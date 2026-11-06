"""Synthetic checker sensitivity; never hardware coverage."""
import copy, unittest
from artifact_checks import CheckFailure
from scenario_checks import check_scenario
from trace_checks import equal_fields, assert_endpoint, VETO_HOLD, TAIL_HOLD

def state(**values):
    return {key:format(value,'b') for key,value in values.items()}

class EndpointTests(unittest.TestCase):
    def test_enumerated_old_source(self):
        good=state(shift=166,consumed_tx=1,l0=2)
        assert_endpoint(good,{'shift':166,'tx_count':1,'l0':2},'endpoint')
        for field in good:
            bad=good.copy();bad[field]=format(int(good[field],2)+1,'b')
            with self.assertRaises(CheckFailure):assert_endpoint(bad,{'shift':166,'tx_count':1,'l0':2},'endpoint')
    def test_veto_automatic_fields(self):
        good={key:'0' for key in VETO_HOLD}
        equal_fields(good,good.copy(),VETO_HOLD,'veto')
        for field in VETO_HOLD:
            bad=good.copy();bad[field]='1'
            with self.assertRaisesRegex(CheckFailure,field):equal_fields(good,bad,VETO_HOLD,'veto')
    def test_tail_fields(self):
        good={key:'0' for key in TAIL_HOLD}
        for field in TAIL_HOLD:
            bad=good.copy();bad[field]='1'
            with self.assertRaisesRegex(CheckFailure,field):equal_fields(good,bad,TAIL_HOLD,'tail')
    def raw_case(self,name):
        a=state(running=1,active_valid=1,active_pc=1,shift=166,l0=0,l1=0,reject_reason=19,reject_now=1,fire=0,
                encoded_bad=1,kind=0,action_ready=1,due=0,raw_next_value=2,raw_next_oe=3,driven_next=1,
                drive_allow=1,wm=2,wd=2,we=2,serial_input=1,driven=0,consumed_tx=0,rx_count=0,return_pc=0,return_valid=0)
        b=state(shift=166,driven=0,consumed_tx=0,rx_count=0,l0=0,l1=0,return_pc=0,return_valid=0)
        return {19:{'pre':a,'post':b}}, {'pre_shift':166,'pre_l0':0,'pre_l1':0,'terminal':[19,19,0,1]}
    def test_minimum_reason_and_ordinary_veto(self):
        ticks,want=self.raw_case('raw-act-reserved')
        check_scenario('raw-act-reserved',ticks,{},want)
        bad=copy.deepcopy(ticks);bad[19]['pre']['reject_reason']=format(21,'b')
        with self.assertRaises(CheckFailure):check_scenario('raw-act-reserved',bad,{},want)
        bad=copy.deepcopy(ticks);bad[19]['post']['shift']=format(77,'b')
        with self.assertRaises(CheckFailure):check_scenario('raw-act-reserved',bad,{},want)
        bad=copy.deepcopy(ticks);bad[19]['pre']['raw_next_oe']='1'
        with self.assertRaises(CheckFailure):check_scenario('raw-act-reserved',bad,{},want)
    def test_untaken_bounds_vs_encoding(self):
        ticks,want=self.raw_case('raw-untaken-target')
        ticks[19]['pre'].update(state(kind=3,encoded_bad=0,branch_value=1,next_pc=2,reject_reason=20))
        want['terminal'][1]=20
        check_scenario('raw-untaken-target',ticks,{},want)
        bad=copy.deepcopy(ticks);bad[19]['pre']['encoded_bad']='1'
        with self.assertRaises(CheckFailure):check_scenario('raw-untaken-target',bad,{},want)

if __name__=='__main__':unittest.main()
