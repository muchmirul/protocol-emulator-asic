#!/usr/bin/env python3
"""New-only B64 supplement producer. Does not execute the independent checker."""
import argparse, datetime, hashlib, json, os, resource, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OWN=Path('examples/g2-evaluation-harness/b64-class-supplement')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def tree(p):return sorted(x for x in p.rglob('*') if x.is_file() and '__pycache__' not in x.parts)
CORE_FILES={
 'examples/g2-connected-model/candidate-b/g2_b64.sv':'fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af',
 'examples/g2-connected-model/g2_serial_slice.sv':'1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4',
 'examples/g2-connected-model/candidate-b/assemble.py':'151a6d45003f6f9711778e8646a2391bfd9e6b6d4df5cf2ef99cf92834c20603'}
PRODUCER_SUPPORT=['AGENTS.md','docs/g1-approval.md','docs/workflow-separation.md','scripts/run-tool.sh','examples/g2-connected-model/candidate-b/README.md','evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-b-state-cost/state-inventory.json','evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-b-state-cost/report.md']
ALLOWED_SCENARIOS=['status','origin-success','origin-expiry','loop-conflict-3','loop-conflict-4','loop-conflict-5','loop-conflict-6','raw-kind','raw-act-reserved','raw-data-op7','raw-untaken-target','raw-term-reason','origin-stop']
def producer_paths():return sorted(set([ROOT/f for f in list(CORE_FILES)+PRODUCER_SUPPORT]+tree(ROOT/OWN)))
def identities(paths):return {str(p.relative_to(ROOT)):sha(p) for p in sorted(paths)}
def validate_gate(independent_dir,readiness_path,authorization_path):
 # No command, import of project code, or attempt directory creation precedes this gate.
 auth=json.loads(authorization_path.read_text())
 if auth.get('status')!='GO_B_CLASS_SUPPLEMENT':raise ValueError('root authorization is not GO_B_CLASS_SUPPLEMENT')
 readiness=json.loads(readiness_path.read_text())
 if readiness.get('status')!='READY_FROZEN_CHECKER_ONLY':raise ValueError('independent readiness is not READY_FROZEN_CHECKER_ONLY')
 if auth.get('readiness_path')!=str(readiness_path.resolve()) or auth.get('readiness_sha256')!=sha(readiness_path):raise ValueError('root authorization does not bind readiness bytes')
 producer=identities(producer_paths());independent=identities(tree(independent_dir))
 for obj in (auth,readiness):
  if obj.get('source_sets')!={'producer':producer,'independent':independent}:raise ValueError('producer or independent file set/SHA/size mismatch')
  if obj.get('core_sha256')!=CORE_FILES:raise ValueError('core identities missing or incorrect')
  if obj.get('cases')!=ALLOWED_SCENARIOS:raise ValueError('explicit thirteen-case allowlist mismatch')
 for f,h in CORE_FILES.items():
  if sha(ROOT/f)!=h:raise ValueError('unchanged core SHA mismatch: '+f)
 cfg=json.loads((ROOT/OWN/'cases.json').read_text())['scenarios']
 if list(cfg)!=ALLOWED_SCENARIOS:raise ValueError('case configuration differs from allowed thirteen cases')
 attempt=auth.get('attempt_name','')
 if not attempt.startswith('B-class-') or not attempt or Path(attempt).name!=attempt or attempt in ('.','..'):raise ValueError('root-selected unique attempt_name required')
 return {'authorization_sha256':sha(authorization_path),'readiness_sha256':sha(readiness_path),'source_sets':{'producer':producer,'independent':independent},'attempt_name':attempt}
