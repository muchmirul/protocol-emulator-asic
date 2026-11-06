"""Preregistered B missing-class assertions. No DUT or cycle simulation."""
from collections import defaultdict
from pathlib import Path
import json
from artifact_checks import require, integer, resolve_bus, parse_vcd

CORE = ('shift','driven','consumed_tx','rx_count','l0','l1','return_pc','return_valid')
VETO_HOLD = CORE + ('run_ticks','phase_origin','wait_origin','wait_started','condition_run','stable_span',
    'route_enable','route_od','route_pin','active_pc','active_row','look_pc','look_row','fill_pc','fill_issued',
    'wanted_pc','tx_requested','tx_response_data','image_response_lane','image_response_pc','image_response_data',
    'loading','image_count','tx_loaded','tx_limit','rx_limit','allow_q','od_q')
CANCEL = ('active_valid','look_valid','fill_busy','image_response_valid','tx_pending','tx_response_valid','armed','sealed','e_q','v_q')
TAIL_HOLD = CORE + ('run_ticks','phase_origin','wait_origin','wait_started','condition_run','stable_span',
    'route_enable','route_od','route_pin','v_q','e_q','active_valid','active_pc','active_row','look_valid','look_pc',
    'look_row','fill_busy','fill_pc','fill_issued','wanted_pc','tx_requested','tx_pending','tx_response_valid',
    'tx_response_data','image_response_valid','image_response_lane','image_response_pc','image_response_data',
    'loading','sealed','armed','image_count','tx_loaded','tx_limit','rx_limit','allow_q','od_q')
KEYS = {'tx_count':'consumed_tx'}

def number(state,key):
    return integer(state[key],2)

def equal_fields(a,b,fields,label):
    for field in fields:
        require(field in a and field in b, label+': missing '+field)
        require(a[field]==b[field], label+': '+field)

def assert_endpoint(state, expected, label):
    for key,value in expected.items():
        actual=number(state,KEYS.get(key,key))
        require(actual==value, f'{label}: {key} expected{value} got{actual}')

def check_vcd(path, edges, pins, schema):
    defs,events=parse_vcd(path)
    fields={k:defs['tb.'+v['sv_read_only_expression']] for k,v in schema['state_fields'].items()}
    wanted=sorted((e['time_ps'],e) for e in edges)
    state={};index=0
    for time,e in wanted:
        while index<len(events) and events[index][0]<=time:
            _,code,value=events[index];state[code]=value;index+=1
        for field,code in fields.items():
            require(state.get(code)==e['post'][field], 'VCD/post join: '+field)
    # Every recorded callback contributes to the raw record. Check its final
    # timestamp state, not an invented internal delta-cycle source ordering.
    grouped=defaultdict(list)
    for p in pins:grouped[p['time_ps']].append(p)
    state={};index=0
    pinfields=('pin_value','pin_oe','peer_value','peer_oe','raw','observed')
    for time,group in sorted(grouped.items()):
        while index<len(events) and events[index][0]<=time:
            _,code,value=events[index];state[code]=value;index+=1
        for field in pinfields:
            require(state.get(fields[field])==group[-1][field], 'VCD/final callback join: '+field)
    # Conversely, every VCD pin-related timestamp must have its immediate
    # callback; time0 is explicitly included. VCD need not preserve all deltas.
    pin_codes={fields[f] for f in pinfields}
    require({t for t,c,v in events if c in pin_codes}<=set(grouped), 'missing VCD pin callback timestamp')
    return len(fields)

