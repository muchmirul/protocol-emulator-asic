#!/usr/bin/env python3
"""G3.03 nibble-host testbench generator.

Usage: gen_tb_nibble.py CASE.json OUT_TB.sv [OUT_PLAN.json]

Generates a Verilog testbench that instantiates g303_nibble_host
(contains the frozen g2_c128 core) and drives the G1.03 nibble
request/response interface with a precomputed frame list:
  * one nibble accepted per clock, low nibble first,
  * H_VALID/H_READY and R_READY/R_VALID handshakes,
  * CRC16 (CCITT-FALSE) checked in the TB on every response,
  * first-R_VALID budget measured per frame,
  * DISCOVER payload and STATUS payload checked against expected bytes,
  * READ_RX result bytes printed for the runner,
  * physical STOP (ui_in[6]) sequences, mid-frame STOP, response hold
    (no-progress link block), early-frame (second frame before drain)
    probe, and reset-release phasing check.
The case's image (v1 .img) is read by the generator; WRITE_IMAGE frames
carry the row bytes and BEGIN_IMAGE carries the envelope
(architecture_id 0xC128, format rev 1, length, entry, image CRC, pin
masks). No backdoor memory access: the core is loaded only through the
nibble host (G3 rule).

tb_plan.json (3rd arg) carries the expectations the runner checks.
"""
import hashlib
import json
import sys
from pathlib import Path

ARCH_ID = 0xC128
FMT_REV = 1
OP = {"discover": 0x00, "status": 0x01, "recover": 0x02, "begin": 0x10,
      "write": 0x11, "commit": 0x12, "arm": 0x20, "start": 0x21,
      "read_rx": 0x22, "stop": 0x7F}
OPCLASS_BUDGET = {0x11: 256, 0x12: 512}   # others: 16
DISC_EXPECT = [0x01, 0x28, 0xC1, 0x01, 0x00, 0x01, 0x10, 0x10, 0x18,
               0x00, 0xD0, 0x31, 0x01, 0x80, 0x84, 0x1E, 0x00,
               0xF0, 0x55, 0x00, 0x00, 0x01, 0x00]
FLAG_BITS = {"no_response": 1, "hold": 2, "midstop": 4, "early": 8,
             "disc_check": 32, "stat_check": 64, "rx_check": 128}


def crc16(data):
    c = 0xFFFF
    for b in data:
        for i in range(7, -1, -1):
            c = ((c << 1) ^ 0x1021) if (c >> 15) ^ ((b >> i) & 1) else (c << 1)
            c &= 0xFFFF
    return c


def frame_bytes(op, payload):
    raw = bytes([op, len(payload)]) + payload
    c = crc16(raw)
    return raw + bytes([c & 0xFF, c >> 8])


def parse_img(data):
    if len(data) < 7 or data[0] != 1:
        raise ValueError("not an image v1 file")
    n = data[1]
    nb = data[2] | (data[3] << 8)
    if nb != n * 16 or len(data) != 7 + nb:
        raise ValueError("bad image v1 file")
    return {"row_count": n, "image_bytes": data[7:],
            "entry_row": data[4], "tx_count": data[5], "rx_capacity": data[6]}


