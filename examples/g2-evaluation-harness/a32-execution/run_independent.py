#!/usr/bin/env python3
"""Frozen independent public-case adapter. Every producer command requires ROOT GO."""
import argparse,datetime,json,subprocess
from pathlib import Path
from authorization import validate,validate_snapshot,validate_attempt,validate_plan
from freeze import freeze,source_files,tool_files,ROOT,sha
OWN=Path('examples/g2-evaluation-harness/a32-execution')
NATIVE=Path('examples/g2-connected-model')

def fixture_stimulus(case):
 """Pack only public events; this never reads case.expected or manual image bytes."""
 f=case['fixture']
 if (f['period_ps'],f['settled_ps'],f['clear_edges'],f['terminal_tail_edges'])!=(50000,1,2,4):
  raise ValueError('passive fixture supports 50000ps/1ps/2clear/4tail only')
 if f['rx_drain_addresses']!=list(range(16)):raise ValueError('fixed public RX drain required')
 if not 0<f['run_edges']<=2044:raise ValueError('short fixed capture only; watchdog has separate observer')
 host_flags={'rx_re':23,'stop':22,'begin_load':21,'image_we':20,'seal':19,'tx_we':18,'arm':17,'start':16}
 host_events={}
 for event in f.get('host_events',[]):
  tick=event['after_run_tick']
  if tick in host_events or not 0<=tick<f['run_edges']+4:raise ValueError('host pulse outside capture or duplicate tick')
  if set(event)-set(host_flags)-{'after_run_tick','rx_read_address'}:raise ValueError('unknown public host pulse field')
  if any(event.get(key,0) not in (0,1) for key in host_flags):raise ValueError('host pulse bit width')
  if event.get('rx_read_address',0)!=0:raise ValueError('RUN host events support fixed public RX address zero only')
  host_events[tick]={key:event[key] for key in host_flags if key in event}
 events=f['peer_events']
 if [event['after_run_tick'] for event in events]!=sorted({event['after_run_tick'] for event in events}):
  raise ValueError('public peer events must be uniquely ordered')
 if any(not 0<=event['after_run_tick']<f['run_edges']+4 for event in events):raise ValueError('peer event outside capture')
 value,oe=f['initial_peer_value'],f['initial_peer_oe'];position=0;words=[]
 host_state=dict.fromkeys(host_flags,0)
 for tick in range(f['run_edges']+4):
  while position<len(events) and events[position]['after_run_tick']<=tick:
   value,oe=events[position]['peer_value'],events[position]['peer_oe'];position+=1
  if not 0<=value<=255 or not 0<=oe<=255:raise ValueError('public peer field width')
  host_state.update(host_events.get(tick,{}))
  words.append(sum(host_state[key]<<bit for key,bit in host_flags.items())|(value<<8)|oe)
 return words

def source_path(snapshot,source):
 source=Path(source).resolve()
 rel=source.relative_to(ROOT) if source.is_relative_to(ROOT) else Path('authority')/source.relative_to('/')
 return snapshot/rel

def build_plan(attempt,case,root,case_path,program,checker,source_kind):
 snap=attempt/'sources';own=snap/OWN;py=ROOT/'.venv/bin/python';wrapper=snap/'scripts/run-tool.sh'
 copied_case=source_path(snap,case_path);copied_program=source_path(snap,program);copied_checker=source_path(snap,checker)
 images=attempt/'images';stem=images/case['case_id'];stim=attempt/'public-stimulus.hex';tx=attempt/'public-tx.hex';mp=attempt/'manifest.json'
 assembled_stem=images/(case['case_id']+'-assembled') if case.get('producer_patches') else stem
 f=case['fixture'];nimage=8 if source_kind=='raw-defect' else 4*len(json.loads(program.read_text())['rows'])
 plan=[]
 if source_kind=='raw-defect':plan.append(('raw-materialize',[py,own/'emit_raw_defect_image.py',copied_program,'--capacity',case['capacity_bytes'],'--output-prefix',stem]))
 else:plan.append(('assembly',[py,snap/NATIVE/'candidate-a/assemble.py',copied_program,'--capacity',case['capacity_bytes'],'--output-prefix',assembled_stem]))
 if case.get('producer_patches'):plan.append(('public-image-patch',[py,own/'patch_public_image.py','--case',copied_case,'--input-prefix',assembled_stem,'--output-prefix',stem,'--receipt',attempt/'public-image-patch.json']))
 sources=[snap/NATIVE/x for x in ['g2_record_fetch.sv','ac-scalar-decode/g2_ac_scalar_decode.sv','ac-shared/g2_ac_serial_payload.sv','ac-pins/g2_ac_pins.sv','candidate-a/runtime/g2_a32.sv']]
 plan.append(('compile',[wrapper,'/home/dev/.local/bin/iverilog','-g2012','-Wall','-s','top','-Ptop.IMAGE_BYTES='+str(case['capacity_bytes']),'-I'+str(own),'-o',attempt/'simulation.vvp',*sources,own/'tb_independent.sv']))
 plus=['+IMAGE='+str(stem.with_suffix('.hex')),'+TRACE='+str(attempt/'trace.jsonl'),'+VCD='+str(attempt/'trace.vcd'),'+STIM='+str(stim),'+NIMAGE='+str(nimage),'+NTX='+str(len(f['tx_bytes'])),'+NRUN='+str(f['run_edges']),'+ENTRY='+str(case['entry_row'])]
 plus+=['+'+key+'='+str(f[field]) for key,field in {'IV':'initial_value','IO':'initial_oe','ALLOW':'drive_allow','OD':'open_drain','RXCAP':'arm_rx_capacity'}.items()]
 if f['tx_bytes']:plus+=['+TX='+str(tx)]
 plan.append(('simulation',[wrapper,'/home/dev/.local/bin/vvp',attempt/'simulation.vvp',*plus]))
 plan.append(('independent-check',[py,copied_checker,mp,'--case',copied_case,'--output',attempt/'independent-check.json']))
 return plan

