#!/usr/bin/env python3
"""Freeze public C128 cases; execute only an exact root-authorized frozen attempt."""
import argparse,datetime,hashlib,json,os,shlex,shutil,subprocess
from pathlib import Path
import expanded_fixture
ROOT=Path('/home/dev/protocol-emulator-asic')
OWN=Path('examples/g2-evaluation-harness/c128-execution')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path,obj):path.write_text(json.dumps(obj,indent=2)+'\n')
def binding(path,with_bytes=False):
 data=Path(path).read_bytes();item={'path':str(path),'sha256':hashlib.sha256(data).hexdigest()}
 if with_bytes:item['bytes']=len(data)
 return item
ROOT_AUTHORIZATION=Path('/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/root-current-execution-authorization.json')
PROFILE_SHA256='a142d8cfa1156906905f2350be173c19b4b233cbe710c9f6ff1e59ea448cb085'
READINESS_FAMILIES={'g201-independent-corrected-initial-adapter-readiness-v1':'initial','g201-independent-fresh-common-readiness-v1':'common','c128-resident-readiness-v1':'resident','g201-ac-defect-regressions-readiness-v1':'raw'}
def load_root(path):
 if path.resolve()!=ROOT_AUTHORIZATION:raise ValueError('authorization must resolve to the designated current root-owned path')
 obj=json.loads(ROOT_AUTHORIZATION.read_text())
 if obj.get('schema')!='g201-root-execution-authorization-v1':raise ValueError('root authorization schema')
 return obj
def verify_inventory(path):
 obj=json.loads(path.read_text())
 for item in obj['files']:
  if digest(item['path'])!=item['sha256']:raise ValueError('frozen source/input changed: '+item['path'])
  if item.get('original') and digest(item['original'])!=item['sha256']:raise ValueError('live consumed source/authority changed: '+item['original'])
 return obj
def check_readiness(path,case_id):
 obj=json.loads(path.read_text())
 if obj.get('schema') not in READINESS_FAMILIES or obj.get('status')!='READY_FROZEN_CHECKER_ONLY' or obj.get('ready')is not True or 'C128' not in obj.get('branches',[obj.get('branch')]) or case_id not in obj.get('case_ids',[]):
  raise ValueError('independent readiness does not explicitly authorize selected C case')
 if not obj.get('sources'):raise ValueError('readiness lacks frozen checker/expectations source identities')
 seen=set()
 for item in obj['sources']:
  original=Path(item['path']).resolve()
  if str(original) in seen:raise ValueError('duplicate readiness source path')
  seen.add(str(original))
  if digest(original)!=item['sha256']:raise ValueError('independent readiness source hash changed: '+str(original))
  if item.get('snapshot') and digest(item['snapshot'])!=item['sha256']:raise ValueError('independent immutable snapshot changed')
 return obj
def readiness_selection(ready,case_id,legacy_smoke):
 family=READINESS_FAMILIES[ready['schema']]
 if legacy_smoke!=(family=='initial'):raise ValueError('initial six-smoke readiness must use only the distinct legacy-smoke route')
 if family=='initial':
  hierarchy=Path(ready['hierarchy_root']).resolve()
  if len(ready['sources'])!=9 or any(not Path(item['path']).resolve().is_relative_to(hierarchy) for item in ready['sources']):raise ValueError('initial readiness must contain exact nine unchanged oracle files in one hierarchy')
  selection={role:ready[key]['path'] for role,key in (('case','config'),('checker','checker'),('schema','schema_authority'),('expectations','expectations'))}
  selection['program']=ready['programs']['C128']['path']
 elif family=='common':
  matches=[item for item in ready['selected_cases'] if item['case_id']==case_id and item['branch']=='C128']
  if len(matches)!=1:raise ValueError('common readiness selected-case identity')
  selected=matches[0];base=Path(ready['hierarchy_root'])
  selection={'case':base/selected['path'],'program':base/selected['program_path'],'checker':base/selected['checker'],'schema':base/ready['checker_identities']['schema']['relative']}
  selection['expectations']=selection['case']
 elif family=='resident':
  if digest(ready['freeze_path'])!=ready['freeze_sha256'] or digest(ready['case_catalog_path'])!=ready['case_catalog_sha256']:raise ValueError('resident freeze/catalog identity changed')
  freeze=json.loads(Path(ready['freeze_path']).read_text());catalog=json.loads(Path(ready['case_catalog_path']).read_text())
  matches=[item for item in catalog['cases'] if item['case_id']==case_id]
  if len(matches)!=1:raise ValueError('resident selected case identity')
  selected=matches[0]
  selection={'case':selected['path'],'program':selected['program'],'checker':freeze['checker']['path'],'schema':Path(freeze['checker']['path']).parent/'trace-schema.json','expectations':selected['path']}
  if digest(selection['schema'])!=ready['schema_sha256']:raise ValueError('resident schema identity changed')
 elif family=='raw':
  selection={'case':Path(ready['case_directory'])/(case_id+'.json'),'checker':ready['checker']['path'],'schema':ready['schema_path']}
  case=json.loads(Path(selection['case']).read_text());selection['program']=Path(selection['case']).parent/case['program'];selection['expectations']=selection['case']
 selection={role:str(Path(path).resolve()) for role,path in selection.items()}
 authority={str(Path(item['path']).resolve()):item['sha256'] for item in ready['sources']}
 for role,path in selection.items():
  if path not in authority or digest(path)!=authority[path]:raise ValueError('active '+role+' path/SHA absent from exact independent readiness hierarchy')
 return family,selection
