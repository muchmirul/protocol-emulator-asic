"""Producer authorization gate sensitivity only. No entrypoint/native command."""
import copy, importlib.util, json, tempfile, unittest
from pathlib import Path

def read_runner():
    frozen=Path(__file__).with_name('producer-run.py')
    if not frozen.exists():
        frozen=Path(__file__).parents[1]/'b64-class-supplement'/'run.py'
    spec=importlib.util.spec_from_file_location('producer_gate_only',frozen)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

class GateTests(unittest.TestCase):
    def setUp(self):
        self.directory=tempfile.TemporaryDirectory();self.addCleanup(self.directory.cleanup)
        self.root=Path(self.directory.name);self.m=read_runner();self.m.ROOT=self.root
        self.m.OWN=Path('producer');self.m.CORE_FILES={'core.sv':'unused'};self.m.PRODUCER_SUPPORT=[]
        self.m.ALLOWED_SCENARIOS=['case1'];(self.root/'producer').mkdir();(self.root/'independent').mkdir()
        (self.root/'core.sv').write_text('frozen core');(self.root/'independent/check.py').write_text('checker')
        self.m.CORE_FILES={'core.sv':self.m.sha(self.root/'core.sv')}
        (self.root/'producer/cases.json').write_text(json.dumps({'scenarios':{'case1':{}}}))
        self.ready=self.root/'readiness.json';self.auth=self.root/'authorization.json'
        self.data={'status':'READY_FROZEN_CHECKER_ONLY','source_sets':{'producer':self.m.identities(self.m.producer_paths()),'independent':self.m.identities(self.m.tree(self.root/'independent'))},'core_sha256':self.m.CORE_FILES,'cases':['case1']}
        self.ready.write_text(json.dumps(self.data))
        self.go={**self.data,'status':'GO_B_CLASS_SUPPLEMENT','readiness_path':str(self.ready.resolve()),'readiness_sha256':self.m.sha(self.ready),'attempt_name':'B-class-unit-only'}
        self.auth.write_text(json.dumps(self.go))
    def validate(self):return self.m.validate_gate(self.root/'independent',self.ready,self.auth)
    def test_positive_content_bound_only(self):
        self.assertEqual(self.validate()['attempt_name'],'B-class-unit-only')
        self.assertFalse((self.root/'B-class-unit-only').exists())
    def test_root_hold_rejected(self):
        self.go['status']='HOLD_EXPANDED_DUT_EXECUTION';self.auth.write_text(json.dumps(self.go))
        with self.assertRaisesRegex(ValueError,'not GO'):self.validate()
    def test_readiness_bytes_rejected(self):
        self.ready.write_text(self.ready.read_text()+' ')
        with self.assertRaisesRegex(ValueError,'readiness bytes'):self.validate()
    def test_source_mutation_rejected(self):
        (self.root/'independent/check.py').write_text('changed')
        with self.assertRaisesRegex(ValueError,'file set'):self.validate()
    def test_exact_source_set_rejected(self):
        self.go['source_sets']['producer']['extra']='0';self.auth.write_text(json.dumps(self.go))
        with self.assertRaisesRegex(ValueError,'file set'):self.validate()
    def test_core_and_case_and_attempt_rejected(self):
        for key,value,match in [('core_sha256',{},'core identities'),('cases',[],'allowlist'),('attempt_name','../B-class-escape','attempt_name')]:
            bad=copy.deepcopy(self.go);bad[key]=value;self.auth.write_text(json.dumps(bad))
            with self.assertRaisesRegex(ValueError,match):self.validate()

if __name__=='__main__':unittest.main()
