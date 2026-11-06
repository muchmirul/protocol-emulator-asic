#!/usr/bin/env python3
"""Rerun the unchanged independent scalar fixture on one exact corrected image."""
import argparse,json,subprocess
from pathlib import Path
from authorization import validate,validate_snapshot,validate_attempt,validate_plan
from freeze import freeze,source_files,tool_files,ROOT,sha
from run_independent import source_path
OWN=Path('examples/g2-evaluation-harness/a32-execution')
NATIVE=Path('examples/g2-connected-model')

def build_plan(attempt,inputs):
 snap=attempt/'sources';own=snap/OWN;py=ROOT/'.venv/bin/python';wrapper=snap/'scripts/run-tool.sh'
 copied={name:source_path(snap,path) for name,path in inputs.items()};stem=attempt/'images/smoke';mp=attempt/'manifest.json'
 sources=[snap/NATIVE/path for path in ['g2_record_fetch.sv','ac-scalar-decode/g2_ac_scalar_decode.sv','ac-shared/g2_ac_serial_payload.sv','ac-pins/g2_ac_pins.sv','candidate-a/runtime/g2_a32.sv']]
 return [
 ('assembly',[py,snap/NATIVE/'candidate-a/assemble.py',copied['program'],'--capacity',128,'--output-prefix',stem]),
 ('compile',[wrapper,'/home/dev/.local/bin/iverilog','-g2012','-Wall','-s','top','-I'+str(own),'-o',attempt/'simulation.vvp',*sources,own/'tb_execution.sv']),
 ('simulation',[wrapper,'/home/dev/.local/bin/vvp',attempt/'simulation.vvp','+IMAGE='+str(stem.with_suffix('.hex')),'+TRACE='+str(attempt/'trace.jsonl'),'+VCD='+str(attempt/'trace.vcd')]),
 ('independent-check',[py,copied['checker'],mp,'--output',attempt/'independent-check.json'])]

