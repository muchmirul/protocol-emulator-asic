"""Fail-closed ROOT authorization guard. This module never runs external commands."""
import hashlib,json,os,shutil
from pathlib import Path
ROOT_AUTHORITY=Path('/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/root-current-execution-authorization.json')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def readiness_info(grant,case,bound):
 files=[]
 def binding(item):
  path=Path(item['path']).resolve();expected=item['sha256']
  if bound.get(path)!=expected or sha(path)!=expected:raise RuntimeError('readiness file not exact ROOT bound: '+str(path))
  files.append(str(path));return path
 def relative(root,name,expected):
  path=(root/name).resolve()
  if not path.is_relative_to(root):raise RuntimeError('readiness path escapes frozen hierarchy')
  binding({'path':str(path),'sha256':expected});return path
 publication=binding(grant['independent_readiness']);path=publication;ready=json.loads(path.read_text())
 if 'original_readiness' in ready:
  path=binding(ready['original_readiness']);ready=json.loads(path.read_text())
 schema=ready.get('schema')
 active={}
 if schema=='g201-independent-fresh-common-readiness-v1':
  root=Path(ready['source_tree']).resolve();freeze_root=Path(ready['freeze_root']).resolve()
  identity_path=binding(ready['source_identity']);identity=json.loads(identity_path.read_text())
  if identity['schema']!='g201-independent-fresh-common-source-freeze-v1' or len(identity['entries'])!=ready['source_identity']['entries']:
   raise RuntimeError('common readiness source identity schema/count mismatch')
  for item in identity['entries']:relative(freeze_root,item['relative'],item['sha256'])
  selected=[item for item in ready['selected_cases'] if item['case_id']==case and item['branch']=='A32']
  if len(selected)!=1:raise RuntimeError('no unique selected A case in original common readiness')
  selected=selected[0]
  active['config']=active['expectations']=relative(root,selected['path'],selected['sha256'])
  active['program']=relative(root,selected['program_path'],selected['program_sha256'])
  checker=[item for item in ready['checker_identities'].values() if item['relative']==selected['checker']]
  if len(checker)!=1:raise RuntimeError('selected common checker not uniquely declared')
  active['checker']=relative(root,selected['checker'],checker[0]['sha256'])
  item=ready['checker_identities']['schema'];active['schema']=relative(root,item['relative'],item['sha256'])
  sensitivity=ready['python_sensitivity']
  if sensitivity['exit_code']!=0 or sensitivity['is_HDL_or_native_coverage'] is not False:raise RuntimeError('common readiness sensitivity not complete')
  binding(sensitivity['command_receipt']);binding(sensitivity['log'])
 elif schema in ['g201-independent-corrected-initial-readiness-v1','g201-independent-corrected-initial-adapter-readiness-v1']:
  if case!='scalar-smoke' or ready.get('status')!='READY_FROZEN_CHECKER_ONLY' or ready.get('ready') is not True:
   raise RuntimeError('initial readiness does not select unchanged scalar route')
  root=Path(ready['oracle_source_root']).resolve()
  for item in ready['sources']:binding(item)
  for item in ready.get('authority_snapshots',[]):binding(item)
  if 'source_readback' in ready:binding(ready['source_readback'])
  binding(ready['python_sensitivity']['receipt'])
  binding(ready['oracle_source_identity'])
  for role,key in {'checker':'checker','schema':'schema_authority','expectations':'expectations','config':'config'}.items():active[role]=binding(ready[key])
  active['program']=binding(ready['programs']['A32'])
 elif schema=='g201-ac-defect-regressions-readiness-v1':
  if ready.get('status')!='READY_FROZEN_CHECKER_ONLY' or ready.get('ready') is not True or 'A32' not in ready.get('branches',[]) or case not in ready.get('case_ids',[]):
   raise RuntimeError('raw readiness does not select exact A case')
  root=Path(ready['hierarchy_root']).resolve()
  for item in ready['sources']:binding(item)
  active['checker']=binding(ready['checker'])
  active['schema']=Path(ready['schema_path']).resolve()
  active['config']=active['expectations']=(Path(ready['case_directory'])/(case+'.json')).resolve()
  for key in ['schema','config']:
   if active[key] not in bound or not active[key].is_relative_to(root):raise RuntimeError('raw active path not bound within hierarchy')
  case_doc=json.loads(active['config'].read_text());active['program']=(active['config'].parent/case_doc['program']).resolve()
  if active['program'] not in bound or not active['program'].is_relative_to(root):raise RuntimeError('raw public program not bound within hierarchy')
 else:raise RuntimeError('unsupported exact independent readiness schema')
 for role in ['checker','schema','expectations','config']:
  selected=grant['independent_'+role]
  if Path(selected['path']).resolve()!=active[role] or selected['sha256']!=bound[active[role]]:
   raise RuntimeError('ROOT active role differs from exact readiness-selected '+role)
 for role,path in active.items():
  if not path.is_relative_to(root):raise RuntimeError('active '+role+' outside exact frozen hierarchy')
 if case!='scalar-smoke':
  case_doc=json.loads(active['config'].read_text())
  if case_doc['case_id']!=case or case_doc['branch']!='A32' or (active['config'].parent/case_doc['program']).resolve()!=active['program']:
   raise RuntimeError('selected public case/program does not join readiness')
 candidate=Path('/home/dev/protocol-emulator-asic/examples/g2-connected-model/candidate-a/runtime/g2_a32.sv')
 if ready['allowed_corrected_candidate_sha256']['A32']!=bound.get(candidate.resolve()):raise RuntimeError('readiness candidate differs from ROOT A revision')
 profile=grant['profile'];profile_path=binding(profile)
 if profile['sha256']!=ready['required_profile_sha256']:raise RuntimeError('readiness required profile differs from ROOT')
 return {'publication':str(publication),'hierarchy_root':str(root),'files':list(dict.fromkeys(files)),
 'active':{role:{'path':str(path),'sha256':bound[path]} for role,path in active.items()}}

