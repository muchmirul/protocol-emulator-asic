"""Offline public stimulus packing only; no hardware execution model."""
import json
from pathlib import Path
FIELDS = {'clear': {'lsb': 0, 'width': 1}, 'stop': {'lsb': 1, 'width': 1}, 'begin_load': {'lsb': 2, 'width': 1}, 'image_we': {'lsb': 3, 'width': 1}, 'image_address': {'lsb': 4, 'width': 8}, 'image_data': {'lsb': 12, 'width': 8}, 'seal': {'lsb': 20, 'width': 1}, 'tx_we': {'lsb': 21, 'width': 1}, 'tx_address': {'lsb': 22, 'width': 4}, 'tx_input': {'lsb': 26, 'width': 8}, 'arm': {'lsb': 34, 'width': 1}, 'arm_tx_count': {'lsb': 35, 'width': 5}, 'arm_rx_capacity': {'lsb': 40, 'width': 5}, 'start': {'lsb': 45, 'width': 1}, 'entry_row': {'lsb': 46, 'width': 4}, 'initial_value': {'lsb': 50, 'width': 8}, 'initial_oe': {'lsb': 58, 'width': 8}, 'drive_allow': {'lsb': 66, 'width': 8}, 'open_drain': {'lsb': 74, 'width': 8}, 'rx_re': {'lsb': 82, 'width': 1}, 'rx_read_address': {'lsb': 83, 'width': 4}, 'peer_value': {'lsb': 87, 'width': 8}, 'peer_oe': {'lsb': 95, 'width': 8}}
ALIASES={'clear_execution':'clear','tx_data':'tx_input'}
def bits(value,width):
 if isinstance(value,str):
  if len(value)!=width or any(c not in '01xz' for c in value.lower()):raise ValueError('four-state width/value')
  return value.lower()
 if type(value)is not int or value<0 or value>=1<<width:raise ValueError('public field value/range')
 return format(value,'0%db'%width)
