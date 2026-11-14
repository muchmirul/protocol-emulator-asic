#!/usr/bin/env python3
"""G3.01 generic C128 testbench generator.

Usage: gen_tb.py CASE.json OUT_TB.sv

Case spec (JSON):
  rows         : assemble.py row list (OR)
  image_bytes  : raw little-endian image bytes [b0..bN-1] (bypasses assembler)
  entry_row    : int (default 0)
  tx_count     : K (default 0)
  tx_pattern   : [bytes] (default zero-padded to 16)
  rx_capacity  : int (default 16)
  initial_value / initial_oe / drive_allow / open_drain : "0x.." or int
  host_script  : list of steps (default: clear->begin_load->image_we->[tx_we]->seal->arm->start)
                 step ops: clear, begin_load, image_we{n}, tx_we{n}, seal, arm, start,
                           dual_image_tx (one cycle), stop, begin_abort, clear_abort
  host_events  : [{"at": tick, "action": "stop"|"begin_load"|"clear"}]  (during run)
  tb_events    : [{"at": tick, "pin": 0-7, "value": 0/1, "oe": 0/1, "until": tick|0}]
  probe        : [{"at": wt_tick} or {"at_rt": run_ticks value}] -> prints done/fault/
                 reason/running plus pin_value/pin_oe/raw_pins at that instant
  (host_script step "set_config" {value,oe,allow,od} reprograms the initial_*
   host-port registers before a later start; PINSTATE pre/term/term2 lines
   report pin_value/pin_oe/raw after clear, after each terminal)
  peer         : "i2c100" | null
  rx_read      : count of RX bytes to read back after terminal (default 0)
  ticks_bound  : wait-loop bound in ticks (default 20000)

The DUT samples host commands on posedge; the TB sets commands after a
negedge and deasserts after the next negedge (G2.04 one-cycle pulse pattern).
TERMINAL is always printed (never fatal); the checker judges.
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

def hx16(v):
    v = int(v, 16) if isinstance(v, str) else int(v)
    return "8'h%02x" % (v & 0xff)

def render_step(st):
    op = st["op"]
    if op == "set_config":
        return (f"  initial_value={hx16(st.get('value',0))};initial_oe={hx16(st.get('oe',0))};"
                f"drive_allow={hx16(st.get('allow',0))};open_drain={hx16(st.get('od',0))};")
    if op == "set_entry":
        return f"  entry_row={int(st['row'])};"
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

PEER_BLOCK = """
 reg peer_done=0;
 reg [7:0] sreg=0; reg [3:0] nd=0; reg state=0, started=0, stopped=0, sda_p=0;
 reg [4:0] nstart=0, nstop=0;
 initial begin peer_done=0; started=0; stopped=0; sda_p=1'b0; capidx=0; nd=0; state=0; nstart=0; end
 always @(raw_pins[0]) begin
  if(started && !stopped && raw_pins[0]!==1'bx) begin
   if(raw_pins[0]) begin
    if(state==0) begin nd=nd+1; if(nd<=8) sreg={sreg[6:0],raw_pins[1]}; end
   end else begin
    if(state==0 && nd==8) begin peer_oe[1]=1'b1; peer_value[1]=1'b0; state=1; end
    else if(state==1) begin $display("CAP %0d=%02x",capidx,sreg); peer_oe[1]=1'b0; state=0; nd=0; sreg=0; capidx=capidx+1; end
   end
  end
 end
 always @(raw_pins[1]) begin
  if(raw_pins[0]===1'b1) begin
   if(raw_pins[1]===1'b0 && sda_p===1'b1) begin started=1; stopped=0; nd=0; state=0; sreg=0; nstart=nstart+1; $display("PEER START #%0d",nstart); end
   else if(raw_pins[1]===1'b1 && sda_p===1'b0 && started) begin stopped=1; nstop=nstop+1; $display("PEER STOP #%0d",nstop); end
  end
  if(sda_p!==raw_pins[1]) sda_p=raw_pins[1];
 end
"""

def main():
    spec = json.load(open(sys.argv[1]))
    # normalize legacy f3tb block
    f3tb = spec.get("f3tb") or {}
    if f3tb:
        spec.setdefault("ticks_bound", f3tb.get("bound", spec.get("ticks_bound")))
        spec.setdefault("post_script", f3tb.get("post_script", []))
        spec.setdefault("post_bound", f3tb.get("post_bound", 500))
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
    bound = spec.get("ticks_bound", 20000)
    probes = spec.get("probe", [])
    if isinstance(probes, dict):
        probes = [probes]
    post_script = spec.get("post_script", [])
    post_bound = spec.get("post_bound", 500)
    def probe_cond(pv):
        return f"run_ticks=={pv['at_rt']}" if "at_rt" in pv else f"wt=={pv['at']}"
    probe_lines = [f"   if({probe_cond(pv)} && !pvfired{k}) begin pvfired{k}=1; $display(\"PROBE %0d done=%b fault=%b reason=%02x running=%b value=%h oe=%h raw=%b\",wt,done,fault,reason,running,pin_value,pin_oe,raw_pins); end" for k, pv in enumerate(probes)]
    probe_decls = " ".join(f"reg pvfired{k}=0;" for k in range(len(probes)))
    post_steps = "\n".join(render_step(st) for st in post_script)
    post_block = f"""  t2=0; wt2=0;
  while(!(done||fault) && wt2<{post_bound}) begin
   @(negedge clk); wt2=wt2+1;
   if(running) t2=t2+1;
  end
  $display("TERMINAL2 done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d",done,fault,reason,run_ticks,consumed_tx,rx_count);
  $display("PINSTATE term2 value=%h oe=%h raw=%b",pin_value,pin_oe,raw_pins);
""" if post_script else ""
    entry = spec.get("entry_row", 0)
    rxcap = spec.get("rx_capacity", 16)

    steps = "\n".join(render_step(st) for st in script)

    ev_lines = []
    sig_map = {"clear": "clear_execution", "begin_load": "begin_load", "seal": "seal",
               "arm": "arm", "start": "start", "stop": "stop"}
    for k, ev in enumerate(events):
        act = sig_map[ev["action"]]
        probe = f" $display(\"PROBE {k} done=%b fault=%b reason=%02x running=%b\",done,fault,reason,running);" if ev.get("probe") else ""
        ev_lines.append(f"   if(t=={ev['at']} && !evfired{k}) begin evfired{k}=1; {act}=1; @(negedge clk); {act}=0;{probe} end")
    tb_lines = []
    for k, ev in enumerate(tbevents):
        tb_lines.append(f"   if(t=={ev['at']} && !tbfired{k}) begin tbfired{k}=1; tb_oe[{ev['pin']}]={ev.get('oe',1)}; tb_value[{ev['pin']}]={ev.get('value',0)}; end")
        u = ev.get("until", 0)
        if u:
            tb_lines.append(f"   if(t=={u} && !tbrel{k}) begin tbrel{k}=1; tb_oe[{ev['pin']}]=0; tb_value[{ev['pin']}]=0; end")

    evfired_decl = " ".join(f"reg evfired{k}=0;" for k in range(len(events)))
    tbfired_decl = " ".join(f"reg tbfired{k}=0, tbrel{k}=0;" for k in range(len(tbevents)))

    rx_block = f"  for(k=0;k<{rx_read};k=k+1)begin rx_re=1;rx_read_address=k[3:0]; @(posedge clk);@(posedge clk); $display(\"RXREAD %0d=%02x valid=%b\",k,rx_read_data,rx_read_valid); rx_re=0; @(negedge clk); end\n" if rx_read else ""
    peer_line = '  $display("PEER bytes=%0d starts=%0d stops=%0d",capidx,nstart,nstop);\n' if has_peer else ""

    sv = f"""`timescale 1ns/1ps
// G3.01 generic C128 op-test testbench (generated by common/gen_tb.py).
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
 integer i,k,n,t,t2,wt,wt2,fd,capidx; string IMAGE; reg [7:0] byte_value;
 {evfired_decl}
 {tbfired_decl}
 {probe_decls}
 initial begin
  {'; '.join(f"txpat[{i}]={hx(b)}" for i,b in enumerate(tpat))};
  if(!$value$plusargs("IMAGE=%s",IMAGE))$fatal(1,"IMAGE required");
  $dumpfile("trace.vcd");$dumpvars(0,tb.raw_pins);
  capidx=0;
  clear_execution=1;@(negedge clk);clear_execution=0;
  $display("PINSTATE pre value=%h oe=%h raw=%b",pin_value,pin_oe,raw_pins);
{steps}
  t=0; wt=0;
  while(!(done||fault) && wt<{bound}) begin
{chr(10).join(ev_lines) if ev_lines else "   ;"}
{chr(10).join(tb_lines) if tb_lines else "   ;"}
{chr(10).join(probe_lines) if probe_lines else "   ;"}
   @(negedge clk); wt=wt+1;
   if(running) t=t+1;
  end
  $display("TERMINAL done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d",done,fault,reason,run_ticks,consumed_tx,rx_count);
  $display("PINSTATE term value=%h oe=%h raw=%b",pin_value,pin_oe,raw_pins);
{post_steps}
{post_block}{rx_block}{peer_line}  $finish;
 end
{PEER_BLOCK if has_peer else ""}
endmodule
"""
    open(sys.argv[2], "w").write(sv)

if __name__ == "__main__":
    main()
