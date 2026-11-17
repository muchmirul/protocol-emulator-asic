#!/usr/bin/env python3
"""G4.03 I2C target TB generator (B16 stack: G1.03 nibble frames ->
g303_nibble_host -> g2_c128 -> open-drain pins).

Pin contract (G1.02 baseline): SCL=uio0, SDA=uio1, BOTH OPEN-DRAIN with
pull-ups. The DUT is the I2C master (GPIO-row SCL, serial-route open-drain
SDA, PHASE-sampled or DUT-ACKed bytes); the TB peer is a behavioral I2C
TARGET on the raw bus, also open-drain (it can only pull Low), so the pad
model is a wired-AND:

  raw[g] = (dut pulls Low) || (peer pulls Low) ? 0 : 1

Peer modes:
  write  DUT master writes N bytes; peer samples SDA on SCL rises 1..8
         (MSB-first, CAP log); on the 9th SCL fall (ACK slot) it responds:
         resp=0 -> pull SDA Low (ACK), resp=1 -> release SDA (NACK);
         releases SDA on the 10th fall. Optional stretch: on the ACK-slot
         fall of byte `stretch_byte`, also hold SCL Low for `stretch_ticks`
         (bounded clock stretching; a DUT fault aborts it).
  read   peer drives `data` MSB-first: first bit at the first SCL fall
         after START (the SCL-assertion fall), next bits on falls 1..7,
         SDA released on the 8th fall (NACK slot); samples the DUT's SDA
         (ACK/NACK) on the 9th rise; drives the next byte's first bit at
         the 10th fall (pre_lo). START = SDA 1->0 while SCL High;
         STOP = SDA 0->1 while SCL High.

Emitted log lines (parsed by check_g403.py):
  FRAME <i> status=<2h> len=<2h> result=<46h> crcok=<b>
  BUDGET <i> cyc=<d> lim=<d> ok=<b>
  RUNSTART tick=<d>
  WAITEND <label> wt=<d> running=<b> done=<b> fault=<b> ticks=<d> tx=<d> rx=<d> reason=<2h>
  PIN <label> oe=<2h> val=<2h> raw=<8b> run=<b> alert=<b> hrdy=<b> rval=<b>
  PEERSTART <label> #<d>
  PEERSTOP <label> #<d>
  CAP <label>=<k> sr=<2h>            (write mode: DUT TX byte captured)
  ACKS <label>=<k> resp=<b>          (write mode: peer ACK(0)/NACK(1) response)
  STRETCH <label> byte=<k> ticks=<d>
  STRETCHEND <label> ticks=<d> [cancelled]
  DRV <label>=<k> b=<b>              (read mode: peer SDA wire-bit drive)
  NACKS <label>=<k> sda=<b>          (read mode: DUT SDA sampled in NACK slot)
  PEERABORT <label>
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


def peer_block(peer):
    L = []
    A = L.append
    lab = peer.get("label", "i2c")
    mode = peer["mode"]
    if mode == "write":
        n = len(peer["resp"])
        A(f" // I2C target peer (write mode): {n} bytes, resp list "
          f"{''.join(str(r) for r in peer['resp'])} (0=ACK 1=NACK)")
        if peer.get("stretch_byte") is not None:
            A(f" // stretch: byte {peer['stretch_byte']}, {peer['stretch_ticks']} ticks")
    else:
        A(f" // I2C target peer (read mode): drives {len(peer['data'])} bytes MSB-first")
    A(f" reg [7:0] pdata [0:15];")
    A(" initial begin")
    if mode == "write":
        for i, r in enumerate(peer["resp"]):
            A(f"  pdata[{i}]={r};")
    else:
        for i, d in enumerate(peer["data"]):
            A(f"  pdata[{i}]=8'h{int(d):02x};")
    A(" end")
    A(" reg [7:0] sreg=0; reg [3:0] sbit=0, fcl=0;")
    A(" reg [4:0] wbyte=0, rbyte=0; reg [3:0] rbit=4'd7; reg [5:0] nackn=0;")
    A(" reg started=0, in_ack=0, await_fall=0, scl_p=1, sda_p=1;")
    A(" reg [15:0] nstart=0, nstop=0;")
    A(" reg stretch_active=0; integer stretch_t0; reg stretch_off=0; reg [7:0] capn=0;")
    A(f" reg peerd_{lab}=0;")
    A(" integer ntot;")
    A(f" initial ntot={len(peer['resp']) if mode == 'write' else len(peer['data'])};")
    # stretch timer + fault abort
    A(" always @(posedge clk) begin")
    A("  if(stretch_active && $time >= stretch_t0) begin")
    A("   stretch_active=1'b0; peer_oe[0]=1'b0;")
    A(f'   $display("STRETCHEND {lab}");')
    A("  end")
    A(" end")
    A(" always @(fault) begin")
    A("  if(fault===1'b1) begin")
    A("   stretch_active=1'b0; peer_oe[0]=1'b0; peer_oe[1]=1'b0;")
    A("   started=0; in_ack=0; await_fall=0;")
    A(f'   $display("PEERABORT {lab}");')
    A("  end")
    A(" end")
    # START/STOP detection (SDA edge while SCL High)
    A(" always @(raw_pins[1]) begin")
    A("  if(raw_pins[0]===1'b1 && raw_pins[1]!==1\'bx) begin")
    A("   if(sda_p===1\'b1 && raw_pins[1]===1\'b0) begin")
    A("    started=1; in_ack=0; fcl=0;")
    if mode == "write":
        A("    wbyte=0; sbit=0; sreg=0;")
    else:
        A("    rbyte=0; rbit=4\'d7; fcl=4\'d0; peer_oe[1]=1\'b0;")
    A("    nstart=nstart+1;")
    A(f'    $display("PEERSTART {lab} #%0d", nstart);')
    A("   end")
    A("   else if(sda_p===1\'b0 && raw_pins[1]===1\'b1 && started) begin")
    A("    started=0; nstop=nstop+1;")
    A("    peer_oe[1]=1\'b0; peer_oe[0]=1\'b0; stretch_active=1\'b0;")
    A(f'    $display("PEERSTOP {lab} #%0d", nstop);')
    A(f'    if(wbyte>=ntot || nackn>=ntot || capn>=ntot) begin peerd_{lab}=1\'b1; $display("PEERDONE {lab}"); end')
    A("   end")
    A("  end")
    A("  if(sda_p !== raw_pins[1]) sda_p=raw_pins[1];")
    A(" end")
    # SCL edge handling
    A(" always @(raw_pins[0]) begin")
    A("  if(raw_pins[0]!==1\'bx) begin")
    A("   if(scl_p===1\'b0 && raw_pins[0]===1\'b1) begin")
    A("    if(started && !in_ack) begin")
    if mode == "write":
        A("     if(sbit<4\'d8) begin")
        A("      sreg={sreg[6:0], raw_pins[1]}; sbit=sbit+1;")
        A("      if(sbit==4\'d8) begin")
        A("       capn=capn+1;")
        A(f'       $display("CAP {lab}=%0d sr=%02x", wbyte, sreg);')
        A("      end")
        A("     end")
    else:
        A("     if(fcl==4\'d9) begin")
        A("      nackn=nackn+1;")
        A(f'      $display("NACKS {lab}=%0d sda=%b", rbyte, raw_pins[1]);')
        A("      rbit=4\'d7;")
        A("      if(rbyte<ntot-1) begin rbyte=rbyte+1; fcl=4\'d10; end")
        A("      else fcl=4\'d11;   // final NACK slot: done, ignore further falls")
        A("     end")
    A("    end")
    A("   end else if(scl_p===1\'b1 && raw_pins[0]===1\'b0) begin")
    A("    if(started) begin")
    if mode == "write":
        A("     if(in_ack) begin")
        A("      peer_oe[1]=1\'b0; in_ack=1\'b0; sbit=0; wbyte=wbyte+1;")
        A("     end else if(sbit==4\'d8) begin")
        A("      in_ack=1;")
        A("      if(pdata[wbyte[3:0]]==1\'b0) begin")
        A("       peer_oe[1]=1\'b1; peer_val[1]=1\'b0;")
        A(f'       $display("ACKS {lab}=%0d resp=0", wbyte);')
        A("      end else begin")
        A("       peer_oe[1]=1\'b0;")
        A(f'       $display("ACKS {lab}=%0d resp=1", wbyte);')
        A("      end")
        sb = peer.get("stretch_byte")
        if sb is not None:
            A(f"      if(wbyte=={sb} && !stretch_off) begin")
            A("       stretch_off=1\'b1;   // one-shot: only the first occurrence stretches")
            A("       peer_oe[0]=1\'b1; peer_val[0]=1\'b0; stretch_active=1;")
            A("       stretch_t0 = $time + {peer['stretch_ticks']}*50;".replace("{peer['stretch_ticks']}", str(peer['stretch_ticks'])))
            A(f'       $display("STRETCH {lab} byte=%0d ticks=%0d", wbyte, {peer["stretch_ticks"]});')
            A("      end")
        A("      end")
    else:
        A("     if(fcl==4\'d0) begin")
        A("      fcl=4\'d1;")
        A("      peer_oe[1]=1\'b1; peer_val[1]=pdata[rbyte[3:0]][7];")
        A(f'      $display("DRV {lab}=%0d b=%b", rbyte*8+7, pdata[rbyte[3:0]][7]);')
        A("     end else if(fcl>=4\'d1 && fcl<=4\'d7) begin")
        A("      fcl=fcl+1; rbit=rbit-1;")
        A("      peer_oe[1]=1\'b1; peer_val[1]=pdata[rbyte[3:0]][rbit];")
        A(f'      $display("DRV {lab}=%0d b=%b", rbyte*8+rbit, pdata[rbyte[3:0]][rbit]);')
        A("     end else if(fcl==4\'d8) begin")
        A("      fcl=4\'d9; peer_oe[1]=1\'b0;   // NACK slot: release SDA (DUT NACKs: SDA High)")
        A("     end else if(fcl==4\'d10) begin")
        A("      if(rbyte<ntot) begin")
        A("       fcl=4\'d1; peer_oe[1]=1\'b1; peer_val[1]=pdata[rbyte[3:0]][7];")
        A(f'       $display("DRV {lab}=%0d b=%b", rbyte*8+7, pdata[rbyte[3:0]][7]);')
        A("      end")
        A("     end")
    A("    end")
    A("   end")
    A("  end")
    A("  if(scl_p !== raw_pins[0]) scl_p=raw_pins[0];")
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
        A(f"  fdata[{fi}]=224\'h{val:056x};")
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
    A(f'  $dumpfile("{vcd}"); $dumpvars(1, tb.raw_pins, tb.pin_value, tb.pin_oe, tb.peer_oe, tb.peer_val, tb.observed_pins_g, tb.uo, tb.hready, tb.rvalid, tb.rnib, tb.hnib, tb.hvalid, tb.alert, tb.reason, tb.consumed_tx, tb.rx_count);')
    A("  rst_n=0; repeat(8) @(negedge clk); rst_n=1; repeat(4) @(negedge clk);")
    A("  hvalid=0; rready=0; hstop=0; hnib=0; ena=1; rflag=0;")
    A("  // pin_value/pin_oe are DUT outputs - never assigned procedurally (iverilog quirk)")
    A("  peer_oe=8\'h00; peer_val=8\'h00;")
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
        L.append(f"  pwait=0; while(peerd_{lab} !== 1\'b1 && pwait<60000) begin @(negedge clk); pwait=pwait+1; end")
    L.append("  @(negedge clk);")
    L.append("  $finish;")
    L.append(" end")
    return L


def header(name):
    L = []
    A = L.append
    A(f"// auto-generated G4.03 I2C TB for {name}")
    A("`timescale 1ns/1ps")
    A("module tb;")
    A(" reg clk=0; always #25 clk=~clk;")
    A(" reg rst_n=0;")
    A(" reg ena=1;")
    A(" reg [3:0] hnib=0; reg hvalid=0, rready=0, hstop=0;")
    A(" wire [7:0] uo; wire hready=uo[4]; wire rvalid=uo[5]; wire [3:0] rnib=uo[3:0];")
    A(" wire alert=uo[7];")
    A(" reg [7:0] pin_value, pin_oe;")
    A(" reg [7:0] peer_val=8'h00, peer_oe=8'h00;   // open-drain target: oe && !val = pull Low")
    A(" reg [7:0] observed_pins_g=8'h00;   // posedge-sampled pad observation")
    A(" wire running, done, fault; wire [7:0] reason;")
    A(" wire [4:0] consumed_tx, rx_count; wire [20:0] run_ticks;")
    A(" wire [7:0] raw_pins;   // open-drain wired-AND pad: any Low driver wins, else pulled High")
    A(" genvar g;")
    A(" generate for(g=0;g<8;g=g+1) begin: lines")
    A("  assign raw_pins[g] = (pin_oe[g] && !pin_value[g]) ? 1\'b0 : (peer_oe[g] && !peer_val[g]) ? 1\'b0 : 1\'b1;")
    A(" end endgenerate")
    A(" always @(posedge clk) observed_pins_g<=raw_pins;")
    A(" g303_nibble_host #(.IMAGE_BYTES(256)) dut(")
    A("  .clk(clk), .rst_n(rst_n), .ena(ena),")
    A("  .ui_in({1\'b0, hstop, rready, hvalid, hnib}),")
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
    A("  cc=16\'hFFFF; for(i=0;i<nb;i=i+1) for(bb=7;bb>=0;bb=bb-1) cc=(cc[15]^data[8*i+bb])?(cc<<1)^16\'h1021:(cc<<1); crc16f=cc; end endfunction")
    A(" task send_nib(input [3:0] n); integer gg; begin")
    A("  gg=0; while(!hready) begin @(negedge clk); gg=gg+1; if(gg>200000) $fatal(1,\"send_nib: no hready\"); end")
    A("  hnib=n; hvalid=1;")
    A("  @(posedge clk); hvalid=0;")
    A(" end endtask")
    A(" reg [7:0] rbyte_out;")
    A(" task recv_byte; integer gg; reg [3:0] lo, hi; begin")
    A("  gg=0; @(negedge clk);")
    A('  while(!rvalid) begin @(negedge clk); gg=gg+1; if(gg>600000) $fatal(1,"recv: no rvalid"); end')
    A("  lo=rnib; rready=1\'b1; @(posedge clk); rready=1\'b0;")
    A("  gg=0; @(negedge clk);")
    A('  while(!rvalid) begin @(negedge clk); gg=gg+1; if(gg>600000) $fatal(1,"recv: no rvalid2"); end')
    A("  hi=rnib; rready=1\'b1; @(posedge clk); rready=1\'b0;")
    A("  rbyte_out={hi,lo};")
    A(" end endtask")
    A(" always @(negedge clk) begin")
    A("  if(running) begin if(!rflag) begin rflag=1; $display(\"RUNSTART tick=%0d\", $time/50); end end")
    A("  else rflag=0;")
    A(" end")
    for peer in []:
        pass
    return L


def build(spec, out_tb):
    peers = spec.get("peers", [])
    L = header(spec["name"])
    L.extend(x for p in peers for x in peer_block(p))
    L.extend(main_block(spec, peers))
    L.append("endmodule")
    out_tb.write_text("\n".join(L) + "\n")
    return out_tb
