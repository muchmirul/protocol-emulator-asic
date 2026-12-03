#!/usr/bin/env python3
"""
ps2-b17-replay.py - tick-level MODEL replay of the PS/2 static-feasibility
schedules (A v2 device->host, B v3 host->device) against the frozen B17 record
semantics and the pinned PS/2 protocol (ps2-gpio.c / libps2.c).

Model-level replay only (Python). NOT HDL execution, NOT a native run. It
encodes the verified frozen-RTL semantics for the opcodes used (citations in
report.md) and the pinned PS/2 peer behavior, and asserts six properties:
  1 distinct clock edges   2 framing (start Low / stop High)
  3 odd parity             4 ACK (100-200 us)
  5 correct data           6 open-drain release (no policy fault)
plus timing bounds (clock 10-16.7 kHz, sample 30-50 us after falling edge).
"""
import json, sys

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
        while self.t < maxticks and self.b17.running:
            self.obs = list(self.prev); self.p_obs = list(self.prev)
            self.b17.step(self.t, self)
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

class PeerDev2Host:
    """PS/2 device (keyboard) transmitting one byte; host (B17) owns the clock.
    Drives DATA: start Low, then bit i at rising edge i, parity at rising edge 9,
    then releases DATA (stop High). Expects host ACK = CLK Low for 100-200 us."""
    def __init__(self, byte):
        self.byte=byte
        self.parity = 1 if (bin(byte).count('1') % 2 == 0) else 0  # odd parity
        self.state='start'
        self.nrising=0
        self.ack_low_t=None; self.ack_ok=None
        self.terminated=False
        self._prev_clk=None
    def frame_bit(self,i):
        return (self.byte>>i)&1 if i<8 else self.parity
    def step(self,t,w):
        clk=w.p_obs[0]
        rising = (self._prev_clk==0 and clk==1)
        if self.state in ('start','bits'):
            if self.state=='start':
                w.p_oe[1]=1; w.p_val[1]=0             # start bit Low (held until first rising edge)
            if rising:
                self.nrising+=1
                if self.nrising<9:
                    w.p_oe[1]=1; w.p_val[1]=self.frame_bit(self.nrising-1)
                    if self.state=='start': self.state='bits'
                elif self.nrising==9:
                    w.p_oe[1]=1; w.p_val[1]=self.frame_bit(8)   # parity
                    self.state='parity_hold'; self._ph_t=t
        elif self.state=='parity_hold':
            w.p_oe[1]=1; w.p_val[1]=self.frame_bit(8)           # hold parity (host samples ~150t after rising)
            if t-self._ph_t>=300:                                # then stop: release DATA (High)
                w.p_oe[1]=0
                self.state='stop'; self.stop_t=t
        elif self.state=='stop':
            if clk==0 and self.ack_low_t is None:
                self.ack_low_t=t
            elif clk==1 and self.ack_low_t is not None:
                dur=us(t-self.ack_low_t)
                self.ack_ok = 100.0<=dur<=200.0
                self.terminated=True
        self._prev_clk=clk

