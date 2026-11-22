#!/usr/bin/env python3
"""Old image's sampled-ACK boundary, with a fixed transport and a 1 ps pad fixture."""
import json,subprocess,sys,re
from pathlib import Path
from probe_position import probe
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'i2c-standard-retiming'

def main(out):
    out.mkdir(exist_ok=False); rows=[]
    for ppm,clk in [(-100,50005),(0,50000),(100,49995)]:
        for offset in (-1,0,1):
            valid=20*clk+offset; wd=out/(str(ppm)+'_'+str(offset))
            # The peer already waits 1 ps before applying an optional delay.
            res=subprocess.run([sys.executable,'-B',HERE/'simulate.py',wd,OLD/'program.json','--case','nominal','--ppm',str(ppm),'--extra-ps',str(valid-1)],capture_output=True,text=True)
            (wd/'check.log').write_text(res.stdout+res.stderr)
            pin=probe(wd/'trace.vcd'); log=(wd/'run.log').read_text()
            status=re.search(r'^STATUS state=(\w+) reason=(\w+) ticks=(\d+) tx=(\d+) rx=(\d+)$',log,re.M)
            assert status and pin['valid_ps']==valid and pin['setup_ps']>=300000
            check=status.groups(); assert pin['events'][-1][-1]=='STOP' and check[0]=='6' and check[3]=='2'
            if pin['read_hex']==['c3','69']:
                assert res.returncode==0 and pin['ninth']==[0,0,1] and check[1:] == ('01','10194','2','2') and 'READ_RX offset=0 count=2 data=c369' in log
                outcome='two bytes'
            else:
                assert res.returncode==1 and pin['read_hex']==['c3'] and pin['ninth']==[0,1] and check[1:] == ('02','8367','2','1') and 'op=22 tag=a2 status=05 len=00 result= crcok=1' in log
                outcome='one byte'
            rows.append(dict(period_ps=clk,offset_ps=offset,pin=pin,sim_exit=res.returncode,status=check,outcome=outcome))
    (out/'rows.json').write_text(json.dumps(rows,indent=2)+'\n'); print([(r['period_ps'],r['offset_ps'],r['outcome']) for r in rows])
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
