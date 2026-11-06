#!/usr/bin/env python3
"""A32 focused checker. Expectations are frozen manual ledgers, not DUT values.
This is the implementer's checker, NOT the independent scalar-smoke checker.
"""
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent/'ac-execution-independent'))
from check_trace import Checks,envelope,check_vcd,number,digest

def check(attempt):
 m=json.loads((attempt/'manifest.json').read_text()); c=Checks()
 for s in m['sources']:
  c.need(Path(s['path']).is_file() and digest(s['path'])==s['sha256'],'frozeninputhash '+s['source'])
 for command in m['commands']:
  c.need(command.get('exit_code')==0,'nativecommand '+command['label'])
  c.need(command['started_utc']>=m['frozen_utc'],'commandafterfreeze')
  for stream in ['stdout_log','stderr_log']:c.need(digest(command[stream]['path'])==command[stream]['sha256'],'nativecommandloghash')
 paths={k:Path(v['path']) for k,v in m['artifacts'].items()}
 for k,p in paths.items():c.need(digest(p)==m['artifacts'][k]['sha256'],'artifacthash '+k)
 expected=json.loads(paths['expectations'].read_text()); schema=json.loads(paths['schema'].read_text())
 records=[json.loads(x) for x in paths['trace'].read_text().splitlines()]
 edges,pins=envelope(records,schema,c);check_vcd(paths['vcd'],m['vcd_signals'],edges,pins,schema,c)
 image=paths['image_bin'].read_bytes(); writes=[(number(e['pre']['image_address']),number(e['pre']['image_data'])) for e in edges if e['pre']['image_we']=='1' and e['pre']['running']=='0']
 c.need(writes==list(enumerate(image)),'publicnativeimagepreload')
 c.need(len(image)==expected['image_bytes'],'frozenimagelength')
 starts=[e for e in edges if e['pre']['start']=='1'];c.need(len(starts)==1,'onepublicstart')
 start=starts[0]['edge_id']
 c.need(number(starts[0]['post']['run_ticks'])==0 and starts[0]['post']['running']=='1','RUNentry')
 actions=[];ticks={};terminal=None
 for e in edges:
  pre,post=e['pre'],e['post']
  if pre['clear']=='0':c.need(post['observed']==pre['raw'],'actualregisteredoldwire')
  if pre['running']=='1':
   tick=number(pre['run_ticks'])+1;ticks[tick]=e
   c.need(number(pre['now22'])==tick and number(post['run_ticks'])==tick,'decisiontime '+str(tick))
   if pre['fire']=='1':
    actions.append([tick,number(pre['pc'])//4]);c.need(pre['held_valid']=='1','oldcompleteheldaction')
   if post['running']=='0':terminal=e
  if pre['clear']=='0' and pre['running']=='0' and post['running']=='0' and number(pre['reason']):
   c.need(post['reason']==pre['reason'] and post['done']==pre['done'] and post['fault']==pre['fault'],'firstterminalholds')
 c.need(actions==expected['action_tick_row'],'manualactiontickandrowledger')
 c.need(terminal is not None,'terminalpresent')
 if terminal:
  p=terminal['post'];c.need(number(p['run_ticks'])==expected['terminal_tick'],'terminaldecisiontick')
  for k in ['reason','done','fault','consumed_tx']:c.need(number(p[k])==expected[k],'terminal '+k)
  c.need(number(p['rx_count'])==len(expected['RX']),'completeRXprefixcount')
  c.need(number(p['pin_value'])==0 and number(p['pin_oe'])==0,'actualterminalrelease')
  if 'E_final' in expected:c.need(number(p['E'])==expected['E_final'],'finaltimestamp')
  tail=[e for e in edges if e['edge_id']>terminal['edge_id']]
  c.need(len(tail)>=20,'full4tail+16drain')
  for e in tail:
   for k in ['reason','done','fault','run_ticks','rx_count','consumed_tx']:c.need(e['post'][k]==p[k],'terminaltailhold '+k)
   c.need(number(e['post']['pin_value'])==0 and number(e['post']['pin_oe'])==0,'tailactualrelease')
 drains=[e for e in edges if e['pre']['rx_re']=='1']
 c.need([number(e['pre']['rx_read_address']) for e in drains]==list(range(16)),'publicdrainaddresses')
 for i,e in enumerate(drains):
  c.need(number(e['post']['rx_read_valid'])==int(i<len(expected['RX'])),'publicRXvalid')
  if i<len(expected['RX']):c.need(number(e['post']['rx_read_data'])==expected['RX'][i],'publicRXprefixdata')
 for side in ['pre','post']:
  for tick,fields in expected.get(side+'_targets',{}).items():
   for k,v in fields.items():c.need(number(ticks[int(tick)][side][k])==v,'frozen'+side+'target '+tick+' '+k)
 for k,v in expected.get('terminal_flags',{}).items():c.need(number(terminal['post'][k])==v,'terminalflag '+k)
 for e in edges:
  for side in ['pre','post']:
   for field,width in [('gate_wait_limit',19),('wait_reason',1)]:
    c.need(len(e[side][field])==width and set(e[side][field].lower())<=set('01xz'),'branchfieldwidth '+field)
  if e['pre']['running']=='1' and (e['pre']['stop']=='1' or e['pre']['reject_now']=='1'):
   for field in ['shift','driven','consumed_tx','rx_count','E','loop0','loop1','cmask','cvalue','flag']:
    c.need(e['post'][field]==e['pre'][field],'vetoordinaryandautomatic '+field)
 if expected['case']=='flow-input-rx':
  for tick in [26,30]:c.need(number(ticks[tick]['post']['E'])==tick,'WAITfirstmatchSTAMP')
  c.need(ticks[28]['post']['wait_seen']=='0' and number(ticks[28]['post']['wait_count'])==0,'WAITfalsereset')
  c.need(number(ticks[32]['post']['E'])==30 and ticks[32]['post']['wait_seen']=='0','WAITretireresidencyreset')
  c.need(ticks[193]['post']['rx_pending']=='1' and number(ticks[193]['post']['rx_snapshot'])==255,'oldRXsnapshot')
  c.need(ticks[194]['pre']['fire']=='0' and ticks[194]['post']['rx_pending']=='0' and number(ticks[194]['post']['rx_count'])==1,'automaticRXcommitduringfetch')
  c.need(number(ticks[186]['post']['loop0'])==0,'finite8iterationloop')
  c.need(number(ticks[53]['post']['pc'])==24 and number(ticks[214]['post']['pc'])==60,'bothbranchpaths')
  c.need(number(ticks[60]['post']['pin_value'])==1 and number(ticks[60]['post']['pin_oe'])==1,'realGPIOwrite')
 if expected['case']=='timers':
  for lo,hi in [(42,59),(74,99)]:
   for tick in range(lo,hi+1):c.need(ticks[tick]['pre']['fire']=='0' and ticks[tick]['pre']['held_valid']=='1','exactdueheldstall')
 if expected['case']=='programmed-fault':
  c.need(ticks[7]['pre']['reject_now']=='1' and number(ticks[7]['pre']['reject_reason'])==24,'programmedFAULTEdge')
 c.need(len(edges)==start+expected['terminal_tick']+20,'fixedwholecapture')
 return {'accepted':not c.errors,'checks':c.count,'errors':c.errors,'action_tick_row':actions,'scope':'implementer focused manual-ledger checker, not independent validation','case':expected['case']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('attempt',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 result=check(a.attempt);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));raise SystemExit(0 if result['accepted'] else 1)
