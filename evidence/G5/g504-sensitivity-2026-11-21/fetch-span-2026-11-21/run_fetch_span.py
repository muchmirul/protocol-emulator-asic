#!/usr/bin/env python3
"""Capped unit replay of the 256-byte B17 record fetch extent guard."""
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FREEZE = HERE.parents[3] / 'evidence/G4/g407-freeze-20261118/freeze-manifest.json'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(out, name, *cmd):
    with (out / name).open('w') as f:
        subprocess.run(['timeout','8s','prlimit','--as=536870912','--',*map(str,cmd)],
                       check=True,stdout=f,stderr=subprocess.STDOUT)


def observe(text, mutant):
    assert text.count('END all three observations complete') == 1
    cases = {}
    for extent,base in [(240,224),(240,240),(256,240)]:
        rows = {}
        for token in ('PRE','ACCEPT','READ','ASSEMBLE','HELD','CONSUME'):
            prefix=f'{token} {extent} {base} '
            rows[token]=[l.removeprefix(prefix) for l in text.splitlines() if l.startswith(prefix)]
        legal=base+16<=extent
        goes=legal or mutant
        assert rows['PRE']==[f'{int(goes)} {int(not goes)}']==rows['ACCEPT']
        assert rows['READ']==([f'{j+1} {base+j}' for j in range(16)] if goes else [])
        assert rows['ASSEMBLE']==([f'{j+2} {j}' for j in range(16)] if goes else [])
        assert rows['CONSUME']==(['18'] if goes else [])
        assert len(rows['HELD'])==int(goes)
        if legal:
            assert int(rows['HELD'][0],16)==int.from_bytes(bytes((37*j+11)%256 for j in range(base,base+16)),'little')
        rows['reads_outside_loaded_extent']=sum(int(s.split()[1])>=extent for s in rows['READ'])
        assert rows['reads_outside_loaded_extent']==(16 if mutant and not legal else 0)
        cases[f'{extent}/{base}']=rows
    return cases


def main(out):
    out.mkdir(exist_ok=True)
    assert not any(out.iterdir())
    assert sha(FREEZE)=='ca9f768f07dd85534beb9587417f84092f8996d705b84d77f17b331c2bb89f82'
    entry,=[e for e in json.loads(FREEZE.read_text())['sets']['rtl_and_reviewed_semantics']['files'] if e['name']=='g2_record_fetch.sv']
    original=Path(entry['path']); assert sha(original)==entry['sha256']
    clean=original.read_text()
    anchor="    wire fetch_entry_valid = (fetch_address[LANE_WIDTH-1:0] == '0)\n                            && (fetch_end <= loaded_count);"
    assert clean.count(anchor)==1
    mutant=clean.replace(anchor,anchor.splitlines()[0]+';')
    (out/'span.patch').write_text(''.join(difflib.unified_diff(clean.splitlines(True),mutant.splitlines(True),entry['name'],entry['name']+'.mutant',n=0)))
    cases={}
    for label,source in [('clean',clean),('mutant',mutant),('restored',original.read_text())]:
        d=out/label; d.mkdir()
        rtl=d/entry['name']; rtl.write_text(source)
        assert (sha(rtl)==entry['sha256'])==(label!='mutant')
        exe=d/'test.vvp'
        run(d,'compile.log','iverilog','-g2012','-s','tb_fetch_span','-o',exe,HERE/'tb_fetch_span.sv',rtl)
        run(d,'native.log','vvp',exe)
        obs=observe((d/'native.log').read_text(),label=='mutant')
        cases[label]={'source_sha256':sha(rtl),'cases':obs}
        print(label, 'out-of-loaded-extent reads:', obs['240/240']['reads_outside_loaded_extent'],flush=True)
    assert cases['clean']==cases['restored'] and sha(original)==entry['sha256']
    for key in ('240/224','256/240'):
        assert cases['clean']['cases'][key]==cases['mutant']['cases'][key]
    (out/'observations.json').write_text(json.dumps({'bench_sha256':sha(HERE/'tb_fetch_span.sv'),'variants':cases},indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
