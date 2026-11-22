#!/usr/bin/env python3
"""Make a scratch bench from the tracked G4.03 s5 host driver; never edit s5."""
import argparse
import binascii
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
G4 = HERE.parents[2] / 'G4/g403-i2c-2026-11-17'

def make(case):
    src = (G4 / 'out/s5-i2c-rs/tb.sv').read_text()
    start = src.index('  // I2C target peer') if '  // I2C target peer' in src else src.index(' // I2C target peer')
    end = src.index(' reg [223:0] fdata', start)
    src = src[:start] + ' wire peer_pull;\n addressed_peer target(raw_pins[0], raw_pins[1], peer_pull);\n' + src[end:]
    old = "reg [7:0] peer_val=8'h00, peer_oe=8'h00;"
    new = "wire [7:0] peer_val=8'h00, peer_oe={6'b0,peer_pull,1'b0};"
    src = src.replace(' wire peer_pull;', '').replace(old, 'wire peer_pull; ' + new)
    src = src.replace("  peer_oe=8'h00; peer_val=8'h00;", '')
    src = re.sub(r'  pwait=0; while\(peerd_i2c[^\n]+', '  repeat (8) @(negedge clk);', src)
    src = re.sub(r'\$dumpfile\("[^"]+"\);', '$dumpfile("trace.vcd");', src)
    if case == 'address-fields':
        # Replace ARM_DATA TX bytes only, not any OP_WRITE bytes of the image.
        addr = re.search(r"fdata\[18\]=224'h([0-9a-f]+);",src)
        original = bytes.fromhex(addr[1]); frame = original[:8]
        assert frame[:6] == bytes.fromhex('20 04 02 10 05 a4')
        assert int.from_bytes(frame[-2:], 'little') == binascii.crc_hqx(frame[:-2],0xffff)
        msg = frame[:4] + bytes.fromhex('a4 a5'); crc = binascii.crc_hqx(msg,0xffff).to_bytes(2,'little')
        src = src.replace(addr[0], addr[0].replace(addr[1],(msg+crc+original[8:]).hex()))
    return src

if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('case',choices=['original','address-fields']); parser.add_argument('output',type=Path)
    args = parser.parse_args(); args.output.write_text(make(args.case))