def readiness_metadata(ready):
 family=READINESS_FAMILIES[ready['schema']]
 keys={'initial':['oracle_source_identity','source_identity','unchanged_original_readiness','source_readback'],'common':['source_identity','original_readiness'],'resident':[],'raw':[]}[family]
 bindings=[ready[key] for key in keys]
 if family=='initial':bindings+=ready['authority_snapshots']
 if family=='resident':bindings=[{'path':ready['freeze_path'],'sha256':ready['freeze_sha256']},{'path':ready['case_catalog_path'],'sha256':ready['case_catalog_sha256']}]
 for item in bindings:
  if digest(item['path'])!=item['sha256']:raise ValueError('readiness metadata identity changed')
 return bindings
def authorize(root_path,build,stage):
 root_sha=digest(ROOT_AUTHORIZATION);root=load_root(root_path);case_id=stage['case_id']
 if stage['authorization_path_at_prepare']!=str(ROOT_AUTHORIZATION):raise ValueError('prepared attempt designated authority mismatch')
 if root.get('status')!='GO_SCOPED_DUT_EXECUTION':raise ValueError('root HOLD; no project/native command permitted')
 grant=root.get('C',{}).get('allowed_cases',{}).get(case_id)
 if digest(build/'frozen'/ROOT_AUTHORIZATION.parent.relative_to('/')/'common-profile-before-implementation.json')!=PROFILE_SHA256:raise ValueError('frozen profile must match exact root profile authority')
 wanted={'case_sha256':digest(stage['case_path']),'candidate_sha256':digest(stage['candidate_path']),'profile_sha256':PROFILE_SHA256,'readiness_sha256':digest(stage['readiness_path']),'inventory_sha256':digest(build/'source-inventory.json'),'attempt_path':str(build),'commands':['tool-identity','assemble','compile','native','independent-check']}
 if grant!=wanted:raise ValueError('root exact case/revision/readiness/inventory/command grant mismatch')
 inv=verify_inventory(build/'source-inventory.json');by_original={item['original']:item for item in inv['files'] if item.get('original')}
 ready=check_readiness(Path(stage['readiness_path']),case_id);family,selection=readiness_selection(ready,case_id,stage['legacy_smoke'])
 if family!=stage['readiness_family'] or selection!=stage['readiness_selection']:raise ValueError('readiness selected role identity changed')
 consumed=[*ready['sources'],*readiness_metadata(ready)]
 consumed += [{'path':item['snapshot'],'sha256':item['sha256']} for item in ready['sources'] if item.get('snapshot')]
 for item in consumed:
  original=str(Path(item['path']).resolve());frozen=build/'frozen'/Path(original).relative_to('/')
  if original not in by_original or by_original[original]['path']!=str(frozen) or by_original[original]['sha256']!=item['sha256']:raise ValueError('readiness path/SHA not joined to complete copied hierarchy: '+original)
 for role,original in selection.items():
  if stage[role+'_path']!=str(build/'frozen'/Path(original).relative_to('/')):raise ValueError('active '+role+' is not its exact independently selected frozen path')
 verify_tools(build)
 if digest(ROOT_AUTHORIZATION)!=root_sha:raise ValueError('root authorization changed while checking grant')
 return {'path':str(ROOT_AUTHORIZATION),'sha256':root_sha}
TOOL_NAMES=('iverilog','vvp','bash','sg','id','tr','grep','getent','cut','dirname','basename')
TOOL_ENV=('PATH','HOME','VIRTUAL_ENV','ASIC_PDK_ROOT','BASH_ENV','ENV','PYTHONPATH','PYTHONHOME','IVERILOG_ICONFIG','IVERILOG_VPI_MODULE_PATH')
def tool_resolution():
 effective_path=str(ROOT/'.venv/bin')+os.pathsep+os.environ['PATH'];resolution={}
 for name in TOOL_NAMES:
  path=shutil.which(name,path=effective_path)
  if path is None:raise ValueError('required command executable missing: '+name)
  resolution[name]={'path':path,'resolved':str(Path(path).resolve())}
 launch_resolution={name:shutil.which(name) for name in TOOL_NAMES}
 if any(path is None for path in launch_resolution.values()):raise ValueError('required launch executable missing')
 return {'effective_path_after_activate':effective_path,'commands':resolution,'launch_commands':{name:{'path':path,'resolved':str(Path(path).resolve())} for name,path in launch_resolution.items()},'python':{'path':str(ROOT/'.venv/bin/python'),'resolved':str((ROOT/'.venv/bin/python').resolve())}}