def validate(authorization,case,required_files):
 path=Path(authorization).resolve()
 if path!=ROOT_AUTHORITY.resolve():raise RuntimeError('authorization must be the current root-owned authority file')
 authority_bytes=path.read_bytes();authority_sha=hashlib.sha256(authority_bytes).hexdigest();data=json.loads(authority_bytes)
 if data.get('schema')!='g201-root-execution-authorization-v1':raise RuntimeError('unknown root authorization schema')
 if data.get('status')!='GO_SCOPED_DUT_EXECUTION':raise RuntimeError('ROOT HOLD: expanded native execution is not authorized')
 allowed=data.get('A',{}).get('allowed_cases',{})
 grant=allowed.get(case)
 if not isinstance(grant,dict) or grant.get('status')!='GO':raise RuntimeError('no exact A case GO: '+case)
 if not isinstance(grant.get('authorization_id'),str) or not grant['authorization_id'] or any(char not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-' for char in grant['authorization_id']):raise RuntimeError('per-attempt authorization identity must be a nonempty filename-safe root ID')
 bindings=grant.get('files',[])
 if not isinstance(bindings,list):raise RuntimeError('GO files must be path/hash bindings')
 bound={}
 for item in bindings:
  p=Path(item['path']).resolve()
  if p==ROOT_AUTHORITY.resolve():raise RuntimeError('ROOT GO must not bind its own hash in files')
  if p in bound:raise RuntimeError('duplicate GO path')
  if not p.is_file() or sha(p)!=item.get('sha256'):raise RuntimeError('GO hash mismatch: '+str(p))
  bound[p]=item['sha256']
 for required in required_files:
  p=Path(required).resolve()
  if p not in bound or sha(p)!=bound[p]:raise RuntimeError('consumed file not bound by exact GO: '+str(p))
 for role in ['independent_checker','independent_expectations','independent_schema','independent_config','independent_readiness']:
  item=grant.get(role)
  if not isinstance(item,dict):raise RuntimeError('missing independent frozen role: '+role)
  p=Path(item.get('path','')).resolve()
  if p not in bound or item.get('sha256')!=bound[p]:raise RuntimeError('independent role not in GO bindings: '+role)
 info=readiness_info(grant,case,bound)
 if path.read_bytes()!=authority_bytes:raise RuntimeError('ROOT authorization changed while validating')
 return {'path':str(path),'sha256':authority_sha,'authorization_id':grant['authorization_id'],'case':case,'grant':grant,'readiness':info}

def validate_attempt(permit,parent):
 parent=Path(parent).resolve()
 expected_parent=ROOT_AUTHORITY.parent/'A'
 attempt=Path(permit['grant'].get('attempt_path','')).resolve()
 if parent!=expected_parent or attempt.parent!=expected_parent:raise RuntimeError('A attempt must use exact ROOT-owned BASE/A parent')
 if not Path(permit['grant']['attempt_path']).is_absolute():raise RuntimeError('ROOT attempt_path must be absolute')
 plan=permit['grant'].get('command_plan')
 if not isinstance(plan,list) or not plan or any(not isinstance(item,dict) or set(item)!={'label','argv','cwd'} or not isinstance(item['label'],str) or not isinstance(item['argv'],list) or not item['argv'] or not all(isinstance(arg,str) for arg in item['argv']) or item['cwd']!=str(attempt/'sources') for item in plan):raise RuntimeError('ROOT complete command_plan shape/cwd is invalid')
 return attempt

def validate_plan(permit,parent,plan):
 attempt=validate_attempt(permit,parent)
 normalized=[{'label':label,'argv':[str(arg) for arg in argv],'cwd':str(attempt/'sources')} for label,argv in plan]
 if len({item['label'] for item in normalized})!=len(normalized):raise RuntimeError('command plan labels must be unique')
 if permit['grant'].get('command_plan')!=normalized:raise RuntimeError('complete planned argv/cwd/checker differs from exact ROOT GO')
 return normalized

def command_output_paths(label,argv):
 if label in ['assembly','raw-materialize','public-image-patch']:
  stem=Path(argv[argv.index('--output-prefix')+1])
  paths=[stem.with_suffix(suffix) for suffix in ['.bin','.hex','.rows.hex','.meta.json']]
  if label=='public-image-patch':paths.append(Path(argv[argv.index('--receipt')+1]))
 elif label=='compile':paths=[Path(argv[argv.index('-o')+1])]
 elif label=='simulation':
  paths=[Path(next(arg.split('=',1)[1] for arg in argv if arg.startswith('+'+key+'='))) for key in ['TRACE','VCD']]
 elif label in ['independent-check','focused-check']:paths=[Path(argv[argv.index('--output')+1])]
 else:raise RuntimeError('no declared outputs for command label: '+label)
 if len(set(paths))!=len(paths) or any(not path.is_absolute() for path in paths):raise RuntimeError('declared outputs must be distinct absolute paths')
 return paths

def validate_snapshot(manifest):
 permit=manifest['root_authorization']
 attempt=validate_attempt(permit,ROOT_AUTHORITY.parent/'A')
 if Path(manifest['attempt_path']).resolve()!=attempt:raise RuntimeError('manifest attempt differs from ROOT exact destination')
 if manifest['command_plan']!=permit['grant']['command_plan']:raise RuntimeError('manifest complete command plan differs from ROOT GO')
 current=validate(permit['path'],manifest['case'],[item['path'] for item in permit['grant']['files']])
 if current['sha256']!=permit['sha256'] or current['authorization_id']!=permit['authorization_id']:
  raise RuntimeError('ROOT authorization no longer matches exact attempt')
 bound={str(Path(item['path']).resolve()):item['sha256'] for item in current['grant']['files']}
 for source in manifest['sources']:
  live=Path(source['source']);frozen=Path(source['path'])
  if live.resolve()==ROOT_AUTHORITY.resolve():raise RuntimeError('GO authority must be separate from its own source closure')
  if bound.get(str(live.resolve()))!=source['sha256'] or sha(live)!=source['sha256'] or sha(frozen)!=source['sha256']:
   raise RuntimeError('copied/live consumed source not exact GO bound: '+str(live))
 def check_file(item,kind):
  if not isinstance(item,dict) or set(['path','sha256'])-set(item) or sha(item['path'])!=item['sha256']:
   raise RuntimeError('bound '+kind+' changed or missing')
 if manifest.get('source_kind') in ['assembled','raw-defect']:
  fixture=manifest['fixture_inputs']
  for name in ['case','stimulus','tx']:check_file(fixture[name],'public fixture:'+name)
 for name,item in manifest.get('artifacts',{}).items():check_file(item,'artifact:'+name)
 for index,record in enumerate(manifest['commands']):
  if record.get('exit_code')!=0 or not record.get('outputs_complete'):raise RuntimeError('prior command failed or incomplete')
  expected=manifest['command_plan'][index]
  if any(record.get(key)!=expected[key] for key in ['label','argv','cwd']):raise RuntimeError('completed command differs from exact ROOT plan')
  outputs=record['outputs']
  if [item['path'] for item in outputs]!=[str(path) for path in command_output_paths(record['label'],record['argv'])]:raise RuntimeError('completed command output bindings missing or different')
  for item in outputs:check_file(item,'completed '+record['label']+' output')
  for stream in ['stdout_log','stderr_log']:check_file(record[stream],'completed '+record['label']+' '+stream)
 identity=manifest['tool_identity'];path=Path(identity['path'])
 if sha(path)!=identity['sha256']:raise RuntimeError('frozen tool identity changed')
 tool_identity=json.loads(path.read_text())
 if tool_identity['PATH']!=os.environ.get('PATH'):raise RuntimeError('tool search PATH changed')
 for name,selected in tool_identity['command_resolution'].items():
  if shutil.which(name)!=selected:raise RuntimeError('actual command resolution changed: '+name)
 tools=tool_identity['tools']
 if not tools:raise RuntimeError('actual tool inventory missing')
 for item in tools:
  live=Path(item['path']);resolved=Path(item['resolved']);frozen=Path(item['snapshot'])
  if str(live.resolve())!=item['resolved']:raise RuntimeError('tool resolution changed: '+str(live))
  if bound.get(str(resolved))!=item['sha256'] or sha(live)!=item['sha256'] or sha(resolved)!=item['sha256'] or sha(frozen)!=item['sha256']:
   raise RuntimeError('live/resolved/frozen tool hash changed or not GO bound: '+str(live))
 return current
