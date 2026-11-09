import copy
import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('startup',Path(__file__).with_name('check_startup.py'))
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)


def fixture():
    edges=[]
    for i in range(1,7):
        pre=dict(clear=str(int(i<=2)),running='x' if i==1 else str(int(3<i<=5)))
        post=dict(running=str(int(3<=i<5)),done='0',fault='0',reason='00000000',run_ticks='0'*21)
        edges.append(dict(edge_id=i,pre=pre,post=post))
    return edges


class StartupTests(unittest.TestCase):
    def test_positive_and_first_zero(self):
        e=fixture();self.assertEqual(s.check(e,3,5),[])
        e[0]['pre']['running']='0';self.assertEqual(s.check(e,3,5),[])

    def test_first_one_z_and_later_hidden_run(self):
        for position in (0,1,5):
            for bit in ('1','x','z'):
                if position==0 and bit=='x':continue
                e=fixture();e[position]['pre']['running']=bit
                self.assertTrue(s.check(e,3,5),(position,bit))

    def test_every_clear_post_status_unknown_or_nonzero(self):
        for field in ('running','done','fault','reason','run_ticks'):
            for value in ('1','x','z',None):
                for position in (0,1):
                    e=fixture();e[position]['post'][field]=value
                    self.assertTrue(s.check(e,3,5),(field,value,position))

    def test_source_window_and_clear_schedule(self):
        self.assertTrue(s.check(fixture(),4,5))
        self.assertTrue(s.check(fixture(),3,6))
        e=fixture();e[0]['pre']['clear']='0';self.assertTrue(s.check(e,3,5))
        e=fixture();e[-1]['edge_id']=7;self.assertTrue(s.check(e,3,5))


if __name__=='__main__':
    unittest.main(verbosity=2,failfast=True)
