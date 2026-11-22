#!/usr/bin/env python3
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent / 'i2c-bus-transcript'))
from decode import decode
root = Path(sys.argv[1])
def normalize_control(path, output):
    # Expose the synthetic controller's first (legal) transaction to the same wire decoder.
    # Select on observed STOP, never on a host estimate of completion.
    signals = ['scl','sda','peer_sda_low','ctl_scl_low','ctl_sda_low']; ids = {}; values = {}; t = 0; prev = None; started=False
    header=True; rows=[]
    def flush(t):
        nonlocal prev, started
        if any(values.get(x) not in ('0','1') for x in signals): return False
        scl,sda,target,ctlclk,ctldata = (int(values[x]) for x in signals)
        cur = (scl,sda); start = prev==(1,1) and cur==(1,0); stop = started and prev==(1,0) and cur==(1,1)
        started |= start; prev=cur
        rows.extend([f'#{t}',f'b{scl+2*sda:b} a',f'b{64 if started else 0:b} b',f'b{ctlclk+2*ctldata:b} c','b0 d',f'b{2*target:b} e','b0 f'])
        if stop: rows.extend([f'#{t+1}','b0 b'])
        return stop
    for line in path.read_text().splitlines():
        if header:
            words=line.split()
            if words and words[0]=='$var' and words[4] in signals: ids[words[3]]=words[4]
            if '$enddefinitions' in line: header=False
        elif line.startswith('#'):
            if flush(t): break
            t=int(line[1:])
        elif line and line[0] in '01xz' and line[1:] in ids: values[ids[line[1:]]]=line[0]
    else: raise ValueError('no complete control STOP')
    vars_ = ['raw_pins','uo','pin_oe','pin_value','peer_oe','peer_val']
    output.write_text('$timescale 1ps $end\n'+'\n'.join(f'$var wire 8 {chr(97+i)} {v} [7:0] $end' for i,v in enumerate(vars_))+'\n$enddefinitions $end\n'+'\n'.join(rows)+'\n')

def combined_errors(o):
    # This oracle is for one specified (address 52, W 3c, Sr, R c3 69) transaction,
    # not a general I2C conformance checker. Verify the ninth-clock owner too.
    errors=[]
    if [e[2] for e in o['events']] != ['START','Sr','STOP']: errors.append('expected START, Sr, STOP')
    for i,(bs,ack,owners,dataowners) in enumerate([(['a4','3c'],[0,0],'TT','DD'),(['a5','c3','69'],[0,0,1],'TD-','DTT')]):
        if i>=len(o['segments']): errors.append(f'missing leg {i}'); continue
        seg=o['segments'][i]; src=seg['sda_low_sources']; n=len(seg['bytes_hex'])
        if seg['bytes_hex']!=bs: errors.append(f'leg {i} complete bytes {seg["bytes_hex"]} != {bs}')
        if seg['ninth']!=ack or src[8:n*9:9]!=owners: errors.append(f'leg {i} ninth levels/owners differ')
        for j,role in enumerate(dataowners):
            if set(src[j*9:j*9+8])-{'-',role}: errors.append(f'leg {i} byte {j} unexpected low driver')
        if seg['trailing_rise_samples']!=([1] if i==0 else [0]): errors.append(f'leg {i} partial group differs from Sr/STOP setup')
    return errors

normalize_control(root/'control/control.vcd',root/'control/first.vcd')
positive=decode(root/'control/first.vcd'); (root/'control/transcript.json').write_text(json.dumps(positive,indent=2)+'\n')
assert not combined_errors(positive),combined_errors(positive)
control=(root/'control/run.log').read_text(); assert all(f'PASS case {i}' in control for i in (1,2,3)) and 'PASS control_tb' in control
results={'synthetic_combined':'PASS','early_nack_release':'PASS','wrong_address_then_retry':'PASS','dut':{}}
for name in ('b16-original','b17-original','b17-address-fields'):
    d=root/name; o=decode(d/'trace.vcd'); (d/'transcript.json').write_text(json.dumps(o,indent=2)+'\n'); errors=combined_errors(o)
    logs=(d/'run.log').read_text(); frames=[l for l in logs.splitlines() if l.startswith('FRAME ')]; assert len(frames)==21 and all('status=00 ' in l and l.endswith('crcok=1') for l in frames)
    assert 'running=0 done=1 fault=0 ticks=3499 tx=2 rx=0 reason=01' in logs
    events=[e[2] for e in o['events']]; s,z=o['segments']; first,tail,ack,owner,stopped=('05',0xa4,1,'-',True) if name.endswith('original') else ('a4',0xa5,0,'B',False)
    assert events==(['START','Sr','STOP'] if stopped else ['START','Sr']); assert s['bytes_hex']==[first] and s['ninth']==[ack] and s['sda_low_sources'][8]==owner
    assert z['bytes_hex']==[] and z['ninth']==[] and z['trailing_rise_samples']==list(map(int,format(tail,'08b')))
    assert errors, 'Unexpected passing DUT: review the result and supersede this failure witness'
    results['dut'][name]={'combined_conformance':'FAIL','mismatches':errors,'host_frames':len(frames),'witness_reproduced':True}
(root/'summary.json').write_text(json.dumps(results,indent=2)+'\n'); print(json.dumps(results,indent=2))
if '--require-conformance' in sys.argv and any(v['combined_conformance']!='PASS' for v in results['dut'].values()): sys.exit(1)