def run(args):
 independent=args.independent_root.resolve();own=ROOT/OWN
 if sha(own/'observer_initial79.svh')!='f2006f5461c4b995722f135359178c3b257098b46c4f391abfd51ce864f2045b':raise ValueError('initial observer must exactly preserve accepted79-field bytes')
 inputs={name:independent/path for name,path in {'program':'programs/a-scalar-smoke.json','config':'smoke-config.json','expectations':'smoke-expectations.json','schema':'trace-schema.json','checker':'check_trace.py'}.items()}
 if sha(inputs['checker'])!='590ef2675d6bd745d76d6f641c0c8ef70e2e31990f031af17287fefb7e81ff83':raise ValueError('unchanged independent v2 checker required')
 if sha(inputs['schema'])!='b4aba16dfc1dad9d8bbca7b49c2faccf56c5c14b8cdfeac5cb0f343f4be4930f':raise ValueError('unchanged independent79-field schema required')
 if sha(inputs['expectations'])!='f0b2f523f1f6a9c9472ff42d2ee6c7dbb64097821a1831cf64322af818fcb37e':raise ValueError('unchanged independent sixrow expectations required')
 independent_files=sorted(path for path in independent.rglob('*') if path.is_file() and '__pycache__' not in path.parts)
 required=[ROOT/NATIVE/path for path in ['g2_record_fetch.sv','ac-scalar-decode/g2_ac_scalar_decode.sv','ac-shared/g2_ac_serial_payload.sv','ac-pins/g2_ac_pins.sv','candidate-a/runtime/g2_a32.sv','candidate-a/assemble.py']]
 required += [own/path for path in ['run_initial_revision.py','run_independent.py','command.py','freeze.py','authorization.py','tb_execution.sv','observer_initial79.svh','observer.svh','cost.json']]
 required += [ROOT/'scripts/run-tool.sh',*independent_files]
 required=source_files(args.parent,required)+tool_files()
 permit=validate(args.authorization,'scalar-smoke',required)
 for role,path in {'independent_checker':inputs['checker'],'independent_expectations':inputs['expectations'],'independent_config':inputs['config'],'independent_schema':inputs['schema']}.items():
  if Path(permit['grant'][role]['path']).resolve()!=path:raise ValueError('ROOT GO differs from selected initial '+role)
 profile=Path(permit['grant']['profile']['path']).resolve()
 info=permit['readiness'];ready_files=[Path(path) for path in info['files']]
 if Path(info['hierarchy_root'])!=independent:raise ValueError('selected initial oracle root differs from exact ready hierarchy')
 if Path(info['active']['program']['path'])!=inputs['program']:raise ValueError('unchanged scalar program differs from readiness')
 required += [profile,*ready_files]
 permit=validate(args.authorization,'scalar-smoke',required)
 if sha(profile)!=permit['grant']['profile']['sha256']:raise ValueError('profile GO hash mismatch')
 attempt=validate_attempt(permit,args.parent)
 if args.attempt.resolve()!=attempt:raise RuntimeError('--attempt differs from ROOT exact scalar destination')
 plan=build_plan(attempt,inputs);validate_plan(permit,args.parent,plan);commands=dict(plan)
 used=args.parent/('authorization-used-'+permit['authorization_id']+'.json')
 if used.exists():raise RuntimeError('per-attempt ROOT GO already used')
 attempt=freeze(args.parent,extra_sources=independent_files+ready_files+[profile],label='A-corrected-initial',authorization=args.authorization,case='scalar-smoke',attempt_path=args.attempt)
 snap=attempt/'sources';own=snap/OWN;py=ROOT/'.venv/bin/python';wrapper=snap/'scripts/run-tool.sh'
 copied={name:source_path(snap,path) for name,path in inputs.items()}
 mp=attempt/'manifest.json';m=json.loads(mp.read_text());m['root_authorization']=permit
 for source in m['sources']:
  if Path(source['path'])==copied['checker']:source['role']='checker'
 mp.write_text(json.dumps(m,indent=2)+'\n')
 images=attempt/'images';images.mkdir();stem=images/'smoke'
 def command(label):
  argv=commands[label]
  current=validate(args.authorization,'scalar-smoke',required)
  if current['sha256']!=permit['sha256']:raise RuntimeError('ROOT authorization changed before command')
  validate_snapshot(json.loads(mp.read_text()))
  return subprocess.run([str(py),str(own/'command.py'),str(attempt),label,'--',*map(str,argv)],cwd=ROOT).returncode
 for label in ['assembly','compile']:
  if command(label):return 1
 native=command('simulation')
 m=json.loads(mp.read_text())
 artifacts={name:copied[name] for name in ['program','config','expectations','schema']}
 artifacts.update(profile=source_path(snap,profile),image_bin=stem.with_suffix('.bin'),image_hex=stem.with_suffix('.hex'),image_rows=stem.with_suffix('.rows.hex'),image_metadata=stem.with_suffix('.meta.json'),trace=attempt/'trace.jsonl',vcd=attempt/'trace.vcd',native_log=attempt/'simulation.stdout.log',compile_log=attempt/'compile.stdout.log',cost=own/'cost.json',tool_identity=attempt/'tool-identity.json')
 m['artifacts']={name:{'path':str(path),'sha256':sha(path)} for name,path in artifacts.items() if path.is_file()}
 mp.write_text(json.dumps(m,indent=2)+'\n')
 if native:return native
 final_bytes=mp.read_bytes()
 with (attempt/'checker-input-manifest.json').open('x') as frozen:
  frozen.write(json.dumps({'path':str(mp),'sha256':sha(mp),'bytes':len(final_bytes)},indent=2)+'\n')
 if mp.read_bytes()!=final_bytes:raise RuntimeError('producer manifest changed while freezing checker input')
 result=command('independent-check')
 print('RESULT '+str(attempt)+' independent_checker_exit='+str(result),flush=True);return result
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('parent',type=Path)
 parser.add_argument('--independent-root',type=Path,required=True);parser.add_argument('--authorization',type=Path,required=True);parser.add_argument('--attempt',type=Path,required=True)
 raise SystemExit(run(parser.parse_args()))
