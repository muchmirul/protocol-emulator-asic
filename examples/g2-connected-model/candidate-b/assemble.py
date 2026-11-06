#!/usr/bin/env python3
"""Assemble experimental Candidate-B fixed 64-bit rows; stdlib only.

Usage (repository root):
  .venv/bin/python examples/g2-connected-model/candidate-b/assemble.py SOURCE.json

Outputs default to images/SOURCE.{bin,hex,rows.hex,lst,meta.json}. .hex is one
byte per line in physical-address order; .rows.hex is a human-readable 64-bit
word per line, NOT the byte-wide RAM input. No padding or implicit rows exist.
Assembly proves field encodability only, not execution, timing or pin policy.
"""
import argparse
import binascii
import hashlib
import json
from pathlib import Path
import sys

KIND = {"ACT": 0, "DATA": 1, "WAIT": 2, "BRANCH": 3, "SET": 4, "TERM": 5}
FLOW = {"NEXT": 0, "JUMP": 1, "LOOP0": 2, "LOOP1": 3, "CALL": 4, "RETURN": 5}
OP = {"LOAD_IMMEDIATE": 0, "TX_TO_SHIFT": 1, "SHIFT_TO_RX": 2,
      "LOAD_L0_IMMEDIATE": 3, "LOAD_L1_IMMEDIATE": 4,
      "LOAD_L0_TX_REMAINING": 5, "LOAD_L1_RX_REMAINING": 6}
SERIAL = {"HOLD": 0, "SHIFT_INPUT": 1, "SHIFT_ZERO": 2, "SHIFT_ONE": 3}
CONDITION = {"TRUE": 0, "INPUT": 1, "L0_ZERO": 2, "L1_ZERO": 3,
             "TX_REMAINING": 4, "RX_REMAINING": 5, "RUN_AGE": 6,
             "PHASE_AGE": 7, "WAIT_AGE": 8}
REASON = {"COMPLETE": 0x01, "PEER_NACK": 0x02, "RUN_TIMEOUT": 0x10,
          "WAIT_TIMEOUT": 0x11, "BUS_BUSY": 0x12, "ILLEGAL_EXECUTION": 0x13,
          "ADDRESS_BOUNDS": 0x14, "PIN_POLICY": 0x15, "TX_UNDERFLOW": 0x16,
          "RX_OVERFLOW": 0x17, "UART_FRAMING": 0x18, "SERVICE_TIMEOUT": 0x1a}
REFERENCE = {"WAIT_ENTRY": 0, "WAIT_ORIGIN": 1, "RUN_ENTRY": 2}
EXPIRY = {"WAIT_TIMEOUT": 0, "BUS_BUSY": 1}
# (least-significant bit, width); reserved bits are never writable.
COMMON = {"due": (45, 16), "phase_reset": (44, 1), "flow": (41, 3), "target": (36, 5)}
FIELDS = {
    "ACT": {**COMMON, "W": (28, 8), "D": (20, 8), "O": (12, 8),
            "input_pin": (9, 3), "lsb_first": (8, 1), "serial_mode": (6, 2), "drive": (5, 1)},
    "DATA": {**COMMON, "operation": (33, 3), "immediate": (25, 8)},
    "WAIT": {"reference": (59, 2), "timeout": (38, 21), "stable_ticks": (22, 16),
             "M": (14, 8), "X": (6, 8), "success_target": (1, 5), "expiry_reason": (0, 1)},
    "BRANCH": {"condition": (57, 4), "input_pin": (54, 3), "invert": (53, 1),
               "true_target": (48, 5), "false_target": (43, 5), "immediate": (22, 21)},
    "SET": {"target": (56, 5), "W": (48, 8), "D": (40, 8), "O": (32, 8),
            "route_write": (31, 1), "route_enable": (30, 1), "route_pin": (27, 3),
            "route_open_drain": (26, 1), "L0_write": (25, 1), "L0_value": (20, 5),
            "L1_write": (19, 1), "L1_value": (14, 5),
            "phase_reset": (13, 1), "wait_origin_reset": (12, 1)},
    "TERM": {"fault": (60, 1), "reason": (52, 8)},
}
ENUMS = {"flow": FLOW, "operation": OP, "serial_mode": SERIAL, "condition": CONDITION,
         "reason": REASON, "reference": REFERENCE, "expiry_reason": EXPIRY}
TARGETS = {"target", "success_target", "true_target", "false_target"}


class AssemblyError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise AssemblyError(message)


