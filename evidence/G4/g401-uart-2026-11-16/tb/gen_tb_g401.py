#!/usr/bin/env python3
"""G4.01 UART program TB generator (B16 stack: G1.03 nibble frames ->
g303_nibble_host -> g2_c128 -> pins).

Pin model: tri net per uio pin with external pullup; the DUT drives it when
pin_oe=1; the TB peer drives it via peer_oe/peer_val when the DUT releases
(both driving = X, correct electrical conflict, never happens in these
scenarios). The DUT observes the resolved net (posedge-sampled) as
observed_pins, exactly as on a real pad.

Reuses the proven G3.05 nibble-master core (frame_block, crc16f,
send_nib/recv_byte). UART peers run in their own initial blocks:
  * tx_capture: decodes N bytes off the pin (174-tick grid, start-bit
    detection, framing flags) — concurrent with the run;
  * rx_drive: waits for RUN entry, then drives N bytes (8N1 MSB-first,
    174-tick bit, inter-byte gap, per G1.02 U-RX envelope).
Scenario spec JSON: {"name": str, "items": [ {type: frame|wait_terminal|
  reset_mid|pin_probe}, ... ], "peers": [ {type: tx_capture|rx_drive,
  pin, count|data, bit, gap, start_delay, label} ], "expect": {...}}
Emitted log lines (parsed by check_g401.py):
  FRAME <i> status=<2h> len=<2h> result=<46h> crcok=<b>
  BUDGET <i> cyc=<d> lim=<d> ok=<b>
  RUNSTART tick=<d>
  WAITEND <label> wt=<d> running=<b> done=<b> fault=<b> ticks=<d> tx=<d> rx=<d> reason=<2h>
  CAP <label>=<k> sr=<2h> stop=<b>
  UARTDONE <label> count=<d> fe=<d>
  TXDRIVE <label>=<k> b=<2h>
  UARTTXDONE <label> count=<d>
  PIN <label> oe=<2h> val=<2h> raw=<8b> run=<b> alert=<b> hrdy=<b> rval=<b>
  RESETMID <label> ticks=<d>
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
    a("   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};")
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
    A(f"// auto-generated G4.01 UART TB for {name}")
    A("`timescale 1ns/1ps")
    A("module tb;")
    A(" reg clk=0; always #25 clk=~clk;")
    A(" reg rst_n=0;")
    A(" reg ena=1;")
    A(" reg [3:0] hnib=0; reg hvalid=0, rready=0, hstop=0;")
    A(" wire [7:0] uo; wire hready=uo[4]; wire rvalid=uo[5]; wire [3:0] rnib=uo[3:0];")
    A(" wire alert=uo[7];")
    A(" reg [7:0] pin_value, pin_oe;")
    A(" reg [7:0] peer_val=8'h00, peer_oe=8'h00;   // external pin driver (peer)")
    A(" reg [7:0] observed_pins_g=8'h00;   // posedge-sampled pad observation (uio_in path)")
    A(" wire running, done, fault; wire [7:0] reason;")
    A(" wire [4:0] consumed_tx, rx_count; wire [20:0] run_ticks;")
    A(" wire [7:0] raw_pins;   // released pad = 1'b1 (pulled up); iverilog pullup+tri-vector bug (X) avoided")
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
    A(" reg [183:0] dispvec;")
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
    A(f'  $dumpfile("{vcd}"); $dumpvars(1, tb.raw_pins, tb.pin_value, tb.pin_oe, tb.peer_oe, tb.peer_val, tb.observed_pins_g, tb.uo, tb.hready, tb.rvalid, tb.rnib, tb.hnib, tb.hvalid, tb.alert, tb.running, tb.done, tb.fault, tb.reason, tb.consumed_tx, tb.rx_count, tb.rst_n, tb.ena);')
    A("  rst_n=0; repeat(8) @(negedge clk); rst_n=1; repeat(4) @(negedge clk);")
    A("  hvalid=0; rready=0; hstop=0; hnib=0; ena=1; rflag=0;")
    A("  // pin_value/pin_oe are DUT outputs — never assigned procedurally (iverilog output-to-reg quirk); default 0 is the released state")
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
            L.append(f'   $display("RUNSTART tick=%0d", t);')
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
        elif ty == "pin_probe":
            L.append("  @(negedge clk);")
            lab = item.get("label", "p")
            L.append(f'  $display("PIN {lab} oe=%02x val=%02x raw=%b run=%b alert=%b hrdy=%b rval=%b", pin_oe, pin_value, raw_pins, running, alert, hready, rvalid);')
        else:
            raise ValueError(f"unknown item type {ty}")
    for peer in peers:
        lab = peer.get("label", "p")
        L.append(f"  pwait=0; while(peerd_{lab} !== 1'b1 && pwait<40000) begin @(negedge clk); pwait=pwait+1; end")
    L.append("  @(negedge clk);")
    L.append("  $finish;")
    L.append(" end")
    return L


def peer_block(peer):
    L = []
    A = L.append
    pin = int(peer["pin"])
    lab = peer.get("label", "peer")
    A(f" initial begin : {peer['type']}_{lab}")
    if peer["type"] == "tx_capture":
        # Empirical DUT drive grid (decoded from G4.01 base VCD, 2026-11-16):
        #   start-bit low: [S, S+155)        (drive fall at S, rise 155 later)
        #   data bit k:    [S+155+174k, S+329+174k)   k=0..7
        #   stop high:     [S+1547, S+1721)   (bytes 1+); byte0 stop rises late at S+1642
        #   inter-byte gap: high until next start fall at S+1816 (byte0: S+1873)
        # Sampling: data k at S+242+174k (center); stop at S+1759 (inside stop-or-gap
        # high region for BOTH byte0 and bytes 1+ -> framing flag stays valid).
        count = int(peer["count"])
        bit = int(peer.get("bit", 174))
        max_wait = int(peer.get("max_wait", 0))   # 0 = unbounded
        A(f"   localparam int BIT={bit}; localparam int MAXW={max_wait};")
        A("   integer kk, bii, fw; reg [7:0] sr; reg stopv; integer fecnt; reg dc;")
        A("   fecnt=0; dc=0;")
        A(f"   for(kk=0;kk<{count} && !dc;kk=kk+1) begin")
        if max_wait == 0:
            A(f"    while(raw_pins[{pin}] !== 1'b1) @(posedge clk);  // wait for defined pad (DUT outs X at t=0)")
            A(f"    while(raw_pins[{pin}]) @(posedge clk);           // falling edge = start")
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
        A("    repeat(126) @(negedge clk);  // S+1759.5 = stop (high in stop-or-gap for all bytes)")
        A(f"    stopv=raw_pins[{pin}];")
        A(f'    $display("CAP {lab}=%0d sr=%02x stop=%b", kk, sr, stopv);')
        A("    if(!stopv) fecnt=fecnt+1;")
        if max_wait != 0:
            A("    end")   # else (start found, defined)
            A("    end")   # else (line defined)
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
        hold_after = int(peer.get("hold_after", 0))   # 1: hold Low (break) after last byte
        rel_fault = int(peer.get("release_on_fault", 0))   # 1: release once DUT faults
        bad_stop_at = int(peer.get("bad_stop_at", -1))     # global byte index whose stop bit is driven Low
        wait_flag = peer.get("wait_flag", "")               # main-block flag this peer waits on
        ntot = runs * per
        A(f"   localparam int BIT={bit}; localparam int GAP={gap};")
        A(f"   reg [7:0] txbuf [{ntot-1}:0];")
        A("   integer rk, bk, bii;")
        for i, d in enumerate(data[:ntot]):
            A(f"   txbuf[{i}]={d};")
        if wait_flag:
            A(f"   while({wait_flag} !== 1'b1) @(negedge clk);   // wait for the main block's gate")
        A(f"   for(rk=0;rk<{runs};rk=rk+1) begin")
        A("     while(running === 1'b1) @(negedge clk);   // wait out in-progress run (no-op on first)")
        A("     while(running !== 1'b1) @(negedge clk);   // wait for RUN entry (G1.02: arming = RUN entry); !== guards t=0 X")
        A(f"     repeat({sdel}) @(negedge clk);")
        A(f"     peer_oe[{pin}]=1'b1;")
        A(f"     for(bk=0;bk<{per};bk=bk+1) begin")
        A(f"      peer_val[{pin}]=1'b0;")
        A(f"      repeat(BIT) @(negedge clk);")
        A(f"      for(bii=0;bii<8;bii=bii+1) begin peer_val[{pin}]=txbuf[rk*{per}+bk][7-bii]; repeat(BIT) @(negedge clk); end")
        A(f"      if(rk*{per}+bk=={bad_stop_at}) peer_val[{pin}]=1'b0;   // framing error: stop bit Low")
        A(f"      else peer_val[{pin}]=1'b1;")
        A(f"      repeat(BIT+GAP) @(negedge clk);")
        A(f"      $display(\"TXDRIVE {lab}=%0d b=%02x\", rk*{per}+bk, txbuf[rk*{per}+bk]);")
        A("     end")
        A(f"     if({hold_after}) begin")
        A(f"      peer_val[{pin}]=1'b0;   // hold Low (persistent break) — run must die on limit, not resync")
        if rel_fault:
            A(f"      while(fault !== 1'b1) @(negedge clk);   // wait for the bounded-limit fault")
            A(f"      peer_oe[{pin}]=1'b0; peer_val[{pin}]=1'b1;   // release for the fresh run")
        A(f"     end else begin")
        A(f"      peer_val[{pin}]=1'b1;")
        A(f"      peer_oe[{pin}]=1'b0;")
        A("     end")
        A("   end")
        A(f'   $display("UARTTXDONE {lab} count={ntot}");')
        A(f'   $display("PEERDONE {lab}");')
        A(f"   peerd_{lab}=1'b1;")
    else:
        raise ValueError(f"unknown peer type {peer['type']}")
    A(" end")
    return L


def build(spec, out_tb):
    L = header(spec.get("name", "case"))
    for it in spec.get("items", []):
        if it["type"] == "set_flag":
            L.append(f"reg {it['name']} = 1'b0;")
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
