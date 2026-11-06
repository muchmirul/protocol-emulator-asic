#!/usr/bin/env python3
"""Frozen independent class-supplement checker; never compiles/runs HDL."""
import argparse, hashlib, json
from pathlib import Path
from artifact_checks import require, read_json, sha, verify_producer, verify_loaded_image
from trace_checks import check_trace
from scenario_checks import check_scenario

MODEL='fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af'
SERIAL='1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4'
OWN=Path('examples/g2-evaluation-harness/b64-class-independent')
PRODUCER=Path('examples/g2-evaluation-harness/b64-class-supplement')

def check(build, expectation_path=None):
    build=Path(build)
    identity,commands=verify_producer(build,MODEL,SERIAL)
    own=build/'sources'/OWN
    producer=build/'sources'/PRODUCER
    expected=read_json(expectation_path or own/'expectations.json')
    require(expected['status']=='FROZEN BEFORE NATIVE', 'expectations not frozen')
    config=read_json(producer/'cases.json')
    schema=read_json(producer/'trace-schema.json')
    for relative,digest in expected['producer_source_sha256'].items():
        require(sha(producer/relative)==digest, 'preregistered producer source: '+relative)
    require(set(expected['cases'])==set(config['scenarios']), 'all planned scenario set')
    cost=read_json(producer/'cost.json')
    require(set(cost['categories'])=={'execution','image','payload','loader_host','pin_policy','conditioning','safety_reset','clock_physical'},'eight cost categories')
    require(cost['mapped_area'] is None and cost['support_logic_area'] is None,'missing physical/support area remains null')
    require(cost['nonarray_declared_bits']==374 and cost['nonarray_optimized_bits']==369 and cost['g1_constants_changed']==[], 'historical cost/unchanged constants')
    results=[]
    for name,want in expected['cases'].items():
        run=build/'runs'/name
        native=[c for c in commands if c['label']=='native-'+name]
        require(len(native)==1 and native[0]['exit_code']==0,'native exit: '+name)
        require(str(run/'trace.jsonl') in [a.partition('=')[2] for a in native[0]['argv'] if a.startswith('+trace=')], 'actual native trace path')
        image,rows,metadata=verify_loaded_image(build,name,config['scenarios'][name])
        records=[json.loads(line) for line in (run/'trace.jsonl').read_text().splitlines()]
        ticks,observations=check_trace(records,image,rows,config['scenarios'][name],want,schema,run/'trace.vcd')
        check_scenario(name,ticks,config['scenarios'][name],want)
        results.append({'scenario':name,'status':'pass',**observations,'image_sha256':hashlib.sha256(image).hexdigest(),'trace_sha256':sha(run/'trace.jsonl'),'vcd_sha256':sha(run/'trace.vcd')})
    return {'status':'pass','scope':'independent checker only; no HDL execution by checker; not G1/human acceptance','model_sha256':MODEL,'serial_sha256':SERIAL,'expectations_sha256':sha(expectation_path or own/'expectations.json'),'cases':results}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('build',type=Path);p.add_argument('--expectations',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    result=check(a.build,a.expectations)
    text=json.dumps(result,indent=2)+'\n'
    if a.output:
        with a.output.open('x') as out:out.write(text)
    print(text,end='')
if __name__=='__main__':main()