def tool_snapshot(build):
 resolution=tool_resolution();paths=[Path(item['path']) for group in ('commands','launch_commands') for item in resolution[group].values()]+[ROOT/'.venv/bin/python',ROOT/'.venv/bin/activate',Path('/usr/bin/env'),Path('/bin/sh')]
 toolroot=Path('/home/dev/.local/share/chipsim-hdl-tools/usr')
 paths += [toolroot/'bin/iverilog',toolroot/'bin/vvp']+sorted(path for path in (toolroot/'lib/x86_64-linux-gnu/ivl').rglob('*') if path.is_file())
 tools=[];seen=set()
 for path in paths:
  if not path.is_file():raise ValueError('missing known tool/backend identity: '+str(path))
  for source in (path,path.resolve()):
   if str(source) in seen:continue
   seen.add(str(source));dst=build/'tool-files'/source.relative_to('/');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dst)
   tools.append({'original':str(source),'resolved':str(source.resolve()),'snapshot':str(dst),'sha256':digest(dst),'executable':os.access(source,os.X_OK)})
 return {'tools':tools,'resolution':resolution,'environment':{k:os.environ.get(k) for k in TOOL_ENV},'environment_limits':['Known actual PATH resolutions after project activation, interpreter, wrapper, activation and Icarus backend files must remain unchanged before every command.','Frozen venv symlink still points at project environment; complete packages/shared libraries/kernel are not frozen; not a hermetic build.']}
def verify_tools(build):
 tools=json.loads((build/'tool-identity.json').read_text())
 if {k:os.environ.get(k) for k in TOOL_ENV}!=tools['environment'] or tool_resolution()!=tools['resolution']:raise ValueError('actual command environment/PATH resolution changed since freeze')
 for item in tools['tools']:
  path=Path(item['original'])
  if str(path.resolve())!=item['resolved'] or os.access(path,os.X_OK)!=item['executable'] or digest(path)!=item['sha256'] or digest(item['snapshot'])!=item['sha256']:raise ValueError('actual executable/wrapper/backend identity changed since freeze: '+str(path))
