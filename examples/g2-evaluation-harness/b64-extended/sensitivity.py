#!/usr/bin/env python3
"""Deliberate checker corruption rejection; these are not hardware runs."""
import argparse,copy,json,shutil
from pathlib import Path
from check import check

def main():
 p=argparse.ArgumentParser();p.add_argument('build',type=Path);a=p.parse_args();base=a.build
 tests=[('old_source','route_pp','old-state/data atomic update'),('lane','route_pp','registered image response'),('callback','route_pp','missing immediate output callback'),('tail_truncated','route_pp','terminal tail full window'),('tail_state','route_pp','terminal tail state hold'),('identity','route_pp','source identity'),('native_exit','route_pp','native exit'),('cost_null','route_pp','missing physical cost'),('missing_cost','route_pp','eight cost categories'),('prefix','rx_stop','RX complete prefix readback'),('wait_tie','wait_tie','real stable-success/expiry tie')]
 results=[]
 for label,name,reason in tests:
  dst=base/'corruptions'/label;dst.mkdir(parents=True)
  own=dst/'sources/examples/g2-evaluation-harness/b64-extended';own.mkdir(parents=True)
  for f in ('cases.json','cost.json'):shutil.copy2(base/'sources/examples/g2-evaluation-harness/b64-extended'/f,own/f)
  shutil.copytree(base/'images',dst/'images');shutil.copy2(base/'source-identity.json',dst/'source-identity.json')
  shutil.copytree(base/name,dst/name)
  path=dst/name/'trace.jsonl';records=[json.loads(s) for s in path.read_text().splitlines()]
  edges=[r for r in records if r['kind']=='edge'];ticks={r['host_tick']:r for r in edges}
  if label=='old_source':ticks[40]['post']['driven']='0'
  elif label=='lane':ticks[1]['post']['response_lane']='7'
  elif label=='callback':
   event=ticks[40]['time_ps']-1;records=[r for r in records if not(r['kind']=='pin' and r['time_ps']==event)]
  elif label=='tail_truncated':records=[r for r in records if r['time_ps']<=ticks[81]['time_ps']]
  elif label=='tail_state':ticks[100]['post']['shift']='aa'
  elif label=='identity':
   q=json.loads((dst/'source-identity.json').read_text());q['files'][0]['sha256']='0'*64;(dst/'source-identity.json').write_text(json.dumps(q))
  elif label=='native_exit':(dst/name/'native-exit.json').write_text(json.dumps({'exit_code':1}))
  elif label in ('cost_null','missing_cost'):
   q=json.loads((own/'cost.json').read_text())
   if label=='cost_null':q['whole_system']['mapped_area_um2']=0
   else:del q['categories']['conditioning']
   (own/'cost.json').write_text(json.dumps(q))
  elif label=='prefix':
   for e in edges:
    if e['host_tick']>280 and e['post']['rx_address']=='0' and e['post']['rx_valid']=='1':e['post']['rx_data']='aa'
  elif label=='wait_tie':ticks[15]['pre']['wait_success']='0'
  for i,r in enumerate(records):r['seq']=i
  path.write_text(''.join(json.dumps(r)+'\n' for r in records))
  try:check(dst,name)
  except (AssertionError,KeyError,ValueError) as exc:
   got=str(exc);ok=reason in got
  else:got='accepted corruption';ok=False
  results.append({'name':label,'scenario':name,'expected_error':reason,'actual_error':got,'status':'pass' if ok else 'fail'})
  print(label,got,flush=True)
 (base/'sensitivity.json').write_text(json.dumps(results,indent=2)+'\n')
 return 0 if all(x['status']=='pass' for x in results) else 1
if __name__=='__main__':raise SystemExit(main())
