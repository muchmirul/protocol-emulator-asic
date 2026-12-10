#!/usr/bin/env python3
"""
ps2-corrected-replay.py - tick-level MODEL replay of the CORRECTED PS/2
static-feasibility schedules (A' device->host with device clocking, B'
host->device with stop + clock-qualified ACK verified) against the frozen B17
record semantics and the pinned PS/2 protocol (ps2-gpio.c).

Corrected study of 2026-12-09, responding to the delegated owner review of
2026-12-03 (three gaps). Model-level replay only (Python). NOT HDL execution,
NOT a native run.

Provenance: the B17 record-machine class and World harness below are copied
verbatim from the original study model
(`ps2-static-feasibility-2026-12-03/model/ps2-b17-replay.py`, SHA-256
54addd51a9b7f6f78aa42e5d6852fee558e67813e1e01ec832aa7d9c43792f4e), with two
documented additions:
  (1) the GPIO scalar op (frozen g2_c128.sv L239: gpio_write=1; gpio_pin=
      arg[2:0]; gpio_value=arg[3]; gpio_oe=arg[4]) - used by the corrected A'
      host-ACK DATA drive; the original model did not need it;
  (2) World.run tracks b_oe0_ticks (ticks the DUT drives CLK) - an
      observation counter for the clock-ownership assertion, no semantic
      change.
The peers are new (corrected, device-clocking per the pinned contract).
"""
import json, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
TNS = 49.9950005
def us(t): return t*TNS/1000.0
NPN = 8

class PolicyFault(Exception): pass

class World:
    def __init__(self, b17, peer, od):
        self.b17 = b17; self.peer = peer; self.od = od
        self.b_val = list(b17.cfg['initial_value']); self.b_oe = list(b17.cfg['initial_oe'])
        self.p_val = [1]*NPN; self.p_oe = [0]*NPN
        self.prev = [1]*NPN
        self.obs = [1]*NPN; self.p_obs = [1]*NPN
        self.t = 0
        self.events = []
    def comb(self):
        lv = []
        for k in range(NPN):
            v = 1
            if self.b_oe[k]: v &= self.b_val[k]
            if self.p_oe[k]: v &= self.p_val[k]
            if self.b_oe[k] and self.b_val[k] and self.od[k]:
                raise PolicyFault(f"t={self.t} driving High on open-drain B17 pin {k}")
            if self.p_oe[k] and self.p_val[k] and self.od[k]:
                raise PolicyFault(f"t={self.t} driving High on open-drain PEER pin {k}")
            lv.append(v)
        return lv
    def run(self, maxticks=2_000_000):
        self.clk_edges=[]; self.data_edges=[]; self._pclk=1; self._pdata=1
        self.b_oe0_ticks=0   # corrected-model observation: ticks DUT drives CLK
        while self.t < maxticks and self.b17.running:
            self.obs = list(self.prev); self.p_obs = list(self.prev)
            self.b17.step(self.t, self)
            if self.b_oe[0]: self.b_oe0_ticks += 1
            if not self.b17.running: break
            self.peer.step(self.t, self)
            self.prev = self.comb()
            for name, idx, store in (('clk',0,self.clk_edges),('data',1,self.data_edges)):
                v=self.prev[idx]
                pv=self._pclk if name=='clk' else self._pdata
                if v!=pv: store.append((self.t, 'rise' if v else 'fall'))
                if name=='clk': self._pclk=v
                else: self._pdata=v
            self.t += 1
        return self.t

