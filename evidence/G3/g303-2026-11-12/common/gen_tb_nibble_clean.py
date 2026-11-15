#!/usr/bin/env python3
"""G3.03 nibble-host TB generator (clean, minimal).
Case JSON: {name, frames:[{op:"0xNN",payload:[ints]}], wait_terminal, ticks_bound,
            observed, probes(optional), reset_hold}
Emits a Verilog TB that: drives ui_in nibbles, reads uo_out response,
prints FRAME/TERMINAL lines, then $finish.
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

def build(spec, out_tb):
    name = spec.get("name", "case")
    # frames: list of items; each is either a frame {op, payload[, raw]}
    # or a wait marker {wait_terminal: true, ticks_bound: N}
    items = spec["frames"]
    frames = []
    for f in items:
        if "wait" in f:
            frames.append(None)
        elif "raw" in f:
            frames.append(bytes.fromhex(f["raw"]))
        else:
            frames.append(frame_bytes(int(f["op"], 16), f["payload"]))
    real = [f for f in frames if f is not None]
    wait_terminal = spec.get("wait_terminal", True)
    bound = int(spec.get("ticks_bound", 20000))
    maxb = max(len(f) for f in real) if real else 0
    n = len(real)
    L = []
    L.append(f"// auto-generated G3.03 nibble TB for {name}")
    L.append("module tb;")
    L.append(" reg clk=0; always #25 clk=~clk;")
    L.append(" reg rst_n=0;")
    L.append(" reg [3:0] hnib=0; reg hvalid=0, rready=0, hstop=0;")
    L.append(" wire [7:0] uo; wire hready=uo[4]; wire rvalid=uo[5]; wire [3:0] rnib=uo[3:0];")
    L.append(" wire alert=uo[7]; wire runind=uo[6];")
    L.append(" reg [7:0] pin_value, pin_oe; reg [7:0] observed_pins=0;")
    L.append(" wire running, done, fault; wire [7:0] reason;")
    L.append(" wire [4:0] consumed_tx, rx_count; wire [20:0] run_ticks;")
    L.append(" reg [7:0] tb_oe=8'h00, tb_value=8'h00;")
    L.append(" tri [7:0] raw_pins;")
    L.append(" genvar g;")
    L.append(" generate for(g=0;g<8;g=g+1) begin: lines")
    L.append("  pullup(raw_pins[g]);")
    L.append("  assign raw_pins[g]=pin_oe[g]?pin_value[g]:1'bz;")
    L.append("  assign raw_pins[g]=tb_oe[g]?tb_value[g]:1'bz;")
    L.append(" end endgenerate")
    L.append(" always @(posedge clk) observed_pins<=raw_pins;")
    L.append(" g303_nibble_host #(.IMAGE_BYTES(256)) dut(")
    L.append("  .clk(clk), .rst_n(rst_n), .ena(1'b1),")
    L.append("  .ui_in({1'b0, hstop, rready, hvalid, hnib}),")
    L.append("  .uo_out(uo), .pin_value(pin_value), .pin_oe(pin_oe), .observed_pins(observed_pins),")
    L.append("  .running(running), .done(done), .fault(fault), .reason(reason),")
    L.append("  .consumed_tx(consumed_tx), .rx_count(rx_count), .run_ticks(run_ticks));")
    # frame storage: each frame as a 224-bit reg (28 bytes), left-justified (MSB = byte 0)
    L.append(f" reg [223:0] fdata [0:{max(0,n-1)}];")
    L.append(" initial begin")
    fi = 0
    for f in frames:
        if f is None: continue
        val = int.from_bytes(f.ljust(28, b"\0"), "big")
        L.append(f"  fdata[{fi}]=224'h{val:056x};")
        fi += 1
    L.append(" end")
    L.append(f" reg [5:0] fcnt [0:{max(0,n-1)}];")
    L.append(" initial begin")
    fi = 0
    for f in frames:
        if f is None: continue
        L.append(f"  fcnt[{fi}]={len(f)};")
        fi += 1
    L.append(" end")
    L.append(" integer f, b, t, wt;")
    L.append(" reg [7:0] byt;")
    L.append(" reg [223:0] fr;")
    L.append(" reg [3:0] nn;")
    L.append(" reg [7:0] rb0, rb1, rb2, byt2, byt3;")
    L.append(" reg [7:0] resb [0:23];")
    L.append(" reg [247:0] crcvec;")
    L.append(" reg [183:0] dispvec;")
    L.append(" reg [15:0] rcrc;")
    L.append(" function [15:0] crc16f; input [247:0] data; input [4:0] nb; integer i, bb; reg [15:0] cc; begin")
    L.append("  cc=16'hFFFF; for(i=0;i<nb;i=i+1) for(bb=7;bb>=0;bb=bb-1) cc=(cc[15]^data[8*i+bb])?(cc<<1)^16'h1021:(cc<<1); crc16f=cc; end endfunction")
    L.append(" task send_nib(input [3:0] n); integer g; begin")
    L.append("  g=0; while(!hready) begin @(negedge clk); g=g+1; if(g>100000) $fatal(1,\"send_nib: no hready\"); end")
    L.append("  hnib=n; hvalid=1;")
    L.append("  @(posedge clk); hvalid=0;")
    L.append(" end endtask")
    # NOTE: no task output args (iverilog races the formal->actual transfer);
    # byte result returned via module-level rbyte_out.
    L.append(" reg [7:0] rbyte_out;")
    L.append(" task recv_byte; integer g; reg [3:0] lo, hi; begin")
    L.append("  g=0; @(negedge clk);")
    L.append('  while(!rvalid) begin @(negedge clk); g=g+1; if(g>300000) $fatal(1,"recv: no rvalid"); end')
    L.append("  lo=rnib; rready=1'b1; @(posedge clk); rready=1'b0;")
    L.append("  g=0; @(negedge clk);")
    L.append('  while(!rvalid) begin @(negedge clk); g=g+1; if(g>300000) $fatal(1,"recv: no rvalid"); end')
    L.append("  hi=rnib; rready=1'b1; @(posedge clk); rready=1'b0;")
    L.append("  rbyte_out={hi,lo};")
    L.append(" end endtask")
    # main
    L.append(" initial begin")
    L.append('  $dumpfile("trace.vcd"); $dumpvars(0, tb);')
    L.append("  rst_n=0; repeat(8) @(negedge clk); rst_n=1; repeat(4) @(negedge clk);")
    L.append("  hvalid=0; rready=0; hstop=0;")
    fi = 0
    for item in items:
      if "wait" in item:
        wb = int(item.get("ticks_bound", bound))
        L.append("  begin : waitblk")
        L.append("   t=0; wt=0;")
        L.append(f"   while(!(done||fault) && wt<{wb}) begin")
        L.append("    @(negedge clk); wt=wt+1; if(running) t=t+1;")
        L.append("   end")
        L.append('   $display("TERMINAL done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d",done,fault,reason,run_ticks,consumed_tx,rx_count);')
        L.append("  end")
        continue
      L.append(f"  begin : fr{fi}")
      L.append(f"   b=0; while(b<fcnt[{fi}]) begin")
      L.append(f"    fr=fdata[{fi}] >> (8*(27-b));")
      L.append("    byt=fr[7:0];")
      L.append("    send_nib(byt[3:0]);")
      L.append("    send_nib(byt[7:4]);")
      L.append("    b=b+1;")
      L.append("   end")
      # recv response
      L.append("   recv_byte; rb0=rbyte_out;")
      L.append("   recv_byte; rb1=rbyte_out;")
      L.append("   recv_byte; rb2=rbyte_out;")
      L.append("   for(b=0;b<24;b=b+1) resb[b]=8'h00;")
      L.append("   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end")
      L.append("   recv_byte; byt2=rbyte_out;")
      L.append("   recv_byte; byt3=rbyte_out;")
      # iverilog corrupts self-determined concatenations passed as task/function
      # arguments; stage them in named regs first.
      L.append("   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};")
      L.append("   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};")
      L.append("   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);")

      L.append(f'   $display("FRAME {fi} status=%02x len=%02x result=%h crcok=%b", rb2, rb1, dispvec, (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));')
      L.append("  end")
      fi = fi + 1
    if wait_terminal:
        L.append("  t=0; wt=0;")
        L.append(f"  while(!(done||fault) && wt<{bound}) begin")
        L.append("   @(negedge clk); wt=wt+1; if(running) t=t+1;")
        L.append("  end")
        L.append('  $display("TERMINAL done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d",done,fault,reason,run_ticks,consumed_tx,rx_count);')
    L.append("  $finish;")
    L.append(" end")
    L.append("endmodule")
    Path(out_tb).write_text("\n".join(L) + "\n")

def main():
    spec = json.load(open(sys.argv[1]))
    build(spec, sys.argv[2])

if __name__ == "__main__":
    main()
