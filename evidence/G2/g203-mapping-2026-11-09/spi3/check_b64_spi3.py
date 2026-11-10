#!/usr/bin/env python3
"""Independent checker for B64 SPI mode-0 full-duplex mapping (G2.03).
Verifies: 16 CAP == DUT TX, 16 RXREAD == peer MISO, TERMINAL done=1,
SCK within-byte period=20 ticks (1 MHz @20MHz), byte-boundary=42 ticks."""
import re,sys,collections
log=open(sys.argv[1]).read()
TX=[0x00,0xff,0xa5,0x5a,0x0f,0xf0,0x81,0x7e,0x3c,0xc3,0x55,0xaa,0x01,0xfe,0x2d,0xd2]
MISO=[0x80|i for i in range(16)]
caps=[int(m,16) for m in re.findall(r"^CAP \d+=(\w{2})$",log,re.M)]
rx=[int(m,16) for m in re.findall(r"^RXREAD \d+=(\w{2}) valid=1$",log,re.M)]
term=re.search(r"^TERMINAL done=(\d) fault=(\d) reason=(\w{2}) ticks=(\d+) tx=(\d+) rx=(\d+)$",log,re.M)
ok=True
def chk(name,cond,detail=""):
    global ok
    print(("PASS" if cond else "FAIL"),name,detail)
    ok=ok and cond
chk("CAP count",len(caps)==16,f"got {len(caps)}")
chk("CAP==TX",caps==TX,f"{caps[:4]}..")
chk("RXREAD count",len(rx)==16,f"got {len(rx)}")
chk("RXREAD==MISO",rx==MISO,f"{rx[:4]}..")
if term:
    d,f,r,t,tx,rxn=term.groups()
    chk("done",d=="1"); chk("fault",f=="0"); chk("reason",r=="01"); chk("tx",tx=="16"); chk("rx",rxn=="16")
    ticks=int(t)
else:
    ok=False; print("FAIL TERMINAL missing")
# SCK period from ACT pc 2..17
ev=[(int(m.group(1)),int(m.group(2))) for m in re.finditer(r"^ACT (\d+) pc=(\d+)",log,re.M)]
sck=[(t,pc) for t,pc in ev if 2<=pc<=17]
hi=[t for t,pc in sck if pc%2==1]
gaps=[b-a for a,b in zip(hi,hi[1:])]
c=collections.Counter(gaps)
chk("SCK within-byte=20",c.get(20)==112,f"{dict(c)}")
chk("SCK byte-boundary=42",c.get(42)==15,f"{dict(c)}")
avg=(hi[-1]-hi[0])/127
print(f"INFO avg {avg:.2f} ticks/bit = {20e6/avg:.0f} Hz; within-byte 1 MHz")
print("RESULT","PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