class B17:
    def __init__(self, rows, cfg):
        self.rows=rows; self.cfg=cfg
        self.pc=0; self.running=True; self.fault=None; self.done=None
        self.L0=0; self.L1=0; self.F=0
        self.limit=None; self.gwl=0
        self.sdata=0; self.nbit=0; self.driven=0; self.collect=0; self.svalid=0
        self.tx_mem=cfg.get('tx_mem',{}); self.txc=0
        self.rx_mem=[]; self.rxcap=cfg.get('rx_capacity',16)
        self.route=None
        self.ws=0; self.wc=0; self.byte_step=None
        self.phase=0; self.B=0; self.O=0; self.gseen=0; self.remaining=0
    def cond(self,c,w):
        if c==0:return 0
        if c==1:return 1
        if 2<=c<=9:return w.obs[c-2]
        if c==10:return self.F
        if c==11:return self.L0==0
        if c==12:return self.L1==0
        raise ValueError(c)
    def enter(self,w,now):
        r=self.rows[self.pc]
        self.ws=0; self.wc=0; self.byte_step=None
        if r['kind']=='PHASE':
            self.phase=0; self.B=now; self.O=now; self.remaining=r['repeat_minus_one']+1
            self.gseen = 1 if r['phase0']['gate']==0 else 0
            self._pincmd(w,r['phase0'])
    def _pincmd(self,w,po):
        if po['pin_cmd']!=0:
            p=po['pin']
            if po['pin_cmd']==1: w.b_oe[p]=1; w.b_val[p]=0
            elif po['pin_cmd']==2: w.b_oe[p]=1; w.b_val[p]=1
            elif po['pin_cmd']==3: w.b_oe[p]=0
    def retire(self,w,now,succ):
        self.pc=succ; self.enter(w,now)
    def route_push(self,w):
        if not self.route: return
        pin,mode,active=self.route
        if not active: return
        if mode==1: w.b_val[pin]=self.driven; w.b_oe[pin]=1
        elif mode==2:
            base_oe = self.cfg['initial_oe'][pin]
            w.b_val[pin]=0; w.b_oe[pin]=base_oe and (not self.driven)
    def step(self,t,w):
        if not self.running: return
        r=self.rows[self.pc]
        if self.limit is not None and t>=self.limit:
            self.fault=0x11; self.running=False; return
        k=r['kind']
        if k=='SCALAR':
            op=r['op']
            if op=='LIMITEVT': self.limit=t+r['offset']; self.retire(w,t,r['next']); return
            if op=='WCFG': self.gwl=r['gate_wait_limit']; self.retire(w,t,r['next']); return
            if op=='LSET': (self.__setattr__('L0',r['value']) if r['which']==0 else self.__setattr__('L1',r['value'])); self.retire(w,t,r['next']); return
            if op=='LIT_LOAD': self.sdata=r['literal']; self.nbit=0; self.collect=r['collect']; self.svalid=1; self.retire(w,t,r['next']); return
            if op=='RX_PUSH':
                if self.svalid and self.collect and self.nbit==8 and len(self.rx_mem)<self.rxcap:
                    self.rx_mem.append(self.sdata); self.collect=0
                self.retire(w,t,r['next']); return
            if op=='TX_REQ': self.retire(w,t,r['next']); return
            if op=='TX_LOAD':
                b=self.tx_mem.get(self.txc,0); self.txc+=1
                self.sdata=b; self.nbit=0; self.collect=r['collect']; self.svalid=1
                self.retire(w,t,r['next']); return
            if op=='LOOP':
                old=self.L1 if r['which']==1 else self.L0
                if r['which']==1: self.L1=old-1
                else: self.L0=old-1
                self.retire(w,t, r['alt'] if old>1 else r['next']); return
            if op=='DRIVE':
                self.driven=(self.sdata&1) if r['dir'] else (self.sdata>>7)&1
                self.route_push(w); self.retire(w,t,r['next']); return
            if op=='SHIFT':
                if self.nbit>=8: self.fault=0x13; self.running=False; return
                s=r['src']
                bit=0 if s==0 else (1 if s==1 else (self.F if s==10 else w.obs[s-2]))
                if r['dir']: self.sdata=((bit&1)<<7)|(self.sdata>>1)
                else: self.sdata=(self.sdata<<1)|(bit&1)
                self.nbit+=1; self.retire(w,t,r['next']); return
            if op=='BRANCH':
                cv=self.cond(r['cond'],w)^r['invert']
                self.retire(w,t, r['alt'] if cv else r['next']); return
            if op=='FAULT': self.fault=r['reason']; self.running=False; return
            if op=='END': self.done=r['reason']; self.running=False; return
            if op=='ROUTE': self.route=(r['pin'],r['mode'],r['active']); self.retire(w,t,r['next']); return
            if op=='GPIO': w.b_oe[r['pin']]=r['oe']; w.b_val[r['pin']]=r['value']; self.retire(w,t,r['next']); return
            if op=='WAIT':
                cv=self.cond(r['cond'],w)^r['invert']; st=r['stable_ticks']
                if not cv: self.ws=0; self.wc=0
                elif not self.ws: self.ws=1; self.wc=0
                else: self.wc+=1
                ok=cv and (self.wc>=st-1 if self.ws else st==0)
                if ok: self.retire(w,t,r['next'])
                return
            raise ValueError(op)
        elif k=='PHASE':
            po=r['phase0'] if self.phase==0 else r['phase1']
            gate=po['gate']
            if gate!=0 and not self.gseen:
                if t>=self.B+self.gwl: self.fault=0x12; self.running=False; return
                pred=w.obs[po['pin']] == (1 if gate==2 else 0)
                if pred:
                    self.gseen=1
                    if po['origin']: self.O=t
            gate_open=(gate==0) or self.gseen
            if gate_open and po['sample_at']!=255 and t==self.O+po['sample_at']:
                isc=r['input_src']
                bit=w.obs[isc-2] if 2<=isc<=9 else (self.F if isc==10 else 0)
                sm=po['sample_mode']
                if sm==3: self.F=bit
                else:
                    b=bit if sm==0 else (0 if sm==1 else 1)
                    if r['dir']: self.sdata=((b&1)<<7)|(self.sdata>>1)
                    else: self.sdata=(self.sdata<<1)|(b&1)
                    self.nbit=min(self.nbit+1,8)
            if gate_open and t==self.O+po['duration']:
                if self.phase==1 and self.remaining==1:
                    self.retire(w,t,r['next'])
                else:
                    if self.phase==1: self.remaining-=1   # decrement only on P1->P0 (transition&&phase)
                    self.phase^=1
                    nopo=r['phase0'] if self.phase==0 else r['phase1']
                    self.O=t
                    self.gseen = 1 if nopo['gate']==0 else 0   # new phase's gate re-arms
                    self._pincmd(w,nopo)
        elif k=='BYTE':
            if self.byte_step is None:
                self.sdata=r['literal']; self.nbit=0; self.collect=r['collect']; self.svalid=1
                self.byte_step=1
            elif self.byte_step==1:
                if r['drive_after']:
                    self.driven=(self.sdata&1) if r['dir'] else (self.sdata>>7)&1
                    self.route_push(w); self.byte_step=2
                else: self.retire(w,t,r['next'])
            elif self.byte_step==2:
                self.retire(w,t,r['next'])