def build_frames(case, img):
    env = case.get("env", {})
    tx = case.get("tx", [])
    rx_cap = case.get("rx_cap", 16)
    img_bytes = img["image_bytes"]
    entry = case.get("entry_row", img.get("entry_row", 0))
    allow = int(env.get("drive_allow", "0x00"), 16)
    od = int(env.get("open_drain", "0x00"), 16)
    oe = int(env.get("initial_oe", "0x00"), 16)
    val = int(env.get("initial_value", "0x00"), 16)
    frames = []

    def add(name, payload, st=0, length=None, flags=()):
        payload = bytes(payload)
        raw = frame_bytes(OP[name], payload)
        if length is None:
            if name == "discover":
                length = 23
            elif name == "status":
                length = 16
            elif name == "read_rx":
                length = payload[1]
            else:
                length = 0
        frames.append({"name": name, "bytes": raw, "exp_status": st,
                       "exp_len": length, "flags": set(flags)})

    def begin_payload(arch=ARCH_ID, fmt=FMT_REV, length=None, entry_off=None,
                      crc=None, al=None, o=None, o_e=None, v=None):
        L = length if length is not None else len(img_bytes)
        E = entry_off if entry_off is not None else entry * 16
        C = crc if crc is not None else crc16(img_bytes)
        return bytes([arch & 0xFF, arch >> 8, fmt, L & 0xFF, L >> 8,
                      E & 0xFF, E >> 8, C & 0xFF, C >> 8,
                      al if al is not None else allow,
                      o if o is not None else od,
                      o_e if o_e is not None else oe,
                      v if v is not None else val])

    for step in case["script"]:
        cmd = step["cmd"]
        st = step.get("st", 0)
        if cmd == "discover":
            add("discover", (), st, flags={"disc_check"})
        elif cmd == "status":
            add("status", (), st, flags={"stat_check"})
        elif cmd == "recover":
            add("recover", (), st)
        elif cmd == "begin":
            bp = {k: step[k] for k in ("arch", "fmt", "length", "entry_off",
                                       "crc", "al", "o", "o_e", "v") if k in step}
            add("begin", begin_payload(**bp), st)
        elif cmd == "write":
            off = step.get("offset")
            data = step.get("data")
            if off is None:
                chunk = step.get("chunk", 16)
                o = 0
                while o < len(img_bytes):
                    blk = img_bytes[o:o + chunk]
                    add("write", bytes([o & 0xFF, o >> 8]) + blk, 0)
                    o += len(blk)
            else:
                add("write", bytes([off & 0xFF, off >> 8]) + bytes(data), st)
        elif cmd == "commit":
            add("commit", (), st)
        elif cmd == "arm":
            k = step.get("tx_count", len(tx))
            cap = step.get("rx_cap", rx_cap)
            txb = step.get("tx", tx)
            add("arm", bytes([k, cap]) + bytes(txb[:k]), st)
        elif cmd == "start":
            key = step.get("key", [0xC3, 0x3C])
            add("start", bytes(key), st)
        elif cmd == "read_rx":
            add("read_rx", bytes([step["offset"], step["count"]]), st,
                flags={"rx_check"})
        elif cmd == "stop":
            add("stop", (), st)
        elif cmd == "raw":
            raw = bytes(step["bytes"])
            frames.append({"name": "raw", "bytes": raw, "exp_status": st,
                           "exp_len": step.get("exp_len"),
                           "flags": set(step.get("flags", []))})
        else:
            raise ValueError("unknown script cmd %r" % cmd)
    return frames

I2C_PEER = """
// I2C 100 kHz peer: P0=SCL, P1=SDA. Samples SDA on SCL-high cycles 1..8
// of each byte (after a START), drives the slave ACK low between the
// 8th and 9th SCL-high, prints CAP on the following SCL-low, and skips
// the ACK-slot SCL-high. START/STOP counted on SDA transitions while
// SCL is high.
 reg [7:0] sreg=0; reg [3:0] nd=0; reg state=0, started=0, stopped=0, sda_p=0, skip=0;
 reg [4:0] nstart=0, nstop=0;
 initial begin started=0; stopped=0; sda_p=1'b0; nd=0; state=0; skip=0; nstart=0; nstop=0; end
 always @(raw_pins[0]) begin
  if(started && !stopped && raw_pins[0]!==1'bx) begin
   if(raw_pins[0]) begin
    if(skip) skip=0;
    else if(state==0 && nd<8) begin nd=nd+1; if(nd<=8) sreg={sreg[6:0],raw_pins[1]}; end
   end else begin
    if(state==0 && nd==8) begin peer_oe[1]=1'b1; peer_value[1]=1'b0; state=1; end
    else if(state==1) begin $display("CAP %0d=%02x",capidx,sreg); peer_oe[1]=1'b0; state=0; nd=0; sreg=0; skip=1; capidx=capidx+1; end
   end
  end
 end
 always @(raw_pins[1]) begin
  if(raw_pins[0]===1'b1) begin
   if(raw_pins[1]===1'b0 && sda_p===1'b1) begin started=1; stopped=0; nd=0; sreg=0; state=0; nstart=nstart+1; $display("PEER START #%0d",nstart); end
   else if(raw_pins[1]===1'b1 && sda_p===1'b0 && started) begin stopped=1; nstop=nstop+1; $display("PEER STOP #%0d",nstop); end
  end
  if(sda_p!==raw_pins[1]) sda_p=raw_pins[1];
 end
"""

