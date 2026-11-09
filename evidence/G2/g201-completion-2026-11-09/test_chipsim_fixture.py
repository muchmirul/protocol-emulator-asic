"""Actual Icarus tests of the complete fixture with valid/invalid image endings."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import os
import subprocess

ROOT=Path(__file__).resolve().parent
FIXTURE=ROOT/'chipsim-fixture-v3'
OUT=ROOT/'chipsim-fixture-eof-tests'
OUT.mkdir()
environment={'PATH':'/home/dev/.local/bin:/usr/bin:/bin','LANG':'C','LC_ALL':'C','IVERILOG_DUMPER':'vcd'}
project=json.loads((FIXTURE/'project.json').read_text())
compile_argv=['/home/dev/.local/bin/iverilog','-g2012','-s','top','-o',str(OUT/'simulation.vvp'),
              *[str(FIXTURE/name) for name in project['sources']]]
with (OUT/'compile.stdout.log').open('x') as stdout,(OUT/'compile.stderr.log').open('x') as stderr:
    compiled=subprocess.run(compile_argv,env=environment,stdout=stdout,stderr=stderr)
assert compiled.returncode==0
original=(FIXTURE/'smoke.hex').read_text()
variants=[('newline',original,0),('no-newline',original.rstrip(),0),
          ('whitespace',original+' \t\r\n',0),('extra-byte',original+'00\n',1),
          ('garbage',original+'zz\n',1),('short-image','\n'.join(original.splitlines()[:-1])+'\n',1)]
records=[]
for name,image,expected in variants:
    case=OUT/name;case.mkdir();(case/'smoke.hex').write_text(image)
    argv=['/home/dev/.local/bin/vvp',str(OUT/'simulation.vvp')]
    started=datetime.now(timezone.utc).isoformat()
    with (case/'stdout.log').open('x') as stdout,(case/'stderr.log').open('x') as stderr:
        result=subprocess.run(argv,cwd=case,env=environment,stdout=stdout,stderr=stderr)
    text=(case/'stdout.log').read_text()
    passed=result.returncode==expected and (('selfchecks PASS' in text) if expected==0 else ('scalar image byte' in text))
    records.append(dict(case=name,argv=argv,started_utc=started,exit_code=result.returncode,
                        expected_exit_code=expected,passed=passed,image_sha256=hashlib.sha256(image.encode()).hexdigest()))
    assert passed,(name,result.returncode,text)
report=dict(created_utc=datetime.now(timezone.utc).isoformat(),scope='Complete native fixture parsing and scalar selfchecks; three valid and three deliberately invalid files',
            source_hashes={name:hashlib.sha256((FIXTURE/name).read_bytes()).hexdigest() for name in project['sources']},
            compile_argv=compile_argv,compile_exit_code=compiled.returncode,cases=records,passed=6)
(OUT/'result.json').write_text(json.dumps(report,indent=2)+'\n')
print('6/6 complete native fixture tests passed; extra/garbage/short images rejected.')
