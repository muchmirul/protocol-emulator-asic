"""Encoding-only checks; no candidate DUT or behavioral model is executed."""

import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from assemble import AssemblyError, assemble, main


def scalar(op="NOP", **operands):
    return {"kind": "SCALAR", "next": 0, "alt": 0, "op": op, "stamp": 0, **operands}


def phase():
    return {"duration": 1, "drive_at": 255, "sample_at": 255, "pin": 0,
            "pin_cmd": 0, "gate": 0, "origin": 0, "sample_mode": 0,
            "stamp_gate": 0, "route_cmd": 0}


def phase_row():
    return {"kind": "PHASE", "next": 0, "alt": 0, "repeat_minus_one": 0,
            "dir": 0, "input_src": 0, "tail_cond": 0, "tail_invert": 0,
            "exit_pin": 0, "exit_cmd": 0, "phase0": phase(), "phase1": phase()}


def byte_row():
    return {"kind": "BYTE", "next": 0, "alt": 0, "push_rx": 1,
            "load_kind": 0, "collect": 0, "drive_after": 0, "dir": 0, "literal": 0}


class EncodingTests(unittest.TestCase):
    def reject(self, row, capacity=128):
        with self.assertRaises(AssemblyError):
            assemble({"rows": [row]}, capacity)

    def test_hand_calculated_complete_words_and_little_endian(self):
        # Top 32 SCALAR bits = header012 | op7 | stamp1 | ARG[19:6]=0.
        # ARG1a occupies bits95:90 => next32 bits68000000; low90 bits zero.
        s = scalar("SHIFT", src=10, dir=1)
        s.update(label="start", next="phases", alt=2, stamp=1)
        p = phase_row()
        p.update(label="phases", next=2, alt="start", repeat_minus_one=3, dir=1,
                 input_src=10, tail_cond=18, tail_invert=1, exit_pin=5, exit_cmd=2)
        # PHASE top32=1203d4b6; phases concatenate as two independent 12-digit words.
        p["phase0"].update(duration=0x1234, drive_at=0x56, sample_at=0x78,
                           pin=3, pin_cmd=2, gate=4, origin=1, sample_mode=3,
                           stamp_gate=1, route_cmd=2)
        p["phase1"].update(duration=0x0101, pin=7, pin_cmd=3, stamp_gate=1)
        b = byte_row()
        b.update(next=1, alt="phases", load_kind=2, collect=1,
                 drive_after=1, dir=1, literal=0xA6)
        # BYTE top32=header211 + push80000 + load40000 + collect10000
        #             + drive8000 + dir4000 + literal2980 =211de980.
        expected = ["0123c000680000000000000000000000",
                    "1203d4b61234567874f80101fffff810",
                    "211de980000000000000000000000000"]
        image, meta = assemble({"rows": [s, p, b]}, 128)
        self.assertEqual(image, b"".join(bytes.fromhex(word)[::-1] for word in expected))
        self.assertEqual([r["word_hex"] for r in meta["rows"]], expected)
        self.assertEqual([r["byte_offset"] for r in meta["rows"]], [0, 16, 32])
        self.assertEqual((meta["row_count"], meta["size_bytes"]), (3, 48))
        self.assertEqual(meta["image_sha256"], hashlib.sha256(image).hexdigest())

    def test_every_scalar_opcode_and_operand_position(self):
        # Independent expected OP/ARG values, not derived from encoder tables.
        cases = [
            ("NOP", {}, 0x00, 0),
            ("GPIO", dict(pin=5, value=1, oe=1), 0x01, 0x1D),
            ("ROUTE", dict(pin=6, mode=2, active=1), 0x02, 0x36),
            ("LIT_LOAD", dict(literal=0xA6, collect=1), 0x03, 0x1A6),
            ("TX_REQ", {}, 0x04, 0),
            ("TX_LOAD", dict(collect=1), 0x05, 1),
            ("DRIVE", dict(dir=1), 0x06, 1),
            ("SHIFT", dict(src=9, dir=1), 0x07, 0x19),
            ("RX_PUSH", {}, 0x08, 0),
            ("DROP", {}, 0x09, 0),
            ("CMP", dict(cond=18, invert=1), 0x0A, 0x32),
            ("CMASK", dict(mask=0x5A, value=0x50), 0x0B, 0x505A),
            ("LSET", dict(which=1, value=16), 0x0C, 0x21),
            ("LOOP", dict(which=1), 0x0D, 1),
            ("BRANCH", dict(cond=17, invert=1), 0x0E, 0x31),
            ("TABS", dict(tick=0xABCDE), 0x0F, 0xABCDE),
            ("TEVT", dict(offset=0x54321), 0x10, 0x54321),
            ("LIMITABS", dict(tick=0xFEDCB), 0x11, 0xFEDCB),
            ("LIMITEVT", dict(offset=0x98765), 0x12, 0x98765),
            ("TCLEAR", dict(clear_due=1, clear_limit=1), 0x13, 3),
            ("WAIT", dict(cond=15, invert=1, stable_ticks=0x1234), 0x14, 0x48D2F),
            ("END", dict(reason=2), 0x15, 2),
            ("FAULT", dict(reason=0x18), 0x16, 0x18),
            ("WCFG", dict(busy_reason=1, gate_wait_limit=22000), 0x17, 44001),
        ]
        for op, operands, code, arg in cases:
            with self.subTest(op=op):
                image, _ = assemble({"rows": [scalar(op, **operands)]}, 128)
                word = int.from_bytes(image, "little")
                self.assertEqual(word, (code << 111) | (arg << 90))
                self.assertEqual(word & ((1 << 90) - 1), 0)
                for forbidden in ("arg", "target", "padding", "unexpected"):
                    row = scalar(op, **operands)
                    row[forbidden] = 0
                    self.reject(row)
                for field in ["stamp", *operands]:
                    row = scalar(op, **operands)
                    del row[field]
                    self.reject(row)

    def test_embedded_branch_targets_zero_and_explicit_header(self):
        for row, expected in [
            (scalar("LOOP", which=1), "01268000040000000000000000000000"),
            (scalar("BRANCH", cond=18, invert=1), "01274000c80000000000000000000000"),
        ]:
            row.update(next=1, alt=2)
            if row["op"] == "BRANCH":
                row["stamp"] = 1
            image, _ = assemble({"rows": [row, scalar(), scalar()]}, 128)
            self.assertEqual(image[:16], bytes.fromhex(expected)[::-1])

    def test_targets_labels_and_capacity(self):
        for capacity, count in ((128, 8), (256, 16)):
            rows = [scalar() for _ in range(count)]
            rows[0].update(next=count - 1, alt=count - 1)
            image, _ = assemble({"rows": rows}, capacity)
            self.assertEqual(len(image), capacity)
            for field in ("next", "alt"):
                bad = copy.deepcopy(rows)
                bad[0][field] = count
                with self.assertRaises(AssemblyError):
                    assemble({"rows": bad}, capacity)
            with self.assertRaises(AssemblyError):
                assemble({"rows": rows + [scalar()]}, capacity)
        for field in ("next", "alt"):
            for value in (-1, 1, True, 0.0, "missing"):
                row = scalar("END", reason=1)
                row[field] = value
                self.reject(row)
            row = scalar()
            del row[field]
            self.reject(row)
        for rows in ([scalar(label="x"), scalar(label="x")], [scalar(label="")],
                     [scalar(label=3)], []):
            with self.assertRaises(AssemblyError):
                assemble({"rows": rows}, 128)
        for capacity in (True, 16, 129, 256.0):
            self.reject(scalar(), capacity)

    def test_scalar_reserved_values_and_constant_checks(self):
        invalid = [scalar("ROUTE", pin=0, mode=3, active=0),
                   scalar("ROUTE", pin=0, mode=0, active=1),
                   scalar("SHIFT", src=11, dir=0),
                   scalar("CMASK", mask=0x0F, value=0x10),
                   scalar("TCLEAR", clear_due=0, clear_limit=0)]
        for op in ("CMP", "BRANCH", "WAIT"):
            operands = dict(cond=19, invert=0)
            if op == "WAIT":
                operands["stable_ticks"] = 0
            invalid.append(scalar(op, **operands))
        for value in (0, 17, 31):
            invalid.append(scalar("LSET", which=0, value=value))
        for op, reason in (("END", 0), ("END", 0x11), ("FAULT", 1), ("FAULT", 0x14)):
            invalid.append(scalar(op, reason=reason))
        invalid.append(scalar("WCFG", busy_reason=0, gate_wait_limit=0))
        for row in invalid:
            with self.subTest(row=row):
                self.reject(row)
        for op, operands in (("TABS", dict(tick=0)), ("TEVT", dict(offset=0)),
                             ("LIMITABS", dict(tick=1)), ("LIMITEVT", dict(offset=1)),
                             ("TCLEAR", dict(clear_due=1, clear_limit=0)),
                             ("WCFG", dict(busy_reason=0, gate_wait_limit=1))):
            row = scalar(op, **operands)
            row["stamp"] = 1
            self.reject(row)
        # No dynamic legality inference: current Now/E/valids/policy are not known here.
        for row in [scalar("TABS", tick=0), scalar("TEVT", offset=0),
                    scalar("WAIT", cond=0, invert=0, stable_ticks=0),
                    scalar("CMASK", mask=0, value=0),
                    scalar("ROUTE", pin=0, mode=0, active=0)]:
            assemble({"rows": [row]}, 128)

    def test_phase_constraints_and_no_runtime_route_guessing(self):
        invalid_changes = [dict(duration=0), dict(duration=65536),
                           dict(duration=10, drive_at=10), dict(duration=10, sample_at=10),
                           dict(gate=5), dict(gate=0, origin=1), dict(route_cmd=3),
                           dict(sample_at=255, sample_mode=1), dict(reserved=0)]
        for changes in invalid_changes:
            for lane in ("phase0", "phase1"):
                row = phase_row()
                row[lane].update(changes)
                self.reject(row)
        for field, value in (("input_src", 11), ("tail_cond", 19),
                             ("repeat_minus_one", 16), ("exit_cmd", 4)):
            row = phase_row()
            row[field] = value
            self.reject(row)
        row = phase_row()
        row["phase0"].update(duration=255, drive_at=254, sample_at=254,
                             sample_mode=3, gate=4, origin=0, route_cmd=1, pin_cmd=1)
        # Whether the saved RoutePin conflicts, or F exists, is a DUT runtime check.
        image, _ = assemble({"rows": [row]}, 128)
        self.assertEqual(int.from_bytes(image, "little") & 3, 0)
        self.assertEqual((int.from_bytes(image, "little") >> 48) & 3, 0)
        for lane in ("phase0", "phase1"):
            for field in phase():
                row = phase_row()
                del row[lane][field]
                self.reject(row)

    def test_byte_constraints_and_unused_fields(self):
        for changes in (dict(load_kind=3), dict(push_rx=0), dict(collect=1),
                        dict(drive_after=1), dict(literal=1), dict(dir=1), dict(padding=0)):
            row = byte_row()
            row.update(changes)
            self.reject(row)
        for changes in (dict(load_kind=1, literal=1), dict(load_kind=2, dir=1)):
            row = byte_row()
            row.update(changes)
            self.reject(row)
        row = byte_row()
        row.update(next=0, alt=1)
        with self.assertRaises(AssemblyError):
            assemble({"rows": [row, scalar()]}, 128)
        for load_kind, literal in ((0, 0), (1, 0), (2, 255)):
            row = byte_row()
            row.update(load_kind=load_kind, literal=literal)
            image, _ = assemble({"rows": [row]}, 128)
            self.assertEqual(int.from_bytes(image, "little") & ((1 << 102) - 1), 0)

    def test_type_range_and_schema_rejection(self):
        # Every numeric field rejects bool, negative, fractional and far-too-large.
        representatives = [scalar("GPIO", pin=0, value=0, oe=0),
                           scalar("WAIT", cond=0, invert=0, stable_ticks=0),
                           scalar("WCFG", busy_reason=0, gate_wait_limit=1),
                           phase_row(), byte_row()]
        for template in representatives:
            locations = [(None, key) for key, value in template.items() if type(value) is int]
            if template["kind"] == "PHASE":
                locations += [(lane, key) for lane in ("phase0", "phase1") for key in template[lane]]
            for lane, key in locations:
                for value in (True, -1, 0.5, 1 << 30):
                    row = copy.deepcopy(template)
                    destination = row if lane is None else row[lane]
                    destination[key] = value
                    self.reject(row)
        for doc in ([], {"rows": "x"}, {"rows": [None]}, {"rows": [scalar()], "name": "x"}):
            with self.assertRaises(AssemblyError):
                assemble(doc, 128)
        for kind in (3, "OTHER", True):
            row = scalar()
            row["kind"] = kind
            self.reject(row)
        for op in (24, "RESERVED", True):
            self.reject(scalar(op))
        row = phase_row()
        row["stamp"] = 0
        self.reject(row)
        row = byte_row()
        row["phase0"] = phase()
        self.reject(row)

    def test_cli_outputs_hashes_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "input.json"
            raw = b'{"rows": [{"kind":"SCALAR","next":0,"alt":0,"op":"END","stamp":0,"reason":1}]}\n'
            source.write_bytes(raw)
            prefix = root / "program"
            args = [str(source), "--capacity", "128", "--output-prefix", str(prefix)]
            self.assertEqual(main(args), 0)
            binary = prefix.with_suffix(".bin").read_bytes()
            self.assertEqual(binary, bytes.fromhex("000a8000040000000000000000000000")[::-1])
            byte_lines = prefix.with_suffix(".hex").read_text().splitlines()
            self.assertEqual(bytes(int(line, 16) for line in byte_lines), binary)
            self.assertEqual(Path(str(prefix) + ".rows.hex").read_text(),
                             "000a8000040000000000000000000000\n")
            metadata = json.loads(prefix.with_suffix(".meta.json").read_text())
            self.assertEqual(metadata["source_sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(metadata["image_sha256"], hashlib.sha256(binary).hexdigest())
            self.assertEqual((metadata["size_bytes"], metadata["row_count"]), (16, 1))
            self.assertEqual(len(prefix.with_suffix(".lst").read_text().splitlines()), 1)
            suffixes = (".bin", ".hex", ".rows.hex", ".lst", ".meta.json")
            original = {suffix: Path(str(prefix) + suffix).read_bytes() for suffix in suffixes}
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(args), 1)
            self.assertEqual({suffix: Path(str(prefix) + suffix).read_bytes() for suffix in suffixes}, original)
            # A collision in the final output is checked before creating any earlier output.
            collision = root / "collision"
            Path(str(collision) + ".meta.json").write_bytes(b"keep")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(source), "--capacity", "128", "--output-prefix", str(collision)]), 1)
            self.assertFalse(Path(str(collision) + ".bin").exists())
            self.assertEqual(Path(str(collision) + ".meta.json").read_bytes(), b"keep")
            source.write_text('{"rows": [], "rows": []}')
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(source), "--capacity", "256", "--output-prefix", str(root / "bad")]), 1)
            self.assertFalse((root / "bad.bin").exists())


if __name__ == "__main__":
    unittest.main()
