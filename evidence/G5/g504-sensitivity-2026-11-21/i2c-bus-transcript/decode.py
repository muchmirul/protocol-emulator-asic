#!/usr/bin/env python3
"""Offline transcript for the retained G4.03 digital fixture (1 ps VCD)."""
import hashlib
import json
import sys
from pathlib import Path


SIGNALS = ('raw_pins', 'uo', 'pin_oe', 'pin_value', 'peer_oe', 'peer_val')


def levels(path):
    # Reduce all deltas at a timestamp to the final raw bus / RUN tuple.
    codes = {}
    state = {}
    time = 0
    header = True
    with path.open() as f:
        for line in f:
            line = line.strip()
            if header:
                if line.startswith('$var '):
                    _, _, width, code, name, *_ = line.split()
                    if name in SIGNALS:
                        assert width == '8' and name not in codes.values()
                        codes[code] = name
                if line.startswith('$enddefinitions'):
                    assert set(codes.values()) == set(SIGNALS)
                    header = False
                continue
            if line.startswith('#'):
                if state: yield time, *(state.get(s) for s in SIGNALS)
                time = int(line[1:])
            elif line.startswith('b'):
                value, code = line[1:].split()
                if code in codes:
                    state[codes[code]] = None if set(value)-{'0','1'} else int(value, 2)
        if state: yield time, *(state.get(s) for s in SIGNALS)


def decode(path):
    segments = []; events = []; simultaneous = []; run_windows = []
    prev = None; seg = None; bits = []; last_run = False; seen_run = False
    def segment_end():
        if seg is not None: seg['trailing_rise_samples'] = list(bits)
    for t, bus, uo, oe, val, peer_oe, peer_val in levels(path):
        run = uo is not None and bool(uo & 64)
        if run and not last_run: run_windows.append([t,None]); seen_run = True
        if last_run and not run: run_windows[-1][1] = t
        # Continue through RUN falling edge and the remaining trace; do not invent STOP from terminal state.
        if bus is None:
            if seen_run: raise ValueError('unknown bus after RUN start')
            prev = None
        else:
            scl,sda = bus & 1, (bus >> 1) & 1
            if prev is not None and seen_run:
                a,b = prev
                where = 'run' if run else ('exit' if last_run else 'post')
                if a != scl and b != sda:
                    simultaneous.append([t,where,a,b,scl,sda])
                if a == scl == 1 and b != sda:
                    if sda == 0:
                        event='START' if seg is None else 'Sr'
                        segment_end(); seg={'bytes_hex':[], 'ninth':[], 'begin_ps':t, 'sda_low_sources':[], 'rise_times_ps':[]}; segments.append(seg); bits=[]
                    else:
                        event='STOP' if seg is not None else 'unpaired_SDA_rise'; segment_end(); seg=None; bits=[]
                    events.append([t,where,event])
                if a==0 and scl==1 and seg is not None:
                    dut_low = bool(oe & ~val & 2)
                    peer_low = bool(peer_oe & ~peer_val & 2)
                    if sda != int(not (dut_low or peer_low)):
                        raise ValueError(f'unresolved SDA mismatch at {t}')
                    seg['sda_low_sources'].append('B' if dut_low and peer_low else 'D' if dut_low else 'T' if peer_low else '-')
                    seg['rise_times_ps'].append(t)
                    bits.append(sda)
                    if len(bits)==9:
                        seg['bytes_hex'].append(f'{int("".join(map(str,bits[:8])),2):02x}'); seg['ninth'].append(bits[8]); bits=[]
            prev=(scl,sda)
        last_run=run
    segment_end()
    if len(run_windows)!=1 or run_windows[0][1] is None: raise ValueError('expected one complete RUN')
    for s in segments:
        s['sda_low_sources'] = ''.join(s['sda_low_sources'])
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(), 'run_windows_ps':run_windows, 'events':events, 'segments':segments, 'simultaneous_changes':simultaneous}

if __name__ == '__main__':
    print(json.dumps({p.parent.name:decode(p) for p in map(Path,sys.argv[1:])},indent=2))