SPI_PEER = """
 reg sclk_p=1'b0; reg [7:0] sreg=0; reg [3:0] ns=0;
 always @(posedge clk) begin
  if(raw_pins[0] && !sclk_p && !raw_pins[3]) begin
   sreg={sreg[6:0],raw_pins[1]};
   ns=ns+1;
   if(ns==8) begin $display("CAP %0d=%02x",capidx,sreg); capidx=capidx+1; sreg=8'h00; ns=4'd0; end
  end
  sclk_p=raw_pins[0];
 end
"""

UART_PEER = """
// UART peer, 174 ticks/bit: bit k sampled 398+174*k ticks after the
// start-bit falling edge (mid-bit k), stop bit sampled at uct 1750.
 reg p0_p=1'b1; reg [7:0] ureg=0; reg [3:0] uidx=0; reg uactive=0; reg [16:0] uct=0;
 always @(posedge clk) begin
  if(!uactive) begin
   if(p0_p && !raw_pins[0]) begin uactive=1; uidx=4'd0; uct=17'd0; ureg=8'h00; end
  end else begin
   uct=uct+17'd1;
   if(uidx<8 && uct==16'd398 + 16'd174*uidx) begin ureg={ureg[6:0],raw_pins[0]}; uidx=uidx+1; end
   if(uct==16'd1750) begin $display("CAP %0d=%02x stop=%b",capidx,ureg,raw_pins[0]); capidx=capidx+1; uactive=0; end
  end
  p0_p=raw_pins[0];
 end
"""

