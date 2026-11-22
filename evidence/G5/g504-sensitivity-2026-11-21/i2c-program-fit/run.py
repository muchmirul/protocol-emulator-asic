#!/usr/bin/env python3
"""Reassemble and run five directed B17 tests, serially, in a new directory."""
import hashlib
import json
import resource
import subprocess
import sys
from pathlib import Path
from build_tb import make_tb

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
G4 = REPO / 'evidence/G4'
G403 = G4 / 'g403-i2c-2026-11-17'
PEER = HERE.parent / 'i2c-addressed-peer/addressed_peer.sv'
CASES = ['nominal', 'changed-read', 'nack-write-address', 'nack-payload', 'nack-read-address']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def peer_for(case):
    text = PEER.read_text()
    if case == 'changed-read':
        assert text.count("8'hc3") == 2 and text.count("8'h69") == 1
        return text.replace("8'hc3", "8'h3c").replace("8'h69", "8'h96")
    if case in ('nack-write-address', 'nack-read-address'):
        old = 'rx_shift[7:1] == ADDRESS && !$isunknown(read_direction)'
        assert text.count(old) == 1
        return text.replace(old, old + (' && read_direction' if case == 'nack-write-address' else ' && !read_direction'))
    if case == 'nack-payload':
        old = 'W data=%02h ACK", $time, last_write_byte);\n                            phase = PEER_ACK;'
        assert text.count(old) == 1
        return text.replace(old, old.replace(' ACK"', ' NACK"').replace('PEER_ACK;', 'SILENT;'))
    assert case == 'nominal'
    return text


def limit():
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))


def run(args, cwd, log):
    with log.open('w') as out:
        subprocess.run(args, cwd=cwd, check=True, stdout=out, stderr=subprocess.STDOUT, timeout=20, preexec_fn=limit)


def simulate(dest):
    dest.mkdir(parents=True, exist_ok=False)
    sources = [G4 / 'g404-switching-2026-11-17/rtl/g303_nibble_host.sv', *sorted((G403 / 'rtl/dut').glob('*.sv'))]
    inventory = json.loads((G4 / 'g407-freeze-20261118/freeze-manifest.json').read_text())['sets']['rtl_and_reviewed_semantics']['files']
    expected = {r['name']:r['sha256'] for r in inventory}
    assert len(sources) == 6 and all(sha(p) == expected[p.name] for p in sources)
    assembler = REPO / 'evidence/G3/g303-2026-11-12/tools/assembler.py'
    run([sys.executable, '-B', assembler, 'assemble', (HERE/'program.json').relative_to(REPO), '--capacity', '256', '--output-prefix', dest/'combined'], REPO, dest/'assemble.log')
    run([sys.executable, '-B', assembler, 'validate', dest/'combined.img', '--capacity', '256'], REPO, dest/'validate.log')
    for ext in ('bin', 'img', 'lst', 'rows.hex', 'hex', 'meta.json'):
        assert (dest/f'combined.{ext}').read_bytes() == (HERE/f'combined.{ext}').read_bytes(), ext
    image = (dest / 'combined.bin').read_bytes()
    assert len(image) == 256 and sha(dest/'combined.bin') == 'd6f7fdac886775f15492cae850ecb0a4e107bb96d03077b23ad332d3d3cd7cff'
    for case in CASES:
        d = dest/case
        d.mkdir()
        (d/'tb.sv').write_text(make_tb(REPO, image, bytes.fromhex('a4 3c'), 2, 0 if case.startswith('nack-') else 2, 50000))
        (d/'addressed_peer.sv').write_text(peer_for(case))
        run(['iverilog','-g2012','-s','tb','-o','sim','tb.sv','addressed_peer.sv',*sources], d, d/'compile.log')
        run(['vvp','sim'], d, d/'run.log')
        (d/'sim').unlink()


def main(dest):
    simulate(dest)
    run([sys.executable, '-B', HERE/'wire_oracle.py', dest], dest, dest/'wire-check.log')
    print((dest/'wire-check.log').read_text(),end='')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
