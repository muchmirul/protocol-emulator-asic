from pathlib import Path
import sys,json,re
from check_g501 import check
sp=json.loads(Path(sys.argv[1]).read_text()); out=Path(sys.argv[2]); v=check(sp,out); name=sp['name']; lines=(out/'native.log').read_text().splitlines(); ok=v['pass'] and not v['errors']; ordered=[int(s.split()[1]) for s in lines if s.startswith('BUDGET ')]; ok &= ordered==list(range(v['frames'])); msgs=[]
if name.endswith('midrun'):
    idxs=[[i for i,s in enumerate(lines) if s.startswith(pref)] for pref in ('RUNSTART ','RUNWAIT ','RESETMID ','WAITEND ')]; starts,waits,resets,terms=idxs
    interrupted=(len(starts)==len(terms)==2 and len(waits)==len(resets)==1 and starts[0]<waits[0]<resets[0]<terms[0]<starts[1]<terms[1] and lines[waits[0]].endswith('running=1') and lines[terms[0]].endswith('running=0 done=0 fault=0 ticks=0 tx=0 rx=0 reason=00')); ok &= interrupted; msgs.append({'interruption_order_and_state':interrupted})
if name=='h1-midload':
    empty=len([s for s in lines if s.startswith('FRAME 7 status=00 len=10 result=01'+'00'*22+' crcok=1')])==1; ok &= empty; msgs.append({'post_reset_empty_status':empty})
v.update(ordered_budgets=ordered==list(range(v['frames'])),supplement=msgs,overall_pass=bool(ok)); print(json.dumps(v,indent=2)); sys.exit(0 if ok else 1)
