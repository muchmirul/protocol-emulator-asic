#!/usr/bin/env python3
"""G3.05 end-to-end scenario TB generator.

Extends the proven G3.03 nibble-host TB pattern
(evidence/G3/g303-2026-11-12/common/gen_tb_nibble_clean.py) with:
  * controllable ena port (S9), rst_n pulses (S7), physical STOP (S10),
    single-nibble sends (S10), wait blocks (terminal/running/ticks/link-block),
    pin probes (OE/value/raw + uo status bits), RUNSTART markers,
    per-frame response-budget measurement (16/256/512 cycles from the last
    request-nibble accept to first R_VALID).
The TB only observes and prints; all pass/fail judgment is in check_e2e.py.

Scenario spec JSON (see build_scenarios.py):
  {"name": str, "items": [ {type: frame|raw|nibble|wait_terminal|wait_running|
    wait_ticks|wait_link_blocked|reset_assert|reset_release|ena|stop_pulse|
    pin_probe}, ...], "expect": {...} (checker side)}

Emitted log lines (parsed by check_e2e.py):
  FRAME <i> status=<2h> len=<2h> result=<46h> crcok=<b>
  BUDGET <i> cyc=<d> lim=<d> ok=<b>
  TERMINAL done=<b> fault=<b> reason=<2h> ticks=<d> tx=<d> rx=<d>
  PIN <label> oe=<2h> val=<2h> raw=<8b> run=<b> alert=<b> hrdy=<b> rval=<b>
  RUNSTART tick=<d>
  WAITEND <label> wt=<d> running=<b> done=<b> fault=<b> ticks=<d>
  LINKBLOCK wt=<d> hrdy=<b> rval=<b> alert=<b>
"""
import json, sys
from pathlib import Path


def crc16(data, init=0xFFFF):
    c = init
    for byte in data:
        for b in range(7, -1, -1):
            c = ((c << 1) ^ 0x1021) if ((c >> 15 & 1) ^ ((byte >> b) & 1)) else (c << 1)
            c &= 0xFFFF
    return c


def frame_bytes(op, payload):
    raw = bytes([op & 0xFF, len(payload) & 0xFF]) + bytes(payload)
    c = crc16(raw)
    return raw + bytes([c & 0xFF, c >> 8])


def frame_block(fi, lim):
    """Verilog lines: send frame fi, measure budget, consume response, print.
    The response CRC is always verified (B16 DUT: valid CRC on every
    response, incl. READ_RX rejections)."""
    A = []
    a = A.append
    a(f"  begin : fr{fi}")
    a(f"   b=0; while(b<fcnt[{fi}]) begin")
    a(f"    fr=fdata[{fi}] >> (8*(27-b));")
    a("    byt=fr[7:0];")
    a("    send_nib(byt[3:0]);")
    a("    send_nib(byt[7:4]);")
    a("    b=b+1;")
    a("   end")
    a(f"   blim={lim};")
    a("   bg=0; @(negedge clk);")
    a("   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end")
    a(f'   $display("BUDGET {fi} cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));')
    a("   recv_byte; rb0=rbyte_out;")
    a("   recv_byte; rb1=rbyte_out;")
    a("   recv_byte; rb2=rbyte_out;")
    a("   for(b=0;b<24;b=b+1) resb[b]=8'h00;")
    a("   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end")
    a("   recv_byte; byt2=rbyte_out;")
    a("   recv_byte; byt3=rbyte_out;")
    a("   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};")
    a("   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};")
    a("   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);")
    res_fmt = "result=" + "%02x" * 23
    res_args = ", ".join(f"resb[{k}]" for k in range(23))
    crc_expr = "(rcrc[7:0]==byt2 && rcrc[15:8]==byt3)"
    a(f'   $display("FRAME {fi} status=%02x len=%02x {res_fmt} crcok=%b", rb2, rb1, {res_args}, {crc_expr});')
    a("  end")
    return A


def wait_block(label, cond, bound, extra=""):
    A = []
    a = A.append
    a(f"  begin : w_{label}")
    a("   t=0; wt=0;")
    a(f"   while(!({cond}) && wt<{bound}) begin")
    a("    @(negedge clk); wt=wt+1; if(running) t=t+1;")
    a("   end")
    a(f'   $display("WAITEND {label} wt=%0d running=%b done=%b fault=%b ticks=%0d tx=%0d rx=%0d reason=%02x", wt, running, done, fault, run_ticks, consumed_tx, rx_count, reason);')
    a("  end")
    return A


