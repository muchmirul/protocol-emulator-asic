#!/usr/bin/env python3
"""Invoke one recorded project command via normal CLI. No hardware behavior here."""
import argparse,datetime,hashlib,json,os,shlex,subprocess
from pathlib import Path
from authorization import validate,validate_snapshot,command_output_paths
def main():
 p=argparse.ArgumentParser();p.add_argument('attempt',type=Path);p.add_argument('label');p.add_argument('argv',nargs=argparse.REMAINDER);a=p.parse_args()
 argv=a.argv[1:] if a.argv and a.argv[0]=='--' else a.argv
 mpath=a.attempt/'manifest.json';manifest_bytes=mpath.read_bytes();m=json.loads(manifest_bytes)
 observed_manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest()
 validate_snapshot(m)
 if a.attempt.resolve()!=Path(m['attempt_path']).resolve():raise RuntimeError('command attempt path differs from exact ROOT destination')
 index=len(m['commands'])
 if any(record.get('exit_code')!=0 for record in m['commands']):raise RuntimeError('prior command failed or incomplete; new exact attempt required')
 plan=m['command_plan']
 expected={'label':a.label,'argv':argv,'cwd':str(a.attempt/'sources')}
 if index>=len(plan) or plan[index]!=expected:raise RuntimeError('command is not exact next ROOT-authorized argv/cwd/checker')
 checking=a.label in ['independent-check','focused-check']
 if checking:
  frozen=json.loads((a.attempt/'checker-input-manifest.json').read_text())
  if frozen!={'path':str(mpath),'sha256':observed_manifest_sha256,'bytes':len(manifest_bytes)}:raise RuntimeError('final producer manifest differs from frozen checker input')
 if mpath.read_bytes()!=manifest_bytes:raise RuntimeError('manifest changed during precommand validation')
 with (a.attempt/('command-claim-'+str(index)+'.json')).open('x') as claim:claim.write(json.dumps(expected,indent=2)+'\n')
 for source in m['sources']:
  if hashlib.sha256(Path(source['path']).read_bytes()).hexdigest()!=source['sha256']:
   raise RuntimeError('frozen source hash changed before command: '+source['path'])
 if a.label not in ['independent-check','focused-check']:
  permit=m.get('root_authorization')
  if not isinstance(permit,dict):raise RuntimeError('producercommand missing exact ROOT authorization')
  required=[item['path'] for item in permit['grant']['files']]
  current=validate(permit['path'],m['case'],required)
  if current['sha256']!=permit['sha256'] or current['authorization_id']!=permit['authorization_id']:
   raise RuntimeError('ROOT authorization no longer matches frozen attempt')
 rec={'label':a.label,'command':shlex.join(argv),'argv':argv,'cwd':str(a.attempt/'sources'),
 'observed_manifest':{'path':str(mpath),'sha256':observed_manifest_sha256},
 'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'environment':{k:os.environ.get(k) for k in ['PATH','HOME','VIRTUAL_ENV','ASIC_PDK_ROOT']},
 'stdout_log':str(a.attempt/(a.label+'.stdout.log')),'stderr_log':str(a.attempt/(a.label+'.stderr.log'))}
 if a.label not in ['independent-check','focused-check']:
  m['commands'].append(rec);mpath.write_text(json.dumps(m,indent=2)+'\n')
 with open(rec['stdout_log'],'w') as out,open(rec['stderr_log'],'w') as err:
  code=subprocess.run(argv,cwd=rec['cwd'],stdout=out,stderr=err).returncode
 rec.update(exit_code=code,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 for stream in ['stdout_log','stderr_log']:
  path=Path(rec[stream]);rec[stream]={'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 declared_outputs=command_output_paths(a.label,argv)
 rec['outputs']=[{'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for path in declared_outputs if path.is_file()]
 rec['outputs_complete']=len(rec['outputs'])==len(declared_outputs)
 if a.label=='simulation':m['native_exit_code']=code
 if checking:
  rec['observed_manifest_unchanged']=mpath.read_bytes()==manifest_bytes
  (a.attempt/(a.label+'-command.json')).write_text(json.dumps(rec,indent=2)+'\n')
  if not rec['observed_manifest_unchanged']:raise RuntimeError('checker changed its frozen input manifest')
 else:mpath.write_text(json.dumps(m,indent=2)+'\n')
 if code==0 and not rec['outputs_complete']:raise RuntimeError('successful command did not produce every declared output')
 print(a.label+' exit='+str(code));return code
if __name__=='__main__':raise SystemExit(main())
