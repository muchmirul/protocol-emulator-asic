#!/usr/bin/env python3
"""Read the retained cases; no waveform generation. All event times in ps."""
import binascii
import hashlib
import json
from pathlib import Path
import re
import zipfile

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / 'g504-sensitivity-2026-11-21/i2c-phase-fit'
archive = SRC / 'captures/tt-stable.zip'
sha = lambda data: hashlib.sha256(data).hexdigest()
assert sha(archive.read_bytes()) == '215772d27a9a54f9e2c72be52cbef3414eb4d96e45652e7ac044aa781d90c308'


def loaded(tb, image):
    rows = []
    for arg in re.findall(r"exchange\(8'h11, 22, 224'h([0-9a-f]+), 0\); // WRITE", tb):
        frame = int(arg, 16).to_bytes(22, 'little')
        assert frame[:4] == bytes([17, 18, 16*len(rows), 0])
        assert binascii.crc_hqx(frame[:-2], 65535) == int.from_bytes(frame[-2:], 'little')
        rows.append(frame[4:-2])
    assert len(rows) == 16 and b''.join(rows) == image
    assert sha(image) == 'dd9112c3fe5c25ed3e8c92a5b70cdfdc9962553d8a0b958bb9ebf74e13b058dc'
    return [int.from_bytes(r,'little') for r in rows]


def pins(vcd):
    head, body = vcd.split('$enddefinitions $end')
    assert re.search(r'\$timescale\s*1ps\s*\$end', head)
    names = {'uo','raw_pins','pin_oe','pin_value','peer_oe'}
    ids = {s[3]: s[4] for s in (line.split() for line in head.splitlines())
           if s and s[0]=='$var' and s[4] in names}
    assert set(ids.values()) == names
    values = {}; times = {}
    for line in body.splitlines():
        if line.startswith('#'):
            t = int(line[1:])
        elif line.startswith('b'):
            bits, sym = line[1:].split()
            if sym in ids:
                times.setdefault(t, {})[ids[sym]] = (None if set(bits)-{'0','1'} else int(bits,2))
    released = []; rises = []; stops = []
    for t, change in times.items():
        old = values.copy(); values.update(change)
        if not ((values.get('uo') or 0) & 64):
            continue
        assert values['peer_oe'] & 1 == 0 and values['pin_value'] & 3 == 0
        if old['pin_oe'] & 1 and not values['pin_oe'] & 1:
            released.append(t)
        if not old['raw_pins'] & 1 and values['raw_pins'] & 1:
            rises.append(t)
        if old['raw_pins'] & 3 == 1 and values['raw_pins'] & 3 == 3:
            assert old['pin_oe'] & 2 and not values['pin_oe'] & 2 and not values['peer_oe'] & 2
            stops.append(t)
    assert released == rises and len(stops) == 1 and rises[-1] < stops[0]
    return dict(releases=len(released), noncoincident_rises=0,
                stop_scl_release_ps=rises[-1], stop_sda_release_ps=stops[0],
                observed_stop_setup_ps=stops[0]-rises[-1])


with zipfile.ZipFile(archive) as z:
    cases = {}
    for v in sorted(n for n in z.namelist() if n.endswith('/trace.vcd')):
        c = v.split('/')[0]
        tb = z.read(c+'/tb.sv').decode(); raw = z.read(v)
        words = loaded(tb, z.read(c+'/image.bin'))
        row_info = [{'index':i,'gates':[(w>>s)&7 for s in (56,8)]}
                    for i,w in enumerate(words) if w>>124 == 1]
        assert all(r['gates']==[0,0] for r in row_info)
        scalars = [(i, (w>>111)&31) for i,w in enumerate(words) if w>>124 == 0]
        assert scalars == [(0,2),(13,21),(15,21)]  # ROUTE, END, END
        w = words[14]; phase = w & (2**48-1)
        assert (w>>124, (w>>120)&15, (w>>116)&15, (w>>102)&31) == (1,15,13,14)
        assert ((phase>>13)&7, (phase>>11)&3, phase>>32, (w>>98)&7, (w>>96)&3) == (0,3,100,1,3)
        entry = pins(raw.decode()); period = sum(map(int,re.search(r'#\((\d+)ps\) clk=1; #\((\d+)ps\) clk=0;',tb).groups()))
        assert entry['observed_stop_setup_ps'] == 100*period
        entry.update(period_ps=period, trace_sha256=sha(raw)); cases[c] = entry
assert len(cases)==45
nom = cases['0_nominal_0']['observed_stop_setup_ps']
print(json.dumps(dict(archive_sha256=sha(archive.read_bytes()), phase_rows=row_info,
    scalar_index_opcode=scalars, total_scl_releases=sum(e['releases'] for e in cases.values()),
    measured=cases, derived_nominal_stop_setup_ps={str(t):nom-t for t in (1_000_000,1_250_000)}), indent=2))
