#!/usr/bin/env python3
"""Replay the timing/control matrix and verify the delayed-ACK counterexample."""
import json, hashlib, runpy, sys, subprocess
from pathlib import Path
from simulate import test
HERE=Path(__file__).resolve().parent
FIT=HERE.parent/'i2c-program-fit'

def verify(out):
    out.mkdir(parents=True,exist_ok=False)
    sys.path.insert(0,str(FIT))
    deps=runpy.run_path(str(FIT/'run.py')); invoke=deps['run']
    cap=HERE/'captures'; decoder=FIT.parent/'i2c-bus-transcript/decode.py'
    def timing(trace, expected, folder, ppm=0):
        try:
            invoke([sys.executable,'-B',HERE/'timing.py',trace,'--ppm',str(ppm),'--out',folder/'timing.json'],folder,folder/'timing.log')
            rc=0
        except subprocess.CalledProcessError as ex:
            rc=ex.returncode
        result=json.loads((folder/'timing.json').read_text())
        assert 'input_error' not in result and rc==int(expected!=0) and result['failure_count']==expected, result
    baseline=out/'baseline'; baseline.mkdir(); timing(FIT/'captures/nominal/trace.vcd',25,baseline)
    for ppm,case in [(0,x) for x in deps['CASES']]+[(-100,'nominal'),(100,'nominal')]:
        folder=out/(str(ppm)+'_'+case)
        test(folder,HERE/'program.json',FIT,ppm,case)
        assert (folder/'image.bin').read_bytes()==(HERE/'image.bin').read_bytes()
        if case=='nominal': timing(folder/'trace.vcd',0,folder,ppm)
    partial=out/'partial-retime'; test(partial,cap/'partial-retime/program.json',FIT,0,'nominal');timing(partial/'trace.vcd',5,partial)
    late=out/'delayed-address-r-ack'; late.mkdir(); norm=out/'0_nominal'; fix=cap/late.name
    assert (fix/'tb.sv').read_bytes()==(norm/'tb.sv').read_bytes()
    base=(norm/'addressed_peer.sv').read_text(); before='PEER_ACK:  pull_sda_low = 1;'; after='PEER_ACK:  if (read_direction) pull_sda_low <= #2000000 1; else pull_sda_low = 1;'
    assert base.count(before)==1 and base.replace(before,after)==(fix/'addressed_peer.sv').read_text()
    (late/'tb.sv').write_bytes((norm/'tb.sv').read_bytes());(late/'addressed_peer.sv').write_bytes((fix/'addressed_peer.sv').read_bytes())
    sources=[deps['G4']/'g404-switching-2026-11-17/rtl/g303_nibble_host.sv',*sorted((deps['G403']/'rtl/dut').glob('*.sv'))]
    invoke(['iverilog','-g2012','-s','tb','-o','sim','tb.sv','addressed_peer.sv',*sources],late,late/'compile.log')
    try: invoke(['vvp','sim'],late,late/'run.log')
    except subprocess.CalledProcessError as ex: assert ex.returncode==1
    else: raise AssertionError('expected short RX to fail the original test')
    (late/'sim').unlink()
    invoke([sys.executable,'-B',HERE/'measure_read_address_ack.py',decoder,late/'trace.vcd'],late,late/'observation.json')
    assert json.loads((late/'observation.json').read_text())==json.loads((fix/'observation.json').read_text())
    assert (late/'run.log').read_bytes()==(fix/'run.log').read_bytes()
    print('Controls reproduced: baseline 25 timing failures; first retime 5; late ACK correctly rejected by the two-byte test (simulation exit 1).')
if __name__=='__main__': verify(Path(sys.argv[1]).resolve())