TB_TEMPLATE_A = """`timescale 1ns/1ps
// G3.03 nibble-host testbench (generated by common/gen_tb_nibble.py).
// Case: @NAME@
// DUT: g303_nibble_host #(.IMAGE_BYTES(256)) containing the frozen g2_c128.
// Host interface: G1.03 wire revision 1 nibble request/response.
module tb;
 reg clk=0; always #25 clk=~clk;
 reg rst_n=0;
 reg [3:0] hnib=0; reg hvalid=0, rready=0, hstop=0;
 wire [7:0] uo; wire hready=uo[4]; wire rvalid=uo[5]; wire [3:0] rnib=uo[3:0];
 wire alert=uo[7]; wire runind=uo[6];
 reg [7:0] pin_value, pin_oe; reg [7:0] observed_pins=0;
 wire running, done, fault; wire [7:0] reason;
 wire [4:0] consumed_tx, rx_count; wire [20:0] run_ticks;
 reg [7:0] tb_oe=8'h00, tb_value=8'h00;
 reg [7:0] peer_oe=0; reg [7:0] peer_value=0;
 integer capidx=0;
 tri [7:0] raw_pins;
 genvar g;
 generate for(g=0;g<8;g=g+1) begin: lines
  pullup(raw_pins[g]);
  assign raw_pins[g]=pin_oe[g]?pin_value[g]:1'bz;
  assign raw_pins[g]=tb_oe[g]?tb_value[g]:1'bz;
  assign raw_pins[g]=peer_oe[g]?peer_value[g]:1'bz;
 end endgenerate
 always @(posedge clk) observed_pins<=raw_pins;
 g303_nibble_host #(.IMAGE_BYTES(256)) dut(
  .clk(clk), .rst_n(rst_n), .ena(1'b1),
  .ui_in({1'b0, hstop, rready, hvalid, hnib}),
  .uo_out(uo), .pin_value(pin_value), .pin_oe(pin_oe), .observed_pins(observed_pins),
  .running(running), .done(done), .fault(fault), .reason(reason),
  .consumed_tx(consumed_tx), .rx_count(rx_count), .run_ticks(run_ticks));

 function [15:0] crc16f;
  input [247:0] data;
  input [4:0] nb;
  integer i, b;
  reg [15:0] c;
  begin
   c = 16'hFFFF;
   for(i=0;i<nb;i=i+1) begin
    for(b=7;b>=0;b=b-1)
     c = (c[15] ^ data[8*i + 7 - b]) ? (c << 1) ^ 16'h1021 : (c << 1);
   end
   crc16f = c;
  end
 endfunction

 reg [223:0] fdata [0:@NFR1@];
 initial begin
@FDATA@
 end
 reg [5:0] fcnt [0:@NFR1@];
 initial begin
@FCNT@
 end
 reg [7:0] fexp_stat [0:@NFR1@];
 initial begin
@FSTAT@
 end
 reg [5:0] fexp_len [0:@NFR1@];
 initial begin
@FLEN@
 end
 reg [7:0] fflags [0:@NFR1@];
 initial begin
@FFLAGS@
 end
 reg [7:0] fstatidx [0:@NFR1@];
 initial begin
@FSTIDX@
 end
 reg [7:0] fmid [0:@NFR1@];
 initial begin
@FMID@
 end
 reg [31:0] fhold [0:@NFR1@];
 initial begin
@FHOLD@
 end
 reg [7:0] disc_exp [0:22];
 initial begin
  {disc_exp[0],disc_exp[1],disc_exp[2],disc_exp[3],disc_exp[4],disc_exp[5],disc_exp[6],
   disc_exp[7],disc_exp[8],disc_exp[9],disc_exp[10],disc_exp[11],disc_exp[12],
   disc_exp[13],disc_exp[14],disc_exp[15],disc_exp[16],disc_exp[17],disc_exp[18],
   disc_exp[19],disc_exp[20],disc_exp[21],disc_exp[22]} = @DISC@;
 end
@STAT_ARRS@
@TBEV_DECLS@
 task send_nib(input [3:0] n);
  integer cw;
  begin
   hnib=n; hvalid=1;
   cw=0;
   @(negedge clk);
   while(!hready && cw<100) begin @(negedge clk); cw=cw+1; end
   @(posedge clk);
  end
 endtask
 task recv_nib(output [3:0] n);
  integer cw;
  begin
   rready=1;
   cw=0;
   @(negedge clk);
   while(!rvalid && cw<2000) begin @(negedge clk); cw=cw+1; end
   n=rnib;
   @(posedge clk);
  end
 endtask
 task recv_byte(output [7:0] by);
  reg [3:0] lo, hi;
  begin
   recv_nib(lo); recv_nib(hi);
   by={hi,lo};
  end
 endtask
 task phys_stop(input integer cyc);
  integer c;
  begin
   hvalid=0;
   hstop=1;
   for(c=0;c<cyc;c=c+1) @(negedge clk);
   hstop=0;
   @(negedge clk);
  end
 endtask
"""

