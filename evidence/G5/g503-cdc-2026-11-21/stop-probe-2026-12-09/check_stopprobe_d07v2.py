#!/usr/bin/env python3
"""G5.03 STOP-release directed probe: compile + run tb_stopprobe.sv against the D07-v2
candidate DUT (candidate-scoped; no install). This is a DIAGNOSTIC probe (not the formal
no-progress re-evaluation): it reaches the blocked state, asserts a physical STOP, and
measures the release cycle + verifies DISCOVER is accepted after the STOP.
Pass = rc 0 (no $fatal) + the measured release cycle is reported."""
import hashlib, json, subprocess, sys
from pathlib import Path

ROOT = Path('/home/dev/protocol-emulator-asic-qwen')
TB = ROOT / 'evidence/G5/g503-cdc-2026-11-21/stop-probe-2026-12-09/tb_stopprobe.sv'
DUT = ROOT / 'candidates/d07-v2/src'
OUT = ROOT / 'runs/g503-stopprobe-d07v2'
OUT.mkdir(parents=True, exist_ok=True)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:12]

srcs = [TB, DUT/'tt_um_g3_c128_256.v', DUT/'g303_nibble_host.sv', DUT/'g2_c128.sv',
        DUT/'g2_ac_pins.sv', DUT/'g2_ac_scalar_decode.sv', DUT/'g2_ac_serial_payload.sv',
        DUT/'g2_record_fetch.sv']
cmd = ['iverilog', '-g2012', '-o', str(OUT/'probe.vvp')] + [str(s) for s in srcs]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode != 0:
    print('COMPILE FAILED:', file=sys.stderr); print(r.stderr, file=sys.stderr)
    (OUT/'run.stdout').write_text(r.stdout); (OUT/'run.stderr').write_text(r.stderr); sys.exit(1)

r = subprocess.run(['vvp', str(OUT/'probe.vvp')], capture_output=True, text=True, timeout=600)
(OUT/'run.stdout').write_text(r.stdout); (OUT/'run.stderr').write_text(r.stderr)
print(r.stdout)
if r.returncode != 0:
    print('PROBE FAILED (rc=%d):' % r.returncode, file=sys.stderr); print(r.stderr, file=sys.stderr); sys.exit(1)

# Extract the measured release cycle.
release_cyc = None
for line in r.stdout.splitlines():
    if 'host idle after' in line:
        import re
        m = re.search(r'idle after (\d+) tick', line)
        if m: release_cyc = int(m.group(1))
manifest = {
    'probe': 'G5.03 STOP-release directed probe (diagnostic; not the formal re-evaluation)',
    'dut': {str(s.relative_to(ROOT)): sha(s) for s in srcs if s.is_relative_to(DUT)},
    'bench': {'tb_stopprobe.sv': sha(TB)},
    'release_cyc': release_cyc,
    'argv': cmd, 'cwd': str(ROOT), 'rc': 0,
}
(OUT/'run-manifest.json').write_text(json.dumps(manifest, indent=2))
print('PROBE PASS (rc=0); release_cyc=%s; manifest at %s' % (release_cyc, OUT/'run-manifest.json'))
