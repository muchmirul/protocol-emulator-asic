#!/usr/bin/env python3
"""Synthetic checker sensitivity tests, NOT hardware runs or coverage."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

import check_trace as check

ROOT = Path(__file__).parent


class IndependentCheckerTests(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads((ROOT / "trace-schema.json").read_text())
        self.expected = json.loads((ROOT / "smoke-expectations.json").read_text())["A32"]

    def snapshot(self):
        return {key: "0" * width for key, width in self.schema["widths"].items()}

    def test_unknown_is_not_zero(self):
        self.assertIsNone(check.number("000x0000"))
        self.assertIsNone(check.number("zz"))
        self.assertEqual(check.number("10100110"), 166)

    def test_field_and_sequence_corruptions(self):
        snap = self.snapshot()
        records = [{"kind":"pin","seq":0,"time_ps":0, **{x:snap[x] for x in check.PIN_FIELDS}},
                   {"kind":"edge","seq":1,"time_ps":25001,"edge_id":1,"pre":dict(snap),"post":dict(snap)}]
        checks = check.Checks()
        check.envelope(records, self.schema, checks)
        self.assertEqual(checks.errors, [])
        records[1]["pre"]["row"] = "0" * 127
        records[1]["seq"] = 9
        checks = check.Checks()
        check.envelope(records, self.schema, checks)
        self.assertTrue(any("four-state width row" in x for x in checks.errors))
        self.assertTrue(any("contiguous seq" in x for x in checks.errors))

    def test_old_endpoint_corruption(self):
        actions = []
        for index in range(6):
            post = self.snapshot()
            for key, values in (("shift", self.expected["post_action_shift"]),
                                ("driven", self.expected["post_action_driven"]),
                                ("pin_value", self.expected["post_action_pin_value"]),
                                ("pin_oe", self.expected["post_action_pin_oe"])):
                if values[index] is not None:
                    post[key] = check.binary(values[index], self.schema["widths"][key])
            post["consumed_tx"] = check.binary(0 if index == 0 else 1, 5)
            actions.append({"pre":self.snapshot(),"post":post})
        checks = check.Checks()
        check.check_action_data(actions, self.expected, checks)
        self.assertEqual(checks.errors, [])
        actions[4]["post"]["driven"] = "0"  # new 4D endpoint instead of held old A6 endpoint
        checks = check.Checks()
        check.check_action_data(actions, self.expected, checks)
        self.assertTrue(any("action 4 post driven old-source/result" in x for x in checks.errors))

    def test_source_hash_binding(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.sv"
            source.write_text("module witness; endmodule\n")
            item = {"path":"source.sv","sha256":check.digest(source)}
            checks = check.Checks()
            self.assertEqual(check.bound_file(item, root, checks, "source"), source)
            self.assertEqual(checks.errors, [])
            source.write_text("module changed; endmodule\n")
            checks = check.Checks()
            check.bound_file(item, root, checks, "source")
            self.assertIn("source: sha256 mismatch", checks.errors)
            checks = check.Checks()
            check.bound_file({"path":"source.sv"}, root, checks, "source")
            self.assertIn("source: missing path/hash", checks.errors)

    def test_native_exit_and_missing_cost_null(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cost = {"categories":{x:{"scope":"synthetic checker fixture"} for x in check.CATEGORIES},
                    "whole_system_unknowns":{x:None for x in check.UNKNOWN_COSTS},"mapped_area_claim":False}
            path = root / "cost.json"
            path.write_text(json.dumps(cost))
            manifest = {"schema":"g201-ac-execution-attempt-v1","case":"scalar-smoke","branch":"A32",
                        "native_exit_code":1,"artifacts":{"cost":{"path":"cost.json","sha256":check.digest(path)}}}
            checks = check.Checks()
            check.check_manifest(manifest, root, checks)
            self.assertIn("native execution failed", checks.errors)
            self.assertFalse(any("cost unknown" in x for x in checks.errors))
            del cost["whole_system_unknowns"]["mapped_area_um2"]
            cost["whole_system_unknowns"]["conditioning_cost_bits"] = 0
            path.write_text(json.dumps(cost))
            manifest["artifacts"]["cost"]["sha256"] = check.digest(path)
            checks = check.Checks()
            check.check_manifest(manifest, root, checks)
            self.assertIn("cost unknown must be explicit null: mapped_area_um2", checks.errors)
            self.assertIn("cost unknown must be explicit null: conditioning_cost_bits", checks.errors)

    def test_vcd_missing_callback_and_clock_tail(self):
        fields = list(check.PUBLIC_VCD)
        mapping = {field:"fixture." + field for field in fields}
        ids = {field:chr(33 + index) for index, field in enumerate(fields)}
        widths = {field:(1 if field in ("clk","running") else 8) for field in fields}
        vcd = "$timescale 1ps $end\n$scope module fixture $end\n"
        vcd += "".join("$var wire %d %s %s $end\n" % (widths[f], ids[f], f) for f in fields)
        vcd += "$upscope $end\n$enddefinitions $end\n#0\n"
        vcd += "".join(("0" + ids[f] if widths[f] == 1 else "b00000000 " + ids[f]) + "\n" for f in fields)
        vcd += "#25000\n1%s\nb00000001 %s\n#25001\n#50000\n0%s\n#75000\n1%s\n#75001\n" % (ids["clk"],ids["raw"],ids["clk"],ids["clk"])
        zero = {field:check.binary(0,widths[field]) for field in check.PIN_FIELDS}
        changed = dict(zero,raw="00000001")
        pins = [{"kind":"pin","seq":0,"time_ps":0,**zero},
                {"kind":"pin","seq":1,"time_ps":25000,**changed}]
        edges = [{"time_ps":25001,"post":changed},{"time_ps":75001,"post":changed}]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "native.vcd"
            path.write_text(vcd)
            checks = check.Checks()
            check.check_vcd(path,mapping,edges,pins,self.schema,checks)
            self.assertEqual(checks.errors, [])
            checks = check.Checks()
            check.check_vcd(path,mapping,edges[:1],pins[:1],self.schema,checks)
            self.assertIn("JSONL omits native clock edges", checks.errors)
            self.assertIn("missing immediate callback at native public change 25000", checks.errors)

    def test_image_byte_and_metadata_corruptions(self):
        expected = self.expected
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = {name:root/name for name in ("program","image_bin","image_hex","image_rows","image_metadata")}
            paths["program"].write_bytes((ROOT / "programs/a-scalar-smoke.json").read_bytes())
            image = bytes.fromhex(expected["image_hex"])
            paths["image_bin"].write_bytes(image)
            paths["image_hex"].write_text("".join("%02x\n" % x for x in image))
            paths["image_rows"].write_text("\n".join(expected["row_words_hex"]) + "\n")
            metadata = {"image_sha256":check.hashlib.sha256(image).hexdigest(),
                        "source_sha256":check.digest(paths["program"]),"capacity_bytes":128,
                        "row_count":6,"image_bytes":len(image),
                        "rows":[{"index":i,"byte_offset":4*i,"word":int(word,16)}
                                for i,word in enumerate(expected["row_words_hex"])]}
            paths["image_metadata"].write_text(json.dumps(metadata))
            checks = check.Checks()
            check.check_images(paths,"A32",expected,checks)
            self.assertEqual(checks.errors, [])
            paths["image_bin"].write_bytes(bytes([image[0] ^ 1]) + image[1:])
            metadata["rows"][3]["word"] ^= 1
            paths["image_metadata"].write_text(json.dumps(metadata))
            checks = check.Checks()
            check.check_images(paths,"A32",expected,checks)
            self.assertIn("binary image differs from independent fields", checks.errors)
            self.assertIn("metadata row word", checks.errors)

    def test_binary_hex_rows_manual_identity(self):
        for branch in ("A32","C128"):
            expected = json.loads((ROOT / "smoke-expectations.json").read_text())[branch]
            image = bytes.fromhex(expected["image_hex"])
            r = expected["record_bits"] // 8
            self.assertEqual([int.from_bytes(image[i:i+r],"little") for i in range(0,len(image),r)],
                             [int(w,16) for w in expected["row_words_hex"]])
            self.assertEqual(len(image),6*r)
            self.assertEqual(expected["action_pcs"], [i*r for i in range(6)])
            self.assertEqual(expected["capture_edges"], 93 if branch == "A32" else 237)


if __name__ == "__main__":
    unittest.main()
