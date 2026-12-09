#!/usr/bin/env python3
"""Validate captured D07-v2 replies against the documented G1.03 sec.4 adapter."""
import binascii, re, sys
from pathlib import Path

def crc16(b): return binascii.crc_hqx(b, 0xffff)

def documented(reply):
    """Documented adapter: OPCODE|0x80, LEN, STATUS, RESULT[LEN-1], CRC_LO, CRC_HI.
    LEN is 1..24 (STATUS + RESULT bytes); CRC covers OPCODE|0x80, LEN, STATUS, RESULT."""
    length = reply[1]
    if not 1 <= length <= 24:
        return dict(outcome='illegal_length', received=None, expected=None)
    end = 2 + length
    if len(reply) != end + 2:
        return dict(outcome=f'wrong_total_{len(reply)}_want_{end+2}', received=None, expected=None)
    got = int.from_bytes(reply[end:end+2], 'little')
    want = crc16(reply[:end])
    return dict(outcome='accepted' if got == want else 'crc_mismatch',
                received=f'{got:04x}', expected=f'{want:04x}')

def main(log, expect):
    rows = []
    for line in log.read_text().splitlines():
        m = re.fullmatch(r'REPLY (\w+) ([0-9a-f]{2}( [0-9a-f]{2})+)', line)
        if not m: continue
        tag = m.group(1)
        reply = bytes(int(x, 16) for x in m.group(2).split())
        rows.append((tag, reply, documented(reply)))
    if len(rows) != len(expect):
        print(f'FAIL: captured {len(rows)} replies, expected {len(expect)}'); sys.exit(1)
    ok = True
    for (tag, reply, scored), (exp_op, exp_len) in zip(rows, expect):
        op_ok = reply[0] == (exp_op | 0x80)
        len_ok = reply[1] == exp_len
        total_ok = len(reply) == exp_len + 4
        verdict = scored['outcome']
        passed = op_ok and len_ok and total_ok and verdict == 'accepted'
        ok = ok and passed
        print(f"{'PASS' if passed else 'FAIL'} {tag}: op={reply[0]:02x}(want {exp_op|0x80:02x}) "
              f"LEN={reply[1]}(want {exp_len}) total={len(reply)}(want {exp_len+4}) "
              f"crc={scored['outcome']} recv={scored['received']} want={scored['expected']} "
              f"hex={reply.hex()}")
    if ok:
        print('PASS all replies accepted by the documented G1.03 sec.4 adapter')
    else:
        print('FAIL: one or more replies rejected by the documented adapter'); sys.exit(1)

if __name__ == '__main__':
    # expected (opcode, documented LEN): DISC d_len=23->24, STAT d_len=16->17, REJ d_len=0->1
    expect = [('DISC', 0x00, 24), ('STAT', 0x01, 17), ('REJ', 0x30, 1)]
    main(Path(sys.argv[1]), expect)
