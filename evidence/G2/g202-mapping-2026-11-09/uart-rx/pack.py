#!/usr/bin/env python3
"""Independent A32 packer for the G2.02 UART TX mapping. Validates every row
against the A32 scalar-decode static rules, then emits a little-endian 32-bit
row image and a manifest pinning the DUT source identities."""
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent.parent  # repo root
DUT = [
    'examples/g2-connected-model/g2_record_fetch.sv',
    'examples/g2-connected-model/ac-scalar-decode/g2_ac_scalar_decode.sv',
    'examples/g2-connected-model/ac-shared/g2_ac_serial_payload.sv',
    'examples/g2-connected-model/ac-pins/g2_ac_pins.sv',
    'examples/g2-connected-model/candidate-a/runtime/g2_a32.sv',
]
ALLOWED = {0x00:0,0x01:0x1f,0x02:0x3f,0x03:0x1ff,0x04:0,0x05:1,0x06:1,0x07:0x1f,0x08:0,
           0x0a:0x3f,0x0b:0xffff,0x0c:0x3f,0x0d:0x7f,0x0e:0xfff,0x0f:0xfffff,
           0x10:0xfffff,0x11:0xfffff,0x12:0xfffff,0x13:3,0x14:0xfffff,
           0x15:0xff,0x16:0xff,0x17:0xfffff}

def b(v, hi, lo=0):
    return (v >> lo) & ((1 << (hi - lo + 1)) - 1)

def extra_illegal(op, arg):
    if op == 0x02: return b(arg,4,3) == 3 or (b(arg,5) and b(arg,4,3) == 0)
    if op == 0x07: return b(arg,3) > 10
    if op == 0x0a: return b(arg,4) > 18
    if op == 0x0b: return bool(b(arg,15,8) & ~b(arg,7))
    if op == 0x0c: return b(arg,5,1) == 0 or b(arg,5,1) > 16
    if op == 0x0e: return b(arg,4) > 18
    if op == 0x13: return b(arg,1) == 0
    if op == 0x14: return b(arg,4) > 18
    if op == 0x15: return b(arg,7) not in (0x01, 0x02)
    if op == 0x16: return b(arg,7) not in (0x11, 0x12, 0x13, 0x18)
    if op == 0x17: return b(arg,19,1) == 0
    if 0x18 <= op <= 0x1f: return True
    return False

def main():
    prog = json.loads((HERE / 'program.json').read_text())
    rows, committed = prog['rows'], prog['image_bytes']
    n = len(rows)
    assert n * 4 <= committed and committed % 4 == 0
    words = []
    for i, r in enumerate(rows):
        op, arg, nxt = r['op'], r['arg'], r['next']
        assert op in ALLOWED, (i, hex(op))
        assert not (arg & ~ALLOWED[op]), (i, hex(op), hex(arg))
        assert not extra_illegal(op, arg), (i, hex(op), hex(arg))
        assert nxt < n, (i, nxt)
        assert (nxt * 4 + 4) <= n * 4, (i, 'next bounds')
        if op == 0x0d:
            assert (b(arg,6,1) * 4 + 4) <= n * 4, (i, 'loop branch bounds')
        elif op == 0x0e:
            assert (b(arg,11,6) * 4 + 4) <= n * 4, (i, 'branch bounds')
        assert not (r['stamp'] and (0x0f <= op <= 0x13 or op == 0x17)), (i, 'stamp on timer/wcfg')
        word = (op << 27) | (nxt << 21) | (r['stamp'] << 20) | arg
        words.append(word)
    img = b''.join(w.to_bytes(4, 'little') for w in words)
    (HERE / 'image.hex').write_text(' '.join(f'{x:02x}' for x in img) + '\n')
    man = {
        'schema': 'g202-a32-uart-tx-manifest-v1',
        'case': prog['case'],
        'rows': n, 'image_bytes_packed': n * 4, 'capacity_bytes': committed,
        'words_le': [hex(w) for w in words],
        'dut_sources': [],
        'packer_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'program_sha256': hashlib.sha256((HERE / 'program.json').read_bytes()).hexdigest(),
        'image_sha256': hashlib.sha256(img).hexdigest(),
    }
    for rel in DUT:
        p = ROOT / rel
        man['dut_sources'].append({'path': rel, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
    (HERE / 'manifest.json').write_text(json.dumps(man, indent=1) + '\n')
    print('packed', n, 'rows =', n * 4, 'bytes; manifest written')

if __name__ == '__main__':
    sys.exit(main())
