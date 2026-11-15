#!/usr/bin/env python3
"""G3.03 C128 image assembler and validator.

Promoted from examples/g2-connected-model/candidate-c/assemble.py (G2.01)
with the G3.03 additions required by the WP:

  * explicit format version and byte order (image format v1, see below);
  * on-disk image files carry a 7-byte header (format_version, row_count,
    image_bytes, entry_row, tx_count, rx_capacity) before the row data;
  * CLI subcommands:
      assemble  SOURCE [--capacity 128|256] --output-prefix PREFIX
      validate  IMAGE [--capacity 128|256]
    (a bare "assembler.py SOURCE ..." form is accepted and treated as
    assemble, for compatibility with the G2.01/G3.01 harness call style)

Image format v1 (on disk, little-endian throughout):
  offset  field         type   value
  [0]     format_version u8    1
  [1]     row_count    u8     1..16 (hard cap: 256-byte store / 16-byte rows)
  [2:4]   image_bytes  u16    row_count*16
  [4]     entry_row    u8     0..row_count-1
  [5]     tx_count     u8     0..16
  [6]     rx_capacity  u8     0..16
  [7:]    rows         row_count x 16 bytes, each row is a 128-bit word
                       little-endian (byte 7 is bit 7..0 of the word)

The DUT-loadable image is the row section only (image_bytes); the nibble
host loader (rtl/g303_nibble_host.sv) transports exactly those bytes in
WRITE_IMAGE blocks and takes the remaining envelope fields (architecture
id, format revision, entry byte offset, image CRC, pin policy masks) from
the BEGIN_IMAGE frame.

validate exit codes: 0 = legal, 1 = legality violation(s) reported,
2 = usage / unreadable / unknown format.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

FORMAT_VERSION = 1
HEADER_LEN = 7

class AssemblyError(ValueError):
    """The source cannot be represented by the defined C128 encoding."""


# Operand name, least significant ARG bit, width. Embedded targets are fixed zero.
SCALAR_OPS = {
    "NOP": (0x00, ()),
    "GPIO": (0x01, (("pin", 0, 3), ("value", 3, 1), ("oe", 4, 1))),
    "ROUTE": (0x02, (("pin", 0, 3), ("mode", 3, 2), ("active", 5, 1))),
    "LIT_LOAD": (0x03, (("literal", 0, 8), ("collect", 8, 1))),
    "TX_REQ": (0x04, ()),
    "TX_LOAD": (0x05, (("collect", 0, 1),)),
    "DRIVE": (0x06, (("dir", 0, 1),)),
    "SHIFT": (0x07, (("src", 0, 4), ("dir", 4, 1))),
    "RX_PUSH": (0x08, ()),
    "DROP": (0x09, ()),
    "CMP": (0x0A, (("cond", 0, 5), ("invert", 5, 1))),
    "CMASK": (0x0B, (("mask", 0, 8), ("value", 8, 8))),
    "LSET": (0x0C, (("which", 0, 1), ("value", 1, 5))),
    "LOOP": (0x0D, (("which", 0, 1),)),
    "BRANCH": (0x0E, (("cond", 0, 5), ("invert", 5, 1))),
    "TABS": (0x0F, (("tick", 0, 20),)),
    "TEVT": (0x10, (("offset", 0, 20),)),
    "LIMITABS": (0x11, (("tick", 0, 20),)),
    "LIMITEVT": (0x12, (("offset", 0, 20),)),
    "TCLEAR": (0x13, (("clear_due", 0, 1), ("clear_limit", 1, 1))),
    "WAIT": (0x14, (("cond", 0, 5), ("invert", 5, 1), ("stable_ticks", 6, 14))),
    "END": (0x15, (("reason", 0, 8),)),
    "FAULT": (0x16, (("reason", 0, 8),)),
    "WCFG": (0x17, (("busy_reason", 0, 1), ("gate_wait_limit", 1, 19))),
}

PHASE_FIELDS = (
    ("duration", 32, 16), ("drive_at", 24, 8), ("sample_at", 16, 8),
    ("pin", 13, 3), ("pin_cmd", 11, 2), ("gate", 8, 3),
    ("origin", 7, 1), ("sample_mode", 5, 2), ("stamp_gate", 4, 1),
    ("route_cmd", 2, 2),
)
PHASE_HEADER_FIELDS = (
    ("repeat_minus_one", 112, 4), ("dir", 111, 1), ("input_src", 107, 4),
    ("tail_cond", 102, 5), ("tail_invert", 101, 1),
    ("exit_pin", 98, 3), ("exit_cmd", 96, 2),
)
BYTE_FIELDS = (
    ("push_rx", 115, 1), ("load_kind", 113, 2), ("collect", 112, 1),
    ("drive_after", 111, 1), ("dir", 110, 1), ("literal", 102, 8),
)
COMMON = {"kind", "next", "alt"}
TIMER_OPS = {"TABS", "TEVT", "LIMITABS", "LIMITEVT", "TCLEAR", "WCFG"}


def _object(value, where):
    if not isinstance(value, dict) or any(not isinstance(k, str) for k in value):
        raise AssemblyError(f"{where}: expected object with string keys")


def _fields(value, required, where, optional=()):
    _object(value, where)
    missing = set(required) - value.keys()
    extra = value.keys() - set(required) - set(optional)
    if missing or extra:
        raise AssemblyError(f"{where}: missing {sorted(missing)}, unknown {sorted(extra)}")


def _integer(value, name, low, high):
    if type(value) is not int or not low <= value <= high:
        raise AssemblyError(f"{name}: expected integer {low}..{high}, not {value!r}")
    return value


def _pack(value, fields, where):
    word = 0
    for name, shift, width in fields:
        word |= _integer(value[name], f"{where}.{name}", 0, (1 << width) - 1) << shift
    return word


def _selector(value, name, maximum):
    _integer(value, name, 0, maximum)


def _scalar(row, where):
    op = row.get("op")
    if not isinstance(op, str) or op not in SCALAR_OPS:
        raise AssemblyError(f"{where}.op: unknown scalar operation {op!r}")
    code, operands = SCALAR_OPS[op]
    _fields(row, COMMON | {"op", "stamp"} | {f[0] for f in operands}, where, {"label"})
    stamp = _integer(row["stamp"], f"{where}.stamp", 0, 1)
    arg = _pack(row, operands, where)
    if op in TIMER_OPS and stamp:
        raise AssemblyError(f"{where}: {op} requires stamp=0")
    if op == "ROUTE" and (row["mode"] == 3 or (row["active"] and row["mode"] == 0)):
        raise AssemblyError(f"{where}: reserved/disabled active route mode")
    if op == "SHIFT":
        _selector(row["src"], f"{where}.src", 10)
    if op in {"CMP", "BRANCH", "WAIT"}:
        _selector(row["cond"], f"{where}.cond", 18)
    if op == "CMASK" and row["value"] & ~row["mask"]:
        raise AssemblyError(f"{where}: value has bits outside mask")
    if op == "LSET":
        _integer(row["value"], f"{where}.value", 1, 16)
    if op == "TCLEAR" and not arg:
        raise AssemblyError(f"{where}: TCLEAR must select a comparison")
    if op == "END" and row["reason"] not in {0x01, 0x02}:
        raise AssemblyError(f"{where}: reserved END reason")
    if op == "FAULT" and row["reason"] not in {0x11, 0x12, 0x13, 0x18}:
        raise AssemblyError(f"{where}: reserved FAULT reason")
    if op == "WCFG":
        _integer(row["gate_wait_limit"], f"{where}.gate_wait_limit", 1, 524287)
    return (code << 111) | (stamp << 110) | (arg << 90)


def _phase(phase, where):
    _fields(phase, {f[0] for f in PHASE_FIELDS}, where)
    word = _pack(phase, PHASE_FIELDS, where)
    _integer(phase["duration"], f"{where}.duration", 1, 65535)
    _selector(phase["gate"], f"{where}.gate", 4)
    _selector(phase["route_cmd"], f"{where}.route_cmd", 2)
    if phase["gate"] == 0 and phase["origin"]:
        raise AssemblyError(f"{where}: gate=0 requires origin=0")
    for name in ("drive_at", "sample_at"):
        offset = phase[name]
        if offset != 255 and offset >= phase["duration"]:
            raise AssemblyError(f"{where}.{name}: enabled offset must be less than duration")
    if phase["sample_at"] == 255 and phase["sample_mode"]:
        raise AssemblyError(f"{where}: disabled sample requires sample_mode=0")
    return word


def _phase_row(row, where):
    _fields(row, COMMON | {f[0] for f in PHASE_HEADER_FIELDS} | {"phase0", "phase1"}, where, {"label"})
    word = _pack(row, PHASE_HEADER_FIELDS, where)
    _selector(row["input_src"], f"{where}.input_src", 10)
    _selector(row["tail_cond"], f"{where}.tail_cond", 18)
    return word | (_phase(row["phase0"], f"{where}.phase0") << 48) | _phase(row["phase1"], f"{where}.phase1")


def _byte(row, where):
    _fields(row, COMMON | {f[0] for f in BYTE_FIELDS}, where, {"label"})
    word = _pack(row, BYTE_FIELDS, where)
    if row["load_kind"] == 3:
        raise AssemblyError(f"{where}: reserved load_kind")
    if not row["push_rx"] and not row["load_kind"]:
        raise AssemblyError(f"{where}: BYTE requires a push or load")
    if row["load_kind"] != 2 and row["literal"]:
        raise AssemblyError(f"{where}: literal must be zero without literal load")
    if row["load_kind"] == 0 and (row["collect"] or row["drive_after"]):
        raise AssemblyError(f"{where}: collect/drive_after requires a load")
    if not row["drive_after"] and row["dir"]:
        raise AssemblyError(f"{where}: unused dir must be zero")
    return word


def _target(value, labels, count, where):
    if isinstance(value, str):
        if value not in labels:
            raise AssemblyError(f"{where}: unknown label {value!r}")
        value = labels[value]
    return _integer(value, where, 0, count - 1)


def assemble(document, capacity):
    """Return (little-endian row bytes, header fields, metadata) without executing.

    capacity is exactly 128 or 256 bytes. document is
    {"rows": [...], "entry_row": i, "tx_count": k, "rx_capacity": r}
    (the three header fields are optional, defaults 0/0/16).
    """
    if type(capacity) is not int or capacity not in (128, 256):
        raise AssemblyError("capacity must be integer 128 or 256")
    _fields(document, {"rows"}, "document", {"entry_row", "tx_count", "rx_capacity"})
    rows = document["rows"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= capacity // 16:
        raise AssemblyError(f"rows must be a list of 1..{capacity // 16} descriptors")
    entry_row = _integer(document.get("entry_row", 0), "entry_row", 0, len(rows) - 1)
    tx_count = _integer(document.get("tx_count", 0), "tx_count", 0, 16)
    rx_capacity = _integer(document.get("rx_capacity", 16), "rx_capacity", 0, 16)
    labels = {}
    for index, row in enumerate(rows):
        _object(row, f"row {index}")
        if "label" in row:
            label = row["label"]
            if not isinstance(label, str) or not label or label in labels:
                raise AssemblyError(f"row {index}: label must be a unique nonempty string")
            labels[label] = index
    encoded = bytearray()
    listing = []
    kinds = {"SCALAR": (0, _scalar), "PHASE": (1, _phase_row), "BYTE": (2, _byte)}
    for index, row in enumerate(rows):
        where = f"row {index}"
        kind = row.get("kind")
        if not isinstance(kind, str) or kind not in kinds:
            raise AssemblyError(f"{where}: unknown kind {kind!r}")
        code, encode = kinds[kind]
        payload = encode(row, where)
        next_pc = _target(row["next"], labels, len(rows), f"{where}.next")
        alt_pc = _target(row["alt"], labels, len(rows), f"{where}.alt")
        if kind == "BYTE" and alt_pc != next_pc:
            raise AssemblyError(f"{where}: BYTE alt must equal next")
        word = (code << 124) | (next_pc << 120) | (alt_pc << 116) | payload
        data = word.to_bytes(16, "little")
        encoded.extend(data)
        listing.append({"index": index, "byte_offset": index * 16,
                        "label": row.get("label"), "kind": kind,
                        "next": next_pc, "alt": alt_pc,
                        "word_hex": f"{word:032x}", "bytes_hex": data.hex()})
    canonical = json.dumps({"rows": rows, "entry_row": entry_row,
                            "tx_count": tx_count, "rx_capacity": rx_capacity},
                           sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    image = bytes(encoded)
    header = {"format_version": FORMAT_VERSION, "row_count": len(rows),
              "image_bytes": len(image), "entry_row": entry_row,
              "tx_count": tx_count, "rx_capacity": rx_capacity}
    return image, header, {"format": f"C128-v0 (image v{FORMAT_VERSION})",
                           "byte_order": "little-endian (16-byte rows, u16 header fields)",
                           "capacity_bytes": capacity,
                           "size_bytes": len(image), "row_count": len(rows),
                           "image_sha256": hashlib.sha256(image).hexdigest(),
                           "canonical_source_sha256": hashlib.sha256(canonical).hexdigest(),
                           "rows": listing}


def encode_image_v1(row_bytes, header):
    """Pack the G3.03 image v1 file: 7-byte header + row section."""
    out = bytearray()
    out.append(header["format_version"])
    out.append(header["row_count"])
    out += header["image_bytes"].to_bytes(2, "little")
    out.append(header["entry_row"])
    out.append(header["tx_count"])
    out.append(header["rx_capacity"])
    out += row_bytes
    return bytes(out)


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise AssemblyError(f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def cmd_assemble(argv):
    try:
        raw = argv.source.read_bytes()
        document = json.loads(raw, object_pairs_hook=_unique_object)
        image, header, metadata = assemble(document, argv.capacity)
        image_v1 = encode_image_v1(image, header)
        metadata["image_v1_sha256"] = hashlib.sha256(image_v1).hexdigest()
        metadata["source_sha256"] = hashlib.sha256(raw).hexdigest()
        metadata["source_path"] = str(argv.source)
        metadata["header"] = header
        outputs = {
            ".img": image_v1,
            ".bin": image,
            ".hex": ("".join(f"{byte:02x}\n" for byte in image)).encode("ascii"),
            ".rows.hex": ("".join(row["word_hex"] + "\n" for row in metadata["rows"])).encode("ascii"),
            ".lst": ("".join(f"{row['index']:02d} @{row['byte_offset']:03d} {row['word_hex']} "
                             f"{row['kind']} next={row['next']} alt={row['alt']} "
                             f"label={json.dumps(row['label'])}\n" for row in metadata["rows"])).encode("utf-8"),
            ".meta.json": (json.dumps(metadata, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        }
        paths = {suffix: Path(str(argv.output_prefix) + suffix) for suffix in outputs}
        for path in paths.values():
            if path.exists() or path.is_symlink():
                raise AssemblyError(f"refusing to overwrite {path}")
        for suffix, content in outputs.items():
            with paths[suffix].open("xb") as output:
                output.write(content)
    except (AssemblyError, OSError, ValueError, UnicodeError) as exc:
        print(f"assembly rejected: {exc}", file=sys.stderr)
        return 1
    return 0


# ---------------------------------------------------------------- validator

def _check_phase_word(p, where, errors):
    duration = p >> 32
    route_cmd = (p >> 2) & 3
    gate = (p >> 8) & 7
    origin = (p >> 7) & 1
    drive_at = (p >> 24) & 0xFF
    sample_at = (p >> 16) & 0xFF
    sample_mode = (p >> 5) & 3
    if duration == 0:
        errors.append(f"{where}: phase duration 0")
    if route_cmd == 3:
        errors.append(f"{where}: reserved route_cmd 3")
    if gate > 4:
        errors.append(f"{where}: gate code {gate} > 4")
    if gate == 0 and origin:
        errors.append(f"{where}: gate=0 requires origin=0")
    if sample_at == 255 and sample_mode != 0:
        errors.append(f"{where}: disabled sample requires sample_mode=0")
    if 0 < duration:
        if drive_at != 255 and drive_at >= duration:
            errors.append(f"{where}: drive_at {drive_at} >= duration {duration}")
        if sample_at != 255 and sample_at >= duration:
            errors.append(f"{where}: sample_at {sample_at} >= duration {duration}")


def validate_row_word(word, index, row_count, errors):
    where = f"row {index}"
    kind = word >> 124
    next_row = (word >> 120) & 0xF
    alt_row = (word >> 116) & 0xF
    payload = word & ((1 << 116) - 1)
    if next_row >= row_count:
        errors.append(f"{where}.next={next_row} out of bounds (row_count {row_count})")
    if alt_row >= row_count:
        errors.append(f"{where}.alt={alt_row} out of bounds (row_count {row_count})")
    if kind not in (0, 1, 2):
        errors.append(f"{where}: illegal kind {kind} (core rejects with 0x13)")
        return
    if kind == 0:  # SCALAR
        if payload & ((1 << 90) - 1):
            errors.append(f"{where}: reserved SCALAR bits [89:0] nonzero")
        op = (payload >> 111) & 0x1F
        stamp = (payload >> 110) & 1
        arg = (payload >> 90) & 0xFFFFF
        if op >= 0x18:
            errors.append(f"{where}: unconditionally illegal op 0x{op:02x}")
            return
        if op in (0x0F, 0x10, 0x11, 0x12, 0x13, 0x17) and stamp:
            errors.append(f"{where}: timer-bypass op 0x{op:02x} requires stamp=0")
        name = next((n for n, (c, _) in SCALAR_OPS.items() if c == op), f"0x{op:02x}")
        _, operands = SCALAR_OPS[name]
        allowed = 0
        for _, shift, width in operands:
            allowed |= (1 << width) - 1 << shift
        if arg & ~allowed:
            errors.append(f"{where}: {name} operand bits outside declared fields ({arg:#x} & ~{allowed:#x})")
        if op == 0x02 and ((arg >> 3) & 3 == 3 or (arg >> 5) & 1 and (arg >> 3) & 3 == 0):
            errors.append(f"{where}: ROUTE reserved/disabled active mode")
        if op == 0x07 and (arg & 0xF) > 10:
            errors.append(f"{where}: SHIFT src > 10")
        if op in (0x0A, 0x0E, 0x14) and (arg & 0x1F) > 18:
            errors.append(f"{where}: condition code > 18")
        if op == 0x0B:
            mask = arg & 0xFF
            value = (arg >> 8) & 0xFF
            if value & ~mask:
                errors.append(f"{where}: CMASK value has bits outside mask")
        if op == 0x0C and not 1 <= (arg >> 1) & 0x1F <= 16:
            errors.append(f"{where}: LSET value outside 1..16")
        if op == 0x13 and arg == 0:
            errors.append(f"{where}: TCLEAR must select a comparison")
        if op == 0x15 and (arg & 0xFF) not in (0x01, 0x02):
            errors.append(f"{where}: reserved END reason 0x{arg & 0xFF:02x}")
        if op == 0x16 and (arg & 0xFF) not in (0x11, 0x12, 0x13, 0x18):
            errors.append(f"{where}: reserved FAULT reason 0x{arg & 0xFF:02x}")
        if op == 0x17 and not 1 <= (arg >> 1) & 0x7FFFF <= 524287:
            errors.append(f"{where}: WCFG gate_wait_limit outside 1..524287")
    elif kind == 1:  # PHASE
        input_src = (word >> 107) & 0xF
        tail_cond = (word >> 102) & 0x1F
        if input_src > 10:
            errors.append(f"{where}: input_src > 10")
        if tail_cond > 18:
            errors.append(f"{where}: tail_cond > 18")
        _check_phase_word((word >> 48) & 0xFFFFFFFFFFFF, f"{where}.phase0", errors)
        _check_phase_word(word & 0xFFFFFFFFFFFF, f"{where}.phase1", errors)
    else:  # BYTE
        if word & ((1 << 102) - 1):
            errors.append(f"{where}: reserved BYTE bits [101:0] nonzero")
        if alt_row != next_row:
            errors.append(f"{where}: BYTE alt must equal next")
        load_kind = (word >> 113) & 3
        push_rx = (word >> 115) & 1
        collect = (word >> 112) & 1
        drive_after = (word >> 111) & 1
        dir_bit = (word >> 110) & 1
        literal = (word >> 102) & 0xFF
        if load_kind == 3:
            errors.append(f"{where}: reserved BYTE load_kind 3")
        if not push_rx and not load_kind:
            errors.append(f"{where}: BYTE requires a push or load")
        if load_kind != 2 and literal:
            errors.append(f"{where}: literal must be zero without literal load")
        if load_kind == 0 and (collect or drive_after):
            errors.append(f"{where}: collect/drive_after requires a load")
        if not drive_after and dir_bit:
            errors.append(f"{where}: unused dir must be zero")


def parse_image_v1(data):
    """Return (header dict, row_bytes) for an image v1 file, or raise ValueError."""
    if len(data) < HEADER_LEN:
        raise ValueError(f"file too short for image v1 header ({len(data)} bytes)")
    fv = data[0]
    if fv != FORMAT_VERSION:
        raise ValueError(f"unknown format_version {fv} (expected {FORMAT_VERSION})")
    row_count = data[1]
    image_bytes = data[2] | (data[3] << 8)
    entry_row, tx_count, rx_capacity = data[4], data[5], data[6]
    if image_bytes != row_count * 16:
        raise ValueError(f"image_bytes {image_bytes} != row_count*16 ({row_count}*16)")
    if len(data) != HEADER_LEN + image_bytes:
        raise ValueError(f"file size {len(data)} != header+rows ({HEADER_LEN + image_bytes})")
    header = {"format_version": fv, "row_count": row_count, "image_bytes": image_bytes,
              "entry_row": entry_row, "tx_count": tx_count, "rx_capacity": rx_capacity}
    return header, data[HEADER_LEN:]


def cmd_validate(argv):
    errors = []
    try:
        data = argv.image.read_bytes()
    except OSError as exc:
        print(f"validate: cannot read {argv.image}: {exc}", file=sys.stderr)
        return 2
    # Accept either image v1 (header) or raw rows (bin/hex).
    raw_hex = False
    try:
        header, row_bytes = parse_image_v1(data)
    except ValueError as exc:
        text = data.decode("ascii", "ignore").strip()
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        if lines and all(len(ln) == 32 and all(c in "0123456789abcdefABCDEF" for c in ln)
                         for ln in lines):
            # word hex: one 128-bit little-endian row word per line (.rows.hex)
            row_bytes = b"".join(int(ln, 16).to_bytes(16, "little") for ln in lines)
            raw_hex = True
        elif text and all(ch in "0123456789abcdefABCDEF" for ch in text.replace("\n", "")) \
                and len(text.replace("\n", "")) % 2 == 0:
            # byte hex: pairs of hex digits (.hex)
            row_bytes = bytes(int(text.replace("\n", "")[i:i+2], 16)
                              for i in range(0, len(text.replace("\n", "")), 2))
            raw_hex = True
        elif len(data) % 16 == 0 and 1 <= len(data) // 16 <= 16:
            # raw binary rows (.bin)
            row_bytes = data
            raw_hex = True
        else:
            print(f"validate: {exc}; not a recognizable image "
                  f"(image v1, raw rows, byte hex or word hex)", file=sys.stderr)
            return 2
    if not raw_hex:
        if not 1 <= header["row_count"] <= argv.capacity // 16:
            errors.append(f"row_count {header['row_count']} outside 1..{argv.capacity // 16}")
        if header["entry_row"] >= header["row_count"]:
            errors.append(f"entry_row {header['entry_row']} >= row_count {header['row_count']}")
        if header["tx_count"] > 16:
            errors.append(f"tx_count {header['tx_count']} > 16")
        if header["rx_capacity"] > 16:
            errors.append(f"rx_capacity {header['rx_capacity']} > 16")
        if header["image_bytes"] > argv.capacity:
            errors.append(f"image_bytes {header['image_bytes']} exceeds capacity {argv.capacity}")
    else:
        header = {"row_count": len(row_bytes) // 16}
        if header["row_count"] > argv.capacity // 16:
            errors.append(f"row_count {header['row_count']} exceeds capacity {argv.capacity // 16}")
    words = [int.from_bytes(row_bytes[i * 16:(i + 1) * 16], "little")
             for i in range(header["row_count"])]
    for index, word in enumerate(words):
        validate_row_word(word, index, header["row_count"], errors)
    if errors:
        for e in errors:
            print(f"illegal: {e}", file=sys.stderr)
        return 1
    if "format_version" in header:
        print(f"legal: image v{header['format_version']} {header['row_count']} rows "
              f"({header['image_bytes']} bytes), entry_row={header.get('entry_row', 0)}, "
              f"tx_count={header.get('tx_count', 0)}, rx_capacity={header.get('rx_capacity', 16)}")
    else:
        print(f"legal: raw rows {header['row_count']} rows ({header['row_count']*16} bytes)")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd")
    pa = sub.add_parser("assemble", help="assemble a row spec into image files")
    pa.add_argument("source", type=Path)
    pa.add_argument("--capacity", type=int, choices=(128, 256), required=True)
    pa.add_argument("--output-prefix", type=Path, required=True)
    pv = sub.add_parser("validate", help="validate an image file (image v1 or raw rows)")
    pv.add_argument("image", type=Path)
    pv.add_argument("--capacity", type=int, choices=(128, 256), default=256)
    args = parser.parse_args(argv)
    if args.cmd == "assemble":
        return cmd_assemble(args)
    if args.cmd == "validate":
        return cmd_validate(args)
    # Legacy form: assembler.py SOURCE --capacity N --output-prefix P
    if len(sys.argv) > 1 and sys.argv[1] not in ("assemble", "validate", "-h", "--help"):
        legacy = argparse.ArgumentParser()
        legacy.add_argument("source", type=Path)
        legacy.add_argument("--capacity", type=int, choices=(128, 256), required=True)
        legacy.add_argument("--output-prefix", type=Path, required=True)
        return cmd_assemble(legacy.parse_args())
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