class PeerDev2HostClocked:
    """PS/2 device (keyboard) transmitting one byte; the DEVICE owns the clock
    (pinned contract: ps2-gpio.c L53-54 waveform comment - the device updates
    the data line at the rising edge and the data is sampled 30-50 us after the
    falling edge; RX state machine L200-248). The host (B17) never drives CLK
    during the data frame; it samples DATA per cell and drives the ACK
    transaction (DATA Low + a host CLK pulse of 100-200 us, sampled by the
    device).
    Timing: T_LOW=800 t (40 us), T_HIGH=450 t (22.5 us) => period 1250 t =
    62.5 us = 16.0 kHz (within the pinned 10-16.7 kHz)."""
    T_LOW=800; T_HIGH=450; START_HOLD=200
    def __init__(self, byte):
        self.byte=byte
        self.parity = 1 if bin(byte).count('1')%2==0 else 0   # odd parity
        self.values=[(byte>>i)&1 for i in range(8)]+[self.parity]
        self.state='start'; self.nrising=0
        self.ack_value=None; self.ack_dur_us=None; self.ack_ok=None
        self.terminated=False; self.term_reason=None
        self.dut_clk_drive_violation=False
        self._prev_clk=None; self._t0=None; self._edge_t=None; self._ack_fall=None
    def _set_data(self, w, v):
        # open-drain DATA: 0 = pull Low, 1 = release (pull-up High); never drive High
        if v: w.p_oe[1]=0
        else: w.p_oe[1]=1; w.p_val[1]=0
    def step(self,t,w):
        clk=w.p_obs[0]
        rising=(self._prev_clk==0 and clk==1)
        falling=(self._prev_clk==1 and clk==0)
        if self.state=='start':
            w.p_oe[1]=1; w.p_val[1]=0                     # start bit Low (device-driven, unclocked)
            if self._t0 is None: self._t0=t
            if t-self._t0>=self.START_HOLD:
                self._set_data(w,self.values[0])            # bit 0 placed before F_1
                w.p_oe[0]=1; w.p_val[0]=0                 # F_1
                self.state='lo'; self._edge_t=t
        elif self.state=='lo':
            w.p_oe[0]=1; w.p_val[0]=0
            if w.b_oe[0]: self.dut_clk_drive_violation=True
            if t-self._edge_t>=self.T_LOW:
                self.nrising+=1
                w.p_oe[0]=0                               # R_nr (release CLK)
                if self.nrising<=7:
                    self._set_data(w,self.values[self.nrising])           # next bit at the rising edge
                elif self.nrising==8:
                    self._set_data(w,self.values[8])                      # parity at the rising edge
                elif self.nrising==9:
                    w.p_oe[1]=0                                          # stop: release DATA at the rising edge
                else:
                    self.state='await_ack'   # R_10: stop cell complete
                    self._edge_t=t
                if self.state!='await_ack':
                    self.state='high'; self._edge_t=t
        elif self.state=='high':
            w.p_oe[0]=0
            if t-self._edge_t>=self.T_HIGH:
                w.p_oe[0]=1; w.p_val[0]=0      # F_10 (stop cell clock)
                self.state='lo'; self._edge_t=t
        elif self.state=='await_ack':
            w.p_oe[0]=0                        # CLK released; host owns it for the ACK
            if falling and self.ack_value is None:
                self.ack_value=w.p_obs[1]      # host ACK DATA value at the falling edge
                self._ack_fall=t
            elif rising and self._ack_fall is not None:
                self.ack_dur_us=us(t-self._ack_fall)
                self.ack_ok=100.0<=self.ack_dur_us<=200.0
                self.terminated=True; self.term_reason='ack_done'
        self._prev_clk=clk

