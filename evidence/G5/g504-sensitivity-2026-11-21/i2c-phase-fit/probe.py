#!/usr/bin/env python3
"""Read-only check of RX execution on one exact-3-us direct-input capture."""
import sys, resource, subprocess, json, hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
# resolve relative to evidence/G5, not the current working directory
rtl=here.parents[1]/'glasgow-c3-planning/spi-loopback/sim/rtl'
src,out=map(Path,sys.argv[1:]); out.mkdir(parents=True,exist_ok=False)
mon="""  always @(posedge clk) if (top.dut.core.data_fire && top.dut.core.serial_shift && top.dut.core.collect) begin
    $display("CAPTURE ps=%0t nbit=%0d src=%0d raw=%0b scl=%0b serial=%0b flag=%0b",$time,top.dut.core.nbit,top.dut.core.held_record[110:107],raw_pins[1],raw_pins[0],top.dut.core.serial_bit,top.dut.core.F);
  end
"""
tb=(src/'tb.sv').read_text(); assert tb.count('endmodule')==1 and 'tt_um_g3_c128_256 top(' in tb
(out/'tb.sv').write_text(tb.replace('endmodule',mon+'endmodule'))
def cap():resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))
for name,args in [('compile',['iverilog','-g2012','-s','tb','-o','sim','tb.sv',src.resolve()/'addressed_peer.sv',*sorted(rtl.glob('*'))]),('run',['vvp','sim'])]:
    with (out/(name+'.log')).open('w') as f:subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,cwd=out,preexec_fn=cap,timeout=20,check=True)
(out/'sim').unlink(); reads=(out/'run.log').read_text().splitlines(); samples=[l for l in reads if l.startswith('CAPTURE ')]; assert len(samples)==16
assert [l for l in reads if l.startswith(('FRAME','STATUS','READ_RX','DIAG_COMPLETE'))]==[l for l in (src/'run.log').read_text().splitlines() if l.startswith(('FRAME','STATUS','READ_RX','DIAG_COMPLETE'))]
print('\n'.join(samples))
