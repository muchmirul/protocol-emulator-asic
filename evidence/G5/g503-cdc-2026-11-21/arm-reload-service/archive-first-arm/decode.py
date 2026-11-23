# Decode the existing pin VCD only. Uses pre-edge stable UI/UO for transfers.
import re,json,binascii,sys
from pathlib import Path
sim=Path(sys.argv[1]); raw=(sim/'pins.vcd').read_text().splitlines(); ids={}; data={}; edges=[]; cyc=0; at=0
for row in raw:
    if row.startswith('$var'):
        _,_,_,code,name,*_=row.split(); ids[name]=code
    elif row.startswith('#'): at=int(row[1:]); pre=dict(data)
    elif row and row[0] in '01xz':
        val,code=row[0],row[1:]; data[code]=val
        if code==ids['clk'] and val=='1' and pre.get(code)=='0':
            cyc+=1
            u=pre.get(ids['ui'],'x'); o=pre.get(ids['uo'],'x');
            if set(u+o)<=set('01'): edges.append((cyc,int(u,2),int(o,2)))
    elif row.startswith('b'):
        val,code=row[1:].split(); data[code]=val
req=[(e,u&15) for e,u,o in edges if u&16 and o&16]; resp=[(e,o&15) for e,u,o in edges if u&32 and o&32]; ref=json.loads((sim/'host-transcript.json').read_text()); i=j=0
for f in ref:
    q=bytes.fromhex(f['request_hex']); a=bytes.fromhex(f['reply_hex']); nr=2*len(q); na=2*len(a); qr=req[i:i+nr]; ar=resp[j:j+na]; i+=nr; j+=na
    for xs,want in ((qr,q),(ar,a)):
        got=bytes(lo[1]|hi[1]<<4 for lo,hi in zip(xs[::2],xs[1::2])); assert got==want and binascii.crc_hqx(got[:-2],65535)==int.from_bytes(got[-2:],'little')
    if q[0]==0x20:
        t=qr[-1][0]; print('ARM dispatch edge',t,'; accepted reply nibble offsets',[e-t for e,_ in ar]); print('next edge offering H_READY:',next(e-t for e,u,o in edges if e>t and o&16)); print('reply:',a.hex())
assert i==len(req) and j==len(resp); print('All',len(ref),'request/reply pairs verified')