TB_TEMPLATE_B = """
 integer f, b, cwc, m, i, t, wt;
 reg [7:0] byt;
 reg [223:0] fr;
 reg [7:0] rop, rlenb, rstat;
 reg [7:0] res [0:23];
 reg [255:0] body;
 reg [15:0] rcrc;
 reg [9:0] budget;
 reg r1, r2, r3, r4;
 reg sent_all;
 initial begin
  $dumpfile("trace.vcd"); $dumpvars(0, tb);
  // reset: hold >=200ns and >=4 rising edges
  rst_n=0; repeat(6) @(negedge clk);
  rst_n=1;
  r1=hready; @(posedge clk);
  r2=hready; @(posedge clk);
  r3=hready; @(posedge clk);
  r4=hready; @(posedge clk);
  $display("RESETPHASE %b %b %b %b", r1, r2, r3, r4);
  for(f=0;f<@NFR@;f=f+1) begin
   if(fflags[f] & 8) begin
    // early-frame probe: offer first nibble while frame f-1 response is pending
    fr=fdata[f] >> (8*27); byt=fr[7:0];
    hnib=byt[3:0]; hvalid=1;
    cwc=0;
    @(negedge clk);
    while(!hready && cwc<64) begin @(negedge clk); cwc=cwc+1; end
    if(hready) begin @(posedge clk); $display("EARLY f=%0d ok=1", f); end
    else $display("EARLY f=%0d ok=0", f);
    hvalid=0;
    recv_resp(f-1, fstatidx[f-1]);
   end
   b=0; sent_all=1;
   while(b<fcnt[f] && sent_all) begin
    fr=fdata[f] >> (8*(27-b)); byt=fr[7:0];
    if((fflags[f] & 4) && (2*b + 1) >= fmid[f]) begin
     hvalid=0;
     $display("MIDSTOP f=%0d after_nib=%0d", f, 2*b);
     phys_stop(2);
     sent_all=0;
    end
    if((fflags[f] & 1) && alert && !hready) begin
     hvalid=0;
     sent_all=0;
    end
    if(sent_all) begin
     send_nib(byt[3:0]);
     send_nib(byt[7:4]);
    end
    b=b+1;
   end
   if(sent_all) begin
   if(fflags[f] & 1) begin
    cwc=0;
    while(cwc<200 && !(!hready && alert)) begin @(negedge clk); cwc=cwc+1; end
    if(!hready && alert) begin
     $display("LINKBLOCK f=%0d", f);
     phys_stop(2);
    end else $display("LINKALIVE f=%0d", f);
   end else if(fflags[f] & 2) begin
    cwc=0;
    while(cwc<fhold[f]) begin @(negedge clk); cwc=cwc+1; end
    if(!hready && alert) begin
     $display("LINKBLOCK f=%0d", f);
     phys_stop(2);
    end else begin
     $display("LINKALIVE f=%0d", f);
     recv_resp(f, fstatidx[f]);
    end
   end else begin
    recv_resp(f, fstatidx[f]);
   end
   end
  end
  t=0; wt=0;
  while(!(done||fault) && wt<@BOUND@) begin
   @(negedge clk); wt=wt+1;
   if(running) t=t+1;
@TBEV@
  end
  $display("TERMINAL done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d",done,fault,reason,run_ticks,consumed_tx,rx_count);
  @PEERSUM@
  $finish;
 end
 task recv_resp(input integer idx, input integer sidx);
  begin
   cwc=0;
   @(negedge clk);
   while(!rvalid && cwc<700) begin @(negedge clk); cwc=cwc+1; end
   budget=cwc[9:0];
   recv_byte(rop); recv_byte(rlenb); recv_byte(rstat);
   for(i=0;i<24;i=i+1) begin
    if(i<rlenb[4:0]) recv_byte(res[i]);
    else res[i]=8'h00;
   end
   recv_byte(byt);
   body={{32'h0, res[22], res[21], res[20], res[19], res[18], res[17], res[16],
          res[15], res[14], res[13], res[12], res[11], res[10], res[9], res[8],
          res[7], res[6], res[5], res[4], res[3], res[2], res[1], res[0]}, rstat, rlenb, rop};
   rcrc=crc16f(body[255:8], 3'd3 + rlenb[4:0]);
   m=(rcrc[7:0]==byt) ? 1 : 0;
   $display("RESP f=%0d op=%02x len=%0d status=%02x crcok=%b lenok=%b statok=%b budget=%0d",
            idx, rop, rlenb, rstat, m, (rlenb==fexp_len[idx]), (rstat==fexp_stat[idx]), budget);
   if(fflags[idx] & 32) begin
    m=1;
    for(i=0;i<23;i=i+1) if(res[i]!=disc_exp[i]) m=0;
    $display("DISC_OK %b", m);
   end
   if(fflags[idx] & 64) begin
    m=1;
    for(i=0;i<16;i=i+1) if(stat_mask[sidx][i] && res[i]!=stat_exp[sidx][i]) m=0;
    $display("STAT_OK %b", m);
   end
   if(fflags[idx] & 128) begin
    for(i=0;i<rlenb[4:0];i=i+1) $display("RXREAD %0d=%02x", i, res[i]);
   end
   rready=0;
  end
 endtask
@PEER@
endmodule
"""


