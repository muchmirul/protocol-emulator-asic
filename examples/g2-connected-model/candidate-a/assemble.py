#!/usr/bin/env python3
"""Strict offline encoder for the experimental A32 v0 format; no execution model."""

import argparse
import hashlib
import json
from pathlib import Path


# AC §2: OP[31:27], NEXT[26:21], STAMP[20], ARG[19:0].
# Each operand is (name, low_bit, minimum, maximum); omitted ARG bits stay zero.
OPERATIONS = {
    "NOP": (0x00, ()),
    "GPIO": (0x01, (("pin", 0, 0, 7), ("value", 3, 0, 1), ("oe", 4, 0, 1))),
    "ROUTE": (0x02, (("pin", 0, 0, 7), ("mode", 3, 0, 2), ("active", 5, 0, 1))),
    "LIT_LOAD": (0x03, (("literal", 0, 0, 255), ("collect", 8, 0, 1))),
    "TX_REQ": (0x04, ()),
    "TX_LOAD": (0x05, (("collect", 0, 0, 1),)),
    "DRIVE": (0x06, (("dir", 0, 0, 1),)),
    "SHIFT": (0x07, (("src", 0, 0, 10), ("dir", 4, 0, 1))),
    "RX_PUSH": (0x08, ()),
    "DROP": (0x09, ()),
    "CMP": (0x0A, (("cond", 0, 0, 18), ("invert", 5, 0, 1))),
    "CMASK": (0x0B, (("mask", 0, 0, 255), ("value", 8, 0, 255))),
    "LSET": (0x0C, (("which", 0, 0, 1), ("value", 1, 1, 16))),
    "LOOP": (0x0D, (("which", 0, 0, 1), ("target", 1, 0, 63))),
    "BRANCH": (0x0E, (("cond", 0, 0, 18), ("invert", 5, 0, 1), ("target", 6, 0, 63))),
    "TABS": (0x0F, (("tick", 0, 0, 1048575),)),
    "TEVT": (0x10, (("offset", 0, 0, 1048575),)),
    "LIMITABS": (0x11, (("tick", 0, 0, 1048575),)),
    "LIMITEVT": (0x12, (("offset", 0, 0, 1048575),)),
    "TCLEAR": (0x13, (("clear_due", 0, 0, 1), ("clear_limit", 1, 0, 1))),
    "WAIT": (0x14, (("cond", 0, 0, 18), ("invert", 5, 0, 1), ("stable_ticks", 6, 0, 16383))),
    "END": (0x15, (("reason", 0, 0, 255),)),
    "FAULT": (0x16, (("reason", 0, 0, 255),)),
    "WCFG": (0x17, (("busy_reason", 0, 0, 1), ("gate_wait_limit", 1, 1, 524287))),
}
NO_STAMP = {"TABS", "TEVT", "LIMITABS", "LIMITEVT", "TCLEAR", "WCFG"}
COMMON_FIELDS = {"op", "next", "stamp", "label"}


def _integer(value, low, high, context):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{context}: expected integer {low}..{high}, not {value!r}")
    return value


def _target(value, labels, row_count, context):
    if isinstance(value, str):
        if value not in labels:
            raise ValueError(f"{context}: unknown label {value!r}")
        value = labels[value]
    return _integer(value, 0, row_count - 1, context)


