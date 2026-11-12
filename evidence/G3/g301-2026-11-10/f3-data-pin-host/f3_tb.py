#!/usr/bin/env python3
"""F3 custom TB generator (family-local; common harness is unmodified).

Identical to common/gen_tb.py except:
  * the run loop is bounded by TOTAL negedges (total_bound) as well as
    done||fault, so mid-run host STOP / clear_execution cases terminate;
  * host_events entries may set "probe": 1 -> after the event pulse the TB
    prints a PROBE line with the DUT state (done/fault/reason/running/tx/rx);
  * optional post_script: host steps executed after the run loop (e.g. a
    fresh begin_load->...->start after a mid-run clear_execution);
  * optional post_run: 1 -> loop again after post_script until done||fault.
Case spec: common case fields + "f3tb": {"total_bound":N,
 "post_script":[steps], "post_run":0/1}.
TERMINAL is printed once at the end (final state), same format as common.
"""
import json, sys

def hx(v):
    v = int(v, 16) if isinstance(v, str) else int(v)
    return "8'h%02x" % (v & 0xff)

def default_script(n_img, tx_count):
    s = [{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": n_img}]
    if tx_count:
        s.append({"op": "tx_we", "n": tx_count})
    s += [{"op": "seal"}, {"op": "arm"}, {"op": "start"}]
    return s

def render_step(st):
    op = st["op"]
    if op == "image_we":
        return """  fd=$fopen(IMAGE,"r");if(!fd)$fatal(1,"cannot open image");n=0;
  while(!$feof(fd))begin
   if($fscanf(fd,"%h",byte_value)==1)begin image_we=1;image_address=n[7:0];image_data=byte_value;@(negedge clk);n=n+1;end
  end
  image_we=0;$fclose(fd);"""
    if op == "tx_we":
        return f"  for(i=0;i<{st['n']};i=i+1)begin tx_we=1;tx_address=i[3:0];tx_data=txpat[i];@(negedge clk);end\n  tx_we=0;"
    if op == "dual_image_tx":
        return "  image_we=1;tx_we=1;image_address=8'h00;image_data=8'h00;tx_address=4'h0;tx_data=8'h00;@(negedge clk);image_we=0;tx_we=0;"
    sig = {"clear": "clear_execution", "begin_load": "begin_load", "seal": "seal",
           "arm": "arm", "start": "start", "stop": "stop",
           "begin_abort": "begin_load", "clear_abort": "clear_execution"}[op]
    return f"  {sig}=1;@(negedge clk);{sig}=0;"

PROBE = (' @(negedge clk); @(negedge clk); '
          '$display("PROBE done=%b fault=%b reason=%02x running=%b tx=%0d rx=%0d",'
         'done,fault,reason,running,consumed_tx,rx_count);')

def main():
    spec = json.load(open(sys.argv[1]))
    rows = spec.get("rows")
    img = spec.get("image_bytes")
    assert rows is not None or img is not None, "rows or image_bytes required"
    n_img = len(img) if img is not None else 16 * len(rows)
    tx_count = spec.get("tx_count", 0)
    tpat = (spec.get("tx_pattern", [0] * tx_count) + [0] * 16)[:16]
    script = spec.get("host_script", default_script(n_img, tx_count))
    events = spec.get("host_events", [])
    tbevents = spec.get("tb_events", [])
    has_peer = spec.get("peer") == "i2c100"
    rx_read = spec.get("rx_read", 0)
    entry = spec.get("entry_row", 0)
    rxcap = spec.get("rx_capacity", 16)
    f3tb = spec.get("f3tb", {})
    total = f3tb.get("bound", f3tb.get("total_bound", 1000))
    post_bound = f3tb.get("post_bound", 1000)
    post_bound = f3tb.get("post_bound", 1000)
    post_script = f3tb.get("post_script", [])
    post_run = f3tb.get("post_run", 0)

    steps = "\n".join(render_step(st) for st in script)
    post_steps = "\n".join(render_step(st) for st in post_script)

    evsig = {"stop": "stop", "begin_load": "begin_load", "clear": "clear_execution"}
    ev_lines = []
    for k, ev in enumerate(events):
        act = evsig[ev["action"]]
        probe = PROBE if ev.get("probe") else ""
        ev_lines.append(f"   if(t=={ev['at']} && !evfired{k}) begin evfired{k}=1; {act}=1; @(negedge clk); {act}=0;{probe} end")

    tb_lines = []
    for k, ev in enumerate(tbevents):
        tb_lines.append(f"   if(t=={ev['at']} && !tbfired{k}) begin tbfired{k}=1; tb_oe[{ev['pin']}]={ev.get('oe',1)}; tb_value[{ev['pin']}]={ev.get('value',0)}; end")
        u = ev.get("until", 0)
        if u:
            tb_lines.append(f"   if(t=={u} && !tbrel{k}) begin tbrel{k}=1; tb_oe[{ev['pin']}]=0; tb_value[{ev['pin']}]=0; end")

    evfired_decl = " ".join(f"reg evfired{k}=0;" for k in range(len(events)))
    tbfired_decl = " ".join(f"reg tbfired{k}=0, tbrel{k}=0;" for k in range(len(tbevents)))

    rx_block = ""
    if rx_read:
        rx_block = (f"  for(k=0;k<{rx_read};k=k+1)begin rx_re=1;rx_read_address=k[3:0]; @(posedge clk);@(posedge clk); "
                    '$display("RXREAD %0d=%02x valid=%b",k,rx_read_data,rx_read_valid); rx_re=0; @(negedge clk); end\n')
    peer_line = ''
    if has_peer:
        peer_line = '  $display("PEER bytes=%0d starts=%0d stops=%0d",capidx,nstart,nstop);\n'

    post_block = ""
    if post_script:
        post_block = "\n  // F3 post-event host sequence\n" + post_steps + "\n"
        if post_run:
            post_block += (f"\n  tt2=0;\n  while(!(done||fault) && tt2<{post_bound}) begin\n"
                           "   @(negedge clk);tt2=tt2+1;\n  end\n")
        else:
            post_block += "\n  @(negedge clk);@(negedge clk);@(negedge clk);@(negedge clk);\n"

    sv_head = f"""`timescale 1ns/1ps
// F3 custom C128 op-test testbench (generated by f3-data-pin-host/f3_tb.py).
// Case: {spec.get('name','?')}
// DUT: g2_c128 #(.IMAGE_BYTES(256)); host via external interface only (no backdoor).
module tb;
 reg clk=0; always #25 clk=~clk;
 reg clear_execution=1,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0,rx_re=0;
 reg [7:0] image_address=0,image_data=0,tx_data=0;
 reg [3:0] tx_address=0,rx_read_address=0;
 reg [4:0] arm_tx_count={tx_count},arm_rx_capacity={rxcap};
 reg [3:0] entry_row={entry};
 reg [7:0] initial_value={hx(spec.get('initial_value',0))}, initial_oe={hx(spec.get('initial_oe',0))}, drive_allow={hx(spec.get('drive_allow',0))}, open_drain={hx(spec.get('open_drain',0))};
 wire [7:0] pin_value,pin_oe,rx_read_data;wire rx_read_valid,running,done,fault;
 wire [7:0] reason;wire [4:0] consumed_tx,rx_count;wire [20:0] run_ticks;
 wire fire,reject_now;
 reg [7:0] tb_oe=8'h00, tb_value=8'h00, peer_oe=8'h00, peer_value=8'h00;
 tri [7:0] raw_pins;
 genvar g;
 generate for(g=0;g<8;g=g+1) begin: lines
  pullup(raw_pins[g]);
  assign raw_pins[g]=pin_oe[g]?pin_value[g]:1'bz;
  assign raw_pins[g]=tb_oe[g]?tb_value[g]:1'bz;
  assign raw_pins[g]=peer_oe[g]?peer_value[g]:1'bz;
 end endgenerate
 reg [7:0] observed_pins;
 always @(posedge clk) observed_pins<=raw_pins;
 g2_c128 #(.IMAGE_BYTES(256)) dut(.clk(clk),.clear_execution(clear_execution),.stop(stop),
 .begin_load(begin_load),.image_we(image_we),.image_address(image_address),.image_data(image_data),.seal(seal),
 .tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),.arm(arm),.arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),
 .start(start),.entry_row(entry_row),.initial_value(initial_value),.initial_oe(initial_oe),.drive_allow(drive_allow),.open_drain(open_drain),
 .observed_pins(observed_pins),.rx_re(rx_re),.rx_read_address(rx_read_address),.rx_read_data(rx_read_data),.rx_read_valid(rx_read_valid),
 .pin_value(pin_value),.pin_oe(pin_oe),.running(running),.done(done),.fault(fault),.reason(reason),
 .consumed_tx(consumed_tx),.rx_count(rx_count),.run_ticks(run_ticks),.fire(fire),.reject_now(reject_now));
 reg [7:0] txpat[0:15];
 integer i,k,n,t,tt,tt2,fd,capidx; string IMAGE; reg [7:0] byte_value;
 {evfired_decl}
 {tbfired_decl}
 initial begin
  {'; '.join(f"txpat[{i}]={hx(b)}" for i,b in enumerate(tpat))};
  if(!$value$plusargs("IMAGE=%s",IMAGE))$fatal(1,"IMAGE required");
  $dumpfile("trace.vcd");$dumpvars(0,tb.raw_pins);
  capidx=0;
  clear_execution=1;@(negedge clk);clear_execution=0;
"""
    sv_mid = (steps + "\n  t=0;tt=0;\n  while(!(done||fault) && tt<" + str(total) + ") begin\n"
              + ("\n".join(ev_lines) if ev_lines else "   ;") + "\n"
              + ("\n".join(tb_lines) if tb_lines else "   ;") + "\n"
              + "   @(negedge clk);tt=tt+1;\n   if(running) t=t+1;\n  end\n")
    sv_tail = (post_block
               + '  $display("TERMINAL done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d",done,fault,reason,run_ticks,consumed_tx,rx_count);\n'
               + rx_block + peer_line + "  $finish;\n end\nendmodule\n")
    open(sys.argv[2], "w").write(sv_head + sv_mid + sv_tail)

if __name__ == "__main__":
    main()
