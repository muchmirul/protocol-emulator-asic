"""Checker-only synthetic integrity tests; no HDL coverage."""
import copy, hashlib, json, tempfile, unittest
from pathlib import Path
from artifact_checks import CheckFailure, integer, resolve_bus, verify_images, verify_inventory, parse_vcd

class ArtifactTests(unittest.TestCase):
    def test_pin_truth(self):
        self.assertEqual(resolve_bus('00000000','00000001','0x000000','01000100'),'zx111010')
        self.assertEqual(resolve_bus('00000001','00000001','0x000000','01000100'),'zx111011')
        self.assertEqual(resolve_bus('00000001','00000001','0x000000','01000101'),'zx11101x')
    def test_unknown_oe(self):
        self.assertEqual(resolve_bus('00000000','0000000x','0x000000','01000100')[-1], 'x')
    def test_numeric_unknown(self):
        with self.assertRaisesRegex(CheckFailure,'unknown numeric'):
            integer('x')
    def test_source_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x';p.write_bytes(b'old')
            e={'source':str(p),'snapshot':str(p),'sha256':hashlib.sha256(b'old').hexdigest(),'bytes':3}
            self.assertEqual(len(verify_inventory({'files':[e]})),1)
            p.write_bytes(b'new')
            with self.assertRaisesRegex(CheckFailure,'frozen input digest'):
                verify_inventory({'files':[e]})
    def make_image(self,d):
        prefix=Path(d)/'test';image=(0xa010000000000000).to_bytes(8,'little')
        prefix.with_suffix('.bin').write_bytes(image)
        prefix.with_suffix('.hex').write_text(''.join(f'{b:02x}\n' for b in image))
        Path(str(prefix)+'.rows.hex').write_text('a010000000000000\n')
        metadata={'capacity_bytes':256,'image_bytes':8,'row_count':1,'sha256':hashlib.sha256(image).hexdigest(),'rows':[{'row':0,'byte_address':0,'word_hex':'a010000000000000','bytes_hex':image.hex()}]}
        Path(str(prefix)+'.meta.json').write_text(json.dumps(metadata))
        return prefix
    def test_image_join(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.make_image(d);self.assertEqual(len(verify_images(p)[0]),8)
            p.with_suffix('.hex').write_text('ff\n'*8)
            with self.assertRaisesRegex(CheckFailure,'bin/hex'):
                verify_images(p)
    def test_patch_exact(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.make_image(d);image=(0xa000000000000000).to_bytes(8,'little')
            p.with_suffix('.bin').write_bytes(image)
            p.with_suffix('.hex').write_text(''.join(f'{b:02x}\n' for b in image))
            Path(str(p)+'.rows.hex').write_text('a000000000000000\n')
            patch={'rows':[{'row':0,'before':'a010000000000000','after':'a000000000000000'}]}
            verify_images(p,patch)
            patch['rows'][0]['after']='a020000000000000'
            with self.assertRaisesRegex(CheckFailure,'raw patch exact'):
                verify_images(p,patch)
    def test_vcd_widths(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.vcd';p.write_text('$scope module tb $end\n$var wire 8 ! bus $end\n$upscope $end\n$enddefinitions $end\n#0\nbx !\n#5\nb1 !\n')
            defs,events=parse_vcd(p)
            self.assertEqual(defs,{'tb.bus':'!'})
            self.assertEqual(events,[(0,'!','xxxxxxxx'),(5,'!','00000001')])

if __name__=='__main__':
    unittest.main()