def prepare(a):
 # This path only copies/serializes inputs. It invokes no project command or DUT.
 prepare_authority_sha256=digest(ROOT_AUTHORIZATION);root=load_root(a.authorization)
 case_path=a.case.resolve();case=json.loads(case_path.read_text());readiness=a.readiness.resolve()
 if a.legacy_smoke:
  if a.image_mode!='assembler':raise ValueError('initial smoke must use unchanged strict assembler route')
  ready=check_readiness(readiness,'scalar-smoke')
  if ready.get('schema')!='g201-independent-corrected-initial-adapter-readiness-v1' or digest(case_path)!=ready['config']['sha256']:raise ValueError('unchanged initial smoke config readiness binding')
  oracle=json.loads(Path(ready['expectations']['path']).read_text())['C128']
  case={'branch':'C128','case_id':'scalar-smoke','capacity_bytes':128,'entry_row':0,'program':ready['programs']['C128']['path'],'manual_record_words_hex':oracle['row_words_hex'],'manual_image_hex':oracle['image_hex'],'fixture':{**case,'tx_bytes':[166],'arm_tx_count':1,'arm_rx_capacity':1,'run_edges':114,'terminal_tail_edges':4,'rx_drain_addresses':list(range(16))}}
 else:ready=check_readiness(readiness,case['case_id'])
 if case.get('branch')!='C128':raise ValueError('C128 case required')
 family,selection=readiness_selection(ready,case['case_id'],a.legacy_smoke);metadata_bindings=readiness_metadata(ready)
 if any(str(Path(path).resolve())!=selection[role] for role,path in (('case',case_path),('checker',a.checker),('schema',a.schema))):raise ValueError('selected case/checker/schema must be exact independent readiness paths, not equal-hash aliases')
 if not isinstance(case['program'],str) or str((case_path.parent/case['program']).resolve())!=selection['program']:raise ValueError('public program must be the exact independently selected path')
 if a.authority.resolve()!=ROOT_AUTHORIZATION.parent:raise ValueError('authority directory must be designated root integration directory')
 if a.artifacts.resolve()!=ROOT_AUTHORIZATION.parent/'C':raise ValueError('attempt artifact parent must be designated private C directory')
 build=a.attempt.resolve()
 if build.parent!=ROOT_AUTHORIZATION.parent/'C':raise ValueError('attempt must be an exact direct child of designated private C directory')
 if build.exists():raise ValueError('attempt already exists; preserve it and request a fresh exact root grant')
 if digest(a.authority/'common-profile-before-implementation.json')!=PROFILE_SHA256:raise ValueError('profile must match exact root profile authority')
 if digest(ROOT_AUTHORIZATION)!=prepare_authority_sha256:raise ValueError('root authorization changed during preparation checks')
 prepare_grant=root.get('C',{}).get('prepare_cases',{}).get(case['case_id'],{})
 grant_id=prepare_grant.get('grant_id')
 if not isinstance(grant_id,str) or not grant_id or any(ch not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-' for ch in grant_id):raise ValueError('prepare grant_id must be nonempty filename-safe ASCII letters/digits/underscore/hyphen')
 expected_prepare={'grant_id':grant_id,'case_sha256':digest(case_path),'profile_sha256':PROFILE_SHA256,'readiness_sha256':digest(readiness),'runner_sha256':digest(Path(__file__)),'artifacts_parent':str(a.artifacts.resolve()),'attempt_path':str(build),'commands':['prepare-only']}
 if root.get('status')!='GO_PREPARE_ONLY' or prepare_grant!=expected_prepare:raise ValueError('root HOLD/no exact copy-only preparation grant; no attempt may be created')
 if digest(ROOT_AUTHORIZATION)!=prepare_authority_sha256:raise ValueError('root authorization changed before preparation claim')
 prepare_claim=ROOT_AUTHORIZATION.parent/'C'/('authorization-used-'+grant_id+'.json')
 with prepare_claim.open('x') as claim:json.dump({'schema':'g201-c128-exclusive-prepare-claim-v1','claimed_utc':now(),'pid':os.getpid(),'attempt_path':str(build),'authorization':{'path':str(ROOT_AUTHORIZATION),'sha256':prepare_authority_sha256},'grant':expected_prepare},claim);claim.flush();os.fsync(claim.fileno())
 if digest(ROOT_AUTHORIZATION)!=prepare_authority_sha256:raise ValueError('root authorization changed before preparation create; preserve consumed claim')
 build.mkdir()
 prepare_authority_snapshot=build/'root-prepare-authorization.json';shutil.copy2(a.authorization,prepare_authority_snapshot)
 sources=[];seen={}
 def copy(src,role):
  src=Path(src).resolve()
  if not src.is_file():raise ValueError('missing consumed source '+str(src))
  dst=build/'frozen'/src.relative_to('/')
  if str(dst) in seen:
   if seen[str(dst)]!=digest(src):raise ValueError('conflicting frozen destination')
   if role in ('checker','schema','expectations','program','testbench'):
    for item in sources:
     if item['path']==str(dst):item['role']=role
   return dst
  dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);seen[str(dst)]=digest(dst)
  sources.append({**binding(dst),'role':role,'original':str(src)})
  return dst
 component_files={'candidate':'examples/g2-connected-model/candidate-c/runtime/g2_c128.sv','fetch':'examples/g2-connected-model/g2_record_fetch.sv','payload':'examples/g2-connected-model/ac-shared/g2_ac_serial_payload.sv','pin_policy':'examples/g2-connected-model/ac-pins/g2_ac_pins.sv','decoder':'examples/g2-connected-model/ac-scalar-decode/g2_ac_scalar_decode.sv','assembler':'examples/g2-connected-model/candidate-c/assemble.py','wrapper':'scripts/run-tool.sh'}
 for role,name in component_files.items():copy(ROOT/name,role)
 for directory,role in [(ROOT/OWN,'support'),(ROOT/'examples/g2-connected-model/candidate-c/runtime','support'),(ROOT/'examples/g2-evaluation-harness/ac-execution-independent','independent_input'),(ROOT/'examples/g2-evaluation-harness/c128-resident-independent','independent_input'),(ROOT/'examples/g2-evaluation-harness/ac-defect-regressions','independent_input')]:
  if directory.exists():
   for path in sorted(directory.rglob('*')):
    if path.is_file() and '__pycache__' not in path.parts and not (directory.name=='ac-execution-independent' and 'residual' in path.relative_to(directory).parts):
     file_role='testbench' if path.name=='tb-expanded.sv' else 'checker' if path.name==a.checker.name else role
     copy(path,file_role)
 for name in ('AGENTS.md','docs/g1-approval.md','docs/workflow-separation.md','evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-ac-control-formats.md','evidence/G2/g201-option2-execution-2026-11-04/owner-C-origin0-decision.md'):copy(ROOT/name,'authority')
 authority_names=['common-profile-before-implementation.json','public-fixture-interface.md','notion-theses-before.json','notion-task-before.json','notion-C-before.json','elapsed-terminal-edge-clarification.md','fixture-TX-count-clarification.md','fixture-lifecycle-qualification.md','superseding-fixture-clarifications.md','C-implementation-brief.md','source-review/root-material-defect-disposition.md','source-review/root-runner-C-findings-disposition.md','independent-defect-regressions/root-raw-source-disposition.md']
 for name in authority_names:copy(a.authority/name,'authority')
 for path in (a.authority/'C/parent-prebuild-source-note.md',a.authority.parent/'owner-C-origin0-immediate-20261104T054104230362Z/owner-decision.json',a.authority.parent/'owner-C-origin0-immediate-20261104T054104230362Z/decision-integration-review.md'):copy(path,'authority')
 for item in [*ready['sources'],*metadata_bindings]:
  copy(item['path'],'independent_input')
  if item.get('snapshot'):copy(item['snapshot'],'independent_snapshot')
 frozen_case=copy(case_path,'config' if a.legacy_smoke else 'expectations');frozen_ready=copy(readiness,'readiness');checker=copy(a.checker.resolve(),'checker');schema=copy(a.schema.resolve(),'schema')
 frozen_expectations=copy(ready['expectations']['path'],'expectations') if a.legacy_smoke else frozen_case
 if not isinstance(case['program'],str):raise ValueError('public program must be an exact independently frozen source file')
 frozen_program=copy(case_path.parent/case['program'],'program')
 if frozen_program!=build/'frozen'/Path(selection['program']).relative_to('/'):raise ValueError('public program frozen hierarchy mismatch')
 program_obj=json.loads(frozen_program.read_text())
 raw_source=set(program_obj)=={'raw_record_words_hex'}
 if (a.image_mode=='manual-raw')!=raw_source:raise ValueError('explicit raw source requires manual-raw mode; no assembler fallback')
 if raw_source and case_path.parent.parent.name!='ac-defect-regressions':raise ValueError('root raw source permission limited to independent narrow defect regressions')
 if a.image_mode=='assembler-patched' and not case.get('producer_patches'):raise ValueError('patched mode requires independently declared public byte patches')
 if a.image_mode=='assembler' and case.get('producer_patches'):raise ValueError('ordinary assembler mode cannot silently apply declared patches')
 words=case['manual_record_words_hex'];image=bytes.fromhex(case['manual_image_hex'])
 if b''.join(int(w,16).to_bytes(16,'little') for w in words)!=image:raise ValueError('manual word/image mismatch')
 inputs=build/'inputs';inputs.mkdir(exist_ok=True)
 for suffix,data in {'.bin':image,'.hex':''.join('%02x\n'%b for b in image).encode(),'.rows.hex':('\n'.join(words)+'\n').encode()}.items():(inputs/('image'+suffix)).write_bytes(data)
 metadata={'format':'C128-v0','producer':'preregistered-independent-field-words','capacity_bytes':case['capacity_bytes'],'image_bytes':len(image),'row_count':len(words),'image_sha256':hashlib.sha256(image).hexdigest(),'source_sha256':digest(frozen_program),'rows':[{'index':i,'byte_offset':16*i,'word_hex':w} for i,w in enumerate(words)]};write(inputs/'image.meta.json',metadata)
 if a.legacy_smoke:fixture={'physical_edge_count':237,'first_time_ps':25001,'last_time_ps':11825001,'terminal_tail_edges':4,'stimulus_rows':0,'start_global_edge':103,'finish_ps':11850000}
 else:
  public_fixture={key:case[key] for key in ('fixture','capacity_bytes','entry_row')};write(inputs/'public-fixture.json',public_fixture)
  public_image_extent=16*len(program_obj['raw_record_words_hex'] if raw_source else program_obj['rows'])
  if public_image_extent!=len(image):raise ValueError('expected image extent differs from public program record count')
  fixture=expanded_fixture.materialize(public_fixture,public_image_extent,inputs/'planned-stimulus.mem');write(inputs/'planned-stimulus-ledger.json',fixture)
 for path in sorted(inputs.iterdir()):
  if path.is_file() and not any(item['path']==str(path) for item in sources):sources.append({**binding(path),'role':'generated_public_input','original':None})
 tools=tool_snapshot(build);write(build/'tool-identity.json',tools)
 snap=build/'frozen'/ROOT.relative_to('/');(snap/'.venv').symlink_to(ROOT/'.venv',target_is_directory=True)
 wrapper=snap/'scripts/run-tool.sh';py=ROOT/'.venv/bin/python';frozen_own=snap/OWN;candidate=snap/component_files['candidate']
 active_tb=copy(ROOT/OWN/('tb.sv' if a.legacy_smoke else 'tb-expanded.sv'),'testbench')
 if ready.get('allowed_corrected_candidate_sha256',{}).get('C128',digest(candidate))!=digest(candidate):raise ValueError('readiness corrected candidate mismatch')
 if ready.get('required_profile_sha256',digest(a.authority/'common-profile-before-implementation.json'))!=digest(a.authority/'common-profile-before-implementation.json'):raise ValueError('readiness profile authority mismatch')
 prefix=build/'assembled-image';public_prefix=build/'patched-image' if a.image_mode=='assembler-patched' else prefix;stim=build/'stimulus.mem';out=build/'simulation.vvp';long_mode=int(case['fixture'].get('capture_mode')=='watchdog-landmarks' or case['fixture'].get('long_mode',False))
 if long_mode or case['fixture']['run_edges']>=2000000:raise ValueError('long watchdog draft lacks frozen independent bounded-capture checker; not executable')
 assembly=[py,snap/component_files['assembler'],frozen_program,'--capacity',case['capacity_bytes'],'--output-prefix',prefix]
 if a.image_mode=='manual-raw':assembly=[py,frozen_own/'emit_manual_image.py',frozen_case,frozen_program,prefix]
 plan=[{'label':'iverilog-version','kind':'tool-identity','argv':[wrapper,'iverilog','-V']},{'label':'vvp-version','kind':'tool-identity','argv':[wrapper,'vvp','-V']},{'label':'python-version','kind':'tool-identity','argv':[py,'--version']},{'label':'assemble','kind':'assemble','argv':assembly},{'label':'compile','kind':'compile','argv':[wrapper,'iverilog','-g2012','-Wall','-s','top','-Ptop.IMAGE_BYTES='+str(case['capacity_bytes']),'-o',out,*[snap/component_files[k] for k in ('fetch','payload','pin_policy','decoder','candidate')],active_tb]},{'label':'native','kind':'native','argv':[wrapper,'vvp',out,'+image='+str(public_prefix)+'.hex','+image_bytes='+str(len(image)),'+stimulus='+str(stim),'+stimulus_rows='+str(fixture['stimulus_rows']),'+finish_ps='+str(fixture['finish_ps']),'+start_edge='+str(fixture['start_global_edge']),'+long_mode='+str(long_mode),'+trace='+str(build/'trace.jsonl'),'+vcd='+str(build/'trace.vcd')]}]
 if a.legacy_smoke:plan[-1]['argv']=[wrapper,'vvp',out,'+image='+str(public_prefix)+'.hex','+trace='+str(build/'trace.jsonl'),'+vcd='+str(build/'trace.vcd'),'+image_bytes=96','+run_edges=114']
 if a.image_mode=='assembler-patched':plan.insert(4,{'label':'public-image-patch','kind':'assemble','argv':[py,frozen_own/'patch_public_image.py','--case',frozen_case,'--input-prefix',prefix,'--output-prefix',public_prefix,'--receipt',build/'public-image-patch.json']})
 if not a.legacy_smoke:plan.insert(next(i for i,item in enumerate(plan) if item['label']=='compile'),{'label':'public-materialize','kind':'assemble','argv':[py,frozen_own/'expanded_fixture.py','--fixture',inputs/'public-fixture.json','--image-bin',str(public_prefix)+'.bin','--image-hex',str(public_prefix)+'.hex','--stimulus',stim,'--ledger',build/'stimulus-ledger.json','--receipt',build/'public-materializer.json']})
 for item in plan:item['argv']=list(map(str,item['argv']));item['cwd']=str(ROOT)
 checker_argv=[py,checker,build/'manifest.json']+([] if a.legacy_smoke else ['--case',frozen_case])+['--output',build/'independent-check.json']
 checker_plan={'argv':list(map(str,checker_argv)),'cwd':str(ROOT)}
 write(build/'command-plan.json',{'producer_commands':plan,'checker_command':checker_plan,'image_mode':a.image_mode})
 stage={'schema':'g201-c128-frozen-stage-v1','case_id':case['case_id'],'case_path':str(frozen_case),'candidate_path':str(candidate),'readiness_path':str(frozen_ready),'checker_path':str(checker),'schema_path':str(schema),'program_path':str(frozen_program),'expectations_path':str(frozen_expectations),'readiness_family':family,'readiness_selection':selection,'authorization_path_at_prepare':str(a.authorization.resolve()),'case_sha256':digest(frozen_case),'candidate_sha256':digest(candidate),'readiness_sha256':digest(frozen_ready),'source_count':len(sources),'runner_sha256':digest(Path(__file__)),'legacy_smoke':a.legacy_smoke,'image_mode':a.image_mode,'public_prefix':str(public_prefix),'fixture':fixture,'long_mode':long_mode};write(build/'stage.json',stage)
 files=[{**binding(path),'role':item['role'],'original':item['original']} for item in sources for path in [Path(item['path'])]]
 for path,role in [(build/'tool-identity.json','tool_identity'),(build/'command-plan.json','command_plan'),(build/'stage.json','stage'),(prepare_authority_snapshot,'prepare_authorization')]:files.append({**binding(path),'role':role})
 for item in tools['tools']:files.append({**binding(Path(item['snapshot'])),'role':'tool_file','original':item['original']})
 write(build/'source-inventory.json',{'schema':'g201-c128-frozen-inventory-v1','files':files})
 capture={'edge_count':fixture['physical_edge_count'],'physical_edge_count':fixture['physical_edge_count'],'terminal_tail_edges':case['fixture']['terminal_tail_edges'],'first_time_ps':fixture['first_time_ps'],'last_time_ps':fixture['last_time_ps'],'mode':'bounded-watchdog' if long_mode else 'full-paired'}
 if long_mode:capture['edge_count']=None
 arts={'program':frozen_program,'config':frozen_case,'expectations':frozen_expectations,'case':frozen_case,'profile':build/'frozen'/a.authority.resolve().relative_to('/')/'common-profile-before-implementation.json','schema':schema,'reference_image_bin':inputs/'image.bin','reference_image_hex':inputs/'image.hex','reference_image_rows':inputs/'image.rows.hex','reference_image_metadata':inputs/'image.meta.json','cost':frozen_own/'cost.json','tool_identity':build/'tool-identity.json','source_inventory':build/'source-inventory.json'}
 if not a.legacy_smoke:arts.update(public_fixture=inputs/'public-fixture.json',planned_stimulus=inputs/'planned-stimulus.mem',planned_stimulus_ledger=inputs/'planned-stimulus-ledger.json')
 manifest={'schema':'g201-ac-execution-attempt-v1','branch':'C128','case':case['case_id'],'frozen_utc':now(),'native_exit_code':None,'commands':[],'sources':sources,'artifacts':{k:binding(v) for k,v in arts.items()},'capture':capture,'vcd_signals':{k:'top.'+k for k in ('clk','running','pin_value','pin_oe','peer_value','peer_oe','raw','observed')},'revision_scope':'Only this exact corrected frozen source image; no aggregation with historical a7ddf3 smoke.','prepared_only':True};write(build/'manifest.json',manifest);write(build/'before-commands.json',manifest)
 verify_inventory(build/'source-inventory.json')
 if digest(a.authorization)!=prepare_authority_sha256:raise ValueError('copy-only preparation authority SHA changed; preserve incomplete attempt')
 print('PREPARED '+str(build));print('INVENTORY_SHA256 '+digest(build/'source-inventory.json'));return 0