def build(spec, out_tb):
    name = spec.get("name", "case")
    items = spec["items"]
    frames = []
    for it in items:
        t = it["type"]
        if t == "frame":
            op = int(it["op"], 16) if isinstance(it["op"], str) else it["op"]
            frames.append(frame_bytes(op, it["payload"]))
        elif t == "raw":
            frames.append(bytes.fromhex(it["hex"]))
        else:
            frames.append(None)
    n = sum(1 for f in frames if f is not None)
    maxb = max(len(f) for f in frames if f is not None) if any(f is not None for f in frames) else 0
    L = []
    A = L.append
    A(f"// auto-generated G3.05 end-to-end TB for {name}")
    A("`timescale 1ns/1ps")
    A("module tb;")
    A(" reg clk=0; always #25 clk=~clk;")
    A(" reg rst_n=0;")
    A(" reg ena=1;")
    A(" reg [3:0] hnib=0; reg hvalid=0, rready=0, hstop=0;")
    A(" wire [7:0] uo; wire hready=uo[4]; wire rvalid=uo[5]; wire [3:0] rnib=uo[3:0];")
    A(" wire alert=uo[7];")
    A(" reg [7:0] pin_value, pin_oe; reg [7:0] observed_pins=0;")
    A(" wire running, done, fault; wire [7:0] reason;")
    A(" wire [4:0] consumed_tx, rx_count; wire [20:0] run_ticks;")
    A(" tri [7:0] raw_pins;")
    A(" genvar g;")
    A(" generate for(g=0;g<8;g=g+1) begin: lines")
    A("  pullup(raw_pins[g]);")
    A("  assign raw_pins[g]=pin_oe[g]?pin_value[g]:1'bz;")
    A(" end endgenerate")
    A(" always @(posedge clk) observed_pins<=raw_pins;")
    A(" g303_nibble_host #(.IMAGE_BYTES(256)) dut(")
    A("  .clk(clk), .rst_n(rst_n), .ena(ena),")
    A("  .ui_in({1'b0, hstop, rready, hvalid, hnib}),")
    A("  .uo_out(uo), .pin_value(pin_value), .pin_oe(pin_oe), .observed_pins(observed_pins),")
    A("  .running(running), .done(done), .fault(fault), .reason(reason),")
    A("  .consumed_tx(consumed_tx), .rx_count(rx_count), .run_ticks(run_ticks));")
    A(f" reg [223:0] fdata [0:{max(0,n-1)}];")
    A(" initial begin")
    fi = 0
    for f in frames:
        if f is None: continue
        val = int.from_bytes(f.ljust(28, b"\0"), "big")
        A(f"  fdata[{fi}]=224'h{val:056x};")
        fi += 1
    A(" end")
    A(f" reg [5:0] fcnt [0:{max(0,n-1)}];")
    A(" initial begin")
    fi = 0
    for f in frames:
        if f is None: continue
        A(f"  fcnt[{fi}]={len(f)};")
        fi += 1
    A(" end")
    A(" integer f, b, t, wt, bg, rflag;")
    A(" reg [7:0] byt;")
    A(" reg [223:0] fr;")
    A(" reg [7:0] rb0, rb1, rb2, byt2, byt3;")
    A(" reg [7:0] resb [0:23];")
    A(" reg [247:0] crcvec;")
    A(" reg [183:0] dispvec;")
    A(" reg [15:0] rcrc, blim;")
    A(" function [15:0] crc16f; input [247:0] data; input [4:0] nb; integer i, bb; reg [15:0] cc; begin")
    A("  cc=16'hFFFF; for(i=0;i<nb;i=i+1) for(bb=7;bb>=0;bb=bb-1) cc=(cc[15]^data[8*i+bb])?(cc<<1)^16'h1021:(cc<<1); crc16f=cc; end endfunction")
    A(" task send_nib(input [3:0] n); integer g; begin")
    A("  g=0; while(!hready) begin @(negedge clk); g=g+1; if(g>200000) $fatal(1,\"send_nib: no hready\"); end")
    A("  hnib=n; hvalid=1;")
    A("  @(posedge clk); hvalid=0;")
    A(" end endtask")
    A(" reg [7:0] rbyte_out;")
    A(" task recv_byte; integer g; reg [3:0] lo, hi; begin")
    A("  g=0; @(negedge clk);")
    A('  while(!rvalid) begin @(negedge clk); g=g+1; if(g>600000) $fatal(1,"recv: no rvalid"); end')
    A("  lo=rnib; rready=1'b1; @(posedge clk); rready=1'b0;")
    A("  g=0; @(negedge clk);")
    A('  while(!rvalid) begin @(negedge clk); g=g+1; if(g>600000) $fatal(1,"recv: no rvalid2"); end')
    A("  hi=rnib; rready=1'b1; @(posedge clk); rready=1'b0;")
    A("  rbyte_out={hi,lo};")
    A(" end endtask")
    A(" always @(negedge clk) begin")
    A("  if(running) begin if(!rflag) begin rflag=1; $display(\"RUNSTART tick=%0d\", $time/50); end end")
    A("  else rflag=0;")
    A(" end")
    A(" initial begin")
    A('  $dumpfile("trace.vcd"); $dumpvars(0, tb);')
    A("  rst_n=0; repeat(8) @(negedge clk); rst_n=1; repeat(4) @(negedge clk);")
    A("  hvalid=0; rready=0; hstop=0; hnib=0; ena=1; rflag=0;")
    fi = 0
    for item in items:
        ty = item["type"]
        if ty == "frame":
            op = int(item["op"], 16) if isinstance(item["op"], str) else item["op"]
            lim = 256 if op == 0x11 else (512 if op == 0x12 else 16)
            # B16 DUT: every response (incl. READ_RX) carries a valid CRC
            L.extend(frame_block(fi, lim))
            fi += 1
        elif ty == "raw":
            L.extend(frame_block(fi, 16))
            fi += 1
        elif ty == "nibble":
            A(f"  send_nib(4'h{item['value']:x});")
            A("  @(negedge clk);")
        elif ty == "wait_terminal":
            L.extend(wait_block(item.get("label", "terminal"), "(done||fault)", int(item["bound"])))
        elif ty == "wait_running":
            L.extend(wait_block(item.get("label", "runstart"), "running", int(item["bound"])))
        elif ty == "wait_ticks":
            n2 = int(item["n"])
            lab = item.get("label", "ticks")
            A(f"  begin : w_{lab}")
            A(f"   repeat({n2}) @(negedge clk);")
            A(f'   $display("WAITEND {lab} wt=%0d running=%b done=%b fault=%b ticks=%0d", {n2}, running, done, fault, run_ticks);')
            A("  end")
        elif ty == "wait_link_blocked":
            wb = int(item["bound"])
            lab = item.get("label", "link")
            A(f"  begin : w_{lab}")
            A("   wt=0;")
            A(f"   while(!((!hready) && alert) && wt<{wb}) begin")
            A("    @(negedge clk); wt=wt+1;")
            A("   end")
            A('   $display("LINKBLOCK wt=%0d hrdy=%b rval=%b alert=%b", wt, hready, rvalid, alert);')
            A("  end")
        elif ty == "reset_assert":
            A(f"  rst_n=0; repeat({int(item['cycles'])}) @(negedge clk);")
        elif ty == "reset_release":
            A(f"  rst_n=1; repeat({int(item['cycles'])}) @(negedge clk);")
        elif ty == "ena":
            hold = int(item.get("hold", 1))
            A(f"  ena={int(item['value'])}; repeat({hold}) @(negedge clk);")
        elif ty == "stop_pulse":
            cy = int(item.get("cycles", 2))
            A(f"  hstop=1; repeat({cy}) @(negedge clk); hstop=0; @(negedge clk);")
        elif ty == "pin_probe":
            lab = item["label"]
            A("  @(negedge clk);")
            A(f'  $display("PIN {lab} oe=%02x val=%02x raw=%b run=%b alert=%b hrdy=%b rval=%b", pin_oe, pin_value, raw_pins, running, alert, hready, rvalid);')
        else:
            raise ValueError(f"unknown item type {ty}")
    A("  $finish;")
    A(" end")
    A("endmodule")
    Path(out_tb).write_text("\n".join(L) + "\n")


def main():
    spec = json.load(open(sys.argv[1]))
    build(spec, sys.argv[2])


if __name__ == "__main__":
    main()
