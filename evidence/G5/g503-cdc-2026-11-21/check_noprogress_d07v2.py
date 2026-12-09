#!/usr/bin/env python3
"""G5.03 no-progress re-evaluation: compile + run the existing self-checking testbench
against the D07-v2 candidate DUT (candidate-scoped; no install). Pass = rc 0 (no $fatal)."""
import hashlib, json, subprocess, sys
from pathlib import Path

ROOT = Path('/home/dev/protocol-emulator-asic-qwen')
TB = ROOT / 'evidence/G5/g503-cdc-2026-11-21/timeout-bounds-2026-11-21/tb_timeout.sv'
GEN = ROOT / 'evidence/G5/g503-cdc-2026-11-21/timeout-bounds-2026-11-21/run_timeout.py'
DUT = ROOT / 'candidates/d07-v2/src'
OUT = ROOT / 'runs/g503-noprogress-d07v2'
OUT.mkdir(parents=True, exist_ok=True)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:12]

# 1) Generate the arm_uart_tx.svh include (run_timeout.py verifies the frozen B17 inputs + the frozen
#    fixture; the include is the same for D07-v2 since the fixture is unchanged).
r = subprocess.run([sys.executable, str(GEN), str(OUT)], capture_output=True, text=True)
if r.returncode != 0:
    print('GEN FAILED (frozen-input verification):', file=sys.stderr); print(r.stderr, file=sys.stderr); sys.exit(1)

# 2) Compile the testbench with the D07-v2 DUT.
srcs = [TB, DUT/'tt_um_g3_c128_256.v', DUT/'g303_nibble_host.sv', DUT/'g2_c128.sv',
        DUT/'g2_ac_pins.sv', DUT/'g2_ac_scalar_decode.sv', DUT/'g2_ac_serial_payload.sv',
        DUT/'g2_record_fetch.sv']
cmd = ['iverilog', '-g2012', '-o', str(OUT/'tb.vvp'), '-I', str(OUT)] + [str(s) for s in srcs]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode != 0:
    print('COMPILE FAILED:', file=sys.stderr); print(r.stderr, file=sys.stderr)
    (OUT/'run.stdout').write_text(r.stdout); (OUT/'run.stderr').write_text(r.stderr)
    sys.exit(1)

# 3) Run it.
r = subprocess.run(['vvp', str(OUT/'tb.vvp')], capture_output=True, text=True, timeout=600)
(OUT/'run.stdout').write_text(r.stdout); (OUT/'run.stderr').write_text(r.stderr)
print(r.stdout)

# 4) Confirm rc=0 (no $fatal).
if r.returncode != 0:
    print('RUN FAILED (rc=%d):' % r.returncode, file=sys.stderr); print(r.stderr, file=sys.stderr); sys.exit(1)

# 5) Record the run manifest.
manifest = {
    'dut': {str(s.relative_to(ROOT)): sha(s) for s in srcs if s.is_relative_to(DUT)},
    'bench': {'tb_timeout.sv': sha(TB), 'run_timeout.py': sha(GEN)},
    'argv': cmd, 'cwd': str(ROOT), 'rc': 0,
}
(OUT/'run-manifest.json').write_text(json.dumps(manifest, indent=2))
print('PASS: G5.03 no-progress check passed on D07-v2 (rc=0); manifest at', OUT/'run-manifest.json')
