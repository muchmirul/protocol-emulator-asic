"""Check raw VCD pin transitions separately from the B17 host-wire reply bytes."""
from binascii import crc_hqx
from pathlib import Path
import re,json
vec=json.loads(Path('input/vector.json').read_text()); exp=bytes.fromhex(vec['arm_tx_bytes_hex']); terminal=vec['reference_terminal']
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
log=Path('native.stdout').read_text(); matches=re.findall(r'^REPLY (\d+) ([0-9a-f]+)$',log,re.M); requests=[bytes.fromhex(l) for l in Path('requests.hex').read_text().splitlines()]; assert len(requests)==len(matches)==24 and 'COMPLETE\n' in log
transcript=[]; stats=None; echo=None
for i,(req,(j,h)) in enumerate(zip(requests,matches)):
    r=bytes.fromhex(h); op=r[0]; assert int(j)==i and op==(req[0]|0x80) and r[2]==0 and (len(r)==5+r[1]); assert crc_hqx(r[:-2],0xffff)==int.from_bytes(r[-2:],'little'),i
    transcript.append({'frame':i,'request_hex':req.hex(),'reply_hex':h,'reply_crc_ok':True}); result=r[3:-2]; value=int.from_bytes(result,'little')
    def field(lo,w): return (value>>lo)&((1<<w)-1)
    if op==0x81:
        assert len(result)==16; stats={'state':field(0,4),'reason':f'{field(12,8):02x}','sticky_reason':field(20,8),'declared_len':field(28,16),'accepted_len':field(44,16),'armed_tx':field(60,5),'consumed_tx':field(65,5),'armed_rx':field(70,5),'initialized_rx':field(75,5),'run_ticks':field(80,21)}
    if op==0xa2: echo=result
assert echo==exp; assert stats=={'state':6,'reason':terminal['reason'],'sticky_reason':0,'declared_len':256,'accepted_len':256,'armed_tx':16,'consumed_tx':terminal['tx'],'armed_rx':16,'initialized_rx':terminal['rx'],'run_ticks':terminal['terminal_ticks']},stats
assert re.search(r'^TERMINAL done=1 fault=0 ticks=5049 tx=16 rx=16 reason=01$',log,re.M)
Path('host-transcript.json').write_text(json.dumps(transcript,indent=2)+'\n'); result={'software_replay':'PASS','source_tag':vec['source_tag'],'tag_commit':vec['tag_commit'],'image_sha256':next(v for k,v in vec['source_artifacts_sha256'].items() if k.endswith('/img.bin')),'cs_windows':len(windows),'rising_edges_per_window':[len(w['sample_edges_ps']) for w in windows],'equal_mosi_miso_bits':len(samples),'mosi_hex':bytes(mosi_bytes).hex(' '),'miso_hex':bytes(miso_bytes).hex(' '),'read_rx_hex':echo.hex(' '),'valid_reply_crcs':len(transcript),'total_replies':len(transcript),'status_b17':stats,'done':1,'fault':0,'core_clock_hz':20000000,'sck_in_byte_hz':1000000,'board_run':False}
Path('result.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result))