def assemble(document, capacity):
    """Return (image_bytes, metadata) for a strict {"rows": [...]} document.

    capacity is exactly integer 128 or 256. Invalid source raises ValueError.
    Metadata contains image identity/size, labels, and per-row numeric encoding
    (index, byte_offset, label, op, next, stamp, arg, word). CLI-only source byte
    identity is not fabricated for this in-memory API. No padding is returned.
    """
    if type(capacity) is not int or capacity not in (128, 256):
        raise ValueError("capacity must be integer 128 or 256")
    if not isinstance(document, dict) or set(document) != {"rows"}:
        raise ValueError('document must be an object with exactly the field "rows"')
    rows = document["rows"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= capacity // 4:
        raise ValueError(f"rows must be a nonempty list of at most {capacity // 4} records")

    labels = {}
    for index, row in enumerate(rows):
        context = f"row {index}"
        if not isinstance(row, dict):
            raise ValueError(f"{context}: expected an object")
        op = row.get("op")
        if not isinstance(op, str) or op not in OPERATIONS:
            raise ValueError(f"{context}: unknown op {op!r}")
        fields = {field[0] for field in OPERATIONS[op][1]}
        unknown = set(row) - COMMON_FIELDS - fields
        missing = ({"op", "next"} | fields) - set(row)
        if unknown or missing:
            raise ValueError(f"{context}: unknown fields {sorted(map(repr, unknown))}; "
                             f"missing fields {sorted(missing)}")
        if type(row.get("stamp", False)) is not bool:
            raise ValueError(f"{context}.stamp: expected boolean")
        if "label" in row:
            label = row["label"]
            if not isinstance(label, str) or not label:
                raise ValueError(f"{context}.label: expected nonempty string")
            if label in labels:
                raise ValueError(f"{context}: duplicate label {label!r}")
            labels[label] = index

    image = bytearray()
    encoded_rows = []
    for index, row in enumerate(rows):
        context = f"row {index}"
        op = row["op"]
        code, fields = OPERATIONS[op]
        successor = _target(row["next"], labels, len(rows), f"{context}.next")
        stamp = row.get("stamp", False)
        if stamp and op in NO_STAMP:
            raise ValueError(f"{context}: STAMP is reserved for {op}")
        values = {}
        arg = 0
        for name, bit, low, high in fields:
            value = row[name]
            if name == "target":
                value = _target(value, labels, len(rows), f"{context}.target")
            else:
                value = _integer(value, low, high, f"{context}.{name}")
            values[name] = value
            arg |= value << bit
        if op == "ROUTE" and values["active"] and values["mode"] == 0:
            raise ValueError(f"{context}: active route requires mode 1 or 2")
        if op == "CMASK" and values["value"] & ~values["mask"]:
            raise ValueError(f"{context}: CMASK value has bits outside mask")
        if op == "TCLEAR" and arg == 0:
            raise ValueError(f"{context}: TCLEAR must select at least one comparison")
        if op == "END" and values["reason"] not in (0x01, 0x02):
            raise ValueError(f"{context}: reserved END reason")
        if op == "FAULT" and values["reason"] not in (0x11, 0x12, 0x13, 0x18):
            raise ValueError(f"{context}: reserved FAULT reason")
        word = (code << 27) | (successor << 21) | (int(stamp) << 20) | arg
        image.extend(word.to_bytes(4, "little"))
        encoded_rows.append({
            "index": index, "byte_offset": 4 * index, "label": row.get("label"),
            "op": op, "next": successor, "stamp": stamp, "arg": arg, "word": word,
        })

    image = bytes(image)
    return image, {
        "format": "A32-v0", "capacity_bytes": capacity, "image_bytes": len(image),
        "row_count": len(rows), "image_sha256": hashlib.sha256(image).hexdigest(),
        "labels": labels, "rows": encoded_rows,
    }


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON field {key!r}")
        result[key] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--capacity", type=int, choices=(128, 256), required=True)
    parser.add_argument("--output-prefix", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        raw_source = args.source.read_bytes()
        document = json.loads(raw_source.decode("utf-8"), object_pairs_hook=_unique_object)
        image, metadata = assemble(document, args.capacity)
        metadata.update({"source_path": str(args.source), "source_bytes": len(raw_source),
                         "source_sha256": hashlib.sha256(raw_source).hexdigest()})
        listing = [
            f"# A32-v0 source={args.source}",
            f"# source_sha256={metadata['source_sha256']} source_bytes={len(raw_source)}",
            f"# rows={metadata['row_count']} image_bytes={len(image)} capacity_bytes={args.capacity}",
            "# row byte word     next stamp arg   op label",
        ]
        for row in metadata["rows"]:
            listing.append(f"{row['index']:02d} {row['byte_offset']:03d} {row['word']:08x} "
                           f"{row['next']:02d} {int(row['stamp'])} {row['arg']:05x} "
                           f"{row['op']} {json.dumps(row['label'])}")
        outputs = {
            ".bin": image,
            ".hex": "".join(f"{byte:02x}\n" for byte in image).encode("ascii"),
            ".rows.hex": "".join(f"{row['word']:08x}\n" for row in metadata["rows"]).encode("ascii"),
            ".lst": ("\n".join(listing) + "\n").encode("utf-8"),
            ".meta.json": (json.dumps(metadata, indent=2, sort_keys=True) + "\n").encode("utf-8"),
        }
        paths = [(Path(str(args.output_prefix) + suffix), payload)
                 for suffix, payload in outputs.items()]
        for path, _ in paths:
            if path.exists() or path.is_symlink():
                raise ValueError(f"refusing to overwrite {path}")
        for path, payload in paths:
            with path.open("xb") as output:
                output.write(payload)
    except (ValueError, OSError, UnicodeError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
