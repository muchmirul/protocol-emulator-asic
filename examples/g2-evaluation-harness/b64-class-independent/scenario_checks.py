"""Explicit source-derived endpoints for the compact class programs."""
from artifact_checks import require
from trace_checks import number, assert_endpoint, equal_fields, CORE

def check_scenario(name,ticks,config,want):
    for t,e in ticks.items():
        a,b=e['pre'],e['post']
        if a['running']=='1' and a['fire']=='0':
            equal_fields(a,b,CORE,'no accepted operation: core hold')
    if name=='status':
        for endpoint in want['endpoints']:
            edge=ticks[endpoint['tick']]
            assert_endpoint(edge['pre'],endpoint['before'],'enumerated old status source')
            assert_endpoint(edge['post'],endpoint['after'],'enumerated atomic status result')
            require(edge['pre']['encoded_bad']=='0','legal status encoding')
        by_pc={number(e['pre'],'active_pc'):e for e in ticks.values() if e['pre']['fire']=='1'}
        for branch in want['branches']:
            a=by_pc[branch['pc']]['pre']
            require(number(a,'branch_value')==(branch['predicate']^branch['invert']),'independent status/invert predicate')
            require(number(a,'next_pc')==branch['next_pc'],'independent status selected successor')
        # Different payloads prevent a duplicated first TX read from passing.
        for t,payload,count in ((67,166,1),(95,91,2)):
            a,b=ticks[t]['pre'],ticks[t]['post']
            assert_endpoint(a,{'tx_response_valid':1,'tx_response_data':payload,'consumed_tx':count-1},'old TX source exactly once')
            assert_endpoint(b,{'shift':payload,'consumed_tx':count},'TX accepted endpoint')
        for t in (177,214):
            assert_endpoint(ticks[t]['pre'],{'shift':61},'RX literal byte provenance')
        require(number(ticks[47]['pre'],'l1')==16 and number(ticks[47]['post'],'l1')==15,'old opposite-loop decrement DATA5')
        require(number(ticks[195]['pre'],'l0')==16 and number(ticks[195]['post'],'l0')==15,'old opposite-loop decrement DATA6')
    elif name.startswith('origin-'):
        for branch in want['branches']:
            a=ticks[branch['tick']]['pre']
            assert_endpoint(a,{'edge_time':branch['run_time'],'phase_age':branch['phase_age'],
                'branch_value':branch['predicate'],'next_pc':branch['next_pc'],
                'phase_origin':10,'wait_origin':10},'independent time equality/boundary')
            # BRANCH WAIT_AGE reads the stored event origin directly. The
            # combinational wait_age monitor is WAIT-format-dependent on other kinds.
            if branch['pc'] in (5,6):
                require(number(a,'edge_time')-number(a,'wait_origin')==branch['wait_age'],'WAIT-age branch event association')
        assert_endpoint(ticks[10]['post'],{'wait_origin':10,'phase_origin':10},'SET event reset')
        first=want['wait_first_resident_tick']
        require(ticks[first]['pre']['active_valid']=='1' and number(ticks[first]['pre'],'active_pc')==7,'WAIT first resident')
        require(number(ticks[first]['pre'],'wait_age')==66 and number(ticks[first]['pre'],'wait_base')==10,'WAIT fetch charged to event origin')
        for t in range(first,81 if name!='origin-expiry' else 86):
            a=ticks[t]['pre']
            if number(a,'active_pc')==7 and a['active_valid']=='1':
                require(number(a,'wait_base')==10 and number(a,'wait_age')==t-10,'absolute WAIT_ORIGIN not renewed')
        if name=='origin-expiry':
            a=ticks[85]['pre']
            assert_endpoint(a,{'wait_age':75,'wait_predicate':1,'wait_success':1,'wait_expired':1,'reject_reason':17,'fire':0},'real origin success/expiry tie')
        else:
            a=ticks[80]['pre']
            assert_endpoint(a,{'wait_age':70,'wait_predicate':1,'wait_success':1,'wait_expired':0,'fire':1},'origin success before timeout')
            assert_endpoint(ticks[80]['post'],{'phase_origin':80,'wait_origin':10},'WAIT success phase reset only')
            if name=='origin-success':
                assert_endpoint(ticks[85]['pre'],{'kind':5,'action_ready':1,'reject_now':0,'stop':0,'fire':1},'programmed fault TERM premise')
            elif name=='origin-stop':
                assert_endpoint(ticks[85]['pre'],{'kind':5,'action_ready':1,'reject_now':0,'stop':1,'fire':0},'physical STOP wins programmed TERM')
        for edge in ticks.values():
            for point in ('pre','post'):
                assert_endpoint(edge[point],{'shift':0,'driven':0,'consumed_tx':0,'rx_count':0,'l0':0,'l1':0,'return_valid':0,'return_pc':0},'origin control-only core hold')
    else:
        a,b=ticks[19]['pre'],ticks[19]['post']
        assert_endpoint(a,{'active_valid':1,'active_pc':1,'shift':want['pre_shift'],
            'l0':want['pre_l0'],'l1':want['pre_l1'],'reject_reason':want['terminal'][1],
            'reject_now':1,'fire':0},'raw illegal first-resident premise')
        if name=='raw-untaken-target':
            assert_endpoint(a,{'kind':3,'encoded_bad':0,'branch_value':1,'next_pc':2,'action_ready':1},'untaken target bounds independent of selected path')
        else:
            require(a['encoded_bad']=='1','raw encoding/conflict detected')
        if name=='raw-act-reserved':
            assert_endpoint(a,{'kind':0,'action_ready':1,'due':0,'raw_next_value':2,'raw_next_oe':3,'driven_next':1},'legal multi-effect candidate under malformed field')
            require(number(a,'raw_next_oe') & ~number(a,'drive_allow') !=0,'simultaneous pin-policy fault premise')
            require(number(a,'reject_reason')==19<21,'lowest numeric ILLEGAL beats POLICY')
            require(number(a,'wm')==number(a,'wd')==number(a,'we')==2 and number(a,'serial_input')==1,'raw ACT legal GPIO/serial intent')
            assert_endpoint(b,{'shift':166,'driven':0,'consumed_tx':0,'rx_count':0},'serial and memory veto endpoints')
        elif name.startswith('loop-conflict-'):
            op=int(name.rsplit('-',1)[1])
            require(number(a,'data_op')==op and number(a,'flow')==(2 if op in (3,5) else 3),'same destination loop conflict premise')
            assert_endpoint(b,{'l0':3,'l1':4,'shift':0},'conflicting load/decrement both suppressed')
        elif name=='raw-kind':
            require(number(a,'kind')==6,'reserved KIND reached decoder')
        elif name=='raw-data-op7':
            assert_endpoint(a,{'kind':1,'data_op':7},'reserved DATA selector reached decoder')
        elif name=='raw-term-reason':
            assert_endpoint(a,{'kind':5,'action_ready':1},'invalid requested TERM reached decoder')
    return {'explicit_program_endpoint_checks':True,'name':name}
