#!/usr/bin/env python3
"""Measure the read-address ACK from pins even if the two-byte host test fails."""
import sys,runpy,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
DECODER=HERE.parent/'i2c-bus-transcript/decode.py'
def probe(trace):
    wire=runpy.run_path(str(DECODER)); d=wire['decode'](trace)
    w,r=d['segments']; assert w['bytes_hex']==['a4','3c'] and r['bytes_hex'][0]=='a5'
    last,edge=r['rise_times_ps'][7:9]; prev=None; falls=[]; asserts=[]; low_changes=[]; high_end=None
    for t,bus,uo,oe,val,peer,pval in wire['levels'](trace):
        if None in (bus,oe,val,peer,pval): continue
        x=(bus&1,(bus>>1)&1,(oe>>1)&1,(peer>>1)&1)
        if last<t<=edge:
            if prev[0] and not x[0]: falls.append(t)
            if not prev[3] and x[3]: asserts.append(t)
            if prev[1]!=x[1]: low_changes.append(t)
            assert x[2]==0 and bus&3==(~(oe|peer)&3)
        if t>=edge:
            if not x[0]: high_end=t;break
            assert x[1:]==(0,0,1), (t,x)
        prev=x
    fall,=falls; ack,=asserts; assert low_changes==[ack] and fall<ack<edge and high_end and r['sda_low_sources'][8]=='T'
    return dict(read_hex=r['bytes_hex'][1:],ninth=r['ninth'],low_owners=r['sda_low_sources'],fall_ps=fall,ack_ps=ack,rise_ps=edge,valid_ps=ack-fall,setup_ps=edge-ack,high_ps=high_end-edge,events=d['events'])
if __name__=='__main__': print(json.dumps(probe(Path(sys.argv[1])),indent=2))