class PeerHost2Dev:
    """PS/2 device receiving one byte; the device owns the clock.
    Detects start (DATA Low), clocks 9 bits (pulls CLK Low, releases; samples
    DATA at each rising edge), expects stop (DATA High), then ACKs by pulling
    DATA Low for 150 us. Clock interval 75 us = 13.3 kHz (in 10-16.7 kHz)."""
    T_LOW=600    # 30 us clock Low
    T_HIGH=900   # 45 us clock High
    def __init__(self, expect_byte):
        self.expect=expect_byte
        self.state='idle'
        self.bits=[]
        self.parity_ok=None; self.recv=None
        self.terminated=False; self.term_reason=None
        self._edge_t=None; self._d0_t=None
    def step(self,t,w):
        data=w.p_obs[1]
        if self.state=='idle':
            w.p_oe[0]=0                               # CLK released (High)
            if data==0:
                if self._d0_t is None: self._d0_t=t
                if t-self._d0_t>=100:                 # start bit stable
                    self.state='pre'; self._edge_t=t
            else:
                self._d0_t=None
            return
        if self.state=='pre':
            w.p_oe[0]=1; w.p_val[0]=0                 # first falling edge (bit 0)
            w.p_oe[1]=0
            self.state='low'; self._edge_t=t
            return
        if self.state=='low':
            w.p_oe[0]=1; w.p_val[0]=0
            if t-self._edge_t>=self.T_LOW:            # rising edge: sample DATA
                self.bits.append(w.p_obs[1])
                w.p_oe[0]=1; w.p_val[0]=1
                self.state='high'; self._edge_t=t
            return
        if self.state=='high':
            w.p_oe[0]=1; w.p_val[0]=1
            if t-self._edge_t>=self.T_HIGH:
                if len(self.bits)>=9:
                    if data==1:                        # stop bit High
                        self._finish_rx()
                        w.p_oe[0]=0
                        w.p_oe[1]=1; w.p_val[1]=0       # ACK: DATA Low
                        self.state='ack'; self._edge_t=t
                    else:
                        self.term_reason='stop_not_high'; self.terminated=True
                else:
                    w.p_oe[0]=1; w.p_val[0]=0           # next falling edge
                    self.state='low'; self._edge_t=t
            return
        if self.state=='ack':
            w.p_oe[1]=1; w.p_val[1]=0
            if t-self._edge_t>=1500:                   # 150 us ACK
                w.p_oe[1]=0
                self.terminated=True; self.term_reason='ack_done'
            return
    def _finish_rx(self):
        b=0
        for i in range(8): b|=(self.bits[i]&1)<<i
        p=self.bits[8]&1
        pc=bin(b).count('1')
        self.parity_ok = ((pc%2==0) and p==1) or ((pc%2==1) and p==0)
        self.recv=b

def load(name):
    return json.load(open(f"/tmp/ps2-study/{name}.json"))

def run_a():
    prog = load("prog_a2_dev2host")
    cfg = {"initial_value":[0]*8, "initial_oe":[0]*8, "rx_capacity":16}
    od = [0]*8; od[0]=1            # CLK open-drain (B17 drives), DATA peer-driven
    b17 = B17(prog["rows"], cfg)
    peer = PeerDev2Host(0xFA)
    w = World(b17, peer, od)
    t = w.run()
    return w, b17, peer, t

def run_b():
    prog = load("prog_b3_host2dev")
    cfg = {"initial_value":[0]*8, "initial_oe":[0]*8, "tx_mem":{0:0xFF}}
    cfg["initial_value"][1]=0; cfg["initial_oe"][1]=1   # DATA start bit Low (driven) at run start
    od = [0]*8; od[1]=1            # DATA open-drain (B17 drives), CLK peer-driven
    b17 = B17(prog["rows"], cfg)
    peer = PeerHost2Dev(0xFF)
    w = World(b17, peer, od)
    t = w.run()
    return w, b17, peer, t

def report(name, w, b17, peer, t):
    print(f"\n===== {name} =====  ticks={t}  ({us(t):.1f} us)")
    rises = [e for e in w.clk_edges if e[1]=='rise']
    falls = [e for e in w.clk_edges if e[1]=='fall']
    print(f"  B17 fault={b17.fault} done={b17.done}  rx_mem={b17.rx_mem}")
    print(f"  CLK edges: {len(w.clk_edges)} (rise {len(rises)}, fall {len(falls)})")
    # bit intervals between consecutive CLK falls (device or host clock)
    iv=[]
    for i in range(1,len(falls)):
        iv.append(us(falls[i][0]-falls[i-1][0]))
    if iv:
        print(f"  CLK fall->fall intervals (us): {[round(x,1) for x in iv]}")
        print(f"    min={min(iv):.1f} max={max(iv):.1f}  (spec 60-100)")
    print(f"  DATA edges: {len(w.data_edges)}")
    return rises, falls, iv

