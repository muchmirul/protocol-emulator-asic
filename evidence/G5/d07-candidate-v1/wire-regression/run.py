#!/usr/bin/env python3
"""Run all four bug families and their controls; any failure returns nonzero."""
import argparse
import hashlib
import json
from pathlib import Path
import resource
import subprocess
import sys
import tempfile

SOURCES = ['tt_um_g3_c128_256.v', 'g303_nibble_host.sv', 'g2_c128.sv', 'g2_record_fetch.sv', 'g2_ac_scalar_decode.sv', 'g2_ac_serial_payload.sv', 'g2_ac_pins.sv']
CASES = ['whole-row-entry0', 'truncated-entry16', 'address-fault-valid', 'incomplete-reason', 'image-crc-reason', 'recover-counts', 'valid-entry-end', 'transport-priority', 'spi-prefix', 'recover-fresh-reload']
HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('sources', type=Path, help='directory containing the seven D07-compatible HDL files')
    p.add_argument('output', type=Path, help='new results directory; never overwrite existing evidence')
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    files = [a.sources.resolve() / name for name in SOURCES]
    bench = HERE / 'wire_tb.sv'
    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    summary = {'sha256': {p.name: sha(p) for p in [*files, bench, Path(__file__)]}, 'results': {}}
    def limit():
        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024**2, 512 * 1024**2))
    def run(name, cmd):
        with (a.output / (name + '.log')).open('wb') as f:
            try:
                rc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=20, preexec_fn=limit).returncode
            except subprocess.TimeoutExpired:
                rc = 124
        summary['results'][name] = {'argv': list(map(str,cmd)), 'exit': rc, 'log_sha256': sha(a.output / (name + '.log'))}
        return rc
    with tempfile.TemporaryDirectory() as temp:
        exe = Path(temp) / 'wire.vvp'
        compile_rc = run('compile', ['iverilog', '-g2012', '-s', 'wire_tb', '-o', exe, bench, *files])
        if compile_rc == 0:
            for i, name in enumerate(CASES):
                rc = run(name,['vvp',exe,'+CASE='+str(i)])
                print(f'{name}: {"PASS" if rc==0 else "FAIL"} (exit {rc})')
    (a.output / 'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    return int(any(r['exit'] for r in summary['results'].values()))


if __name__ == '__main__':
    sys.exit(main())
