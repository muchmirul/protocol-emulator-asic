#!/usr/bin/env python3
"""B-specific independent observation checks. Native HDL, not Python, owns behavior."""
import argparse,hashlib,json
from pathlib import Path

def require(ok,msg):
    if not ok: raise AssertionError(msg)
def bit(s):
    require(s in ('0','1'),f'nonbinary flag {s!r}')
    return int(s)
def hx(s):
    return int(s,16)
def resolved(v,e,pv,pe):
    result=''
    for a,b,c,d in zip(v,e,pv,pe):
        drivers=([a] if b=='1' else [])+([c] if d=='1' else [])
        drivers=[x for x in drivers if x!='z']
        result+=('z' if not drivers else 'x' if 'x' in drivers or len(set(drivers))>1 else drivers[0])
    return result

def check(build,name):
    build=Path(build); run=build/name
    identity=json.loads((build/'source-identity.json').read_text())
    for f in identity['files']+identity.get('native_tool_files',[]):
        require(hashlib.sha256(Path(f['snapshot']).read_bytes()).hexdigest()==f['sha256'],'source identity')
    require(json.loads((run/'native-exit.json').read_text())['exit_code']==0,'native exit')
    costs=json.loads((build/'sources/examples/g2-evaluation-harness/b64-extended/cost.json').read_text())
    require(set(costs['categories'])=={'execution','image','payload','loader_host','pin_policy','conditioning','safety_reset','clock_physical'},'eight cost categories')
    require(costs['whole_system']['mapped_area_um2'] is None,'missing physical cost must remain null')
    config=json.loads((build/'sources/examples/g2-evaluation-harness/b64-extended/cases.json').read_text())
    c=config['cases'][name]; want=config['expected'][name]
    rows=[int(x,16) for x in (build/'images'/f'{name}.rows.hex').read_text().splitlines()]
    image=(build/'images'/f'{name}.bin').read_bytes()
    records=[json.loads(s) for s in (run/'trace.jsonl').read_text().splitlines()]
    numeric={'ticks','pc','look_pc','reject_reason','image_address','response_lane','response_pc','fill_pc','fill_issued','tx_count','rx_count','l0','l1','return_pc','phase_age','wait_age','span_next','next_pc','route_pin','rx_address','reason'}
    for record in records:
        if record['kind']=='edge':
            for state in (record['pre'],record['post']):
                for key in numeric & state.keys():
                    if state[key].isdecimal():state[key]=int(state[key])
    require([x['seq'] for x in records]==list(range(len(records))),'sequence continuity')
    require(all(a['time_ps']<=b['time_ps'] for a,b in zip(records,records[1:])),'timestamp order')
    edges=[r for r in records if r['kind']=='edge']; pins=[r for r in records if r['kind']=='pin']
    ticks={r['host_tick']:r for r in edges if r['host_tick']>=0}
    require(max(ticks)==c['window'],'terminal tail full window')
    if not c['long']:
        require([e['edge'] for e in edges]==list(range(1,len(edges)+1)),'edge continuity')
        require(sorted(ticks)==list(range(c['window']+1)),'all RUN and terminal edges')
        require(all(b['time_ps']-a['time_ps']==50000 for a,b in zip(edges,edges[1:])),'20MHz edge spacing')
        require((run/'trace.vcd').stat().st_size>0,'VCD absent')
        for p in pins:
            require(p['raw']==p['observed'],'observed wire mismatch')
            require(p['time_ps']<=75000 or p['raw'][0:2]=='zx','unused X/Z lost')
        for e in edges:
            for k in ('pre','post'):
                z=e[k]
                if e['time_ps']<75001 or (e['time_ps']==75001 and k=='pre'):continue
                if k=='pre':pe,pv=z['peer_oe'],z['peer_value']
                else:pe,pv=e['pre']['peer_oe'],e['pre']['peer_value']
                expect=resolved(z['value'],z['oe'],pv,pe)
                # Pullups only on P0..P5.
                expect=expect[:2]+expect[2:].replace('z','1')
                require(expect==z['raw'],'resolved-pin truth')
            post=e['post'];matches=[p for p in pins if e['time_ps']-1<=p['time_ps']<=e['time_ps']]
            if e['time_ps']>=75001 and (e['pre']['value'],e['pre']['oe'])!=(post['value'],post['oe']):
                require(any((p['value'],p['oe'],p['raw'])==(post['value'],post['oe'],post['raw']) for p in matches),'missing immediate output callback')
    fires=[[t,e['pre']['pc']] for t,e in ticks.items() if bit(e['pre']['fire'])]
    require(fires==want['fires'],f'expected fire schedule {want["fires"]}, got {fires}')
    terminal=[t for t,e in ticks.items() if e['pre']['running']=='1' and e['post']['running']=='0']
    require(terminal==[want['terminal'][0]],f'terminal tick {terminal}')
    t,reason,done,fault=want['terminal'];z=ticks[t]['post']
    require([z['reason'],bit(z['done']),bit(z['fault'])]==[reason,done,fault],'terminal outcome')
    require(z['oe']=='00000000' and z['value']=='00000000','terminal release')
    require(z['rx_count']==len(want['rx']),'complete prefix count')
    for later,e in ticks.items():
        b=e['post']
        if later>=t:
            require(b['running']=='0' and b['oe']=='00000000' and b['value']=='00000000','terminal tail output quiescence')
            require((b['reason'],b['done'],b['fault'],b['shift'],b['driven'],b['tx_count'],b['rx_count'],b['l0'],b['l1'],b['return_valid'],b['return_pc'])==(z['reason'],z['done'],z['fault'],z['shift'],z['driven'],z['tx_count'],z['rx_count'],z['l0'],z['l1'],z['return_valid'],z['return_pc']),'terminal tail state hold')
        valid=b['running']=='0' and b['rx_address']<b['rx_count']
        require(bit(b['rx_valid'])==int(valid),'public RX read validity bounds')
        if not valid:require(hx(b['rx_data'])==0,'invalid RX read data')
    for i,data in enumerate(want['rx']):
        drain=[e['post'] for e in edges if e['host_tick']>t and e['post']['rx_address']==i and e['post']['rx_valid']=='1']
        require(drain and all(hx(x['rx_data'])==data for x in drain),'RX complete prefix readback')
    for e in edges:
        a,b=e['pre'],e['post'];tick=e['host_tick']
        if a['running']!='1':continue
        if a['active']=='1':require(hx(a['row'])==rows[a['pc']],'active row byte assembly')
        if bit(a['reject']) or bit(a['stop']):
            require(a['fire']=='0','veto fire')
            require((a['shift'],a['driven'],a['rx_count'],a['tx_count'],a['l0'],a['l1'],a['return_valid'],a['return_pc'])==(b['shift'],b['driven'],b['rx_count'],b['tx_count'],b['l0'],b['l1'],b['return_valid'],b['return_pc']),'veto ordinary write')
            continue
        require(b['ticks']==a['ticks']+1,'RUN time progression')
        if a['image_request']=='1' and a['fire']=='1' and a['image_address']//8!=a['next_pc']:
            require(b['response_valid']=='0','stale selected-target response must be canceled')
        elif a['image_request']=='1':
            require(b['response_valid']=='1' and hx(b['response_data'])==image[a['image_address']] and b['response_lane']==a['image_address']%8 and b['response_pc']==a['image_address']//8,'registered image response')
        shift,driven=hx(a['shift']),bit(a['driven']);rx=a['rx_count'];tx=a['tx_count']
        l0,l1,rv,rp=a['l0'],a['l1'],a['return_valid'],a['return_pc']
        if a['fire']=='1':
            row=rows[a['pc']];kind=row>>61
            if kind in (0,1):
                flow=(row>>41)&7
                if flow==2:l0-=1
                if flow==3:l1-=1
                if flow==4:rp=a['pc']+1;rv='1'
                if flow==5:rv='0'
            if kind==4:
                if (row>>25)&1:l0=(row>>20)&31
                if (row>>19)&1:l1=(row>>14)&31
            if kind==0:
                lsb=(row>>8)&1;mode=(row>>6)&3
                if (row>>5)&1:driven=(shift if lsb else shift>>7)&1
                if mode:
                    inp=0 if mode==2 else 1 if mode==3 else bit(a['observed'][7-((row>>9)&7)])
                    shift=((shift>>1)|(inp<<7)) if lsb else ((shift<<1)|inp)&255
            elif kind==1:
                op=(row>>33)&7
                if op==0:shift=(row>>25)&255
                elif op==1:
                    require(a['tx_valid']=='1','old TX validity')
                    shift=0xa6;tx+=1
                elif op==2:rx+=1
                elif op==3:l0=(row>>25)&255
                elif op==4:l1=(row>>25)&255
                elif op==5:l0=c['tx_count']-a['tx_count']
                elif op==6:l1=c['rx_capacity']-a['rx_count']
        require((b['l0'],b['l1'],b['return_valid'],b['return_pc'])==(l0,l1,rv,rp),'old loop/call/return updates')
        require((hx(b['shift']),bit(b['driven']),b['rx_count'],b['tx_count'])==(shift,driven,rx,tx),'old-state/data atomic update')
    if name.startswith('route_'):
        for t,shift,driven in [(40,0x4d,1),(60,0x4d,0)]:
            z=ticks[t]['post'];require(hx(z['shift'])==shift and bit(z['driven'])==driven,'route old endpoint')
            require(ticks[t]['pre']['route']=='1','actual attached route')
        require(ticks[40]['post']['oe'][-1]==('0' if c['od'] else '1'),'route release/drive')
        require(ticks[60]['post']['oe'][-1]=='1' and ticks[60]['post']['raw'][-1]=='0','later endpoint visibly low')
        if True:
            require(any(p['oe'][-1]=='0' and p['peer_oe'][-1]=='1' and p['raw'][-1]=='0' for p in pins),'peer-held low after DUT release')
        require(ticks[61]['post']['oe'][-1]=='1' and ticks[61]['post']['value'][-1]=='0','explicit constant takeover')
        require(ticks[80]['post']['oe'][-1]=='0' and ticks[80]['post']['raw'][-1]=='0','peer-held low on explicit release')
        require(any(p['time_ps']%50000 not in (25000,25001) and p['peer_oe'][-1]=='1' for p in pins),'subclock peer callback')
    if name=='wait_tie':
        a=ticks[15]['pre'];require(a['wait_success']=='1' and a['wait_expired']=='1' and a['span_next']==5,'real stable-success/expiry tie')
    if name.startswith('watchdog_'):
        require(ticks[2000000]['pre']['ticks']==1999999,'real full watchdog count')
        require(len(edges)<400,'bounded landmarks scope')
    result={'scenario':name,'status':'pass','fires':fires,'terminal':want['terminal'],'paired_edges':len(edges),'pin_callbacks':len(pins),'capture_scope':'bounded landmarks plus every-edge native watchdog assertions; no VCD' if c['long'] else 'all edges and immediate four-state pin callbacks + VCD through fixed tail','trace_sha256':hashlib.sha256((run/'trace.jsonl').read_bytes()).hexdigest()}
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('build');p.add_argument('scenario');p.add_argument('--output');a=p.parse_args()
    try:r=check(a.build,a.scenario)
    except (AssertionError,ValueError,KeyError) as exc:
        r={'scenario':a.scenario,'status':'fail','error':str(exc)}
    out=json.dumps(r,indent=2)+'\n'
    if a.output:Path(a.output).write_text(out)
    print(out,end='');return 0 if r['status']=='pass' else 1
if __name__=='__main__':raise SystemExit(main())
