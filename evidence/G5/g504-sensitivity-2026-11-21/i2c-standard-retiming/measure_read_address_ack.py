import sys,runpy,json
from pathlib import Path
ns=runpy.run_path(sys.argv[1]); p=Path(sys.argv[2]); d=ns['decode'](p); s=d['segments'][1]; lo,hi=s['rise_times_ps'][7:9]; prev=None; fall=ack=None
for t,b,u,oe,v,pe,pv in ns['levels'](p):
 if b is None or pe is None: continue
 state=(b&1,pe&2)
 if lo<t<=hi and prev:
  if prev[0] and not state[0]: fall=t
  if not prev[1] and state[1]: ack=t
 prev=state
assert fall<ack<hi and s['sda_low_sources'][8]=='T'
print(json.dumps({'fall_ps':fall,'ack_ps':ack,'rise_ps':hi,'valid_after_fall_ps':ack-fall,'setup_before_rise_ps':hi-ack,'segments':[(x['bytes_hex'],x['ninth'],x['sda_low_sources']) for x in d['segments']], 'events':d['events']},indent=2))
