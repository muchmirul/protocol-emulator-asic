#!/usr/bin/env python3
"""G5.01 adversarial/seeded TB generator (B17 stack; g404 base + F1 rx_drive phase_shift/shift_byte + dut_mod for F2/F3 mutated DUT copies).

One DUT (g303_nibble_host B16 + C128 core), one sim per scenario. All baseline
programs (G4.01 UART, G4.02 SPI, G4.03 I2C) are loaded through the G1.03 host
frame protocol in sequence (reprogramming regression); no direct internal-memory
initialization (G3.01 no-backdoor rule).

Pin model: per-pin mode switch. `pin_od_mode[g]=1` -> open-drain wired-AND
((DUT pulls Low) || (peer pulls Low) ? 0 : 1); =0 -> push-pull tri-state with
pull-up (released reads 1; dual-drive = X). The mode follows the loaded
program's BEGIN envelope (I2C programs: pins 0/1 OD; UART/SPI: push-pull),
set by scenario `pinmode` items before each run.

Peers (each gated by an `en_<label>` reg set via peer_on/peer_off items):
  uart tx_capture / rx_drive  (G4.01 peer)
  spi  mode-parameterized slave (G4.02 peer)
  i2c  write/read/stretch target (G4.03 peer)

Item types: frame, wait_terminal, wait_running, delay, pin_probe, reset_mid,
set_flag, peer_on, peer_off, pinmode.

Log grammar: G4.01/02/03 line sets + RESETMID <label> ticks=<d>.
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
    a(f'   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);')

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


# ---------------------------------------------------------------- peers
def uart_peer(peer):
    L = []
    A = L.append
    pin = int(peer["pin"])
    lab = peer.get("label", "peer")
    A(f" initial begin : {peer['type']}_{lab}")
    if peer["type"] == "tx_capture":
        count = int(peer["count"])
        bit = int(peer.get("bit", 174))
        max_wait = int(peer.get("max_wait", 0))
        A(f"   localparam int BIT={bit}; localparam int MAXW={max_wait};")
        A("   integer kk, bii, fw; reg [7:0] sr; reg stopv; integer fecnt; reg dc;")
        A("   fecnt=0; dc=0;")
        A(f"   for(kk=0;kk<{count} && !dc;kk=kk+1) begin")
        A(f"    while(en_{lab} !== 1'b1) @(negedge clk);   // enable gate per iteration: peer_off suspends (H1 mid-run: post-reset settle edge must not be captured)")
        if max_wait == 0:
            A(f"    @(negedge clk);")
            A(f"    while(en_{lab} !== 1'b1 || raw_pins[{pin}] !== 1'b1) @(posedge clk);  // defined pad (suspended while off)")
            A(f"    @(negedge clk);")
            A(f"    while(en_{lab} !== 1'b1 || raw_pins[{pin}] !== 1'b0) @(posedge clk);  // falling edge = start (suspended while off)")
        else:
            A(f"    fw=0; while(raw_pins[{pin}] !== 1'b1 && fw<MAXW) begin @(posedge clk); fw=fw+1; end")
            A(f"    if(raw_pins[{pin}] !== 1'b1 || fw>=MAXW) begin dc=1; end else begin")
            A(f"    fw=0; while(raw_pins[{pin}] && fw<MAXW) begin @(posedge clk); fw=fw+1; end")
            A(f"    if(raw_pins[{pin}] || fw>=MAXW) begin dc=1; end else begin")
        A("    @(negedge clk);              // S+0.5")
        A("    repeat(241) @(negedge clk);  // S+241.5 = data0 center")
        A("    for(bii=0;bii<8;bii=bii+1) begin")
        A(f"     sr[7-bii]=raw_pins[{pin}];")
        A("     repeat(BIT) @(negedge clk);")
        A("    end")
        A("    repeat(126) @(negedge clk);  // S+1759.5 = stop")
        A(f"    stopv=raw_pins[{pin}];")
        A(f'    $display("CAP {lab}=%0d sr=%02x stop=%b", kk, sr, stopv);')
        A("    if(!stopv) fecnt=fecnt+1;")
        if max_wait != 0:
            A("    end")
            A("    end")
        A("   end")
        A(f'   $display("UARTDONE {lab} count=%0d fe=%0d", kk, fecnt);')
        A(f'   $display("PEERDONE {lab}");')
        A(f"   peerd_{lab}=1'b1;")
    elif peer["type"] == "rx_drive":
        data = [int(x) for x in peer["data"]]
        bit = int(peer.get("bit", 174))
        gap = int(peer.get("gap", 76))
        sdel = int(peer.get("start_delay", 300))
        runs = int(peer.get("runs", 1))
        per = int(peer.get("per_run", len(data)))
        ntot = runs * per
        pshift = int(peer.get("phase_shift", 0))
        pshift_b = int(peer.get("shift_byte", -1))
        gsh = 1 if (pshift > 0 and pshift_b >= 0) else 0
        A(f"   localparam int BIT={bit}; localparam int GAP={gap};")
        A(f"   localparam int GSH={gsh}; localparam int PSH={pshift}; localparam int SHB={max(pshift_b,0)}; localparam int PER_G={per};")
        A(f"   reg [7:0] txbuf [{ntot-1}:0];")
        A("   integer rk, bk, bii;")
        for i, d in enumerate(data[:ntot]):
            A(f"   txbuf[{i}]={d};")
        A(f"   while(en_{lab} !== 1'b1) @(negedge clk);   // enable gate (other-protocol runs)")
        A(f"   for(rk=0;rk<{runs};rk=rk+1) begin")
        A("     while(running === 1'b1) @(negedge clk);   // wait out in-progress run")
        A("     while(running !== 1'b1) @(negedge clk);   // wait for RUN entry")
        A(f"     repeat({sdel}) @(negedge clk);")
        A(f"     peer_oe[{pin}]=1'b1;")
        A(f"     for(bk=0;bk<{per};bk=bk+1) begin")
        A(f"      peer_val[{pin}]=1'b0;")
        A(f"      repeat(BIT) @(negedge clk);")
        A("      if(GSH==1 && (rk*PER_G+bk)>=SHB) repeat(PSH) @(negedge clk);   // F1: shift data-bit phase from byte SHB (start edge stays on grid: DUT locks to it; data-bit edges move vs the DUT sample point)")
        A(f"      for(bii=0;bii<8;bii=bii+1) begin peer_val[{pin}]=txbuf[rk*{per}+bk][7-bii]; repeat(BIT) @(negedge clk); end")
        A(f"      peer_val[{pin}]=1'b1;")
        A(f"      repeat(BIT+GAP) @(negedge clk);")
        A(f'      $display("TXDRIVE {lab}=%0d b=%02x", rk*{per}+bk, txbuf[rk*{per}+bk]);')
        A("     end")
        A(f"     peer_val[{pin}]=1'b1;")
        A(f"     peer_oe[{pin}]=1'b0;")
        A("   end")
        A(f'   $display("UARTTXDONE {lab} count={ntot}");')
        A(f'   $display("PEERDONE {lab}");')
        A(f"   peerd_{lab}=1'b1;")
    else:
        raise ValueError(f"unknown peer type {peer['type']}")
    A(" end")
    return L


MODE_PEER = {0: ("fall", "rise", True, "gap"),
             1: ("rise", "fall", False, 8),
             2: ("rise", "fall", True, 7),
             3: ("fall", "rise", True, 8)}


def spi_peer(peer):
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
    A(f" reg [8:0] gbyte=0; reg [4:0] dcnt=0; reg [7:0] sreg=0; reg [3:0] sbit_r=0;")
    A(f" reg cs_low=0, cs_prev=1, gap_q=1; integer fallc, risec, capidx;")
    A(f" initial begin fallc=0; risec=0; capidx=0; end")
    A(f" always @(raw_pins[3]) begin")
    A(f"  if(raw_pins[3]===1'b0) begin")
    A(f"   if(en_{lab} && cs_prev) begin")
    A(f"    cs_low=1; sbit_r=0; fallc=0; risec=0;")
    A(f"    gap_q=raw_pins[0];")
    A(f"    peer_oe[2]=1'b1;   // peer owns the MISO pad for the window")
    if csfall_drive:
        A(f"    peer_val[2]=miso_arr[gbyte][7];")
        A(f'    $display("DRV {lab}=%0d b=%b", gbyte*8, miso_arr[gbyte][7]);')
    if dcnt_rule == "gap":
        A(f"    dcnt = gap_q ? 5'd8 : 5'd7;   // mode0: SCK Low at CS-fall = run start")
    else:
        A(f"    dcnt = 5'd{dcnt_rule};")
    A(f"   end")
    A(f"   cs_prev=1'b0;")
    A(f"  end else begin")
    A(f"   if(en_{lab} && !cs_prev) begin")
    A(f"    cs_low=0; peer_oe[2]=1'b0;")
    A(f'    $display("SBYTE {lab} run=%0d falls=%0d rises=%0d end_sck=%b gap_sck=%b", gbyte, fallc, risec, raw_pins[0], gap_q);')
    A(f"    gbyte=gbyte+1;")
    A(f"   end")
    A(f"   cs_prev=1'b1;")
    A(f"  end")
    A(f" end")
    A(f" always @(raw_pins[0]) begin")
    A(f"  if(en_{lab}) begin")
    A(f"   if(cs_low) begin")
    A(f"    if(raw_pins[0]===1'b1) begin risec=risec+1;")
    if drive_edge == "rise":
        A(f"     if(dcnt>5'd0) begin")
        A(f"      peer_val[2]=miso_arr[gbyte][dcnt-1];")
        A(f'      $display("DRV {lab}=%0d b=%b", gbyte*8+(8-dcnt), miso_arr[gbyte][dcnt-1]);')
        A(f"      dcnt=dcnt-1;")
        A(f"     end")
    A(f"    end else begin fallc=fallc+1;")
    if drive_edge == "fall":
        A(f"     if(dcnt>5'd0) begin")
        A(f"      peer_val[2]=miso_arr[gbyte][dcnt-1];")
        A(f'      $display("DRV {lab}=%0d b=%b", gbyte*8+(8-dcnt), miso_arr[gbyte][dcnt-1]);')
        A(f"      dcnt=dcnt-1;")
        A(f"     end")
    A(f"    end")
    cond = "raw_pins[0]===1'b1" if sample_edge == "rise" else "raw_pins[0]===1'b0"
    A(f"    if({cond}) begin")
    A("     sreg={sreg[6:0], raw_pins[1]};")
    A(f"     sbit_r=sbit_r+1;")
    A(f"     if(sbit_r==4'd8) begin")
    A(f'      sbit_r=0; $display("CAP {lab}=%0d sr=%02x", capidx, sreg); capidx=capidx+1;')
    A(f"      if(capidx=={ntot}) begin")
    A(f'       $display("SPIPEERDONE {lab} bytes={ntot}");')
    A(f"       peerd_{lab}=1'b1;")
    A(f"      end")
    A(f"     end")
    A(f"    end")
    A(f"   end")
    A(f"  end")
    A(f" end")
    return L


def i2c_peer(peer):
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
    A(f" reg [7:0] sreg=0; reg [3:0] sbit=0, fcl=0;")
    A(f" reg [4:0] wbyte=0, rbyte=0; reg [3:0] rbit=4'd7; reg [5:0] nackn=0;")
    A(f" reg started=0, in_ack=0, await_fall=0, scl_p=1, sda_p=1;")
    A(f" reg [15:0] nstart=0, nstop=0;")
    A(f" reg stretch_active=0; integer stretch_t0; reg stretch_off=0; reg [7:0] capn=0;")
    A(f" integer ntot;")
    A(f" initial ntot={len(peer['resp']) if mode == 'write' else len(peer['data'])};")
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
    A(" always @(raw_pins[1]) begin")
    A("  if(raw_pins[0]===1'b1 && raw_pins[1]!==1'bx) begin")
    A(f"   if(en_{lab}) begin")
    A("   if(sda_p===1'b1 && raw_pins[1]===1'b0) begin")
    A("    started=1; in_ack=0; fcl=0;")
    if mode == "write":
        A("    wbyte=0; sbit=0; sreg=0;")
    else:
        A("    rbyte=0; rbit=4'd7; fcl=4'd0; peer_oe[1]=1'b0;")
    A("    nstart=nstart+1;")
    A(f'    $display("PEERSTART {lab} #%0d", nstart);')
    A("   end")
    A("   else if(sda_p===1'b0 && raw_pins[1]===1'b1 && started) begin")
    A("    started=0; nstop=nstop+1;")
    A("    peer_oe[1]=1'b0; peer_oe[0]=1'b0; stretch_active=1'b0;")
    A(f'    $display("PEERSTOP {lab} #%0d", nstop);')
    A(f'    if(wbyte>=ntot || nackn>=ntot || capn>=ntot) begin peerd_{lab}=1\'b1; $display("PEERDONE {lab}"); end')
    A("   end")
    A("   end")
    A("  end")
    A("  if(sda_p !== raw_pins[1]) sda_p=raw_pins[1];")
    A(" end")
    A(" always @(raw_pins[0]) begin")
    A("  if(raw_pins[0]!==1'bx) begin")
    A(f"   if(en_{lab}) begin")
    A("   if(scl_p===1'b0 && raw_pins[0]===1'b1) begin")
    A("    if(started && !in_ack) begin")
    if mode == "write":
        A("     if(sbit<4'd8) begin")
        A("      sreg={sreg[6:0], raw_pins[1]}; sbit=sbit+1;")
        A("      if(sbit==4'd8) begin")
        A("       capn=capn+1;")
        A(f'       $display("CAP {lab}=%0d sr=%02x", wbyte, sreg);')
        A("      end")
        A("     end")
    else:
        A("     if(fcl==4'd9) begin")
        A("      nackn=nackn+1;")
        A(f'      $display("NACKS {lab}=%0d sda=%b", rbyte, raw_pins[1]);')
        A("      rbit=4'd7;")
        A("      if(rbyte<ntot-1) begin rbyte=rbyte+1; fcl=4'd10; end")
        A("      else fcl=4'd11;   // final NACK slot: done, ignore further falls")
        A("     end")
    A("    end")
    A("   end else if(scl_p===1'b1 && raw_pins[0]===1'b0) begin")
    A("    if(started) begin")
    if mode == "write":
        A("     if(in_ack) begin")
        A("      peer_oe[1]=1'b0; in_ack=1'b0; sbit=0; wbyte=wbyte+1;")
        A("     end else if(sbit==4'd8) begin")
        A("      in_ack=1;")
        A("      if(pdata[wbyte[3:0]]==1'b0) begin")
        A("       peer_oe[1]=1'b1; peer_val[1]=1'b0;")
        A(f'       $display("ACKS {lab}=%0d resp=0", wbyte);')
        A("      end else begin")
        A("       peer_oe[1]=1'b0;")
        A(f'       $display("ACKS {lab}=%0d resp=1", wbyte);')
        A("      end")
        sb = peer.get("stretch_byte")
        if sb is not None:
            A(f"      if(wbyte=={sb} && !stretch_off) begin")
            A("       stretch_off=1'b1;   // one-shot: only the first occurrence stretches")
            A("       peer_oe[0]=1'b1; peer_val[0]=1'b0; stretch_active=1;")
            A(f"       stretch_t0 = $time + {peer['stretch_ticks']}*50;")
            A(f'       $display("STRETCH {lab} byte=%0d ticks=%0d", wbyte, {peer["stretch_ticks"]});')
            A("      end")
        A("      end")
    else:
        A("     if(fcl==4'd0) begin")
        A("      fcl=4'd1;")
        A("      peer_oe[1]=1'b1; peer_val[1]=pdata[rbyte[3:0]][7];")
        A(f'      $display("DRV {lab}=%0d b=%b", rbyte*8+7, pdata[rbyte[3:0]][7]);')
        A("     end else if(fcl>=4'd1 && fcl<=4'd7) begin")
        A("      fcl=fcl+1; rbit=rbit-1;")
        A("      peer_oe[1]=1'b1; peer_val[1]=pdata[rbyte[3:0]][rbit];")
        A(f'      $display("DRV {lab}=%0d b=%b", rbyte*8+rbit, pdata[rbyte[3:0]][rbit]);')
        A("     end else if(fcl==4'd8) begin")
        A("      fcl=4'd9; peer_oe[1]=1'b0;   // NACK slot: release SDA (DUT NACKs: SDA High)")
        A("     end else if(fcl==4'd10) begin")
        A("      if(rbyte<ntot) begin")
        A("       fcl=4'd1; peer_oe[1]=1'b1; peer_val[1]=pdata[rbyte[3:0]][7];")
        A(f'       $display("DRV {lab}=%0d b=%b", rbyte*8+7, pdata[rbyte[3:0]][7]);')
        A("      end")
        A("     end")
    A("    end")
    A("   end")
    A("   end")
    A("  end")
    A("  if(scl_p !== raw_pins[0]) scl_p=raw_pins[0];")
    A(" end")
    return L


import re as _re


def _suffix(lines, privs, lab):
    """Rename a peer's private module-scope variables with a per-label
    suffix so multiple peer instances can coexist in one TB."""
    out = []
    for ln in lines:
        for p in sorted(privs, key=len, reverse=True):
            ln = _re.sub(r"(?<![A-Za-z0-9_])" + _re.escape(p) + r"(?![A-Za-z0-9_])",
                         p + "_" + lab, ln)
        out.append(ln)
    return out


I2C_PRIVS = ["pdata", "sreg", "sbit", "fcl", "wbyte", "rbyte", "rbit", "nackn",
             "started", "in_ack", "await_fall", "scl_p", "sda_p", "nstart",
             "nstop", "stretch_active", "stretch_t0", "stretch_off", "capn",
             "ntot"]
SPI_PRIVS = ["miso_arr", "gbyte", "dcnt", "sreg", "sbit_r", "cs_low",
             "cs_prev", "gap_q", "fallc", "risec", "capidx"]


def peer_block(peer):
    t = peer["type"]
    lab = peer.get("label", "p")
    if t in ("tx_capture", "rx_drive"):
        return uart_peer(peer)
    if t == "spi_slave":
        return _suffix(spi_peer(peer), SPI_PRIVS, lab)
    if t == "i2c_target":
        return _suffix(i2c_peer(peer), I2C_PRIVS, lab)
    raise ValueError(f"unknown peer type {t}")


# ---------------------------------------------------------------- header
def header(name, peers, dut_mod="g303_nibble_host"):
    L = []
    A = L.append
    A(f"// auto-generated G4.04 protocol-switching TB for {name}")
    A("`timescale 1ns/1ps")
    A("module tb;")
    A(" reg clk=0; always #25 clk=~clk;")
    A(" reg rst_n=0;")
    A(" reg ena=1;")
    A(" reg [3:0] hnib=0; reg hvalid=0, rready=0, hstop=0;")
    A(" wire [7:0] uo; wire hready=uo[4]; wire rvalid=uo[5]; wire [3:0] rnib=uo[3:0];")
    A(" wire alert=uo[7];")
    A(" wire [7:0] pin_value, pin_oe;   // DUT outputs - never assigned procedurally")
    A(" reg [7:0] peer_val=8'h00, peer_oe=8'h00;")
    A(" reg [7:0] pin_od_mode=8'h00;   // per-pin: 1 = open-drain pad, 0 = push-pull")
    A(" reg [7:0] observed_pins_g=8'h00;   // posedge-sampled pad observation")
    A(" wire running, done, fault; wire [7:0] reason;")
    A(" wire [4:0] consumed_tx, rx_count; wire [20:0] run_ticks;")
    A(" wire [7:0] raw_pins;")
    A(" genvar g;")
    A(" generate for(g=0; g<8; g=g+1) begin: plines")
    A("  assign raw_pins[g] = pin_od_mode[g]")
    A("    ? (((pin_oe[g] && !pin_value[g]) || (peer_oe[g] && !peer_val[g])) ? 1'b0 : 1'b1)")
    A("    : (((pin_oe[g] && peer_oe[g]) ? 1'bx : (pin_oe[g] ? pin_value[g] : (peer_oe[g] ? peer_val[g] : 1'b1))));")
    A(" end endgenerate")
    A(" always @(posedge clk) observed_pins_g<=raw_pins;")
    A(f" {dut_mod} #(.IMAGE_BYTES(256)) dut(")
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
    for p in peers:
        lab = p.get("label", "p")
        A(f" reg en_{lab}=0;")
        A(f" reg peerd_{lab}=0;")
    return L


def main_block(spec, peers=None):
    items = spec["items"]
    peers = peers or []
    def _fb(it):
        f = bytearray(frame_bytes(int(it["op"], 16) if isinstance(it["op"], str) else it["op"],
                                  it["payload"]))
        if it.get("corrupt_crc"):
            f[-1] ^= 0xFF
        if it.get("crc_flip_bit") is not None:
            f[-2] ^= (1 << int(it["crc_flip_bit"]))   # H5: single CRC-bit fault
        return bytes(f)
    frames = [_fb(it) if it["type"] == "frame" else None for it in items]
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
    A(f'  $dumpfile("{vcd}"); $dumpvars(1, tb.raw_pins, tb.pin_value, tb.pin_oe, tb.peer_oe, tb.peer_val, tb.observed_pins_g, tb.uo, tb.hready, tb.rvalid, tb.rnib, tb.hnib, tb.hvalid, tb.alert, tb.pin_od_mode, tb.rst_n, tb.ena);')
    A("  rst_n=0; repeat(8) @(negedge clk); rst_n=1; repeat(4) @(negedge clk);")
    A("  hvalid=0; rready=0; hstop=0; hnib=0; ena=1; rflag=0;")
    A("  // pin_value/pin_oe are DUT outputs - never assigned procedurally (iverilog quirk)")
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
        elif ty == "wait_running":
            lab = item.get("label", "wr")
            bound = int(item.get("bound", 5000))
            L.append(f"  begin : wr_{lab}")
            L.append(f"   t=0; wt=0; while(running !== 1'b1 && wt<{bound}) begin @(negedge clk); wt=wt+1; t=t+1; end")
            L.append(f'   $display("RUNWAIT {lab} tick=%0d running=%b", t, running);')
            L.append("  end")
        elif ty == "delay":
            L.append(f"  repeat({int(item['ticks'])}) @(negedge clk);")
        elif ty == "set_flag":
            L.append(f"  {item['name']}=1'b1;")
        elif ty == "reset_mid":
            lab = item.get("label", "rm")
            L.append(f"  begin : r_{lab}")
            L.append(f"   rst_n=0; repeat({int(item['ticks'])}) @(negedge clk); rst_n=1;")
            L.append(f'   $display("RESETMID {lab} ticks={int(item["ticks"])}");')
            L.append("   repeat(8) @(negedge clk);")
            L.append("  end")
        elif ty == "peer_on":
            lab = item["peer"]
            L.append(f"  en_{lab}=1'b1;")
        elif ty == "peer_off":
            lab = item["peer"]
            L.append(f"  en_{lab}=1'b0;")
        elif ty == "pinmode":
            L.append(f"  pin_od_mode=8'h{int(item['od'], 16) if isinstance(item['od'], str) else item['od']:02x};")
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


def build(spec, out_tb):
    peers = spec.get("peers", [])
    L = header(spec["name"], peers, spec.get("dut_mod", "g303_nibble_host"))
    L.extend(main_block(spec, peers))
    for p in peers:
        L.extend(peer_block(p))
    L.append("endmodule")
    out_tb.write_text("\n".join(L) + "\n")
    return out_tb
