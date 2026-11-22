"""Check raw VCD pin transitions separately from the B17 host-wire reply bytes."""
from binascii import crc_hqx
from pathlib import Path
import re,json
vec=json.loads(Path('../frozen/input/vector.json').read_text()); exp=bytes.fromhex(vec['arm_tx_bytes_hex']); terminal=vec['reference_terminal']
scope={}; blocks={}; t=None
for l in Path('pins.vcd').read_text().splitlines():
    if l.startswith('$var '):
        _,_,_,sym,name,*_=l.split(); scope[sym]=name
    elif l.startswith('#'): t=int(l[1:]); blocks[t]={}
    elif t is not None and l[:1] in {'0','1','x','z','b'}:
        if l.startswith('b'): val,sym=l[1:].split()
        else: val,sym=l[0],l[1:]
        blocks[t][scope[sym]]=val
pins={}; win=None; windows=[]; edge_times=[]; mosi_bytes=[]; miso_bytes=[]; samples=[]
for t,change in blocks.items():
    prev=pins.copy(); pins.update(change)
    if pins.get('rst_n')!='1': continue
    assert pins['mosi']==pins['miso'] and not (int(pins['oe'],2)&4),(t,pins)
    if prev['cs_n']=='1' and pins['cs_n']=='0':
        assert win is None; win={'index':len(windows),'cs_fall_ps':t,'sck_at_assertion':int(pins['sck']),'sample_edges_ps':[],'mosi':'','miso':''}
    if pins['cs_n']=='0':
        assert win is not None and int(pins['oe'],2)==0x0b,(t,pins)
        if prev['sck']=='0' and pins['sck']=='1':
            win['sample_edges_ps'].append(t)
            for n in ('mosi','miso'):
                assert prev[n]==pins[n] and pins[n] in '01'; win[n]+=pins[n]
            samples.append(f"{len(windows)},{len(win['sample_edges_ps'])-1},{t},{pins['mosi']},{pins['miso']}")
    if prev['cs_n']=='0' and pins['cs_n']=='1':
        assert win is not None
        edges=win['sample_edges_ps']; assert len(edges)==8 and all(b-a==1000000 for a,b in zip(edges,edges[1:])),win
        assert win['mosi']==win['miso']; mosi_bytes.append(int(win['mosi'],2)); miso_bytes.append(int(win['miso'],2)); win['cs_rise_ps']=t; windows.append(win); win=None
assert win is None and len(windows)==16 and bytes(mosi_bytes)==bytes(miso_bytes)==exp
Path('windows.json').write_text(json.dumps(windows,indent=2)+'\n'); Path('rising-edges.csv').write_text('window,bit_msb_first,time_ps,mosi,miso\n'+'\n'.join(samples)+'\n')
def wire_bytes(ns):
    assert len(ns)%2==0
    return bytes(a|(b<<4) for a,b in zip(ns[::2],ns[1::2]))
txns=[];rxns=[]; signals={}
for t,change in blocks.items():
    before=signals.copy();signals.update(change)
    if before.get('clk')=='0' and signals['clk']=='1' and before.get('rst_n')=='1':
        ui=int(before['ui'],2);uo=int(before['uo'],2)
        if (ui&16) and (uo&16): txns.append(ui&15)
        if (ui&32) and (uo&32): rxns.append(uo&15)
req=[bytes.fromhex(s) for s in Path('requests.hex').read_text().splitlines()];rep=[bytes.fromhex(h) for h in re.findall(r'^REPLY \d+ ([0-9a-f]+)$',Path('native.stdout').read_text(),re.M)]
assert wire_bytes(txns)==b''.join(req) and wire_bytes(rxns)==b''.join(rep)
Path('host-wire.json').write_text(json.dumps([{'frame':i,'request_hex':s.hex(),'reply_hex':r.hex()} for i,(s,r) in enumerate(zip(req,rep))],indent=2)+'\n')
