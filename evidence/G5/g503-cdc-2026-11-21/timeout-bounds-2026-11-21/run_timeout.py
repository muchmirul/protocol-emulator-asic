#!/usr/bin/env python3
"""Verify frozen inputs and generate the host-frame include in a scratch directory."""
import binascii
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FREEZE = ROOT / 'evidence/G4/g407-freeze-20261118/freeze-manifest.json'
FIXTURE = ROOT / 'evidence/G5/g501-adversarial-seeded-2026-11-19/out/h1-uart-midrun/scenario.json'
FIXTURE_SHA = '6d366a6a6c624c24a594d4bd08c79f31959c8e5c50a0a22b3204a04a23322b78'


def require_sha(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Hash mismatch: {path}')


def main(out):
    receipt = json.loads(FREEZE.read_text())
    files = receipt['sets']['rtl_and_reviewed_semantics']['files']
    if len(files) != 7:
        raise ValueError('Expected seven active sources')
    for entry in files:
        require_sha(Path(entry['path']), entry['sha256'])
        print(entry['path'])
    require_sha(FIXTURE, FIXTURE_SHA)
    lines = []
    for item in json.loads(FIXTURE.read_text())['items']:
        if item['type'] != 'frame':
            continue
        opcode = item['op']
        if opcode == 0x21:
            break
        if opcode not in (0x10, 0x11, 0x12, 0x20):
            continue
        body = bytes([opcode, len(item['payload']), *item['payload']])
        frame = body + binascii.crc_hqx(body, 0xffff).to_bytes(2, 'little')
        lines += ['    ' + ' '.join(f"begin_frame(8'h{byte:02x});" for byte in frame), '    reply();']
    if len(lines) != 38 or opcode != 0x21:
        raise ValueError('Expected nineteen load/arm frames followed by START')
    (out / 'arm_uart_tx.svh').write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
