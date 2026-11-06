#!/usr/bin/env python3
"""One focused A32 case per immutable attempt. No inferred expected behavior."""
import argparse,hashlib,json,shlex,subprocess,sys
from pathlib import Path
from freeze import freeze,source_files,tool_files,ROOT,sha
from authorization import validate,validate_snapshot
OWN=Path('examples/g2-evaluation-harness/a32-execution')
IND=Path('examples/g2-evaluation-harness/ac-execution-independent')
def run(parent,case,authorization):
 raise RuntimeError('obsolete implementer-focused execution route disabled; use run_initial_revision.py or run_independent.py with exact root scope')
 own_live=ROOT/OWN
 required=[ROOT/'examples/g2-connected-model'/x for x in ['g2_record_fetch.sv','ac-scalar-decode/g2_ac_scalar_decode.sv','ac-shared/g2_ac_serial_payload.sv','ac-pins/g2_ac_pins.sv','candidate-a/runtime/g2_a32.sv','candidate-a/assemble.py']]
 required += [own_live/x for x in ['run.py','command.py','freeze.py','authorization.py','tb_focused.sv','observer.svh','check_focused.py','cost.json',case+'-expected.json','programs/'+case+'.json','programs/'+case+'.stim.hex']]
 required += [ROOT/'scripts/run-tool.sh']
 exp_live=json.loads((own_live/(case+'-expected.json')).read_text())
 if exp_live.get('tx_bytes'):required += [own_live/'programs'/(case+'.tx.hex')]
 if 'raw_words' in exp_live:required += [own_live/'materialize_raw.py']
 required=source_files(parent,required)+tool_files()
 permit=validate(authorization,case,required)
 used=parent/('authorization-used-'+permit['authorization_id']+'.json')
 if used.exists():raise RuntimeError('per-attempt GO already used')
 attempt=freeze(parent,authorization=authorization,case=case);snap=attempt/'sources';own=snap/OWN;ind=snap/IND
 py=ROOT/'.venv/bin/python';wrapper=snap/'scripts/run-tool.sh';images=attempt/'images';images.mkdir()
 mp=attempt/'manifest.json';m=json.loads(mp.read_text());exp=json.loads((own/(case+'-expected.json')).read_text())
 m['root_authorization']=permit
 m.update(case=case,schema='g201-a32-focused-attempt-v1')
 m['capture']={'edge_count':6+exp['image_bytes']+len(exp['tx_bytes'])+exp['terminal_tick']+20,'terminal_tail_edges':4,'first_time_ps':25001}
 mp.write_text(json.dumps(m,indent=2)+'\n')
 if not all(sha(s['path'])==s['sha256'] for s in m['sources']):raise RuntimeError('precommand sourcehash changed')
 def command(label,argv):
  current=validate(authorization,case,required)
  if current['sha256']!=permit['sha256']:raise RuntimeError('ROOT authorization changed during attempt')
  validate_snapshot(json.loads(mp.read_text()))
  return subprocess.run([str(py),str(own/'command.py'),str(attempt),label,'--',*map(str,argv)],cwd=ROOT).returncode
 if command('assembly',[py,snap/'examples/g2-connected-model/candidate-a/assemble.py',own/'programs'/(case+'.json'),'--capacity',exp['capacity'],'--output-prefix',images/case]):return 1
 if 'raw_words' in exp:
  if command('materialize-raw',[py,own/'materialize_raw.py',own/(case+'-expected.json'),images/case]):return 1
 sources=[snap/'examples/g2-connected-model'/x for x in ['g2_record_fetch.sv','ac-scalar-decode/g2_ac_scalar_decode.sv','ac-shared/g2_ac_serial_payload.sv','ac-pins/g2_ac_pins.sv','candidate-a/runtime/g2_a32.sv']]
 if command('compile',[wrapper,'/home/dev/.local/bin/iverilog','-g2012','-Wall','-s','top','-Ptop.IMAGE_BYTES='+str(exp['capacity']),'-I'+str(own),'-o',attempt/'simulation.vvp',*sources,own/'tb_focused.sv']):return 1
 args=['+IMAGE='+str(images/(case+'.hex')),'+TRACE='+str(attempt/'trace.jsonl'),'+VCD='+str(attempt/'trace.vcd'),'+STIM='+str(own/'programs'/(case+'.stim.hex')),'+NIMAGE='+str(exp['image_bytes']),'+NTX='+str(len(exp['tx_bytes'])),'+NRUN='+str(exp['terminal_tick'])]
 args+=['+'+k+'='+str(exp[v]) for k,v in {'IV':'initial_value','IO':'initial_oe','ALLOW':'drive_allow','OD':'open_drain','ENTRY':'entry_row','RXCAP':'rx_capacity'}.items()]
 if exp['tx_bytes']:args+=['+TX='+str(own/'programs'/(case+'.tx.hex'))]
 native=command('simulation',[wrapper,'/home/dev/.local/bin/vvp',attempt/'simulation.vvp',*args])
 m=json.loads(mp.read_text())
 artifacts={'program':own/'programs'/(case+'.json'),'expectations':own/(case+'-expected.json'),'schema':ind/'trace-schema.json','image_bin':images/(case+'.bin'),'image_hex':images/(case+'.hex'),'image_rows':images/(case+'.rows.hex'),'image_metadata':images/(case+'.meta.json'),'trace':attempt/'trace.jsonl','vcd':attempt/'trace.vcd','native_log':attempt/'simulation.stdout.log','compile_log':attempt/'compile.stdout.log','cost':own/'cost.json','tool_identity':attempt/'tool-identity.json'}
 m['artifacts']={k:{'path':str(p),'sha256':sha(p)} for k,p in artifacts.items()}
 mp.write_text(json.dumps(m,indent=2)+'\n')
 if native:return native
 code=command('focused-check',[py,own/'check_focused.py',attempt,'--output',attempt/'focused-check.json'])
 print('RESULT '+str(attempt)+' checker_exit='+str(code),flush=True);return code
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('case');p.add_argument('--authorization',type=Path,required=True);a=p.parse_args();raise SystemExit(run(a.parent,a.case,a.authorization))
