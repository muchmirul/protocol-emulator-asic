#!/usr/bin/env python3
"""Replay diagnostic 256-byte covers, then export and audit a BTOR2 model (no solve)."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FORMAL = HERE.parent
ROOT = HERE.parents[3]
FREEZE = ROOT / 'evidence/G4/g407-freeze-20261118/freeze-manifest.json'
ASSEMBLER = ROOT / 'examples/g2-connected-model/candidate-c/assemble.py'
COVERS = ['cv_valid_o','cv_bounds_o','cv_oe_o','cv_state_o','cv_state2_o',
          'cv_state3_o','cv_stop_o','cv_watch_o']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(out, name, seconds, *command):
    with (out / (name+'.log')).open('w') as log:
        subprocess.run(['/usr/bin/time','-f','wall_s=%e peak_rss_kib=%M','timeout',f'{seconds}s',
                        'prlimit','--as=536870912','--',*map(str,command)],
                       stdout=log,stderr=subprocess.STDOUT,check=True)


def main(out):
    out.mkdir(exist_ok=True)
    assert not any(out.iterdir())
    assert sha(FREEZE)=='ca9f768f07dd85534beb9587417f84092f8996d705b84d77f17b331c2bb89f82'
    assert sha(ASSEMBLER)=='2a4aa29d7991dff221676094aa6576c0438672f1b42213aa481fa21d7ff41c4e'
    entries=json.loads(FREEZE.read_text())['sets']['rtl_and_reviewed_semantics']['files']
    sources=[entry for entry in entries if entry['name'].startswith('g2_')]
    assert len(sources)==5
    order=[entry['name'] for entry in sources]
    taps=FORMAL/'dut_fml'
    core=next(entry for entry in sources if entry['name']=='g2_c128.sv')
    assert all(sha(Path(entry['path']))==entry['sha256'] for entry in sources)
    assert all(sha(taps/entry['name'])==entry['sha256'] for entry in sources if entry!=core)
    assert sha(taps/core['name'])=='5abd976d7df5472e025cd4cc9c069f9f8385d577bba9ec8f197420f4f5ff3b44'
    previous=FORMAL/'properties_fml_covers.sv'
    assert sha(previous)=='d8c7a22958a0ad50712349b32189f43006fcc2c0024931efbfb008a24bad49e3'
    wrapper=HERE/'properties_256.sv'
    assert wrapper.read_text().split('\n',1)[1]==previous.read_text().replace('  g2_c128 dut (','  g2_c128 #(.IMAGE_BYTES(256)) dut (')
    ref=out/'ref_core.sv'
    ref.write_text(Path(core['path']).read_text().replace('module g2_c128 #','module g2_c128_ref #',1))
    run(out,'assemble',8,sys.executable,'-B',ASSEMBLER,HERE/'upper-eight-rows.json',
        '--capacity',256,'--output-prefix',out/'image')
    assert (out/'image.bin').stat().st_size==256
    files=[taps/name for name in order]+[wrapper]
    run(out,'compile',8,'iverilog','-g2012','-gno-assertions','-s','tb','-o',out/'sim.vvp',
        HERE/'tb_cover_256.sv',ref,*files)
    run(out,'native',8,'vvp',out/'sim.vvp','+IMAGE='+str(out/'image.hex'))
    native=(out/'native.log').read_text()
    hit={COVERS[int(k)]:{'scenario':int(s),'completed_edges':int(e),'phase':p,'run_ticks':int(t),'running':int(r),'reason':reason}
         for k,s,e,p,t,r,reason in re.findall(r'^COVER id=(\d+) scenario=(\d+) edge=(\d+) phase=(\w+) ticks=(\d+) run=([01]) reason=([0-9a-f]+)$',native,re.M)}
    assert set(hit)==set(COVERS) and 'PASS cover bitmap=ff' in native
    assert hit['cv_stop_o']['scenario']==2 and hit['cv_stop_o']['phase']=='pre'
    assert hit['cv_state_o']['scenario']==2 and hit['cv_state_o']['phase']=='post'
    assert hit['cv_stop_o']['completed_edges'] + 1 == hit['cv_state_o']['completed_edges']

    script=out/'export.ys'
    model=out/'draft.btor'
    check=out/'hierarchy.json'
    script.write_text('read_verilog -sv -formal '+' '.join(map(str,files))+'\n' +
        'hierarchy -top g2_c128_fml\nproc\n'+f'write_json {check}\n'+
        'flatten\nmemory\nopt\ndffunmap\nclk2fflogic\ncheck -assert\n'+f'write_btor {model}\n')
    run(out,'elaboration',12,'yosys','-Q','-s',script)
    modules=json.loads(check.read_text())['modules']
    bound=modules['g2_c128_fml']['cells']['dut']['type']
    core_module=modules[bound]
    assert int(core_module['parameter_default_values']['IMAGE_BYTES'],2)==256
    parameters={name:{key:int(value,2) for key,value in
                     modules[core_module['cells'][name]['type']]['parameter_default_values'].items()}
                for name in ('fetch_unit','scalar_decode')}
    assert parameters=={'fetch_unit':{'RECORD_BYTES':16,'STORE_BYTES':256},
                        'scalar_decode':{'C_SCALAR':1,'STORE_BYTES':256}}
    rows=[row.split(';')[0].split() for row in model.read_text().splitlines()]
    rows=[r for r in rows if r]
    kinds=Counter(r[1] for r in rows)
    nodes={r[0]:r for r in rows}
    outputs={r[-1]:r for r in rows if r[1]=='output'}
    for name in COVERS:
        assert nodes[nodes[outputs[name][2].lstrip('-')][2]][2:] == ['bitvec','1']
    data={'scope':'256-byte diagnostic core, not full integration, no solver',
          'image_sha256':sha(out/'image.bin'),'model_counts':dict(kinds),
          'export_sha256':sha(model),
          'canonical_btor_sha256':hashlib.sha256(('\n'.join(' '.join(row) for row in rows)+'\n').encode()).hexdigest(),
          'anonymous_input_count':sum(r[1]=='input' and len(r)==3 for r in rows),
          'core_image_bytes':256,'resolved_parameters':parameters,
          'native_testbench_sha256':sha(HERE/'tb_cover_256.sv'),
          'coverage':hit,'frozen_source_hashes':sources,
          'instrumented_sources_sha256':{str(p.relative_to(ROOT)):sha(p) for p in files}}
    (out/'results.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
