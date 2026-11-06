#!/usr/bin/env python3
"""Prepare immutable A32 attempt inputs; this script does not simulate hardware."""
import argparse,datetime,hashlib,json,os,shutil
from pathlib import Path
from authorization import validate,validate_attempt
ROOT=Path(__file__).resolve().parents[3]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def source_files(parent,extra_sources=()):
 own=ROOT/'examples/g2-evaluation-harness/a32-execution'
 independent=ROOT/'examples/g2-evaluation-harness/ac-execution-independent'
 sources=[ROOT/'examples/g2-connected-model/g2_record_fetch.sv',
 ROOT/'examples/g2-connected-model/ac-scalar-decode/g2_ac_scalar_decode.sv',
 ROOT/'examples/g2-connected-model/ac-shared/g2_ac_serial_payload.sv',
 ROOT/'examples/g2-connected-model/ac-pins/g2_ac_pins.sv',
 ROOT/'examples/g2-connected-model/candidate-a/assemble.py',
 ROOT/'scripts/run-tool.sh',ROOT/'AGENTS.md']
 sources+=list((ROOT/'examples/g2-connected-model/candidate-a/runtime').glob('*'))
 sources+=sorted(x for x in own.rglob('*') if x.is_file() and '__pycache__' not in x.parts)+list(independent.glob('*'))+list((independent/'programs').glob('*'))
 sources+=[ROOT/'docs'/n for n in ['g1-approval.md','workflow-separation.md','workloads.md','interfaces.md','reset-recovery.md','resource-budgets.md']]
 sources+=[Path('/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/A-executable-audit.md'),Path('/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/C-executable-audit.md'),Path('/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/all-three-execution-acceptance-audit.md'),Path('/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/AC-integration-wiring-draft.md'),Path('/home/dev/protocol-emulator-asic/evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-ac-control-formats.md')]
 sources+=[ROOT/'evidence/G2/g201-option2-execution-2026-11-04/owner-C-origin0-decision.md',Path('/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/checker-freeze-v2-20261104T060423824439Z/source-identity.json')]
 sources+=list(parent.parent.glob('notion-*.json'))+list(parent.parent.glob('*clarification*.md'))+[parent.parent/'fixture-lifecycle-qualification.md']
 sources+=[parent.parent/'public-fixture-interface.md',parent.parent/'common-profile-before-implementation.json',parent.parent/'A-implementation-brief.md']
 sources+=list(Path('/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/owner-C-origin0-immediate-20261104T054104230362Z').glob('*.json'))
 sources+=[Path('/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/owner-C-origin0-immediate-20261104T054104230362Z/decision-integration-review.md')]
 sources+=list(extra_sources)
 return list(dict.fromkeys(src for src in sources if src.is_file()))

def tool_files():
 toolroot=Path('/home/dev/.local/share/chipsim-hdl-tools/usr')
 required=[Path('/home/dev/.local/bin/iverilog'),Path('/home/dev/.local/bin/vvp'),toolroot/'bin/iverilog',toolroot/'bin/vvp',ROOT/'.venv/bin/activate',ROOT/'.venv/bin/python',Path('/bin/bash'),Path('/bin/sh')]
 required += [toolroot/'lib/x86_64-linux-gnu/ivl'/name for name in ['ivl','ivlpp','vvp.conf','vvp.tgt']]
 if not all(path.is_file() for path in required):raise RuntimeError('required native/project tool is absent')
 paths=required+sorted(path for path in (toolroot/'lib/x86_64-linux-gnu/ivl').glob('*') if path.is_file())
 paths += [Path(shutil.which(name)) for name in ['iverilog','vvp','env','bash','dirname','basename','id','tr','grep','getent','cut','sg'] if shutil.which(name)]
 return list(dict.fromkeys(path for path in paths if path.is_file()))

