#!/usr/bin/env python3
"""Freeze before all native commands; preserve each failed attempt. Stdlib only."""
import argparse,datetime,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OWN=Path('examples/g2-evaluation-harness/b64-extended')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('--scenario',action='append');a=p.parse_args()
 stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
 build=a.parent/('B-extended-'+stamp);build.mkdir()
 files=[Path('examples/g2-connected-model/candidate-b/g2_b64.sv'),Path('examples/g2-connected-model/g2_serial_slice.sv'),Path('examples/g2-connected-model/candidate-b/assemble.py'),Path('scripts/run-tool.sh'),Path('AGENTS.md'),Path('docs/g1-approval.md'),Path('docs/workflow-separation.md')]+sorted(x.relative_to(ROOT) for x in (ROOT/OWN).rglob('*') if x.is_file() and '__pycache__' not in x.parts)
 authority=[a.parent/x for x in ('notion-theses-after.json','notion-task-after.json','notion-requirement-0-before.json','notion-requirement-1-before.json','notion-requirement-2-before.json','all-three-execution-acceptance-audit.md','protected-before.json')]
 identity={'created_before_commands_utc':stamp,'files':[],'scope':'B64 unchanged; native HDL behavior; no G1/physical pass','capacities':{'image':256,'tx':16,'rx':16},'parameters':[]}
 for src in [ROOT/f for f in files]+authority:
  dst=build/'sources'/src.relative_to(ROOT) if src.is_relative_to(ROOT) else build/'authority'/src.name
  dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
  identity['files'].append({'source':str(src),'snapshot':str(dst),'sha256':sha(dst),'bytes':dst.stat().st_size})
 (build/'sources/.venv').symlink_to(ROOT/'.venv',target_is_directory=True)
 identity['environment_venv_symlink']=str(ROOT/'.venv')
 activation=ROOT/'.venv/bin/activate';identity['activation']={'path':str(activation),'sha256':sha(activation)}
 for tool in ('iverilog','vvp','python'):
  path=shutil.which(tool);identity[tool]={'path':path,'resolved':str(Path(path).resolve()) if path else None,'sha256':sha(Path(path).resolve()) if path else None}
 identity['python_project']={'path':str(ROOT/'.venv/bin/python'),'resolved':str((ROOT/'.venv/bin/python').resolve()),'sha256':sha((ROOT/'.venv/bin/python').resolve())}
 toolroot=Path('/home/dev/.local/share/chipsim-hdl-tools/usr')
 nativefiles=[toolroot/'bin/iverilog',toolroot/'bin/vvp']+sorted((toolroot/'lib/x86_64-linux-gnu/ivl').glob('*'))+[Path('/home/dev/.local/bin/iverilog'),Path('/home/dev/.local/bin/vvp'),activation]
 identity['native_tool_files']=[]
 for src in nativefiles:
  if src.is_file():
   dst=build/'tool-identity'/src.relative_to('/')
   dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
   identity['native_tool_files'].append({'source':str(src),'snapshot':str(dst),'sha256':sha(dst),'bytes':dst.stat().st_size})
 (build/'source-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
 print('BUILD '+str(build),flush=True)
 commands=[]
 def command(argv,label):
  rec={'argv':list(map(str,argv)),'cwd':str(ROOT),'env':{k:os.environ.get(k) for k in ('PATH','HOME','VIRTUAL_ENV','ASIC_PDK_ROOT')},'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
  commands.append(rec);(build/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
  with (build/(label+'.log')).open('w') as f:
   proc=subprocess.run(rec['argv'],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
  rec.update(exit_code=proc.returncode,ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),log=str(build/(label+'.log')))
  (build/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
  print(label+' exit='+str(proc.returncode),flush=True)
  return proc.returncode
 snap=build/'sources';wrapper=snap/'scripts/run-tool.sh';py=ROOT/'.venv/bin/python';own=snap/OWN
 command([wrapper,'iverilog','-V'],'iverilog-version');command([wrapper,'vvp','-V'],'vvp-version');command([py,'--version'],'python-version')
 cfg=json.loads((own/'cases.json').read_text());names=a.scenario or list(cfg['cases'])
 (build/'images').mkdir()
 for name in names:
  if command([py,snap/'examples/g2-connected-model/candidate-b/assemble.py',own/'programs'/f'{name}.json','--capacity','256','--output-prefix',build/'images'/name],'assemble-'+name):return 1
 if command([wrapper,'iverilog','-g2012','-Wall','-s','tb','-o',build/'simulation.vvp',snap/'examples/g2-connected-model/g2_serial_slice.sv',snap/'examples/g2-connected-model/candidate-b/g2_b64.sv',own/'tb.sv'],'compile'):return 1
 for name in names:
  run=build/name;run.mkdir();c=cfg['cases'][name]
  argv=[wrapper,'vvp',build/'simulation.vvp',f'+scenario={name}',f'+image={build}/images/{name}.hex',f'+trace={run}/trace.jsonl',f'+vcd={run}/trace.vcd']+[f'+{k}={int(v) if isinstance(v,bool) else v}' for k,v in c.items() if k!='name']
  code=command(argv,name+'-native');(run/'native-exit.json').write_text(json.dumps({'exit_code':code})+'\n')
  if code:print('STOP: native failure retained',flush=True);return 1
  if command([py,own/'check.py',build,name,'--output',run/'checks.json'],name+'-check'):print('STOP: disagreement retained; investigate before any rerun',flush=True);return 1
 hashes={str(x.relative_to(build)):sha(x) for x in build.rglob('*') if x.is_file() and not x.is_symlink() and 'sources/.venv' not in str(x)}
 (build/'artifact-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
 print('ALL NAMED CHECKS PASS; not G1',flush=True);return 0
if __name__=='__main__':raise SystemExit(main())