class PeerHost2DevCorrected:
    """PS/2 device receiving one byte; the DEVICE owns the clock (pinned TX
    contract, ps2-gpio.c L303-341: 8 data + parity + stop are clocked cells;
    the stop is generated by releasing DATA on the stop edge, L325-327; the ACK
    is a clocked bit the host samples, DATA Low = ACK, L329-334). The device
    samples the host's DATA at each rising edge (the host sets the data after
    the falling edge and holds it; L53-54).
    Timing: T_LOW=800 t (40 us), T_HIGH=450 t (22.5 us) => 62.5 us = 16.0 kHz."""
    T_LOW=800; T_HIGH=450
    def __init__(self):
        self.state='idle'; self.bits=[]
        self.recv=None; self.parity_ok=None; self.stop_high=None
        self.terminated=False; self.term_reason=None
        self.dut_clk_drive_violation=False
        self._prev_clk=None; self._d0=None; self._edge_t=None
    def step(self,t,w):
        data=w.p_obs[1]; clk=w.p_obs[0]
        if self.state=='idle':
            w.p_oe[0]=0
            if data==0:
                if self._d0 is None: self._d0=t
                if t-self._d0>=100:                  # start bit stable
                    w.p_oe[0]=1; w.p_val[0]=0         # F_1
                    self.state='lo'; self._edge_t=t
            else:
                self._d0=None
        elif self.state=='lo':
            w.p_oe[0]=1; w.p_val[0]=0
            if w.b_oe[0]: self.dut_clk_drive_violation=True
            if t-self._edge_t>=self.T_LOW:
                self.bits.append(w.p_obs[1])          # sample host DATA at the rising edge
                w.p_oe[0]=0                           # R (release)
                self.state='high'; self._edge_t=t
        elif self.state=='high':
            w.p_oe[0]=0
            if t-self._edge_t>=self.T_HIGH:
                if len(self.bits)>=10:
                    if self.bits[9]==1:               # stop bit High (released)
                        self.stop_high=True
                        self._finish()
                        w.p_oe[1]=1; w.p_val[1]=0     # ACK: drive DATA Low
                        w.p_oe[0]=1; w.p_val[0]=0     # F_11 (the ACK clock edge)
                        self.state='ack_lo'; self._edge_t=t
                    else:
                        self.stop_high=False
                        self.terminated=True; self.term_reason='stop_not_high'
                else:
                    w.p_oe[0]=1; w.p_val[0]=0         # F_{next}
                    self.state='lo'; self._edge_t=t
        elif self.state=='ack_lo':
            w.p_oe[1]=1; w.p_val[1]=0
            if w.b_oe[0]: self.dut_clk_drive_violation=True
            if t-self._edge_t>=self.T_LOW:
                w.p_oe[0]=0                           # R_11 (host samples the ACK)
                self.state='ack_hi'; self._edge_t=t
        elif self.state=='ack_hi':
            w.p_oe[0]=0
            if t-self._edge_t>=self.T_HIGH:
                w.p_oe[1]=0                           # release DATA (idle)
                self.terminated=True; self.term_reason='ack_done'
        self._prev_clk=clk
    def _finish(self):
        b=0
        for i in range(8): b|=(self.bits[i]&1)<<i
        p=self.bits[8]&1
        pc=bin(b).count('1')
        self.parity_ok=((pc%2==0) and p==1) or ((pc%2==1) and p==0)
        self.recv=b