def freeze(parent,extra_sources=(),label='A-smoke',authorization=None,case='scalar-smoke',attempt_path=None):
 sources=source_files(parent,extra_sources);paths=tool_files()
 permit=validate(authorization,case,sources+paths)
 attempt=validate_attempt(permit,parent)
 if attempt_path is None or Path(attempt_path).resolve()!=attempt:raise RuntimeError('requested --attempt differs from exact ROOT attempt_path')
 if attempt.exists():raise RuntimeError('exact attempt destination already exists; newattempt only')
 used=parent/('authorization-used-'+permit['authorization_id']+'.json')
 with used.open('x') as record:record.write(json.dumps({'authorization':permit,'attempt':str(attempt)},indent=2)+'\n')
 attempt.mkdir()
 copied=[]
 for src in dict.fromkeys(sources):
  if not src.is_file():continue
  rel=src.relative_to(ROOT) if src.is_relative_to(ROOT) else Path('authority')/src.relative_to('/')
  dst=attempt/'sources'/rel
  if dst.exists():raise RuntimeError('snapshot path collision: '+str(dst))
  before=sha(src);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
  role={'g2_a32.sv':'candidate','tb_execution.sv':'testbench','tb_focused.sv':'testbench','tb_watchdog.sv':'testbench','tb_independent.sv':'testbench','check_trace.py':'checker','check_common.py':'checker','check_timing.py':'checker','g2_record_fetch.sv':'fetch','g2_ac_serial_payload.sv':'payload','g2_ac_pins.sv':'pin_policy'}.get(src.name,'frozen_input')
  copied.append((src,dst,before,role))
 identity=[]
 for src,dst,before,role in copied:
  frozen_hash=sha(dst)
  if sha(src)!=before or frozen_hash!=before:raise RuntimeError('source changed during freeze: '+str(src))
  identity.append({'path':str(dst),'source':str(src),'sha256':frozen_hash,'bytes':dst.stat().st_size,'role':role})
 snap=attempt/'sources';(snap/'.venv').symlink_to(ROOT/'.venv',target_is_directory=True)
 tools=[]
 for src in paths:
  if not src.is_file():continue
  before=sha(src);resolved=str(src.resolve())
  dst=attempt/'tool-identity'/src.relative_to('/');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
  if sha(src)!=before or sha(dst)!=before or str(src.resolve())!=resolved:raise RuntimeError('tool changed during freeze: '+str(src))
  tools.append({'path':str(src),'resolved':resolved,'sha256':before,'snapshot':str(dst),'bytes':dst.stat().st_size})
 ti={'PATH':os.environ.get('PATH'),'command_resolution':{name:shutil.which(name) for name in ['iverilog','vvp','env','bash','dirname','basename','id','tr','grep','getent','cut','sg']},'recorded_before_native_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'tools':tools,
 'environment_limits':['Projectvenv symlink and shared libraries/environment remain mutable; snapshots/hashes not signedattestation','Frozen run-tool wrapper used but symlinkvenv live; nativebackend absolute paths recorded beforecommands']}
 (attempt/'tool-identity.json').write_text(json.dumps(ti,indent=2)+'\n')
 frozen=datetime.datetime.now(datetime.timezone.utc).isoformat()
 manifest={'schema':'g201-ac-execution-attempt-v1','branch':'A32','case':case,'frozen_utc':frozen,
 'native_exit_code':None,'commands':[],'tool_identity':{'path':str(attempt/'tool-identity.json'),'sha256':sha(attempt/'tool-identity.json')},
 'sources':identity,'root_authorization':permit,'attempt_path':str(attempt),'command_plan':permit['grant']['command_plan'],'artifacts':{},'capture':{'edge_count':93,'terminal_tail_edges':4,'first_time_ps':25001,'last_time_ps':4625001},
 'vcd_signals':{'clk':'top.clk','running':'top.running','pin_value':'top.pin_value','pin_oe':'top.pin_oe','peer_value':'top.peer_value','peer_oe':'top.peer_oe','raw':'top.raw_pins','observed':'top.observed_pins'}}
 (attempt/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print(attempt)
 return attempt
if __name__=='__main__':raise SystemExit('freeze is not a standalone prepare route; use reviewed exact --attempt runner only')