def run(args):
 root=args.independent_root.resolve();case_path=(root/args.case).resolve();checker=(root/args.checker).resolve();schema=(root/args.schema).resolve()
 if not all(path.is_relative_to(root) for path in [case_path,checker,schema]):raise ValueError('independent relative path escapes frozen tree')
 case=json.loads(case_path.read_text())
 if 'raw_patch' in case or 'raw_record_words_hex' in case:raise ValueError('raw program words belong only in an explicit raw-source program')
 if case['branch']!='A32':raise ValueError('A32 branch required')
 program=(case_path.parent/case['program']).resolve()
 if not program.is_relative_to(root):raise ValueError('program escapes independent tree')
 public_source=json.loads(program.read_text())
 if args.source_kind=='raw-defect':
  allowed={'a32-'+scenario for scenario in ['fault00','fault01','fault-unused11','runread-gpio','runread-tx-response']}
  if case['case_id'] not in allowed or set(public_source)!={'raw_record_words_hex'} or case.get('producer_patches'):
   raise ValueError('raw source kind is limited to five root-disposed narrow defect cases')
  if len(public_source['raw_record_words_hex'])!=2:raise ValueError('narrow raw regressions require exactly two words')
  nimage=8
 else:
  if 'raw_record_words_hex' in public_source or 'rows' not in public_source:raise ValueError('ordinary assembled source rows required; no raw fallback')
  nimage=4*len(public_source['rows'])
 f=case['fixture']
 if case['capacity_bytes'] not in (128,256) or nimage>case['capacity_bytes']:raise ValueError('finite A image extent')
 if not 0<=case['entry_row']<case['capacity_bytes']//4:raise ValueError('entry row range')
 if len(f['tx_bytes'])>16 or not all(0<=byte<=255 for byte in f['tx_bytes']):raise ValueError('TX byte extent')
 stimulus=fixture_stimulus(case)
 own=ROOT/OWN
 required=[ROOT/NATIVE/x for x in ['g2_record_fetch.sv','ac-scalar-decode/g2_ac_scalar_decode.sv','ac-shared/g2_ac_serial_payload.sv','ac-pins/g2_ac_pins.sv','candidate-a/runtime/g2_a32.sv','candidate-a/assemble.py']]
 required += [own/x for x in ['run_independent.py','command.py','freeze.py','authorization.py','tb_independent.sv','observer.svh','cost.json']]
 required += [ROOT/'scripts/run-tool.sh']
 if case.get('producer_patches'):required += [own/'patch_public_image.py']
 raw_disposition=Path('/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent-defect-regressions/root-raw-source-disposition.md')
 if args.source_kind=='raw-defect':required += [own/'emit_raw_defect_image.py',raw_disposition]
 independent_files=sorted(path for path in root.rglob('*') if path.is_file() and '__pycache__' not in path.parts)
 required += independent_files
 required=source_files(args.parent,required)+tool_files()
 permit=validate(args.authorization,case['case_id'],required)
 for role,path in {'independent_checker':checker,'independent_expectations':case_path,'independent_config':case_path,'independent_schema':schema}.items():
  if Path(permit['grant'][role]['path']).resolve()!=path:raise ValueError('ROOT GO role differs from selected '+role)
 profile=Path(permit['grant']['profile']['path']).resolve()
 if profile not in [Path(item['path']).resolve() for item in permit['grant']['files']]:raise ValueError('profile not root bound')
 if sha(profile)!=permit['grant']['profile']['sha256']:raise ValueError('profile GO hash mismatch')
 info=permit['readiness'];ready_files=[Path(path) for path in info['files']]
 if args.source_kind=='raw-defect' and Path(info['active']['checker']['path']).name!='check_defects.py':raise ValueError('raw source kind requires narrow defect readiness/checker')
 if Path(info['hierarchy_root'])!=root:raise ValueError('selected independent root differs from exact ready hierarchy')
 if Path(info['active']['program']['path'])!=program:raise ValueError('selected public program differs from exact readiness')
 required += [profile,*ready_files]
 attempt=validate_attempt(permit,args.parent)
 if args.attempt.resolve()!=attempt:raise RuntimeError('--attempt differs from ROOT exact case destination')
 plan=build_plan(attempt,case,root,case_path,program,checker,args.source_kind)
 validate_plan(permit,args.parent,plan);commands=dict(plan)
 used=args.parent/('authorization-used-'+permit['authorization_id']+'.json')
 if used.exists():raise RuntimeError('per-attempt ROOT GO already used')
 attempt=freeze(args.parent,extra_sources=independent_files+ready_files+[profile]+([raw_disposition] if args.source_kind=='raw-defect' else []),label=case['case_id'],authorization=args.authorization,case=case['case_id'],attempt_path=args.attempt)
 snap=attempt/'sources';copied_root=source_path(snap,root);copied_case=source_path(snap,case_path)
 copied_program=source_path(snap,program);copied_checker=source_path(snap,checker);own=snap/OWN
 images=attempt/'images';images.mkdir();stem=images/case['case_id']
 stim=attempt/'public-stimulus.hex';stim.write_text(''.join('%06x\n'%word for word in stimulus))
 tx=attempt/'public-tx.hex';tx.write_text(''.join('%02x\n'%byte for byte in f['tx_bytes']))
 mp=attempt/'manifest.json';m=json.loads(mp.read_text())
 m.update(case=case['case_id'],root_authorization=permit,source_kind=args.source_kind)
 for source in m['sources']:
  if Path(source['path'])==copied_checker:source['role']='checker'
 edges=6+nimage+len(f['tx_bytes'])+f['run_edges']+20
 m['capture']={'edge_count':edges,'terminal_tail_edges':4,'first_time_ps':25001,'last_time_ps':(edges-1)*50000+25001}
 m['fixture_inputs']={'case':{'path':str(copied_case),'sha256':sha(copied_case)},'stimulus':{'path':str(stim),'sha256':sha(stim)},'tx':{'path':str(tx),'sha256':sha(tx)},'rule':'public case.fixture only; stimulus word[t] applied negedge after RUNtick t; initial peer at t0; no PC/fire polling'}
 m['frozen_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 mp.write_text(json.dumps(m,indent=2)+'\n')
 if any(sha(source['path'])!=source['sha256'] for source in m['sources']):raise RuntimeError('source hash changed before first command')
 py=ROOT/'.venv/bin/python';wrapper=snap/'scripts/run-tool.sh'
 def command(label):
  argv=commands[label]
  current=validate(args.authorization,case['case_id'],required)
  if current['sha256']!=permit['sha256']:raise RuntimeError('ROOT authorization changed before command')
  validate_snapshot(json.loads(mp.read_text()))
  return subprocess.run([str(py),str(own/'command.py'),str(attempt),label,'--',*map(str,argv)],cwd=ROOT).returncode
 assembled_stem=images/(case['case_id']+'-assembled') if case.get('producer_patches') else stem
 for label in ['raw-materialize','assembly','public-image-patch','compile']:
  if label in commands and command(label):return 1
 native=command('simulation')
 m=json.loads(mp.read_text())
 artifacts={'program':copied_program,'config':copied_case,'expectations':copied_case,'profile':source_path(snap,profile),'schema':source_path(snap,schema),'image_bin':stem.with_suffix('.bin'),'image_hex':stem.with_suffix('.hex'),'image_rows':stem.with_suffix('.rows.hex'),'image_metadata':stem.with_suffix('.meta.json'),'trace':attempt/'trace.jsonl','vcd':attempt/'trace.vcd','native_log':attempt/'simulation.stdout.log','compile_log':attempt/'compile.stdout.log','cost':own/'cost.json','tool_identity':attempt/'tool-identity.json','public_stimulus':stim,'public_tx':tx}
 if case.get('producer_patches'):
  artifacts.update(assembled_image_bin=assembled_stem.with_suffix('.bin'),assembled_image_hex=assembled_stem.with_suffix('.hex'),assembled_image_rows=assembled_stem.with_suffix('.rows.hex'),assembled_image_metadata=assembled_stem.with_suffix('.meta.json'),public_image_patch=attempt/'public-image-patch.json')
 m['artifacts']={key:{'path':str(path),'sha256':sha(path)} for key,path in artifacts.items() if path.is_file()}
 mp.write_text(json.dumps(m,indent=2)+'\n')
 if native:return native
 final_bytes=mp.read_bytes()
 with (attempt/'checker-input-manifest.json').open('x') as frozen:
  frozen.write(json.dumps({'path':str(mp),'sha256':sha(mp),'bytes':len(final_bytes)},indent=2)+'\n')
 if mp.read_bytes()!=final_bytes:raise RuntimeError('producer manifest changed while freezing checker input')
 code=command('independent-check')
 print('RESULT '+str(attempt)+' independent_checker_exit='+str(code),flush=True)
 return code

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('parent',type=Path);parser.add_argument('--independent-root',required=True,type=Path)
 parser.add_argument('--case',required=True,type=Path);parser.add_argument('--checker',required=True,type=Path)
 parser.add_argument('--schema',required=True,type=Path);parser.add_argument('--source-kind',required=True,choices=('assembled','raw-defect'))
 parser.add_argument('--authorization',required=True,type=Path);parser.add_argument('--attempt',required=True,type=Path)
 raise SystemExit(run(parser.parse_args()))