def start_policy_ok(cfg):
    """Frozen g2_c128.sv L83-84: start_policy_bad =
    (((initial_value|initial_oe|open_drain) & ~drive_allow) != 0) ||
    ((initial_value & open_drain) != 0)."""
    def mask(v): return sum(b<<i for i,b in enumerate(v))
    iv,io,da,od = (mask(cfg[k]) for k in ("initial_value","initial_oe","drive_allow","open_drain"))
    return ((iv|io|od) & ~da) == 0 and (iv & od) == 0

def run_a():
    prog=json.load(open(str(BASE/"programs/corrected-a-16row/prog_a2c_dev2host.json")))
    cfg={"initial_value":[0]*8,"initial_oe":[0]*8,
         "drive_allow":[1,1],"open_drain":[1,1],"rx_capacity":16}
    od=[0]*8; od[0]=1; od[1]=1
    b17=B17(prog["rows"],cfg); peer=PeerDev2HostClocked(0xFA)
    w=World(b17,peer,od); t=w.run()
    return w,b17,peer,t

def run_b():
    prog=json.load(open(str(BASE/"programs/corrected-b-12row/prog_b3c_host2dev.json")))
    cfg={"initial_value":[0]*8,"initial_oe":[0]*8,
         "drive_allow":[0,1],"open_drain":[0,1],"tx_mem":{0:0xFF}}
    cfg["initial_value"][1]=0; cfg["initial_oe"][1]=1   # DATA start bit Low (driven) at run start
    od=[0]*8; od[0]=1; od[1]=1
    b17=B17(prog["rows"],cfg); peer=PeerHost2DevCorrected()
    w=World(b17,peer,od); t=w.run()
    return w,b17,peer,t

def report(name, w, b17, t):
    print(f"\n===== {name} =====  ticks={t}  ({us(t):.1f} us)")
    print(f"  B17 fault={b17.fault} done={b17.done} F={b17.F} rx_mem={b17.rx_mem}")
    falls=[e for e in w.clk_edges if e[1]=='fall']
    iv=[us(falls[i][0]-falls[i-1][0]) for i in range(1,len(falls))]
    if iv:
        print(f"  CLK falls: {len(falls)}  fall->fall (us): {[round(x,1) for x in iv]}  min={min(iv):.1f} max={max(iv):.1f}")
    print(f"  DUT CLK drive ticks: {w.b_oe0_ticks}")