def materialize(case,image_bytes,output):
 f=case['fixture'];period=f['period_ps']
 if period!=50000 or f['settled_ps']!=1 or f['clear_edges']!=2:raise ValueError('unsupported fixture timing')
 if type(image_bytes)is not int or image_bytes<16 or image_bytes%16 or image_bytes>case['capacity_bytes']:raise ValueError('image extent')
 tx=f['tx_bytes'];events={}
 if len(tx)>16 or f.get('arm_tx_count',len(tx))!=len(tx):raise ValueError('one initialized TX extent required')
 def event(stamp,**updates):
  if type(stamp)is not int or stamp<0:raise ValueError('event time')
  row=events.setdefault(stamp,{})
  for name,value in updates.items():
   name=ALIASES.get(name,name)
   if name not in FIELDS:raise ValueError('non-public stimulus field '+name)
   value=bits(value,FIELDS[name]['width'])
   if name in row and row[name]!=value:raise ValueError('conflicting fixed stimuli at '+str(stamp)+' '+name)
   row[name]=value
 event(0,clear=1,stop=0,begin_load=0,image_we=0,image_address=0,image_data=0,seal=0,tx_we=0,tx_address=0,tx_input=0,arm=0,arm_tx_count=len(tx),arm_rx_capacity=f['arm_rx_capacity'],start=0,entry_row=case['entry_row'],initial_value=f['initial_value'],initial_oe=f['initial_oe'],drive_allow=f['drive_allow'],open_drain=f['open_drain'],rx_re=0,rx_read_address=0,peer_value=f.get('initial_peer_value',0),peer_oe=f.get('initial_peer_oe',0))
 # Public loader positions are global negative-edge timestamps, not DUT triggers.
 event(2*period,clear=0,begin_load=1)
 for index in range(image_bytes):
  event((3+index)*period,begin_load=0,image_we=1,image_address=index)
 cursor=3+image_bytes
 for index,value in enumerate(tx):
  event(cursor*period,image_we=0,tx_we=1,tx_address=index,tx_input=value);cursor+=1
 event(cursor*period,image_we=0,tx_we=0,seal=1);cursor+=1
 event(cursor*period,seal=0,arm=1);cursor+=1
 event(cursor*period,arm=0,start=1);cursor+=1
 event(cursor*period,start=0)
 start_edge=cursor;start_ps=(start_edge-1)*period+period//2
 for group in ('peer_events','public_command_events','host_events'):
  for update in f.get(group,[]):
   update=dict(update)
   if 'before_tick' in update:stamp=start_ps+update.pop('before_tick')*period-period//2
   elif 'after_run_tick' in update:stamp=start_ps+update.pop('after_run_tick')*period+period//2
   elif 'time_offset_ps' in update:stamp=start_ps+update.pop('time_offset_ps')
   elif 'absolute_time_ps' in update:stamp=update.pop('absolute_time_ps')
   else:raise ValueError('public event has no fixed time')
   update.pop('note',None)
   if group=='peer_events':update={ {'value':'peer_value','oe':'peer_oe'}.get(name,name):value for name,value in update.items()}
   event(stamp,**update)
 end_edge=start_edge+f['run_edges']+f['terminal_tail_edges']
 for index,address in enumerate(f['rx_drain_addresses']):event((end_edge+index)*period,rx_re=1,rx_read_address=address)
 end_edge+=len(f['rx_drain_addresses'])
 event(end_edge*period,rx_re=0)
 if max(events)>end_edge*period:raise ValueError('stimulus after capture finish')
 lines=[];ledger=[]
 for stamp,updates in sorted(events.items()):
  mask=['0']*112;values=['0']*112
  for name,value in updates.items():
   pos=FIELDS[name]['lsb'];width=FIELDS[name]['width']
   mask[112-pos-width:112-pos]='1'*width
   values[112-pos-width:112-pos]=value
  lines.append(format(stamp,'064b')+''.join(mask)+''.join(values))
  ledger.append({'absolute_time_ps':stamp,'fields':updates})
 if len(lines)>8192:raise ValueError('stimulus memory bound')
 output.write_text('\n'.join(lines)+'\n')
 return {'schema':'g201-c128-public-stimulus-ledger-v1','fields':FIELDS,'events':ledger,'stimulus_rows':len(lines),'start_global_edge':start_edge,'start_time_ps':start_ps,'physical_edge_count':end_edge,'first_time_ps':25001,'last_time_ps':(end_edge-1)*period+period//2+1,'finish_ps':end_edge*period,'terminal_tail_edges':f['terminal_tail_edges'],'constants_changed':[]}

def main():
 import argparse,hashlib
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--fixture',type=Path,required=True);p.add_argument('--image-bin',type=Path,required=True);p.add_argument('--image-hex',type=Path,required=True);p.add_argument('--stimulus',type=Path,required=True);p.add_argument('--ledger',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args()
 public=json.loads(a.fixture.read_text())
 if set(public)!={'fixture','capacity_bytes','entry_row'}:raise ValueError('public fixture only; no expectations or manual image input')
 actual=a.image_bin.read_bytes()
 if bytes(int(word,16) for word in a.image_hex.read_text().split())!=actual:raise ValueError('actual public producer bin/hex mismatch')
 if any(path.exists() for path in (a.stimulus,a.ledger,a.receipt)):raise ValueError('new materializer outputs required')
 ledger=materialize(public,len(actual),a.stimulus);a.ledger.write_text(json.dumps(ledger,indent=2)+'\n')
 def bind(path):return {'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 receipt={'schema':'g201-c128-public-materializer-receipt-v1','fixture':bind(a.fixture),'actual_producer_bin':bind(a.image_bin),'actual_producer_hex':bind(a.image_hex),'stimulus':bind(a.stimulus),'ledger':bind(a.ledger),'image_bytes':len(actual),'rule':'Only public fixture and actual producer bytes; no expected/manual image data consumed. TB loads actual producer hex via public image_we.'}
 a.receipt.write_text(json.dumps(receipt,indent=2)+'\n');return 0
if __name__=='__main__':raise SystemExit(main())
