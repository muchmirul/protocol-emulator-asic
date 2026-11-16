#!/usr/bin/env python3
"""G4.02 SPI program TB generator (B16 stack: G1.03 nibble frames ->
g303_nibble_host -> g2_c128 -> pins).

Pin contract (G1.02 baseline): SCK=uio0, MOSI=uio1, MISO=uio2, CSn=uio3.
The DUT is the SPI master (C128 PHASE-driven SCK + serial route MOSI +
PHASE-sampled MISO); the TB peer is a behavioral SPI slave on the raw
bus, mode-parameterized (CPOL/CPHA), edge-triggered on raw_pins:

  mode 0 (CPOL=0 CPHA=0): sample MISO at SCK rise, drive MISO at SCK fall
                          (bit0 at CS-fall); sample MOSI at SCK rise.
  mode 1 (CPOL=0 CPHA=1): drive MISO at SCK rise (bit0 at rise1), sample
                          MOSI at SCK fall.
  mode 2 (CPOL=1 CPHA=0): drive MISO bit0 at CS-fall, drive at SCK rise,
                          sample MOSI at SCK fall.
  mode 3 (CPOL=1 CPHA=1): drive MISO at SCK fall (bit0 at CS-fall),
                          sample MOSI at SCK rise.

Reuses the G4.01/G3.05 nibble-master core (frame protocol, per-frame
CRC). Emitted log lines (parsed by check_g402.py):
  FRAME <i> status=<2h> len=<2h> result=<46h> crcok=<b>
  BUDGET <i> cyc=<d> lim=<d> ok=<b>
  RUNSTART tick=<d>
  WAITEND <label> wt=<d> running=<b> done=<b> fault=<b> ticks=<d> tx=<d> rx=<d> reason=<2h>
  CAP <label>=<k> sr=<2h>                (peer MOSI capture, global byte index)
  DRV <label>=<k> b=<b>                 (peer MISO drive, global bit index)
  SBYTE <label> run=<d> falls=<d> rises=<d> end_sck=<b> gap_sck=<b>
  SPIPEERDONE <label> bytes=<d>
  PEERDONE <label>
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
    a("   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);")
    res_fmt = "result=" + "%02x" * 23
    res_args = ", ".join(f"resb[{k}]" for k in range(23))
    crc_expr = "(rcrc[7:0]==byt2 && rcrc[15:8]==byt3)"
    a(f'   $display("FRAME {fi} status=%02x len=%02x {res_fmt} crcok=%b", rb2, rb1, {res_args}, {crc_expr});')
    a("  end")
    return A


def wait_block(label, cond, bound):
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


def header(name):
    L = []
    A = L.append
    A(f"// auto-generated G4.02 SPI TB for {name}")
    A("`timescale 1ns/1ps")
    A("module tb;")
    A(" reg clk=0; always #25 clk=~clk;")
    A(" reg rst_n=0;")
    A(" reg ena=1;")
    A(" reg [3:0] hnib=0; reg hvalid=0, rready=0, hstop=0;")
    A(" wire [7:0] uo; wire hready=uo[4]; wire rvalid=uo[5]; wire [3:0] rnib=uo[3:0];")
    A(" wire alert=uo[7];")
    A(" reg [7:0] pin_value, pin_oe;")
    A(" reg [7:0] peer_val=8'h00, peer_oe=8'h00;   // external pin driver (peer drives MISO=uio2)")
    A(" reg [7:0] observed_pins_g=8'h00;   // posedge-sampled pad observation")
    A(" wire running, done, fault; wire [7:0] reason;")
    A(" wire [4:0] consumed_tx, rx_count; wire [20:0] run_ticks;")
    A(" wire [7:0] raw_pins;   // released pad = 1'b1 (pulled up)")
    A(" genvar g;")
    A(" generate for(g=0;g<8;g=g+1) begin: lines")
    A("  assign raw_pins[g] = pin_oe[g] ? pin_value[g] : (peer_oe[g] ? peer_val[g] : 1'b1);")
    A(" end endgenerate")
    A(" always @(posedge clk) observed_pins_g<=raw_pins;")
    A(" g303_nibble_host #(.IMAGE_BYTES(256)) dut(")
    A("  .clk(clk), .rst_n(rst_n), .ena(ena),")
    A("  .ui_in({1'b0, hstop, rready, hvalid, hnib}),")
    A("  .uo_out(uo), .pin_value(pin_value), .pin_oe(pin_oe), .observed_pins(observed_pins_g),")
    A("  .running(running), .done(done), .fault(fault), .reason(reason),")
    A("  .consumed_tx(consumed_tx), .rx_count(rx_count), .run_ticks(run_ticks));")
    A(" integer f, b, t, wt, bg, rflag, k, bi, pwait;")
    A(" reg [7:0] byt;")
    A(" reg [223:0] fr;")
    A(" reg [7:0] rb0, rb1, rb2, byt2, byt3;")
    A(" reg [7:0] resb [0:23];")
    A(" reg [247:0] crcvec;")
    A(" reg [15:0] rcrc, blim;")
    A(" function [15:0] crc16f; input [247:0] data; input [4:0] nb; integer i, bb; reg [15:0] cc; begin")
    A("  cc=16'hFFFF; for(i=0;i<nb;i=i+1) for(bb=7;bb>=0;bb=bb-1) cc=(cc[15]^data[8*i+bb])?(cc<<1)^16'h1021:(cc<<1); crc16f=cc; end endfunction")
    A(" task send_nib(input [3:0] n); integer gg; begin")
    A("  gg=0; while(!hready) begin @(negedge clk); gg=gg+1; if(gg>200000) $fatal(1,\"send_nib: no hready\"); end")
    A("  hnib=n; hvalid=1;")
    A("  @(posedge clk); hvalid=0;")
    A(" end endtask")
    A(" reg [7:0] rbyte_out;")
    A(" task recv_byte; integer gg; reg [3:0] lo, hi; begin")
    A("  gg=0; @(negedge clk);")
    A('  while(!rvalid) begin @(negedge clk); gg=gg+1; if(gg>600000) $fatal(1,"recv: no rvalid"); end')
    A("  lo=rnib; rready=1'b1; @(posedge clk); rready=1'b0;")
    A("  gg=0; @(negedge clk);")
    A('  while(!rvalid) begin @(negedge clk); gg=gg+1; if(gg>600000) $fatal(1,"recv: no rvalid2"); end')
    A("  hi=rnib; rready=1'b1; @(posedge clk); rready=1'b0;")
    A("  rbyte_out={hi,lo};")
    A(" end endtask")
    A(" always @(negedge clk) begin")
    A("  if(running) begin if(!rflag) begin rflag=1; $display(\"RUNSTART tick=%0d\", $time/50); end end")
    A("  else rflag=0;")
    A(" end")
    return L


def main_block(spec, peers=None):
    items = spec["items"]
    peers = peers or []
    frames = [frame_bytes(int(it["op"], 16) if isinstance(it["op"], str) else it["op"],
                          it["payload"]) if it["type"] == "frame" else None
              for it in items]
    n = sum(1 for f in frames if f is not None)
    L = []
    A = L.append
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
    vcd = spec.get("vcd", "trace.vcd")
    A(" initial begin")
    A(f'  $dumpfile("{vcd}"); $dumpvars(1, tb.raw_pins, tb.pin_value, tb.pin_oe, tb.peer_oe, tb.peer_val, tb.observed_pins_g, tb.uo, tb.hready, tb.rvalid, tb.rnib, tb.hnib, tb.hvalid, tb.alert, tb.reason, tb.consumed_tx, tb.rx_count, tb.sreg, tb.sbit_r, tb.gbyte, tb.dcnt, tb.fallc, tb.risec, tb.capidx, tb.gap_q, tb.peer_val, tb.peer_oe);')
    A("  rst_n=0; repeat(8) @(negedge clk); rst_n=1; repeat(4) @(negedge clk);")
    A("  hvalid=0; rready=0; hstop=0; hnib=0; ena=1; rflag=0;")
    A("  // pin_value/pin_oe are DUT outputs — never assigned procedurally (iverilog quirk)")
    A("  peer_oe=8'h00; peer_val=8'h00;")
    fi = 0
    for item in items:
        ty = item["type"]
        if ty == "frame":
            op = int(item["op"], 16) if isinstance(item["op"], str) else item["op"]
            lim = 256 if op == 0x11 else (512 if op == 0x12 else 16)
            L.extend(frame_block(fi, lim))
            fi += 1
        elif ty == "wait_terminal":
            L.extend(wait_block(item.get("label", "terminal"), "(done||fault)", int(item["bound"])))
        elif ty == "delay":
            L.append(f"  repeat({int(item['ticks'])}) @(negedge clk);")
        elif ty == "pin_probe":
            L.append("  @(negedge clk);")
            lab = item.get("label", "p")
            L.append(f'  $display("PIN {lab} oe=%02x val=%02x raw=%b run=%b alert=%b hrdy=%b rval=%b", pin_oe, pin_value, raw_pins, running, alert, hready, rvalid);')
        else:
            raise ValueError(f"unknown item type {ty}")
    for peer in peers:
        lab = peer.get("label", "p")
        L.append(f"  pwait=0; while(peerd_{lab} !== 1'b1 && pwait<60000) begin @(negedge clk); pwait=pwait+1; end")
    L.append("  @(negedge clk);")
    L.append("  $finish;")
    L.append(" end")
    return L


# mode: (drive_edge, sample_edge, csfall_drive, dcnt rule)
#  dcnt = bits still to drive in the window (incl. next); on CS-fall:
#   mode0: 7 if SCK Low at CS-fall (run start, bit0 pre-driven and NOT re-driven),
#          8 otherwise (first in-window fall re-drives bit0)
#   mode1: 8 (no CS-fall drive; first drive edge is a rise driving bit0)
#   mode2: 7 (CS-fall drive consumed; first rise drives bit1)
#   mode3: 8 (CS-fall drive re-driven redundantly at first fall)
MODE_PEER = {
    0: ("fall", "rise", 1, "gap"),
    1: ("rise", "fall", 0, "8"),
    2: ("rise", "fall", 1, "7"),
    3: ("fall", "rise", 1, "8"),
}


def peer_block(peer):
    L = []
    A = L.append
    mode = int(peer["mode"])
    drive_edge, sample_edge, csfall_drive, dcnt_rule = MODE_PEER[mode]
    data = [int(x) for x in peer["miso"]]
    ntot = len(data)
    lab = peer.get("label", "spi")
    A(f" // SPI slave peer: mode {mode} (drive MISO at {drive_edge}, sample MOSI at {sample_edge})")
    A(f" reg [7:0] miso_arr [0:{ntot-1}];")
    A(" initial begin")
    for i, d in enumerate(data):
        A(f"  miso_arr[{i}]=8'h{d:02x};")
    A(" end")
    A(" reg [8:0] gbyte=0; reg [4:0] dcnt=0; reg [7:0] sreg=0; reg [3:0] sbit_r=0;")
    A(" reg cs_low=0, cs_prev=1, gap_q=1; integer fallc, risec, capidx;")
    A(" initial begin fallc=0; risec=0; capidx=0; end")
    A(" always @(raw_pins[3]) begin")
    A("  if(raw_pins[3]===1'b0) begin")
    A("   if(cs_prev) begin")
    A("    cs_low=1; sbit_r=0; fallc=0; risec=0;")
    A("    gap_q=raw_pins[0];")
    A("    peer_oe[2]=1'b1;   // peer owns the MISO pad for the window (mode1 has no CS-fall drive)")
    if csfall_drive:
        A(f"    peer_val[2]=miso_arr[gbyte][7];")
        A(f'    $display("DRV {lab}=%0d b=%b", gbyte*8, miso_arr[gbyte][7]);')
    if dcnt_rule == "gap":
        A("    dcnt = gap_q ? 5'd8 : 5'd7;   // mode0: SCK Low at CS-fall = run start (bit0 pre-driven, not re-driven)")
    else:
        A(f"    dcnt = 5'd{dcnt_rule};")
    A("   end")
    A("   cs_prev=1'b0;")
    A("  end else if(raw_pins[3]===1'b1) begin")
    A("   if(!cs_prev) begin")
    A("    cs_low=0; peer_oe[2]=1'b0;")
    A(f'    $display("SBYTE {lab} run=%0d falls=%0d rises=%0d end_sck=%b gap_sck=%b", gbyte, fallc, risec, raw_pins[0], gap_q);')
    A("    gbyte=gbyte+1;")
    A("   end")
    A("   cs_prev=1'b1;")
    A("  end")
    A(" end")
    A(" always @(raw_pins[0]) begin")
    A("  if(cs_low) begin")
    A("   if(raw_pins[0]===1'b1) begin risec=risec+1;")
    if drive_edge == "rise":
        A("    if(dcnt>5'd0) begin")
        A("     peer_val[2]=miso_arr[gbyte][dcnt-1];")
        A(f'     $display("DRV {lab}=%0d b=%b", gbyte*8+(8-dcnt), miso_arr[gbyte][dcnt-1]);')
        A("     dcnt=dcnt-1;")
        A("    end")
    A("   end else begin fallc=fallc+1;")
    if drive_edge == "fall":
        A("    if(dcnt>5'd0) begin")
        A("     peer_val[2]=miso_arr[gbyte][dcnt-1];")
        A(f'     $display("DRV {lab}=%0d b=%b", gbyte*8+(8-dcnt), miso_arr[gbyte][dcnt-1]);')
        A("     dcnt=dcnt-1;")
        A("    end")
    A("   end")
    if sample_edge == "rise":
        cond = "raw_pins[0]===1'b1"
    else:
        cond = "raw_pins[0]===1'b0"
    A(f"   if({cond}) begin")
    A("    sreg={sreg[6:0], raw_pins[1]};")
    A("    sbit_r=sbit_r+1;")
    A("    if(sbit_r==4'd8) begin")
    A(f'     sbit_r=0; $display("CAP {lab}=%0d sr=%02x", capidx, sreg); capidx=capidx+1;')
    A(f"     if(capidx=={ntot}) begin")
    A(f'      $display("SPIPEERDONE {lab} bytes={ntot}");')
    A(f"      peerd_{lab}=1'b1;")
    A("     end")
    A("    end")
    A("   end")
    A("  end")
    A(" end")
    return L


def build(spec, out_tb):
    L = header(spec.get("name", "case"))
    for peer in spec.get("peers", []):
        L.append(f"reg peerd_{peer.get('label', 'p')} = 1'b0;")
    L.extend(main_block(spec, spec.get("peers", [])))
    for peer in spec.get("peers", []):
        L.extend(peer_block(peer))
    L.append("endmodule")
    Path(out_tb).write_text("\n".join(L) + "\n")
    return out_tb


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text())
    out = sys.argv[2] if len(sys.argv) > 2 else "tb.sv"
    build(spec, out)
    print("wrote", out)
