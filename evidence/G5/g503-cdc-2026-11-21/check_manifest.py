#!/usr/bin/env python3
import json, sys
from pathlib import Path
m = Path('/home/dev/protocol-emulator-asic-qwen/runs/g503-noprogress-d07v2/run-manifest.json')
if not m.exists():
    print('FAIL: manifest missing', file=sys.stderr); sys.exit(1)
d = json.loads(m.read_text())
assert d.get('rc') == 0, 'rc != 0'
assert d.get('dut'), 'no dut pins'
assert d.get('bench'), 'no bench pins'
assert d.get('argv'), 'no argv'
assert d.get('cwd'), 'no cwd'
print('PASS: manifest complete (rc=0, dut/bench pins, argv, cwd)')
