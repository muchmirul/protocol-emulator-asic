#!/usr/bin/env python3
"""Run B17 loadable image with ideal open-drain peer. No changes to synthesizable RTL."""
import sys,json,runpy,hashlib,subprocess,resource,argparse
from pathlib import Path

def test(out, spec, fit, corner, case, delay):
    out.mkdir(parents=True,exist_ok=False)
    repo=fit.parents[3]
    sys.path.insert(0,str(fit))
    env=runpy.run_path(str(fit/'run.py'))
    run=env['run']
    host=env['G4']/'g404-switching-2026-11-17/rtl/g303_nibble_host.sv'
    sources=[host,*sorted((env['G403']/'rtl/dut').glob('*.sv'))]
    frozen=json.loads((env['G4']/'g407-freeze-20261118/freeze-manifest.json').read_text())['sets']['rtl_and_reviewed_semantics']['files']
    byname={f['name']:f['sha256'] for f in frozen}
    assert len(sources)==6 and all(byname[p.name]==hashlib.sha256(p.read_bytes()).hexdigest() for p in sources)
    sources=sorted((repo/'evidence/G5/glasgow-c3-planning/spi-loopback/sim/rtl').glob('*'))
    assert len(sources)==7 and {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}==byname
    asm=repo/'evidence/G3/g303-2026-11-12/tools/assembler.py'
    run([sys.executable,'-B',asm,'assemble',spec,'--capacity','256','--output-prefix',out/'image'],repo,out/'assemble.log')
    run([sys.executable,'-B',asm,'validate',out/'image.img','--capacity','256'],repo,out/'validate.log')
    data=(out/'image.bin').read_bytes()
    tb=env['make_tb'](repo,data,bytes.fromhex('a4 3c'),2,0 if case.startswith('nack-') else 2,50000)
    old="  reg [7:0] observed_pins_g=0;\n  always @(posedge clk) observed_pins_g <= raw_pins;\n  addressed_peer target(.scl(raw_pins[0]), .sda(raw_pins[1]), .pull_sda_low(peer_pull));\n  g303_nibble_host #(.IMAGE_BYTES(256)) dut(\n    .clk(clk), .rst_n(rst_n), .ena(1'b1),\n    .ui_in({2'b00,rready,hvalid,hnib}), .uo_out(uo),\n    .pin_value(pin_value), .pin_oe(pin_oe), .observed_pins(observed_pins_g),\n    .running(running), .done(done), .fault(fault), .reason(reason),\n    .consumed_tx(consumed_tx), .rx_count(rx_count), .run_ticks(run_ticks));\n\n"
    assert tb.count(old)==1
    tb=tb.replace(old,"  addressed_peer target(.scl(raw_pins[0]), .sda(raw_pins[1]), .pull_sda_low(peer_pull));\n  tt_um_g3_c128_256 top(.clk(clk), .rst_n(rst_n), .ena(1'b1),\n    .ui_in({2'b00,rready,hvalid,hnib}), .uo_out(uo),\n    .uio_in(raw_pins), .uio_out(pin_value), .uio_oe(pin_oe));\n  // Diagnostic reads only. No internal writes or alternate state stimulus.\n  assign {running,done,fault,reason,consumed_tx,rx_count,run_ticks} =\n    {top.dut.running,top.dut.done,top.dut.fault,top.dut.reason,\n     top.dut.consumed_tx,top.dut.rx_count,top.dut.run_ticks};\n\n")
    # Use two unequal integer-ps halves at the corners: full period 49995 or 50005 ps.
    period={-100:50005,0:50000,100:49995}[corner]
    lo=period//2; hi=period-lo
    old='always #25 clk=~clk;'
    assert tb.count(old)==1
    (out/'tb.sv').write_text(tb.replace(old,f'always begin #({lo}ps) clk=1; #({hi}ps) clk=0; end'))
    peer=env['peer_for'](case)
    old='PEER_ACK:  pull_sda_low = 1;'
    assert peer.count(old)==1 and delay>=0
    if delay:
        peer=peer.replace(old,f'PEER_ACK:  if (read_direction) pull_sda_low <= #{delay} 1; else pull_sda_low = 1;')
    (out/'addressed_peer.sv').write_text(peer)
    run(['iverilog','-g2012','-s','tb','-o','sim','tb.sv','addressed_peer.sv',*sources],out,out/'compile.log')
    run(['vvp','sim'],out,out/'run.log'); (out/'sim').unlink()
    from wire_oracle import check_wire,check_host,CASES
    # Only the testbench clock period changes in converting RUN time to core ticks.
    check_wire.__globals__['CLOCK_PS']=period
    decoder=runpy.run_path(str(fit.parent/'i2c-bus-transcript/decode.py'))
    groups,tx,rx=CASES[case]
    ticks=check_wire(decoder,out/'trace.vcd',groups); check_host(out/'run.log',tx,rx,ticks)
    print(f'{case} clk={period}ps functional PASS ticks={ticks}')

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('out',type=Path);ap.add_argument('spec',type=Path);ap.add_argument('--fit',type=Path,default=Path(__file__).resolve().parent.parent/'i2c-program-fit'); ap.add_argument('--ppm',choices=[-100,0,100],type=int,default=0);ap.add_argument('--case',default='nominal'); ap.add_argument('--extra-ps',type=int,default=0); a=ap.parse_args();test(a.out.resolve(),a.spec.resolve(),a.fit.resolve(),a.ppm,a.case,a.extra_ps)