def main():
 p=argparse.ArgumentParser();p.add_argument('--artifact-root',type=Path,required=True);p.add_argument('--authority-root',type=Path,required=True);p.add_argument('--independent-dir',type=Path,required=True);p.add_argument('--readiness',type=Path,required=True);p.add_argument('--authorization',type=Path,required=True);a=p.parse_args()
 gate=validate_gate(a.independent_dir,a.readiness,a.authorization)
 build=a.artifact_root/gate['attempt_name'];build.mkdir();print('BUILD '+str(build),flush=True)
 records=[]
 def freeze(src,dst):
  assert src.is_file(),src;assert not dst.exists(),dst;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert sha(src)==sha(dst);dst.chmod(0o555 if src.stat().st_mode & 0o111 else 0o444)
  r={'source':str(src),'snapshot':str(dst),'sha256':sha(dst),'bytes':dst.stat().st_size};records.append(r);return r
 files=producer_paths()+tree(a.independent_dir)
 for src in sorted(set(files)):
  dst=build/'sources'/src.relative_to(ROOT) if src.is_relative_to(ROOT) else build/'externals'/src.relative_to('/')
  freeze(src,dst)
 authority=[a.authority_root/x for x in ['notion-theses-before.json','notion-task-before.json','notion-task-implementation-start-after.json','notion-A-before.json','notion-C-before.json','B-adequacy-readonly-review.md','B-adequacy-readonly-readback.json']]
 authority += [a.authority_root.parent/x for x in ['notion-B-before.json','notion-requirement-0-before.json','notion-requirement-1-before.json','notion-requirement-2-before.json','all-three-execution-acceptance-audit.md','protected-before.json']]
 authority += [x for x in a.artifact_root.iterdir() if x.is_file()]+[a.readiness,a.authorization]
 for src in sorted(set(authority)):
  dst=build/'authority'/src.relative_to('/');
  if not dst.exists():freeze(src,dst)
 toolroot=Path('/home/dev/.local/share/chipsim-hdl-tools/usr');toolpaths=[Path('/home/dev/.local/bin/iverilog'),Path('/home/dev/.local/bin/vvp'),toolroot/'bin/iverilog',toolroot/'bin/vvp',ROOT/'.venv/bin/activate',(ROOT/'.venv/bin/python').resolve()]+[x for x in (toolroot/'lib/x86_64-linux-gnu/ivl').rglob('*') if x.is_file()]
 for src in sorted(set(toolpaths)):freeze(src,build/'tool-identity'/src.relative_to('/'))
 (build/'sources/.venv').symlink_to(ROOT/'.venv',target_is_directory=True)
 expected=CORE_FILES
 for f,h in expected.items():assert sha(build/'sources'/f)==h
 environment={k:os.environ.get(k) for k in ['PATH','HOME','VIRTUAL_ENV','LD_LIBRARY_PATH','PYTHONPATH','PYTHONHASHSEED','ASIC_PDK_ROOT','PDK','PDK_ROOT','LIBRELANE_TAG','LIBRELANE_IMAGE_OVERRIDE','LANG','LC_ALL']}
 limits={k:resource.getrlimit(getattr(resource,k)) for k in ['RLIMIT_AS','RLIMIT_CORE','RLIMIT_CPU','RLIMIT_DATA','RLIMIT_FSIZE','RLIMIT_NOFILE','RLIMIT_NPROC','RLIMIT_STACK']}
 identity={'schema':'b64-class-source-identity-v1','created_before_commands_utc':utc(),'files':records,'image_bytes_parameter':256,'environment_venv_symlink':str(ROOT/'.venv'),'python_project':str(ROOT/'.venv/bin/python'),'python_resolved':str((ROOT/'.venv/bin/python').resolve()),'environment':environment,'resource_limits':limits,'source_namespace':'full repository or absolute hierarchy; collision refusing','readiness_path':str(a.readiness),'authorization_path':str(a.authorization),'authorization_gate':gate}
 dump(build/'source-identity.json',identity);(build/'source-identity.json').chmod(0o444)
 commands=[];generated=[];tool_live=[r for r in records if '/tool-identity/' in r['snapshot']]
 def command(argv,label,inputs=()):
  if validate_gate(a.independent_dir,a.readiness,a.authorization)!=gate:raise ValueError('root authorization/readiness changed after freeze')
  for r in records:assert sha(r['snapshot'])==r['sha256'],r
  for r in tool_live:assert sha(r['source'])==r['sha256'],r
  cdir=build/'command-inputs'/f'{len(commands):03d}-{label}';cdir.mkdir(parents=True)
  # Every attempted producer command has its own immutable complete input freeze.
  inherited=[]
  for r in records:
   src=Path(r['snapshot']);dst=cdir/'inherited'/src.relative_to(build);dst.parent.mkdir(parents=True,exist_ok=True);os.link(src,dst)
   inherited.append({'path':str(src),'frozen':str(dst),'sha256':r['sha256'],'bytes':r['bytes']})
  for src in inputs:
   src=Path(src);dst=cdir/'generated'/src.relative_to(build);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);dst.chmod(0o444);inherited.append({'path':str(src),'frozen':str(dst),'sha256':sha(dst),'bytes':dst.stat().st_size})
  dump(cdir/'inputs.json',{'completed_before_command_utc':utc(),'inputs':inherited});(cdir/'inputs.json').chmod(0o444)
  rec={'label':label,'argv':list(map(str,argv)),'cwd':str(build/'sources'),'environment':environment,'resource_limits':limits,'pre_command_inventory':str(cdir/'inputs.json'),'started_utc':utc(),'stdout':str(build/(label+'.stdout.log')),'stderr':str(build/(label+'.stderr.log'))}
  commands.append(rec);dump(build/'commands.in-progress.json',commands)
  with Path(rec['stdout']).open('w') as out,Path(rec['stderr']).open('w') as err:
   proc=subprocess.run(rec['argv'],cwd=rec['cwd'],stdout=out,stderr=err)
  rec.update(exit_code=proc.returncode,ended_utc=utc())
  for r in inherited:assert sha(r['path'])==r['sha256'] and sha(r['frozen'])==r['sha256'],r
  dump(build/'commands.in-progress.json',commands);print(label+' exit='+str(proc.returncode),flush=True);return proc.returncode
 snap=build/'sources';own=snap/OWN;wrapper=snap/'scripts/run-tool.sh';py=ROOT/'.venv/bin/python';cfg=json.loads((own/'cases.json').read_text())['scenarios'];okay=True
 try:
  for argv,label in [([wrapper,'iverilog','-V'],'iverilog-version'),([wrapper,'vvp','-V'],'vvp-version'),([py,'--version'],'python-version')]:
   if command(argv,label):raise RuntimeError(label)
  (build/'assembled').mkdir();(build/'images').mkdir();(build/'runs').mkdir()
  for program in sorted({c['program'] for c in cfg.values()}):
   if command([py,snap/'examples/g2-connected-model/candidate-b/assemble.py',own/'programs'/f'{program}.json','--capacity','256','--output-prefix',build/'assembled'/program],'assemble-'+program):raise RuntimeError('assembly '+program)
  for name,c in cfg.items():
   assembly=sorted((build/'assembled').glob(c['program']+'.*'))
   if command([py,own/'patch-image.py','--cases',own/'cases.json','--scenario',name,'--assembled-prefix',build/'assembled'/c['program'],'--output',build/'images'/name],'patch-'+name,assembly):raise RuntimeError('patch '+name)
  allimages=tree(build/'assembled')+tree(build/'images')
  if command([wrapper,'iverilog','-g2012','-Wall','-s','tb','-o',build/'simulation.vvp',snap/'examples/g2-connected-model/g2_serial_slice.sv',snap/'examples/g2-connected-model/candidate-b/g2_b64.sv',own/'tb.sv'],'compile',allimages):raise RuntimeError('compile')
  for name,c in cfg.items():
   run=build/'runs'/name;run.mkdir();image=build/'images'/name;length=len((image/'image.bin').read_bytes())
   opts={'scenario':name,'image':image/'image.hex','txfile':image/'tx.hex','trace':run/'trace.jsonl','vcd':run/'trace.vcd','length':length,'window':c['window_ticks'],'drain_tick':c['drain_start_tick'],'tx_length':len(c['tx_bytes']),'tx_count':c['arm_tx_count'],'rx_capacity':c['arm_rx_capacity'],'allow':c['drive_allow'],'od':c['open_drain'],'initial_value':c['initial_value'],'initial_oe':c['initial_oe'],'entry':c['entry_row'],'peer_oe':c['peer_initial_oe']}
   if c['peer_events']:
    assert len(c['peer_events'])==1;ev=c['peer_events'][0];opts.update(peer_event_ns=ev['after_start_ns'],peer_bit=ev['peer_value_bit'],peer_level=int(ev['value']))
   if c.get('stop_events'):
    assert c['stop_events'][1]['after_start_ns']==c['stop_events'][0]['after_start_ns']+2;opts['stop_ns']=c['stop_events'][0]['after_start_ns']
   if command([wrapper,'vvp',build/'simulation.vvp']+[f'+{k}={v}' for k,v in opts.items()],'native-'+name,[build/'simulation.vvp']+tree(image)):raise RuntimeError('native '+name)
 except Exception as exc:
  okay=False;dump(build/'producer-failure.json',{'type':type(exc).__name__,'message':str(exc),'utc':utc()})
 finally:
  dump(build/'commands.json',{'schema':'b64-class-producer-commands-v1','status':'complete','success':okay,'commands':commands});(build/'commands.json').chmod(0o444)
  hashes={str(f.relative_to(build)):{'sha256':sha(f),'bytes':f.stat().st_size} for f in tree(build) if 'command-inputs' not in f.parts and f.name!='artifact-hashes.json'}
  dump(build/'artifact-hashes.json',hashes)
 print('PRODUCER_COMPLETE '+str(build/'commands.json'),flush=True);return 0 if okay else 1
if __name__=='__main__':sys.exit(main())