def integer(value, name, labels=None):
    if isinstance(value, str):
        if labels is not None and value in labels:
            return labels[value]
        if name in ENUMS and value in ENUMS[name]:
            return ENUMS[name][value]
        try:
            return int(value, 0)
        except ValueError as exc:
            raise AssemblyError(f"{name}: unknown name/integer {value!r}") from exc
    require(isinstance(value, int), f"{name}: integer required")
    return int(value)


def checked_row(row, index, labels, count):
    require(isinstance(row, dict), "row must be an object")
    kind = row.get("kind")
    require(kind in FIELDS, f"unsupported kind {kind!r}")
    fields = FIELDS[kind]
    extra = set(row) - set(fields) - {"kind", "label", "note"}
    require(not extra, f"unknown/reserved fields {sorted(extra)}")
    values = {}
    word = KIND[kind] << 61
    for name, (bit, width) in fields.items():
        value = integer(row.get(name, 0), name, labels if name in TARGETS else None)
        require(0 <= value < (1 << width), f"{name}={value} does not fit {width} bits")
        values[name] = value
        word |= value << bit
    v = values

    def target(name):
        require(0 <= v[name] < count, f"{name}={v[name]} outside {count} initialized rows")

    def fallthrough():
        require(index + 1 < count, "fallthrough/return address outside initialized rows")

    if kind in ("ACT", "DATA"):
        require(v["flow"] <= 5, "unsupported flow")
        if v["flow"] in (0, 5):
            require(v["target"] == 0, "NEXT/RETURN requires target=0")
        else:
            target("target")
        if v["flow"] in (0, 2, 3, 4):
            fallthrough()
    if kind in ("ACT", "SET"):
        require((v["D"] | v["O"]) & ~v["W"] == 0, "GPIO D/O outside W must be zero")
    if kind == "DATA":
        op = v["operation"]
        require(op <= 6, "unsupported DATA operation")
        if op not in (0, 3, 4):
            require(v["immediate"] == 0, "unused DATA immediate must be zero")
        if op in (3, 4):
            require(v["immediate"] <= 16, "loop immediate exceeds 16")
        require(not (op in (3, 5) and v["flow"] == 2), "L0 load conflicts with LOOP0")
        require(not (op in (4, 6) and v["flow"] == 3), "L1 load conflicts with LOOP1")
    elif kind == "WAIT":
        require(v["reference"] <= 2, "unsupported WAIT reference")
        require(0 < v["timeout"] < 2_000_000, "WAIT timeout must be 1..1999999")
        require(v["M"] != 0, "WAIT mask must be nonzero")
        require(v["X"] & ~v["M"] == 0, "WAIT X outside M must be zero")
        require("success_target" in row, "WAIT needs explicit success_target")
        target("success_target")
    elif kind == "BRANCH":
        require(v["condition"] <= 8, "unsupported BRANCH condition")
        require(v["condition"] == 1 or v["input_pin"] == 0, "unused BRANCH input_pin must be zero")
        require(v["condition"] in (6, 7, 8) or v["immediate"] == 0,
                "unused BRANCH immediate must be zero")
        for name in ("true_target", "false_target"):
            require(name in row, f"BRANCH needs explicit {name}")
            target(name)
    elif kind == "SET":
        require("target" in row, "SET needs explicit target")
        target("target")
        if not v["route_write"]:
            require(not (v["route_enable"] or v["route_pin"] or v["route_open_drain"]),
                    "unwritten route fields must be zero")
        elif not v["route_enable"]:
            require(not (v["route_pin"] or v["route_open_drain"]),
                    "disabled route pin/OD must be zero")
        for loop in ("L0", "L1"):
            require(v[loop + "_value"] <= 16, f"{loop} exceeds 16")
            require(v[loop + "_write"] or v[loop + "_value"] == 0,
                    f"unwritten {loop} value must be zero")
    elif kind == "TERM":
        valid = set(range(0x10, 0x1b)) - {0x19} if v["fault"] else {1, 2}
        require(v["reason"] in valid, "TERM reason not legal for fault/DONE selection")
    return word, values