def check_trace(records, image, rows, config, want, schema, vcd_path=None):
    require(records and records[0]['kind']=='pin' and records[0]['time_ps']==0,'from-time0 pin capture')
    require([r['seq'] for r in records]==list(range(len(records))), 'trace sequence continuity')
    require(all(a['time_ps']<=b['time_ps'] for a,b in zip(records,records[1:])), 'trace timestamp order')
    edges=[r for r in records if r['kind']=='edge'];pins=[r for r in records if r['kind']=='pin']
    require(edges and pins, 'edge/pin records absent')
    require([r['edge'] for r in edges]==list(range(1,len(edges)+1)), 'physical edge continuity')
    require(edges[0]['time_ps']==25001, 'first nominal edge')
    require(all(b['time_ps']-a['time_ps']==50000 for a,b in zip(edges,edges[1:])), '20MHz edge spacing')
    for edge in edges:
        for point in ('pre','post'):
            state=edge[point]
            require(set(state)==set(schema['state_fields']), 'trace schema fields')
            for field,desc in schema['state_fields'].items():
                require(isinstance(state[field],str) and len(state[field])==desc['width'] and set(state[field])<=set('01xz'), 'fourstate width: '+field)
    tickedges={e['host_tick']:e for e in edges if e['host_tick']>=0}
    window=config['window_ticks']
    require(sorted(tickedges)==list(range(window+1)), 'full fixed terminal tail window')
    start=tickedges[0]
    start_ps=start['time_ps']-1
    assert_endpoint(start['post'],{'row_count':len(rows),'image_count':len(image),'tx_loaded':len(config['tx_bytes']),'tx_limit':config['arm_tx_count'],'rx_limit':config['arm_rx_capacity']},'public loaded extents')
    require(start['pre']['start']=='1' and number(start['post'],'run_ticks')==0 and start['post']['running']=='1', 'public START epoch')
    clears=[e for e in edges if e['pre']['clear']=='1']
    require(len(clears)==1, 'one synchronous fixture clear')
    clear_ps=clears[0]['time_ps']
    preload=[(number(e['pre'],'image_address'),number(e['pre'],'image_data')) for e in edges if e['pre']['image_we']=='1']
    require(preload==list(enumerate(image)), 'public image preload exact bytes')
    txpre=[(number(e['pre'],'tx_address'),number(e['pre'],'tx_data')) for e in edges if e['pre']['tx_we']=='1']
    require(txpre==list(enumerate(config['tx_bytes'])), 'public TX preload exact bytes')
    arms=[e['pre'] for e in edges if e['pre']['arm']=='1']
    require(len(arms)==1 and number(arms[0],'arm_tx_count')==config['arm_tx_count'] and number(arms[0],'arm_rx_capacity')==config['arm_rx_capacity'], 'public finite arm extents')
    for field in ('entry_row','initial_value','initial_oe','drive_allow','open_drain'):
        require(number(start['pre'],field)==config[field], 'public START config: '+field)
    require(sum(e['pre']['begin_load']=='1' for e in edges)==1 and sum(e['pre']['seal']=='1' for e in edges)==1,'public begin/seal epoch')
    for edge in edges:
        for point in ('pre','post'):
            if edge['time_ps']<clear_ps or edge['time_ps']==clear_ps and point=='pre':continue
            state=edge[point]
            require(state['raw']==state['observed'], 'raw/observed identity')
            require(state['raw']==resolve_bus(state['pin_value'],state['pin_oe'],state['peer_value'],state['peer_oe']), 'resolved public wire truth')
            require(state['raw'][:2]=='zx','unused X/Z preserved')
    for time in sorted({p['time_ps'] for p in pins}):
        last=next(p for p in reversed(pins) if p['time_ps']==time)
        if time<clear_ps-1:continue
        require(last['raw']==resolve_bus(last['pin_value'],last['pin_oe'],last['peer_value'],last['peer_oe']), 'settled callback wire truth')
        require(last['observed']==last['raw'] and last['raw'][:2]=='zx','callback observed X/Z')
    for edge in edges:
        if edge['time_ps']<clear_ps:continue
        pre,post=edge['pre'],edge['post']
        if (pre['pin_value'],pre['pin_oe'])!=(post['pin_value'],post['pin_oe']):
            require(any(p['time_ps']==edge['time_ps']-1 and (p['pin_value'],p['pin_oe'],p['raw'])==(post['pin_value'],post['pin_oe'],post['raw']) for p in pins), 'missing immediate output callback')
    # Public peer events are fixed relative START, independent of DUT PC/fire.
    peer_value=config['peer_initial_value'];peer_oe=f"{config['peer_initial_oe']:08b}"
    peer_events=sorted(config.get('peer_events',[]),key=lambda x:x['after_start_ns'])
    for edge in edges:
        if edge['host_tick']<0:continue
        value=list(peer_value)
        for event in peer_events:
            if event['after_start_ns']*1000<edge['time_ps']-1-start_ps:
                value[7-event['peer_value_bit']]=event['value']
        require(edge['pre']['peer_value']==''.join(value) and edge['pre']['peer_oe']==peer_oe,'public peer fixed-time schedule')
        stop=0
        for event in sorted(config.get('stop_events',[]),key=lambda x:x['after_start_ns']):
            if event['after_start_ns']*1000<edge['time_ps']-1-start_ps:stop=event['value']
        require(number(edge['pre'],'stop')==stop,'public STOP fixed-time schedule')
    fires=[[t,number(e['pre'],'active_pc')] for t,e in tickedges.items() if e['pre']['fire']=='1']
    require(fires==want['fires'], 'preregistered fire schedule')
    terminals=[t for t,e in tickedges.items() if e['pre']['running']=='1' and e['post']['running']=='0']
    terminal,reason,done,fault=want['terminal']
    require(terminals==[terminal], 'first terminal tick')
    terminal_state=tickedges[terminal]['post']
    assert_endpoint(terminal_state,{'reason':reason,'done':done,'fault':fault,'run_ticks':want['run_ticks_terminal'],'rx_count':len(want['rx'])},'terminal outcome')
    for t,e in tickedges.items():
        a,b=e['pre'],e['post']
        if a['running']=='1':
            require(number(a,'edge_time')==number(a,'run_ticks')+1, 'B elapsed premise')
            if a['active_valid']=='1':
                require(number(a,'active_pc')<len(rows) and number(a,'active_row')==rows[number(a,'active_pc')], 'resident loaded row binding')
            if a['stop']=='1' or a['reject_now']=='1':
                require(a['fire']=='0' and a['image_request']=='0','global veto fire/request')
                require(all(a[k]=='0' for k in ('serial_load','serial_shift','serial_drive')), 'global veto serial gates')
                equal_fields(a,b,VETO_HOLD,'global veto ordinary/automatic hold')
                for field in CANCEL:require(number(b,field)==0,'global veto cancellation: '+field)
            else:
                require(number(b,'run_ticks')==number(a,'run_ticks')+1,'RUN tick advancement')
                if a['image_request']=='1':
                    address=number(a,'image_read_address')
                    canceled=a['fire']=='1' and address//8!=number(a,'next_pc')
                    if canceled:require(b['image_response_valid']=='0','stale branch response cancellation')
                    else:
                        assert_endpoint(b,{'image_response_valid':1,'image_response_lane':address%8,'image_response_pc':address//8,'image_response_data':image[address]},'registered byte response')
        if t>=terminal:
            require(b['running']=='0' and number(b,'pin_value')==number(b,'pin_oe')==0,'terminal release/quiescence')
            equal_fields(terminal_state,b,TAIL_HOLD,'terminal stored-state tail')
            assert_endpoint(b,{'reason':reason,'done':done,'fault':fault},'terminal status hold')
        address=number(b,'rx_read_address');count=number(b,'rx_count')
        valid=b['running']=='0' and address<count
        require(number(b,'rx_read_valid')==int(valid), 'public RX validity extent')
        if not valid:require(number(b,'rx_read_data')==0,'invalid RX zero')
    for address in range(16):
        tick=config['drain_start_tick']+address*config['drain_address_ticks']+1
        b=tickedges[tick]['post']
        require(number(b,'rx_read_address')==address,'fixed public drain sweep address')
        require(number(b,'rx_read_valid')==int(address<len(want['rx'])),'public drain extent')
        require(number(b,'rx_read_data')==(want['rx'][address] if address<len(want['rx']) else 0),'public RX exact complete prefix')
    if vcd_path is not None:
        check_vcd(vcd_path,edges,pins,schema)
    return tickedges, {'paired_edges':len(edges),'pin_callbacks':len(pins),'full_short_window':True,'terminal_tick':terminal}
