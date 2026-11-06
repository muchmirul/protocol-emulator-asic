"""Independent static A32 encoding checks, not SystemVerilog/DUT tests."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from assemble import assemble, main


# Hand-calculated full words from AC §2 at NEXT=0/STAMP=0, not production tables.
CASES = [
    ({"op": "NOP"}, 0x00000000),
    ({"op": "GPIO", "pin": 7, "value": 1, "oe": 1}, 0x0800001F),
    ({"op": "ROUTE", "pin": 5, "mode": 2, "active": 1}, 0x10000035),
    ({"op": "LIT_LOAD", "literal": 166, "collect": 1}, 0x180001A6),
    ({"op": "TX_REQ"}, 0x20000000),
    ({"op": "TX_LOAD", "collect": 1}, 0x28000001),
    ({"op": "DRIVE", "dir": 1}, 0x30000001),
    ({"op": "SHIFT", "src": 10, "dir": 1}, 0x3800001A),
    ({"op": "RX_PUSH"}, 0x40000000),
    ({"op": "DROP"}, 0x48000000),
    ({"op": "CMP", "cond": 18, "invert": 1}, 0x50000032),
    ({"op": "CMASK", "mask": 165, "value": 129}, 0x580081A5),
    ({"op": "LSET", "which": 1, "value": 16}, 0x60000021),
    ({"op": "LOOP", "which": 1, "target": 0}, 0x68000001),
    ({"op": "BRANCH", "cond": 18, "invert": 1, "target": 0}, 0x70000032),
    ({"op": "TABS", "tick": 1048575}, 0x780FFFFF),
    ({"op": "TEVT", "offset": 1048575}, 0x800FFFFF),
    ({"op": "LIMITABS", "tick": 1048575}, 0x880FFFFF),
    ({"op": "LIMITEVT", "offset": 1048575}, 0x900FFFFF),
    ({"op": "TCLEAR", "clear_due": 1, "clear_limit": 1}, 0x98000003),
    ({"op": "WAIT", "cond": 18, "invert": 1, "stable_ticks": 16383}, 0xA00FFFF2),
    ({"op": "END", "reason": 2}, 0xA8000002),
    ({"op": "FAULT", "reason": 24}, 0xB0000018),
    ({"op": "WCFG", "busy_reason": 1, "gate_wait_limit": 524287}, 0xB80FFFFF),
]


class EncodingTests(unittest.TestCase):
    def image(self, row, capacity=256):
        return assemble({"rows": [{"next": 0, **row}]}, capacity)[0]

    def reject(self, row):
        with self.assertRaises(ValueError):
            self.image(row)

    def test_every_opcode_full_word_and_little_endian(self):
        for row, expected in CASES:
            with self.subTest(op=row["op"]):
                image, meta = assemble({"rows": [{"next": 0, **row}]}, 128)
                self.assertEqual(image, expected.to_bytes(4, "little"))
                self.assertEqual(meta["rows"][0]["word"], expected)
                self.assertEqual(meta["image_bytes"], 4)
                self.assertEqual(meta["row_count"], 1)
                self.assertEqual(meta["image_sha256"], hashlib.sha256(image).hexdigest())

    def test_header_targets_and_stamp_independent_full_words(self):
        rows = [{"op": "NOP", "next": 7} for _ in range(8)]
        rows[0] = {"op": "GPIO", "pin": 3, "value": 1, "oe": 1, "next": 7, "stamp": True}
        rows[1] = {"op": "BRANCH", "cond": 9, "invert": 1, "target": 5, "next": 7, "stamp": True}
        rows[2] = {"op": "LOOP", "which": 1, "target": 5, "next": 7, "stamp": True}
        image, _ = assemble({"rows": rows}, 128)
        # Header NEXT7=0x00e00000, STAMP=0x00100000. ARGs: 0x1b/0x169/0x0b.
        self.assertEqual(image[:12], bytes.fromhex("1b00f0086901f0700b00f068"))
        self.assertEqual(int.from_bytes(image[:4], "little"), 0x08F0001B)
        self.assertEqual(int.from_bytes(image[4:8], "little"), 0x70F00169)
        self.assertEqual(int.from_bytes(image[8:12], "little"), 0x68F0000B)

    def test_field_types_ranges_and_missing_operands(self):
        # Independent field-width limits; cross-field restrictions are tested below.
        limits = {
            "pin": (0, 7), "value": (0, 1), "oe": (0, 1), "mode": (0, 2),
            "active": (0, 1), "literal": (0, 255), "collect": (0, 1), "dir": (0, 1),
            "src": (0, 10), "cond": (0, 18), "invert": (0, 1), "mask": (0, 255),
            "which": (0, 1), "target": (0, 63), "tick": (0, 1048575),
            "offset": (0, 1048575), "clear_due": (0, 1), "clear_limit": (0, 1),
            "stable_ticks": (0, 16383), "reason": (0, 255),
            "busy_reason": (0, 1), "gate_wait_limit": (1, 524287),
        }
        for original, _ in CASES:
            for field in set(original) - {"op"}:
                low, high = limits[field]
                if field == "value" and original["op"] == "CMASK":
                    low, high = 0, 255
                if field == "value" and original["op"] == "LSET":
                    low, high = 1, 16
                for bad in (low - 1, high + 1, True, False, 0.0, None, [], {}):
                    with self.subTest(op=original["op"], field=field, bad=bad):
                        self.reject({**original, field: bad})
                missing = dict(original)
                del missing[field]
                self.reject(missing)

    def test_legal_boundary_operands(self):
        rows = [
            {"op": "GPIO", "pin": 0, "value": 0, "oe": 0},
            {"op": "ROUTE", "pin": 0, "mode": 0, "active": 0},
            {"op": "ROUTE", "pin": 7, "mode": 1, "active": 1},
            {"op": "LIT_LOAD", "literal": 0, "collect": 0},
            {"op": "TX_LOAD", "collect": 0}, {"op": "DRIVE", "dir": 0},
            {"op": "SHIFT", "src": 0, "dir": 0}, {"op": "CMP", "cond": 0, "invert": 0},
            {"op": "CMASK", "mask": 0, "value": 0},
            {"op": "CMASK", "mask": 255, "value": 255},
            {"op": "LSET", "which": 0, "value": 1},
            {"op": "TABS", "tick": 0}, {"op": "TEVT", "offset": 0},
            {"op": "LIMITABS", "tick": 0}, {"op": "LIMITEVT", "offset": 0},
            {"op": "TCLEAR", "clear_due": 1, "clear_limit": 0},
            {"op": "TCLEAR", "clear_due": 0, "clear_limit": 1},
            {"op": "WAIT", "cond": 0, "invert": 0, "stable_ticks": 0},
            {"op": "WCFG", "busy_reason": 0, "gate_wait_limit": 1},
        ]
        for row in rows:
            with self.subTest(row=row):
                self.assertEqual(len(self.image(row)), 4)

    def test_reserved_reasons_and_cross_field_constraints(self):
        for op, legal in (("END", {1, 2}), ("FAULT", {17, 18, 19, 24})):
            for reason in range(256):
                with self.subTest(op=op, reason=reason):
                    if reason in legal:
                        self.assertEqual(self.image({"op": op, "reason": reason})[0], reason)
                    else:
                        self.reject({"op": op, "reason": reason})
        self.reject({"op": "ROUTE", "pin": 0, "mode": 0, "active": 1})
        self.reject({"op": "CMASK", "mask": 0, "value": 1})
        self.reject({"op": "CMASK", "mask": 254, "value": 255})
        self.reject({"op": "TCLEAR", "clear_due": 0, "clear_limit": 0})

    def test_reserved_selectors(self):
        for src in range(16):
            row = {"op": "SHIFT", "src": src, "dir": 0}
            if src <= 10:
                self.assertEqual(len(self.image(row)), 4)
            else:
                self.reject(row)
        for op in ("CMP", "BRANCH", "WAIT"):
            for cond in range(32):
                row = {"op": op, "cond": cond, "invert": 0}
                if op == "BRANCH":
                    row["target"] = 0
                if op == "WAIT":
                    row["stable_ticks"] = 0
                if cond <= 18:
                    self.assertEqual(len(self.image(row)), 4)
                else:
                    self.reject(row)
        self.reject({"op": "ROUTE", "pin": 0, "mode": 3, "active": 0})

    def test_stamp_type_and_timer_reservation(self):
        timers = {"TABS", "TEVT", "LIMITABS", "LIMITEVT", "TCLEAR", "WCFG"}
        for row, _ in CASES:
            self.assertEqual(self.image({**row, "stamp": False}), self.image(row))
            for bad in (0, 1, "false", None):
                self.reject({**row, "stamp": bad})
            if row["op"] in timers:
                self.reject({**row, "stamp": True})
            else:
                before = int.from_bytes(self.image(row), "little")
                after = int.from_bytes(self.image({**row, "stamp": True}), "little")
                self.assertEqual(after - before, 0x00100000)

    def test_exact_allowlists(self):
        for row, _ in CASES:
            for extra in ("arg", "reserved", "opcode", "drive", "wait", "raw_word"):
                self.reject({**row, extra: 0})
            for extra in ("target", "literal", "stable_ticks", "pin"):
                if extra not in row:
                    self.reject({**row, extra: 0})
        for bad in ("nop", "0x18", "RESERVED", "", 24, True, None, [], {}):
            self.reject({"op": bad})
        self.reject({})
        with self.assertRaises(ValueError):
            assemble({"rows": [{"op": "NOP"}]}, 128)

    def test_document_and_capacity_validation(self):
        for document in (None, [], {}, {"rows": [], "extra": 0}, {"rows": []},
                         {"rows": {}}, {"rows": [None]}, {"rows": [0]}):
            with self.subTest(document=document), self.assertRaises(ValueError):
                assemble(document, 128)
        for capacity in (True, False, 128.0, "128", 0, 64, 129, 512, None):
            with self.subTest(capacity=capacity), self.assertRaises(ValueError):
                self.image({"op": "NOP"}, capacity)

    def test_image_limits_no_filler_and_highest_target(self):
        for capacity, count in ((128, 32), (256, 64)):
            rows = [{"op": "NOP", "next": count - 1} for _ in range(count)]
            rows[-2] = {"op": "LOOP", "next": count - 1, "which": 0, "target": count - 1}
            rows[-1] = {"op": "BRANCH", "next": count - 1, "cond": 1, "invert": 0, "target": count - 1}
            image, meta = assemble({"rows": rows}, capacity)
            self.assertEqual(len(image), capacity)
            self.assertEqual(meta["rows"][-1]["byte_offset"], capacity - 4)
            self.assertEqual(meta["rows"][-2]["arg"], 2 * (count - 1))
            self.assertEqual(meta["rows"][-1]["arg"], 64 * (count - 1) + 1)
            with self.assertRaises(ValueError):
                assemble({"rows": rows + [{"op": "NOP", "next": 0}]}, capacity)
        self.assertEqual(self.image({"op": "NOP"}), bytes(4))

    def test_all_targets_checked_including_terminal_and_untaken(self):
        for row, _ in CASES:
            for bad in (-1, 1, 32, 64, True, False, 0.0, None, [], "missing"):
                self.reject({**row, "next": bad})
        # BRANCH false and LOOP final iteration still must have valid encoded target.
        for row in ({"op": "LOOP", "which": 0},
                    {"op": "BRANCH", "cond": 0, "invert": 0}):
            for bad in (-1, 1, 32, 64, True, 0.0, "missing"):
                self.reject({**row, "target": bad})
        rows = [{"op": "NOP", "next": 0} for _ in range(32)]
        rows[-1] = {"op": "NOP", "next": 32}
        with self.assertRaises(ValueError):
            assemble({"rows": rows}, 128)
        rows[-1] = {"op": "LOOP", "next": 0, "which": 0, "target": 32}
        with self.assertRaises(ValueError):
            assemble({"rows": rows}, 128)

    def test_labels_resolve_only_explicit_targets_without_mutation(self):
        document = {"rows": [
            {"label": "start", "op": "BRANCH", "next": "finish", "target": "start", "cond": 1, "invert": 0},
            {"label": "finish", "op": "END", "next": "finish", "reason": 1},
        ]}
        before = json.dumps(document)
        image, metadata = assemble(document, 128)
        self.assertEqual(json.dumps(document), before)
        self.assertEqual(image, bytes.fromhex("01002070010020a8"))
        self.assertEqual(metadata["labels"], {"start": 0, "finish": 1})
        self.assertEqual(metadata["row_count"], 2)
        self.assertEqual(metadata["rows"][0]["next"], 1)
        self.reject({"op": "GPIO", "label": "p", "pin": "p", "value": 0, "oe": 0})
        document["rows"][0]["op"] = "LOOP"
        del document["rows"][0]["cond"], document["rows"][0]["invert"]
        document["rows"][0]["which"] = 0
        self.assertEqual(assemble(document, 128)[1]["rows"][0]["arg"], 0)

    def test_label_validation(self):
        for label in ("", None, 0, True, []):
            self.reject({"op": "NOP", "label": label})
        with self.assertRaises(ValueError):
            assemble({"rows": [{"op": "NOP", "next": 0, "label": "same"},
                               {"op": "NOP", "next": 0, "label": "same"}]}, 128)


class CLITests(unittest.TestCase):
    def invoke(self, arguments, expected=0):
        with contextlib.redirect_stderr(io.StringIO()):
            if expected:
                with self.assertRaises(SystemExit) as result:
                    main(arguments)
                self.assertEqual(result.exception.code, expected)
            else:
                self.assertEqual(main(arguments), 0)

    def test_cli_artifacts_and_source_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            source = path / "source.json"
            raw = b'{"rows":[{"op":"LIT_LOAD","next":0,"literal":166,"collect":1}]}\n'
            source.write_bytes(raw)
            prefix = path / "image"
            self.invoke([str(source), "--capacity", "128", "--output-prefix", str(prefix)])
            self.assertEqual((path / "image.bin").read_bytes(), bytes.fromhex("a6010018"))
            self.assertEqual((path / "image.hex").read_text().splitlines(), ["a6", "01", "00", "18"])
            self.assertEqual((path / "image.rows.hex").read_text().splitlines(), ["180001a6"])
            metadata = json.loads((path / "image.meta.json").read_text())
            self.assertEqual(metadata["source_sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(metadata["source_bytes"], len(raw))
            self.assertEqual(metadata["row_count"], 1)
            self.assertEqual(metadata["rows"][0]["word"], 0x180001A6)
            listing_row = (path / "image.lst").read_text().splitlines()[-1].split()
            self.assertEqual(int(listing_row[0]), 0)
            self.assertEqual(int(listing_row[2], 16), metadata["rows"][0]["word"])

    def test_cli_refuses_every_existing_output_before_writing(self):
        for suffix in (".bin", ".hex", ".rows.hex", ".lst", ".meta.json"):
            with self.subTest(suffix=suffix), tempfile.TemporaryDirectory() as directory:
                path = Path(directory)
                source = path / "source.json"
                source.write_text('{"rows":[{"op":"NOP","next":0}]}')
                existing = path / ("image" + suffix)
                existing.write_bytes(b"keep original")
                self.invoke([str(source), "--capacity", "256", "--output-prefix", str(path / "image")], 2)
                self.assertEqual(existing.read_bytes(), b"keep original")
                self.assertEqual({p.name for p in path.iterdir()}, {"source.json", existing.name})

    def test_cli_rejects_bad_json_encoding_or_missing_variant(self):
        bad_sources = [b"{", b"\xff", b'{"rows":[{"op":"NOP","next":0,"next":0}]}',
                       b'{"rows":[{"op":"NOP","next":true}]}']
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            source = path / "source.json"
            for raw in bad_sources:
                source.write_bytes(raw)
                self.invoke([str(source), "--capacity", "128", "--output-prefix", str(path / "image")], 2)
                self.assertEqual({p.name for p in path.iterdir()}, {"source.json"})
            source.write_text('{"rows":[{"op":"NOP","next":0}]}')
            self.invoke([str(source), "--output-prefix", str(path / "image")], 2)
            self.invoke([str(source), "--capacity", "512", "--output-prefix", str(path / "image")], 2)


if __name__ == "__main__":
    unittest.main()
