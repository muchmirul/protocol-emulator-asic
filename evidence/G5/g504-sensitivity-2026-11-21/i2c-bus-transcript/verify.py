#!/usr/bin/env python3
"""Reproduce the published seven retained B16 transcripts. No simulator needed."""
import hashlib
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from decode import decode

HERE = Path(__file__).resolve().parent
MANIFEST = HERE.parents[2] / 'G4/g403-i2c-2026-11-17/vcd-regeneration-2026-11-18.sha256'

def main():
    hashes = dict(line.split()[::-1] for line in MANIFEST.read_text().splitlines() if line.strip())
    expected = json.loads((HERE / 'transcripts.json').read_text())
    with ZipFile(HERE / 'retained-traces.zip') as archive, tempfile.TemporaryDirectory() as tmp:
        for name, reference in expected.items():
            filename = name + '/trace.vcd'
            data = archive.read(filename)
            if hashlib.sha256(data).hexdigest() != hashes['out/' + filename]:
                raise ValueError(f'{name}: VCD differs from the G4.03 manifest')
            path = Path(tmp) / 'trace.vcd'
            path.write_bytes(data)
            if decode(path) != reference:
                raise ValueError(f'{name}: decoded transcript differs')
            print(name, 'reproduced')

if __name__ == '__main__':
    main()