def assemble(source, capacity=256):
    require(capacity in (128, 256), "capacity must be 128 or 256 bytes")
    require(isinstance(source, dict), "source must be an object")
    require(source.get("format") == "candidate-b64-experimental-v1", "unsupported source format")
    rows = source.get("rows")
    require(isinstance(rows, list) and rows, "rows must be a nonempty array")
    require(len(rows) * 8 <= capacity,
            f"image needs {len(rows)} rows/{len(rows) * 8} bytes; capacity is {capacity} bytes")
    labels = {}
    for index, row in enumerate(rows):
        require(isinstance(row, dict), f"row {index}: object required")
        label = row.get("label")
        if label is not None:
            require(isinstance(label, str) and label and label not in labels,
                    f"row {index}: missing/duplicate label {label!r}")
            labels[label] = index
    entry = integer(source.get("entry", 0), "entry", labels)
    require(0 <= entry < len(rows), "entry row outside initialized image")
    encoded = []
    for index, row in enumerate(rows):
        try:
            word, values = checked_row(row, index, labels, len(rows))
        except AssemblyError as exc:
            raise AssemblyError(f"row {index} ({row.get('label', '')}): {exc}") from exc
        encoded.append({"row": index, "byte_address": index * 8,
                        "label": row.get("label"), "kind": row["kind"],
                        "word_hex": f"{word:016x}", "bytes_hex": word.to_bytes(8, "little").hex(),
                        "fields": values, "note": row.get("note", "")})
    image = b"".join(bytes.fromhex(row["bytes_hex"]) for row in encoded)
    metadata = {
        "format": source["format"], "status": "assembled-not-execution-or-timing-qualified",
        "architecture_id": None, "image_format_revision": None,
        "identifier_status": "experimental encoding; no assigned G1 transport identifiers",
        "capacity_bytes": capacity, "image_bytes": len(image), "row_count": len(rows),
        "entry_row": entry, "entry_byte_offset": entry * 8,
        "crc16_ccitt_false": f"{binascii.crc_hqx(image, 0xffff):04x}",
        "sha256": hashlib.sha256(image).hexdigest(),
        "byte_order": "little-endian eight-byte rows; hex is one physical-address byte per line",
        "labels": {label: {"row": index, "byte_address": index * 8} for label, index in labels.items()},
        "experiment": source.get("experiment", {}), "pin_policy": source.get("pin_policy", {}),
        "rows": encoded,
    }
    return image, metadata


def write_outputs(prefix, image, metadata, source_path):
    prefix.parent.mkdir(parents=True, exist_ok=True)
    metadata["source"] = str(source_path.resolve())
    Path(str(prefix) + ".bin").write_bytes(image)
    Path(str(prefix) + ".hex").write_text("".join(f"{byte:02x}\n" for byte in image))
    Path(str(prefix) + ".rows.hex").write_text("".join(row["word_hex"] + "\n" for row in metadata["rows"]))
    listing = ["# Candidate-B experimental 64-bit rows; not a timing/execution pass",
               f"# {len(image)} bytes; entry byte {metadata['entry_byte_offset']}; CRC {metadata['crc16_ccitt_false']}",
               "# row byte 64-bit-word       physical bytes (lowest address first) label/kind"]
    for row in metadata["rows"]:
        physical = " ".join(f"{byte:02x}" for byte in bytes.fromhex(row["bytes_hex"]))
        listing.append(f"{row['row']:02d} {row['byte_address']:03x} {row['word_hex']} {physical} {row['label'] or '-'} {row['kind']}")
        listing.append("    " + json.dumps(row["fields"], sort_keys=True))
        if row["note"]:
            listing.append("    # " + row["note"])
    Path(str(prefix) + ".lst").write_text("\n".join(listing) + "\n")
    Path(str(prefix) + ".meta.json").write_text(json.dumps(metadata, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--capacity", type=int, choices=(128, 256), default=256)
    parser.add_argument("--output-prefix", type=Path)
    args = parser.parse_args()
    prefix = args.output_prefix or Path(__file__).resolve().parent / "images" / args.source.stem
    raw = args.source.read_text()
    try:
        source = json.loads(raw)
        image, metadata = assemble(source, args.capacity)
    except (AssemblyError, json.JSONDecodeError) as exc:
        prefix.parent.mkdir(parents=True, exist_ok=True)
        failed = {"status": "rejected", "error": str(exc), "capacity_bytes": args.capacity,
                  "source_path": str(args.source.resolve()), "source_text": raw}
        Path(str(prefix) + ".failed.json").write_text(json.dumps(failed, indent=2) + "\n")
        print(f"REJECTED: {exc}; preserved {prefix}.failed.json", file=sys.stderr)
        return 1
    write_outputs(prefix, image, metadata, args.source)
    print(f"ASSEMBLED {len(image)} bytes ({metadata['row_count']} rows), entry={metadata['entry_byte_offset']}, CRC={metadata['crc16_ccitt_false']}: {prefix}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
