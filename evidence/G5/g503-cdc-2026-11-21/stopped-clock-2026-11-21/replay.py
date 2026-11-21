#!/usr/bin/env python3
"""Replay only the digital user macro; use the physical source paths in the freeze manifest."""
import hashlib, json, pathlib, resource, subprocess, tempfile
here = pathlib.Path(__file__).resolve().parent
root = next(p for p in here.parents if (p / 'AGENTS.md').is_file())
manifest = root / 'evidence/G4/g407-freeze-20261118/freeze-manifest.json'
rows = json.loads(manifest.read_text())['sets']['rtl_and_reviewed_semantics']['files']
assert len(rows) == 7
sources = []
for row in rows:
    p = pathlib.Path(row['path'])
    if hashlib.sha256(p.read_bytes()).hexdigest() != row['sha256']:
        raise ValueError(f'freeze hash mismatch: {p}')
    sources.append(p)
resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
with tempfile.TemporaryDirectory() as work:
    exe = pathlib.Path(work) / 'sim.vvp'
    subprocess.run(['iverilog','-g2012','-s','tb','-o',exe,*sources,here/'tb_stopped_clock.sv'],check=True,timeout=15)
    subprocess.run(['vvp',exe],check=True,timeout=15)
