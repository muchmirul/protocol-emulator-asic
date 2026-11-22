#!/usr/bin/env python3
"""Replay with native Icarus in fresh directories. Each invocation <=20 s / 512 MiB."""
import json
import resource
import subprocess
import sys
from pathlib import Path
from make_tb import HERE, G4, make


def limits():
    resource.setrlimit(resource.RLIMIT_AS,(512 << 20, 512 << 20))


def invoke(args, dest, log):
    with (dest / log).open('w') as f:
        subprocess.run([str(a) for a in args],cwd=dest, stdout=f,stderr=subprocess.STDOUT,
                       preexec_fn=limits, timeout=20,check=True)


def main(dest):
    dest.mkdir(parents=True,exist_ok=False)
    d = dest / 'control'; d.mkdir()
    invoke(['iverilog','-g2012','-s','control_tb','-o','a.vvp',HERE/'control_tb.sv',HERE/'addressed_peer.sv'],d,'compile.log')
    invoke(['vvp','a.vvp'],d,'run.log')
    for name in ['b16-original','b17-original','b17-address-fields']:
        d = dest / name; d.mkdir()
        variant = 'address-fields' if name.endswith('fields') else 'original'
        (d / 'tb.sv').write_text(make(variant))
        host = G4 / 'rtl/g303_nibble_host.sv' if name.startswith('b16') else G4.parent / 'g404-switching-2026-11-17/rtl/g303_nibble_host.sv'
        invoke(['iverilog','-g2012','-s','tb','-o','a.vvp','tb.sv',HERE/'addressed_peer.sv',host,*sorted((G4/'rtl/dut').glob('*.sv'))],d,'compile.log')
        invoke(['vvp','a.vvp'],d,'run.log')
    # A successful simulation process is not evidence of W/Sr/R conformance.
    invoke([sys.executable,'-B',HERE/'check.py',dest],dest,'check.log')
    print((dest/'check.log').read_text(),end='')

if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