def verify_produced(manifest):
 for item in manifest.get('produced_files',[]):
  if digest(item['path'])!=item['sha256']:raise ValueError('completed producer output changed: '+item['path'])
def execute(a):
 build=a.attempt.resolve();stage=json.loads((build/'stage.json').read_text());manifest_path=build/'manifest.json';manifest=json.loads(manifest_path.read_text());plan=json.loads((build/'command-plan.json').read_text())
 if digest(Path(__file__))!=stage['runner_sha256']:raise ValueError('executing runner changed since exact preparation freeze')
 if manifest['commands'] or manifest.get('native_exit_code')is not None:raise ValueError('attempt already has command history; preserve and prepare a fresh attempt')
 authorization=authorize(a.authorization,build,stage);initial_authorization_sha256=authorization['sha256']
 claim_path=build/'execution-claim.json'
 with claim_path.open('x') as claim:json.dump({'schema':'g201-c128-exclusive-execution-claim-v1','claimed_utc':now(),'pid':os.getpid(),'attempt_path':str(build),'inventory_sha256':digest(build/'source-inventory.json'),'authorization':authorization},claim);claim.flush();os.fsync(claim.fileno())
 authorization_snapshot=build/'root-go-at-execution.json';shutil.copy2(a.authorization,authorization_snapshot);manifest['authorization']={**authorization,'snapshot':binding(authorization_snapshot)};manifest['execution_claim']=binding(claim_path);manifest['prepared_only']=False;manifest['produced_files']=[];write(manifest_path,manifest)
 if digest(authorization_snapshot)!=initial_authorization_sha256:raise ValueError('authority changed during execution snapshot')
 for item in plan['producer_commands']:
  if digest(a.authorization)!=initial_authorization_sha256:raise ValueError('root authorization SHA changed during execution; stop')
  authorization=authorize(a.authorization,build,stage)
  if authorization['sha256']!=initial_authorization_sha256:raise ValueError('root authorization SHA changed while checking command grant')
  verify_produced(manifest)
  if digest(claim_path)!=manifest['execution_claim']['sha256']:raise ValueError('exclusive execution claim changed')
  label=item['label'];stdout=build/(label+'.stdout.log');stderr=build/(label+'.stderr.log')
  rec={'command':shlex.join(item['argv']),'argv':item['argv'],'cwd':item['cwd'],'started_utc':now(),'authorization':authorization}
  manifest['commands'].append(rec);write(manifest_path,manifest)
  if digest(ROOT_AUTHORIZATION)!=initial_authorization_sha256:raise ValueError('root authorization changed immediately before producer command')
  with stdout.open('w') as out,stderr.open('w') as err:code=subprocess.run(item['argv'],cwd=item['cwd'],stdout=out,stderr=err).returncode
  rec.update(exit_code=code,finished_utc=now(),stdout_log=binding(stdout),stderr_log=binding(stderr))
  if label=='native':manifest['native_exit_code']=code
  write(manifest_path,manifest);print(label+' exit='+str(code),flush=True)
  if code:print('FAILED preserved '+str(build));return code
  output_files=[]
  if label in ('assemble','public-image-patch'):
   output_prefix=build/'assembled-image' if label=='assemble' else Path(stage['public_prefix']);output_files=[Path(str(output_prefix)+suffix) for suffix in ('.bin','.hex','.rows.hex','.meta.json')]
   if label=='public-image-patch':output_files.append(build/'public-image-patch.json')
  elif label=='public-materialize':output_files=[build/'stimulus.mem',build/'stimulus-ledger.json',build/'public-materializer.json']
  elif label=='compile':output_files=[build/'simulation.vvp']
  elif label=='native':output_files=[build/'trace.jsonl',build/'trace.vcd']
  output_files.extend((stdout,stderr))
  manifest['produced_files'].extend(binding(path) for path in output_files);write(manifest_path,manifest)
  if label=='public-materialize':
   if (build/'stimulus.mem').read_bytes()!=(build/'inputs/planned-stimulus.mem').read_bytes() or json.loads((build/'stimulus-ledger.json').read_text())!=stage['fixture']:raise ValueError('actual producer materialization differs from frozen public schedule')
  if label==('public-image-patch' if stage['image_mode']=='assembler-patched' else 'assemble'):
   for suffix in ('.bin','.hex','.rows.hex'):
    if Path(stage['public_prefix']+suffix).read_bytes()!=(build/'inputs'/('image'+suffix)).read_bytes():raise ValueError('public producer differs from preregistered independent manual image; do not run DUT')
 for key,suffix in {'image_bin':'.bin','image_hex':'.hex','image_rows':'.rows.hex','image_metadata':'.meta.json'}.items():manifest['artifacts'][key]=binding(Path(stage['public_prefix']+suffix))
 if not stage['legacy_smoke']:
  for key,path in {'stimulus':build/'stimulus.mem','stimulus_ledger':build/'stimulus-ledger.json','public_materializer':build/'public-materializer.json'}.items():manifest['artifacts'][key]=binding(path)
 if stage['image_mode']=='assembler-patched':
  for key,suffix in {'assembled_image_bin':'.bin','assembled_image_hex':'.hex','assembled_image_rows':'.rows.hex','assembled_image_metadata':'.meta.json'}.items():manifest['artifacts'][key]=binding(Path(str(build/'assembled-image')+suffix))
  manifest['artifacts']['public_image_patch']=binding(build/'public-image-patch.json')
 for key,path in {'trace':build/'trace.jsonl','vcd':build/'trace.vcd','native_log':build/'native.stdout.log','compile_log':build/'compile.stdout.log','assembler_metadata':build/'assembled-image.meta.json'}.items():manifest['artifacts'][key]=binding(path)
 if stage['long_mode']:
  edges=[json.loads(line) for line in (build/'trace.jsonl').read_text().splitlines() if line.strip() and json.loads(line).get('kind')=='edge'];manifest['capture']['edge_count']=len(edges)
 write(manifest_path,manifest)
 if digest(a.authorization)!=initial_authorization_sha256:raise ValueError('root authorization SHA changed before checker; stop')
 authorization=authorize(a.authorization,build,stage)
 if authorization['sha256']!=initial_authorization_sha256:raise ValueError('root authorization SHA changed while checking checker grant')
 verify_produced(manifest)
 if digest(claim_path)!=manifest['execution_claim']['sha256']:raise ValueError('exclusive execution claim changed')
 consumed_manifest=binding(manifest_path,with_bytes=True);item=plan['checker_command'];stdout=build/'independent-check.stdout.log';stderr=build/'independent-check.stderr.log';rec={'command':shlex.join(item['argv']),'argv':item['argv'],'cwd':item['cwd'],'started_utc':now(),'authorization':authorization,'consumed_completed_producer_manifest':consumed_manifest}
 with (build/'independent-check-start.json').open('x') as receipt:json.dump(rec,receipt,indent=2);receipt.write('\n');receipt.flush();os.fsync(receipt.fileno())
 if digest(ROOT_AUTHORIZATION)!=initial_authorization_sha256:raise ValueError('root authorization changed immediately before checker command')
 if binding(manifest_path,with_bytes=True)!=consumed_manifest:raise ValueError('completed producer manifest changed before checker command')
 with stdout.open('w') as out,stderr.open('w') as err:code=subprocess.run(item['argv'],cwd=item['cwd'],stdout=out,stderr=err).returncode
 unchanged_manifest=binding(manifest_path,with_bytes=True)==consumed_manifest
 rec.update(exit_code=code,finished_utc=now(),stdout_log=binding(stdout),stderr_log=binding(stderr),completed_producer_manifest_unchanged_after_checker=unchanged_manifest);rec['checker_result']=binding(build/'independent-check.json') if (build/'independent-check.json').exists() else None;write(build/'independent-check-command.json',rec)
 if not unchanged_manifest:raise ValueError('completed producer manifest changed during checker command')
 print('independent-check exit='+str(code));print('RESULT '+str(manifest_path));return code
def main():
 p=argparse.ArgumentParser();p.add_argument('--authorization',type=Path,required=True);s=p.add_subparsers(dest='mode',required=True)
 q=s.add_parser('prepare');q.add_argument('--attempt',type=Path,required=True);q.add_argument('--case',type=Path,required=True);q.add_argument('--checker',type=Path,required=True);q.add_argument('--schema',type=Path,required=True);q.add_argument('--readiness',type=Path,required=True);q.add_argument('--artifacts',type=Path,required=True);q.add_argument('--authority',type=Path,required=True);q.add_argument('--legacy-smoke',action='store_true');q.add_argument('--image-mode',choices=('assembler','assembler-patched','manual-raw'),default='assembler')
 q=s.add_parser('execute');q.add_argument('--attempt',type=Path,required=True)
 a=p.parse_args();return prepare(a) if a.mode=='prepare' else execute(a)
if __name__=='__main__':raise SystemExit(main())
