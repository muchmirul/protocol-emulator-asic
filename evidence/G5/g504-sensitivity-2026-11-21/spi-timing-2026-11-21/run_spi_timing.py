#!/usr/bin/env python3
"""Capped B17 SPI interior timing fault, with isolated original/mutant/restore."""
import difflib
import json
from pathlib import Path
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'native-faults-2026-11-21'))
import run_native_faults as support

CORE = 'g2_c128.sv'
BEFORE = "     phase_finish=old_gate_open&&(Now==(old_origin+{6'd0,selected_phase[47:32]}));"
AFTER = """     // Test-only: row 5 of the retained SPI mode-0 image, from 10/10 to 11/9.
     phase_finish=old_gate_open&&(Now==(old_origin+{6'd0,selected_phase[47:32]}
       + ((pc==8'h50 && selected_phase[47:32]==16'd10) ? (phase ? -22'd1 : 22'd1) : 22'd0)));"""
MONITOR = """
 integer spi_tick=0;
 reg run_pre, old_cs, old_sck;
 always @(posedge clk) begin
   run_pre=running;
   old_cs=raw_pins[3];
   old_sck=raw_pins[0];
   #1;
   if(run_pre !== 1'b1 && running === 1'b1) spi_tick=0;
   if(run_pre === 1'b1) begin
     spi_tick=spi_tick+1;
     if(raw_pins[3] !== old_cs)
       $display("SPI_CS %0d %b %b",spi_tick,raw_pins[3],pin_oe[3]);
     if(raw_pins[3] === 1'b0 && raw_pins[0] !== old_sck)
       $display("SPI_SCK %0d %b %b",spi_tick,raw_pins[0],pin_oe[0]);
   end
 end
"""
MOSI = [0,255,165,90,15,240,129,126,60,195,85,170,1,254,45,210]


def main(out):
    out.mkdir(exist_ok=True)
    assert not any(out.iterdir())
    for rel, digest in support.DIGESTS.items():
        assert support.digest(support.ROOT / rel) == digest
    s3 = json.loads(support.G4.read_text())
    s = s3['expect']['segments'][2]
    assert s == {'label':'run_spi0','peer':'spi0','kind':'spi0_16'}
    spec = {'name':'interior_spi_timing', 'items':s3['items'][:2] + s3['items'][57:85],
            'peers':[p for p in s3['peers'] if p['label']=='spi0'],
            'expect':{'expect_runstarts':1,'segments':[s]}}
    sources = json.loads(support.FREEZE.read_text())['sets']['rtl_and_reviewed_semantics']['files']
    expected = {s['name']:s['sha256'] for s in sources}
    def originals():
        return {s['name']:support.digest(Path(s['path'])) for s in sources}
    assert originals() == expected and len(sources)==7
    import gen_tb_g501
    import check_g501
    results = {}
    for kind in ('clean','mutant','restored'):
        d = out / kind
        d.mkdir()
        for s in sources:
            shutil.copyfile(s['path'], d / s['name'])
        if kind=='mutant':
            core = d / CORE
            before = core.read_text()
            after = support.replace_once(before,BEFORE,AFTER)
            core.write_text(after)
            (out/'phase-split.patch').write_text(''.join(difflib.unified_diff(
                before.splitlines(True),after.splitlines(True),CORE,CORE+'.mutant',n=0)))
        compiled = {name:support.digest(d/name) for name in expected}
        assert [n for n in compiled if compiled[n]!=expected[n]] == ([CORE] if kind=='mutant' else [])
        tb = d/'tb.sv'
        gen_tb_g501.build(spec,tb)
        tb.write_text(support.replace_once(support.instrument(tb.read_text()),'\nendmodule\n',MONITOR+'\nendmodule\n'))
        exe = str(d/'test.vvp')
        c = support.capped(['iverilog','-g2012','-s','tb','-o',exe,str(tb),*[str(d/name) for name in expected]])
        (d/'compile.log').write_text(c.stdout)
        if c.returncode:
            raise RuntimeError(c.stdout)
        run = support.capped(['vvp',exe])
        (d/'native.log').write_text(run.stdout)
        if run.returncode:
            raise RuntimeError(run.stdout[-2000:])
        obs = support.observe(spec,run.stdout)
        legacy = check_g501.check(spec,d)
        cap = [(int(i),int(b,16)) for i,b in re.findall(r'^CAP spi0=(\d+) sr=([0-9a-f]{2})$',run.stdout,re.M)]
        assert cap == list(enumerate(MOSI))
        rx, = obs['rx']
        assert rx['len']==16 and rx['status']==0 and rx['data']==list(range(0x80,0x90))
        term, = re.findall(r'^WAITEND run_spi0 .*running=0 done=1 fault=0 ticks=5049 tx=16 rx=16 reason=01$',run.stdout,re.M)
        cs = [(int(t),int(x),int(oe)) for t,x,oe in re.findall(r'^SPI_CS (\d+) (\S) (\S)$',run.stdout,re.M)]
        sck = [(int(t),int(x),int(oe)) for t,x,oe in re.findall(r'^SPI_SCK (\d+) (\S) (\S)$',run.stdout,re.M)]
        assert cs[:2] == [(57,0,1),(293,1,1)]
        assert len(cs)==32 and len(sck)>200
        assert all(oe==1 for _,_,oe in sck)
        clean_ticks = list(range(124,265,10))
        expected_ticks = [t+(kind=='mutant' and i%2==0) for i,t in enumerate(clean_ticks)]
        first = [t for t,_,_ in sck if t<293]
        assert first == expected_ticks, (kind,first,expected_ticks)
        verdict = {'first_cs_sck_matches_10_10':first==clean_ticks}
        assert verdict['first_cs_sck_matches_10_10'] == (kind!='mutant')
        assert legacy['pass'] and not legacy['errors'], legacy
        results[kind] = {'source_sha256':compiled,'bench_sha256':support.digest(tb),'legacy':legacy,'raw':obs,
                         'cs':cs,'sck':sck,'mosi':cap,'terminal':term,'timing_assertions':verdict}
        print(kind, 'first CS SCK:',first,'named timing verdict:',verdict,'legacy',legacy['pass'],flush=True)
    clean, mutant, restored = (results[v] for v in ('clean','mutant','restored'))
    assert clean==restored
    assert all(clean[k]==mutant[k] for k in ('cs','mosi','terminal','bench_sha256'))
    assert len(clean['sck'])==len(mutant['sck'])
    assert all((x,oe)==(mx,moe) and mt==t+x for (t,x,oe),(mt,mx,moe) in zip(clean['sck'],mutant['sck']))
    assert originals()==expected
    (out/'observations.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