def main():
    spec = json.load(open(sys.argv[1]))
    out_tb = sys.argv[2]
    out_plan = sys.argv[3] if len(sys.argv) > 3 else None
    repo = Path(__file__).resolve().parents[4]

    img_data = (repo / spec["image_file"]).read_bytes() if spec.get("image_file") \
        else bytes(spec["image_bytes"])
    img = parse_img(img_data)
    frames = build_frames(spec, img)
    n = len(frames)

    fdata = "\n".join("      fdata[%d]=224'h%056x;" % (i, int.from_bytes(fr["bytes"].ljust(28, b"\0"), "big"))
                       for i, fr in enumerate(frames))
    fcnt = "\n".join("      fcnt[%d]=6'd%d;" % (i, len(fr["bytes"])) for i, fr in enumerate(frames))
    fstat = "\n".join("      fexp_stat[%d]=8'd%d;" % (i, fr["exp_status"]) for i, fr in enumerate(frames))
    flen = "\n".join("      fexp_len[%d]=6'd%d;" % (i, fr["exp_len"]) for i, fr in enumerate(frames))
    fflags = "\n".join("      fflags[%d]=8'd%d;" % (i, sum(b for k, b in FLAG_BITS.items() if k in fr["flags"]))
                        for i, fr in enumerate(frames))

    # STATUS expectations, one pair per stat_check frame
    stat_expect = spec.get("stat_expect", [])
    si = 0
    stat_pairs = []
    for fr in frames:
        if "stat_check" in fr["flags"]:
            exp = stat_expect[si] if si < len(stat_expect) else [None] * 16
            mask = [1 if e is not None else 0 for e in exp]
            expb = [0 if e is None else int(e) for e in exp]
            si += 1
            stat_pairs.append((expb, mask))

    def concat_lhs(name, idx):
        terms = [name + "[%d][%d]" % (idx, j) for j in range(15, -1, -1)]
        return "{%s}" % ",".join(terms)

    ns = max(1, len(stat_pairs))
    stat_lines = []
    stat_lines.append(" reg [7:0] stat_exp [0:%d] [0:15];" % (ns - 1))
    stat_lines.append(" reg [7:0] stat_mask [0:%d] [0:15];" % (ns - 1))
    stat_lines.append(" initial begin")
    for k, (expb, mask) in enumerate(stat_pairs):
        stat_lines.append("  %s = {%s};" % (concat_lhs("stat_exp", k),
                                            ",".join("8'h%02x" % b for b in expb)))
        stat_lines.append("  %s = {%s};" % (concat_lhs("stat_mask", k),
                                            ",".join("8'h%02x" % b for b in mask)))
    stat_lines.append(" end")
    stat_arrs = "\n".join(stat_lines)

    # per-frame stat index
    fstatidx = "\n".join(
        "      f=%d: 8'd%d" % (i, si_i if fr["flags"] & {"stat_check"} else 0)
        for i, fr, si_i in zip(range(n), frames,
                               [v for v in (list(range(n)) * 2)]))
    # (placeholder; rebuilt below with correct indices)
    idx_by_frame = [0] * n
    k = 0
    for i, fr in enumerate(frames):
        if "stat_check" in fr["flags"]:
            idx_by_frame[i] = k
            k += 1
    fstatidx = "\n".join("      fstatidx[%d]=8'd%d;" % (i, idx_by_frame[i]) for i in range(n))

    fmid = "\n".join("      fmid[%d]=8'd%d;" % (i, spec.get("midstop_nibble", 0)) for i in range(n))
    fhold = "\n".join("      fhold[%d]=32'd%d;" % (i, spec.get("hold_cycles", 0)) for i in range(n))

    tb_events = spec.get("tb_events", [])
    tbev = "\n".join(
        "   if(t==%d && !tbf%d) begin tbf%d=1; tb_oe[%d]=%d; tb_value[%d]=%d; end%s"
        % (ev["at"], k2, k2, ev["pin"], ev.get("oe", 1), ev["pin"], ev.get("value", 0),
           (("\n   if(t==%d && !tbr%d) begin tbr%d=1; tb_oe[%d]=0; tb_value[%d]=0; end"
             % (ev["until"], k2, k2, ev["pin"], ev["pin"])) if ev.get("until") else ""))
        for k2, ev in enumerate(tb_events)) or "   ;"
    tbev_decls = "\n".join(" reg tbf%d=0, tbr%d=0;" % (k2, k2) for k2 in range(len(tb_events)))

    peer = spec.get("peer")
    peer_code = {"i2c100": I2C_PEER, "spi0": SPI_PEER, "uart174": UART_PEER}.get(peer or "", "")
    if peer and not peer_code:
        raise ValueError("unknown peer %r" % peer)
    if peer == "i2c100":
        peersum = '$display("PEER bytes=%d starts=%d stops=%d",capidx,nstart,nstop);'
    elif peer:
        peersum = '$display("PEER bytes=%d",capidx);'
    else:
        peersum = ";"

    sv = TB_TEMPLATE_A + TB_TEMPLATE_B
    disc_init = ",".join("8'h%02x" % b for b in DISC_EXPECT)
    for k_, v_ in {"@NAME@": spec.get("name", "?"), "@NFR@": str(n),
                   "@NFR1@": str(n - 1), "@FDATA@": fdata, "@FCNT@": fcnt,
                   "@FSTAT@": fstat, "@FLEN@": flen, "@FFLAGS@": fflags,
                   "@FSTIDX@": fstatidx, "@FMID@": fmid, "@FHOLD@": fhold,
                   "@STAT_ARRS@": stat_arrs, "@TBEV_DECLS@": tbev_decls,
                   "@TBEV@": tbev, "@BOUND@": str(spec.get("ticks_bound", 20000)),
                   "@PEERSUM@": peersum, "@PEER@": peer_code,
                   "@DISC@": "{" + disc_init + "}"}.items():
        sv = sv.replace(k_, v_)
    open(out_tb, "w").write(sv)

    if out_plan:
        plan = {"name": spec.get("name"), "n_frames": n,
                "frames": [{"idx": i, "name": fr["name"],
                            "op": OP.get(fr["name"]),
                            "nbytes": len(fr["bytes"]),
                            "exp_status": fr["exp_status"],
                            "exp_len": fr["exp_len"],
                            "flags": sorted(fr["flags"]),
                            "budget": OPCLASS_BUDGET.get(OP.get(fr["name"], 0), 16)}
                           for i, fr in enumerate(frames)],
                "image_sha256": hashlib.sha256(img["image_bytes"]).hexdigest(),
                "image_row_count": img["row_count"]}
        json.dump(plan, open(out_plan, "w"), indent=1)


if __name__ == "__main__":
    main()