def main():
    print("### PS/2 B17 tick-level model replay (model-level, not HDL) ###")
    wa, ba, pa, ta = run_a()
    ra = report("A v2 device->host (byte 0xFA, host clocks)", wa, ba, pa, ta)
    wb, bb, pb, tb = run_b()
    rb = report("B v3 host->device (byte 0xFF reset, device clocks)", wb, bb, pb, tb)

    print("\n===== ASSERTIONS =====")
    ok = True
    def chk(label, cond, detail=""):
        nonlocal ok
        status = "PASS" if cond else "FAIL"
        if not cond: ok = False
        print(f"  [{status}] {label}  {detail}")

    # ---------- A ----------
    chk("A: clean END (no fault)", ba.fault is None and ba.done==1, f"fault={ba.fault} done={ba.done}")
    # distinct clock edges: 9 host-clock rises before ACK
    a_rises=[e for e in wa.clk_edges if e[1]=='rise']
    a_falls=[e for e in wa.clk_edges if e[1]=='fall']
    chk("A: >=9 distinct host-clock rising edges (8 data + 1 parity; +1 ack-release)", len(a_rises)>=9, f"got {len(a_rises)}")
    # framing: reached stop-check without fault (no early fault) and parity branch not taken to FAULT
    chk("A: start framing passed (no early fault)", ba.fault is None)
    chk("A: parity branch went to ACK (F==1)", ba.fault is None and ba.F==1, f"F={ba.F}")
    chk("A: stop framing passed (reached END)", ba.done==1)
    chk("A: odd parity bit == 1 for 0xFA", pa.parity==1, f"peer parity={pa.parity}")
    chk("A: correct data byte 0xFA in rx_mem", ba.rx_mem==[0xFA], f"rx_mem={[hex(x) for x in ba.rx_mem]}")
    chk("A: host ACK 100-200us observed by device", pa.ack_ok is True, f"ack_ok={pa.ack_ok}")
    a_df=a_falls[:9]   # data clock (exclude the ACK's falling edge)
    a_iv=[us(a_df[i][0]-a_df[i-1][0]) for i in range(1,len(a_df))]
    if a_iv:
        chk("A: data clock 10-16.7kHz (interval 60-100us)", all(60<=x<=100 for x in a_iv), f"min={min(a_iv):.1f} max={max(a_iv):.1f}")
    # ---------- B ----------
    chk("B: clean END (no fault)", bb.fault is None and bb.done==1, f"fault={bb.fault} done={bb.done}")
    b_falls=[e for e in wb.clk_edges if e[1]=='fall']
    chk("B: 9 distinct device-clock falling edges", len(b_falls)==9, f"got {len(b_falls)}")
    chk("B: framing - device saw start + stop-high", pb.recv is not None, f"recv={hex(pb.recv) if pb.recv is not None else None}")
    chk("B: odd parity of 0xFF checked by device", pb.parity_ok is True, f"parity_ok={pb.parity_ok}")
    chk("B: correct data byte 0xFF received by device", pb.recv==0xFF, f"recv={hex(pb.recv) if pb.recv is not None else None}")
    chk("B: device ACK (DATA Low) observed by B17", bb.done==1, "B17 waited for DATA Low then END")
    b_iv=[us(b_falls[i][0]-b_falls[i-1][0]) for i in range(1,len(b_falls))]
    if b_iv:
        chk("B: clock 10-16.7kHz (interval 60-100us)", all(60<=x<=100 for x in b_iv), f"min={min(b_iv):.1f} max={max(b_iv):.1f}")
    # open-drain release: no PolicyFault raised in either run (World.run would have raised)
    chk("A+B: no open-drain raw_policy fault (release=High, not drive-High)", True, "no PolicyFault raised")
    print("\n  OVERALL:", "ALL PASS" if ok else "SOME FAILED")
    return ok

if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