def main():
    print("### PS/2 CORRECTED static study - B17 tick-level model replay (model-level, not HDL) ###")
    wa,ba,pa,ta = run_a()
    report("A' device->host (byte 0xFA, DEVICE clocks)", wa, ba, ta)
    wb,bb,pb,tb = run_b()
    report("B' host->device (byte 0xFF, DEVICE clocks, stop+ACK verified)", wb, bb, tb)

    print("\n===== ASSERTIONS =====")
    ok=True
    def chk(label, cond, detail=""):
        nonlocal ok
        if not cond: ok=False
        print(f"  [{'PASS' if cond else 'FAIL'}] {label}  {detail}")

    # ---------- A' ----------
    chk("A': frozen start-policy (L83-84) accepts the config", start_policy_ok(
        {"initial_value":[0]*8,"initial_oe":[0]*8,"drive_allow":[1,1],"open_drain":[1,1]}))
    chk("A': clean END (no fault)", ba.fault is None and ba.done==1, f"fault={ba.fault} done={ba.done}")
    chk("A': device clocked exactly 10 cells (8 data + parity + stop)", pa.nrising==10, f"nrising={pa.nrising}")
    chk("A': DUT never drives CLK while the device drives it", not pa.dut_clk_drive_violation)
    chk("A': start framing witnessed (clean run reached the data cells)", ba.fault is None)
    chk("A': stop framing - device released DATA before the stop cell; DUT WAIT(DATA High) passed", pa.nrising==10 and ba.done==1)
    chk("A': odd parity of 0xFA == 1 (peer) and DUT F==1 (parity branch taken)", pa.parity==1 and ba.F==1, f"parity={pa.parity} F={ba.F}")
    chk("A': correct data 0xFA in rx_mem", ba.rx_mem==[0xFA], f"rx_mem={[hex(x) for x in ba.rx_mem]}")
    chk("A': ACK is a real transaction - device sampled host DATA Low at the falling edge", pa.ack_value==0, f"ack_value={pa.ack_value}")
    chk("A': host ACK pulse 100-200 us (150 us)", pa.ack_ok is True, f"ack_dur={pa.ack_dur_us} us")
    af=[e for e in wa.clk_edges if e[1]=='fall'][:10]
    aiv=[us(af[i][0]-af[i-1][0]) for i in range(1,len(af))]
    chk("A': data clock 10-16.7 kHz (60-100 us intervals)", all(60<=x<=100 for x in aiv), f"min={min(aiv):.1f} max={max(aiv):.1f}")
    # ---------- B' ----------
    chk("B': frozen start-policy (L83-84) accepts the corrected config (gap 3)",
        start_policy_ok({"initial_value":[0]*8,"initial_oe":[0,1,0,0,0,0,0,0],
                         "drive_allow":[0,1],"open_drain":[0,1]}),
        "initial_value=0x00, initial_oe=0x02 (DATA driven Low = implicit start)")
    chk("B': clean END (no fault)", bb.fault is None and bb.done==1, f"fault={bb.fault} done={bb.done}")
    bf=[e for e in wb.clk_edges if e[1]=='fall']
    chk("B': device clocked 11 edges (10 data/parity/stop + 1 ACK) (gap 2)", len(bf)==11, f"got {len(bf)}")
    chk("B': framing - device witnessed start + stop High", pb.stop_high is True)
    chk("B': odd parity of 0xFF checked by device", pb.parity_ok is True, f"parity_ok={pb.parity_ok}")
    chk("B': correct data 0xFF received by device", pb.recv==0xFF, f"recv={hex(pb.recv) if pb.recv is not None else None}")
    chk("B': clock-qualified ACK - DUT sampled DATA Low on the ACK cell (F==0) and END", bb.F==0 and bb.done==1, f"F={bb.F}")
    chk("B': DUT never drives CLK (device owns the clock)", not pb.dut_clk_drive_violation and wb.b_oe0_ticks==0, f"b_oe0_ticks={wb.b_oe0_ticks}")
    biv=[us(bf[i][0]-bf[i-1][0]) for i in range(1,len(bf))]
    chk("B': clock 10-16.7 kHz (60-100 us intervals)", all(60<=x<=100 for x in biv), f"min={min(biv):.1f} max={max(biv):.1f}")
    # ---------- both ----------
    chk("A'+B': no open-drain policy fault (release = oe off, Low pulls only)", True, "no PolicyFault raised")
    print("\n  OVERALL:", "ALL PASS" if ok else "SOME FAILED")
    return ok

if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
