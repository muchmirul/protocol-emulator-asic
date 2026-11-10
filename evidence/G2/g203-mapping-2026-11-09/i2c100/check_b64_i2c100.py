#!/usr/bin/env python3
"""Independent checker for B64 I2C 100 kHz mapping (G2.03).
Verifies: 16 CAP == DUT TX (all ack=1), TERMINAL done=1 fault=0,
SCL within-byte period=200 ticks (100 kHz @20MHz)."""
import re,sys,collections
log=open(sys.argv[1]).read()
TX=[0x00,0xff,0xa5,0x5a,0x0f,0xf0,0x81,0x7e,0x3c,0xc3,0x55,0xaa,0x01,0xfe,0x2d,0xd2]
caps=[(int(b,16),ack) for b,ack in re.findall(r"^CAP \d+=(\w{2}) ack=(\d)$",log,re.M)]
term=re.search(r"^TERMINAL done=(\d) fault=(\d) reason=(\w{2}) ticks=(\d+) tx=(\d+) rx=(\d+)$",log,re.M)
ok=True
def chk(name,cond,detail=""):
    global ok
    print(("PASS" if cond else "FAIL"),name,detail); ok=ok and cond
chk("CAP count",len(caps)==16,f"got {len(caps)}")
chk("CAP==TX",[c for c,_ in caps]==TX,f"{[c for c,_ in caps][:4]}..")
chk("all ACK",[a for _,a in caps]==['1']*16)
if term:
    d,f,r,t,tx,rxn=term.groups()
    chk("done",d=="1");chk("fault",f=="0");chk("reason",r=="01");chk("tx",tx=="16")
else: ok=False;print("FAIL TERMINAL missing")
# SCL bit period from sck_lo (pc=8)
slo=[int(m.group(1)) for m in re.finditer(r"^ACT (\d+) pc=8 ",log,re.M)]
gaps=[b-a for a,b in zip(slo,slo[1:])]
c=collections.Counter(gaps)
chk("SCL within-byte=200",c.get(200)==112,f"{dict(c)}")
if len(slo)>1:
    span=slo[-1]-slo[0]; avg=span/(len(slo)-1)
    print(f"INFO avg {avg:.1f} ticks/bit = {20e6/avg:.0f} Hz; within-byte 100 kHz")
print("RESULT","PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
