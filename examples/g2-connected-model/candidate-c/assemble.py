#!/usr/bin/env python3
"""Offline encoder for experimental C128 v0. No execution or timing model."""

import argparse
import hashlib
import json
from pathlib import Path
import sys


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
    """Return (little-endian image bytes, metadata) without executing the image.

    capacity is exactly 128 or 256 bytes. The document is {"rows": [...]}.
    Source hashes here use canonical UTF-8 JSON; the CLI additionally hashes the
    exact input file bytes. See ASSEMBLER.md for all required fields and limits.
    """
    if type(capacity) is not int or capacity not in (128, 256):
        raise AssemblyError("capacity must be integer 128 or 256")
    _fields(document, {"rows"}, "document")
    rows = document["rows"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= capacity // 16:
        raise AssemblyError(f"rows must be a list of 1..{capacity // 16} descriptors")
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
    canonical = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    image = bytes(encoded)
    return image, {"format": "C128-v0", "capacity_bytes": capacity,
                   "size_bytes": len(image), "row_count": len(rows),
                   "image_sha256": hashlib.sha256(image).hexdigest(),
                   "canonical_source_sha256": hashlib.sha256(canonical).hexdigest(),
                   "rows": listing}


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise AssemblyError(f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--capacity", type=int, choices=(128, 256), required=True)
    parser.add_argument("--output-prefix", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        raw = args.source.read_bytes()
        document = json.loads(raw, object_pairs_hook=_unique_object)
        image, metadata = assemble(document, args.capacity)
        metadata["source_sha256"] = hashlib.sha256(raw).hexdigest()
        metadata["source_path"] = str(args.source)
        outputs = {
            ".bin": image,
            ".hex": ("".join(f"{byte:02x}\n" for byte in image)).encode("ascii"),
            ".rows.hex": ("".join(row["word_hex"] + "\n" for row in metadata["rows"])).encode("ascii"),
            ".lst": ("".join(f"{row['index']:02d} @{row['byte_offset']:03d} {row['word_hex']} "
                             f"{row['kind']} next={row['next']} alt={row['alt']} "
                             f"label={json.dumps(row['label'])}\n" for row in metadata["rows"])).encode("utf-8"),
            ".meta.json": (json.dumps(metadata, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        }
        paths = {suffix: Path(str(args.output_prefix) + suffix) for suffix in outputs}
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


if __name__ == "__main__":
    sys.exit(main())
