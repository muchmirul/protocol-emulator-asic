#!/usr/bin/env python3
"""Directed read-position regression on a fresh output tree. Never rerun on originals."""
from pathlib import Path
import json,subprocess,sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'i2c-read-position'))
from probe_position import probe
from simulate import test as registered_test
from top_direct import test as direct_test
HERE=Path(__file__).resolve().parent
FIT=HERE.parent/'i2c-program-fit'

def main(out,spec,mode):
    test={'registered':registered_test,'direct':direct_test}[mode]
    out.mkdir(exist_ok=False,parents=True)
    rows=[]; tb_by_clock={}; image_hashes=set()
    for ppm in (0,100,-100):
        for case in ('nominal','changed-read','nack-write-address','nack-payload','nack-read-address'):
            for extra in ((0,20*{-100:50005,0:50000,100:49995}[ppm]-2,20*{-100:50005,0:50000,100:49995}[ppm]-1,2000000,2999999,3449999) if not case.startswith('nack-') else (0,)):
                name=f'{ppm}_{case}_{extra}'; d=out/name
                test(d,spec,FIT,ppm,case,extra)
                raw=(d/'image.bin').read_bytes(); assert len(raw)==256; image_hashes.add(hashlib.sha256(raw).hexdigest())
                # All positive host inputs including READ_RX are byte-identical at a given clock.
                host=[ln for ln in (d/'tb.sv').read_text().splitlines() if ln.lstrip().startswith('exchange(8')]
                assert tb_by_clock.setdefault((ppm,case.startswith('nack-')),host)==host
                row=dict(name=name,extra_ps=extra,ppm=ppm,case=case,terminal=next(l for l in (d/'run.log').read_text().splitlines() if l.startswith('STATUS ')))
                if not case.startswith('nack-'):
                    expected='c369' if case=='nominal' else '3c96'; p=probe(d/'trace.vcd')
                    assert ''.join(p['read_hex'])==expected and p['valid_ps']==extra+1 and p['setup_ps']>=300000 and p['ninth']==[0,0,1]
                    row.update(read_hex=expected,ack_valid_ps=p['valid_ps'],ack_setup_ps=p['setup_ps']); (d/'ack.json').write_text(json.dumps(p,indent=2)+'\n')
                proc=subprocess.run([sys.executable,'-B',HERE/'timing.py',d/'trace.vcd','--ppm',str(ppm),'--case',case,'--out',d/'timing.json'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=20)
                t=json.loads((d/'timing.json').read_text()); (d/'timing.log').write_text(proc.stdout)
                assert 'input_error' not in t,(name,proc.stdout)
                want=int(extra==3449999)
                assert (proc.returncode,t['failure_count'])==(want,want),(name,t['first_failure'])
                if want: assert (t['first_failure']['check'],t['first_failure']['slot'],t['first_failure']['measured_ps'])==('tVD_ACK','leg2.byte1.ninth',3450000)
                row.update(timing_failures=t['failure_count'],period_range_ps=[t['checks']['period'][k] for k in ('min_measured_ps','max_measured_ps')],min_low_ps=t['checks']['tLOW']['min_measured_ps'],min_high_ps=t['checks']['tHIGH']['min_measured_ps'])
                rows.append(row)
                print(name,row['terminal'],flush=True)
    assert len(rows)==45 and len(image_hashes)==1
    (out/'summary.json').write_text(json.dumps({'fixture':mode,'sha256':image_hashes.pop(),'cases':rows},indent=2)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3])
