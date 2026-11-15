#!/usr/bin/env python3
"""G3.03 golden self-test.

For every golden in tools/goldens/:
  * regenerate the image from the .json wrapper (doc field) with the
    assembler's assemble() (no subprocess),
  * compare byte-exactly against the stored .img,
  * check the stored .sha256 matches,
  * run the assembler's validate() on the stored .img.
Also checks the CRC16 (CCITT-FALSE) parameters used by the host loader:
init 0xFFFF, poly 0x1021, MSB-first, no reflection, final XOR 0x0000,
check vector ASCII "123456789" -> 0x29B1.

Exit 0 = all green.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import assembler

GOLDENS = ["nop-end", "loop", "uart-tx", "spi0", "i2c-100k", "rx-byte", "tx-loop", "uart-max16"]


def crc16(data: bytes) -> int:
    c = 0xFFFF
    for b in data:
        for i in range(7, -1, -1):
            c = ((c << 1) ^ 0x1021) if (c >> 15) ^ ((b >> i) & 1) else (c << 1)
            c &= 0xFFFF
    return c


def main() -> int:
    fails = []
    # CRC16 check vector
    got = crc16(b"123456789")
    if got != 0x29B1:
        fails.append(f"crc16 check vector: got {got:#06x}, want 0x29b1")
    print(f'crc16("123456789") = {got:04x} (want 29b1)')
    for name in GOLDENS:
        gdir = HERE / "goldens"
        wrapper = json.loads((gdir / f"{name}.json").read_text())
        doc = wrapper["doc"]
        image, header, meta = assembler.assemble(doc, 256)
        regen = assembler.encode_image_v1(image, header)
        stored = (gdir / f"{name}.img").read_bytes()
        sha_file = (gdir / f"{name}.sha256").read_text().strip()
        sha_stored = hashlib.sha256(stored).hexdigest()
        if regen != stored:
            fails.append(f"{name}: regenerated image differs from stored .img")
        if sha_stored != sha_file:
            fails.append(f"{name}: sha256 mismatch (stored {sha_stored[:12]}.. file {sha_file[:12]}..)")
        # validate() on the stored file
        try:
            vh, vrows = assembler.parse_image_v1(stored)
            errors = []
            words = [int.from_bytes(vrows[i * 16:(i + 1) * 16], "little") for i in range(vh["row_count"])]
            for i, w in enumerate(words):
                assembler.validate_row_word(w, i, vh["row_count"], errors)
            if errors:
                fails.append(f"{name}: validate: {errors}")
        except ValueError as exc:
            fails.append(f"{name}: parse_image_v1: {exc}")
        print(f"{name}: {len(stored) - 7} image bytes, {header['row_count']} rows, "
              f"sha256 {sha_stored[:16]}... {'OK' if not any(name in f for f in fails) else 'FAIL'}")
    if fails:
        for f in fails:
            print("FAIL:", f, file=sys.stderr)
        return 1
    print("selftest: all green")
    return 0


if __name__ == "__main__":
    sys.exit(main())
