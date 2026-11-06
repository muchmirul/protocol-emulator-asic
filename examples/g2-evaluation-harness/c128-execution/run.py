#!/usr/bin/env python3
"""Freeze complete scalar-smoke inputs before commands; retain every attempt."""
import argparse,datetime,hashlib,json,os,shutil,subprocess,sys,shlex
from pathlib import Path
ROOT=Path('/home/dev/protocol-emulator-asic')
OWN=Path('examples/g2-evaluation-harness/c128-execution')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def bind(p):return {'path':str(p),'sha256':sha(p)}
def require_authorization(path, inputs):
 raise ValueError('Legacy nine-key runner is retired; use run-expanded.py prepare --legacy-smoke with full inventory/readiness authorization')
def main():
 p=argparse.ArgumentParser();p.add_argument('artifacts',type=Path);p.add_argument('independent',type=Path);p.add_argument('authority',type=Path);p.add_argument('--prepare-only',action='store_true');p.add_argument('--authorization',type=Path,required=True);a=p.parse_args()
 authorization_inputs={'candidate':ROOT/'examples/g2-connected-model/candidate-c/runtime/g2_c128.sv','testbench':ROOT/OWN/'tb.sv','runner':ROOT/OWN/'run.py','program':a.independent/'programs/c-scalar-smoke.json','config':a.independent/'smoke-config.json','expectations':a.independent/'smoke-expectations.json','schema':a.independent/'trace-schema.json','checker':a.independent/'check_trace.py','profile':a.authority/'common-profile-before-implementation.json'}
 authorization_receipt=require_authorization(a.authorization,authorization_inputs)
 build=a.artifacts/('smoke-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));build.mkdir()
 files=[('candidate','examples/g2-connected-model/candidate-c/runtime/g2_c128.sv'),('fetch','examples/g2-connected-model/g2_record_fetch.sv'),('payload','examples/g2-connected-model/ac-shared/g2_ac_serial_payload.sv'),('pin_policy','examples/g2-connected-model/ac-pins/g2_ac_pins.sv'),('decoder','examples/g2-connected-model/ac-scalar-decode/g2_ac_scalar_decode.sv'),('assembler','examples/g2-connected-model/candidate-c/assemble.py'),('wrapper','scripts/run-tool.sh'),('rules','AGENTS.md')]
 files += [('authority',str(p.relative_to(ROOT))) for p in [ROOT/'docs/g1-approval.md',ROOT/'docs/workflow-separation.md',ROOT/'evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-ac-control-formats.md']]
 files += [('testbench' if p.name=='tb.sv' else 'runner' if p.name=='run.py' else 'support',str(p.relative_to(ROOT))) for p in (ROOT/OWN).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
 sources=[]
 for role,name in files:
  src=ROOT/name;dst=build/'sources'/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);sources.append(dict(bind(dst),role=role,original=str(src)))
 for src in a.independent.rglob('*'):
  if src.is_file():
   dst=build/'independent'/src.relative_to(a.independent);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);sources.append(dict(bind(dst),role='checker' if src.name=='check_trace.py' else 'independent_input',original=str(src)))
 authority_names=['common-profile-before-implementation.json','public-fixture-interface.md','notion-theses-before.json','notion-task-before.json','notion-C-before.json','elapsed-terminal-edge-clarification.md','fixture-TX-count-clarification.md','fixture-lifecycle-qualification.md','superseding-fixture-clarifications.md','C-implementation-brief.md']
 for name in authority_names:
  src=a.authority/name;dst=build/'authority'/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);sources.append(dict(bind(dst),role='authority',original=str(src)))
 for src in [a.authority/'C/parent-prebuild-source-note.md',a.authority.parent/'owner-C-origin0-immediate-20261104T054104230362Z/owner-decision.json',a.authority.parent/'owner-C-origin0-immediate-20261104T054104230362Z/decision-integration-review.md']:
  dst=build/'authority'/src.name;shutil.copy2(src,dst);sources.append(dict(bind(dst),role='authority',original=str(src)))
 snap=build/'sources';(snap/'.venv').symlink_to(ROOT/'.venv',target_is_directory=True)
 toolfiles=[Path(shutil.which(t)) for t in ('iverilog','vvp')]+[ROOT/'.venv/bin/python',ROOT/'.venv/bin/activate']
 toolroot=Path('/home/dev/.local/share/chipsim-hdl-tools/usr');toolfiles += [toolroot/'bin/iverilog',toolroot/'bin/vvp']+sorted((toolroot/'lib/x86_64-linux-gnu/ivl').glob('*'))
 tools=[]
 for src in toolfiles:
  if src.is_file():
   dst=build/'tool-files'/src.relative_to('/');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);tools.append({'path':str(src),'resolved':str(src.resolve()),'sha256':sha(src),'snapshot':str(dst),'snapshot_sha256':sha(dst)})
 identity={'tools':tools,'environment':{k:os.environ.get(k) for k in ('PATH','HOME','VIRTUAL_ENV','ASIC_PDK_ROOT')},'environment_limits':['Tool identities observed before build; versions commands use snapshotted wrapper but runtime PATH/OS/venv/backend libraries remain mutable external environment.','Frozen .venv symlink points to project environment; interpreter and activation hashed but complete dependency closure is not frozen.','Backend known Icarus files copied/hashed; system shared libraries/kernel not hermetic.']}
 toolpath=build/'tool-identity.json';toolpath.write_text(json.dumps(identity,indent=2)+'\n')
 commands=[];manifest={'authorization':authorization_receipt,'schema':'g201-ac-execution-attempt-v1','branch':'C128','case':'scalar-smoke','frozen_utc':now(),'native_exit_code':None,'commands':commands,'sources':sources,'artifacts':{},'capture':{'edge_count':237,'terminal_tail_edges':4,'first_time_ps':25001,'last_time_ps':11825001},'vcd_signals':{k:'top.'+k for k in ('clk','running','pin_value','pin_oe','peer_value','peer_oe','raw','observed')}}
 manifest_path=build/'manifest.json';manifest_path.write_text(json.dumps(manifest,indent=2)+'\n');(build/'before-commands.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print('PREBUILD '+str(manifest_path),flush=True)
 def command(argv,label):
  require_authorization(a.authorization,authorization_inputs)
  for source in sources:
   if sha(source['path'])!=source['sha256']:raise ValueError('frozen source changed before command: '+source['path'])
  rec={'command':shlex.join(list(map(str,argv))),'argv':list(map(str,argv)),'cwd':str(ROOT),'started_utc':now()};commands.append(rec);manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
  stdout=build/(label+'.stdout.log');stderr=build/(label+'.stderr.log')
  with stdout.open('w') as out,stderr.open('w') as err: code=subprocess.run(rec['argv'],cwd=ROOT,stdout=out,stderr=err).returncode
  rec.update(exit_code=code,finished_utc=now(),stdout_log=bind(stdout),stderr_log=bind(stderr));manifest_path.write_text(json.dumps(manifest,indent=2)+'\n');print(label+' exit='+str(code),flush=True);return code
 wrapper=snap/'scripts/run-tool.sh';py=ROOT/'.venv/bin/python';own=snap/OWN;ind=build/'independent';prefix=build/'image'
 plan=[[wrapper,'iverilog','-V'],[wrapper,'vvp','-V'],[py,'--version'],[py,snap/'examples/g2-connected-model/candidate-c/assemble.py',ind/'programs/c-scalar-smoke.json','--capacity','128','--output-prefix',prefix],[wrapper,'iverilog','-g2012','-Wall','-s','top','-o',build/'simulation.vvp',snap/'examples/g2-connected-model/g2_record_fetch.sv',snap/'examples/g2-connected-model/ac-shared/g2_ac_serial_payload.sv',snap/'examples/g2-connected-model/ac-pins/g2_ac_pins.sv',snap/'examples/g2-connected-model/ac-scalar-decode/g2_ac_scalar_decode.sv',snap/'examples/g2-connected-model/candidate-c/runtime/g2_c128.sv',own/'tb.sv'],[wrapper,'vvp',build/'simulation.vvp',f'+image={prefix}.hex',f'+trace={build}/trace.jsonl',f'+vcd={build}/trace.vcd','+image_bytes=96','+run_edges=114']]
 (build/'planned-commands.json').write_text(json.dumps([list(map(str,x)) for x in plan],indent=2)+'\n')
 labels=['iverilog-version','vvp-version','python-version','assemble','compile','native']
 if a.prepare_only:
  print('PREPARED ONLY; no native command launched',flush=True);return 0
 for argv,label in zip(plan,labels):
  code=command(argv,label)
  if label=='native':manifest['native_exit_code']=code
  if code: print('FAILED preserved '+str(build),flush=True);return code
 arts={'program':ind/'programs/c-scalar-smoke.json','config':ind/'smoke-config.json','profile':build/'authority/common-profile-before-implementation.json','expectations':ind/'smoke-expectations.json','schema':ind/'trace-schema.json','image_bin':Path(str(prefix)+'.bin'),'image_hex':Path(str(prefix)+'.hex'),'image_rows':Path(str(prefix)+'.rows.hex'),'image_metadata':Path(str(prefix)+'.meta.json'),'trace':build/'trace.jsonl','vcd':build/'trace.vcd','native_log':build/'native.stdout.log','compile_log':build/'compile.stdout.log','cost':own/'cost.json','tool_identity':toolpath}
 manifest['artifacts']={k:bind(v) for k,v in arts.items()};manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
 require_authorization(a.authorization,authorization_inputs)
 check_argv=[py,ind/'check_trace.py',manifest_path,'--output',build/'independent-check.json']
 check_rec={'argv':list(map(str,check_argv)),'command':shlex.join(list(map(str,check_argv))),'cwd':str(ROOT),'started_utc':now()}
 with (build/'independent-check.stdout.log').open('w') as out,(build/'independent-check.stderr.log').open('w') as err:
  code=subprocess.run(check_rec['argv'],cwd=ROOT,stdout=out,stderr=err).returncode
 check_rec.update(exit_code=code,finished_utc=now(),stdout_log=bind(build/'independent-check.stdout.log'),stderr_log=bind(build/'independent-check.stderr.log'))
 (build/'independent-check-command.json').write_text(json.dumps(check_rec,indent=2)+'\n')
 print('independent-check exit='+str(code),flush=True)
 print('RESULT '+str(manifest_path),flush=True);return code
if __name__=='__main__':raise SystemExit(main())
