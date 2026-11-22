from binascii import crc_hqx
from pathlib import Path
import hashlib, json

def seal(body):
    return body+crc_hqx(body,0xffff).to_bytes(2,'little')
base=[bytes.fromhex(s) for s in Path('frozen/requests.hex').read_text().splitlines()]
assert len(base)==24 and all(seal(f[:-2])==f for f in base)
assert [b[0] for b in base[-5:]]==[0x20,0x21,0x01,0x22,0x7f]
source=json.loads(Path('source-identities.json').read_text())
for path,row in source.items(): assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==row['sha256'],path
for cap in (16,15):
    frames=base[:]
    if cap==15:
        arm=bytearray(frames[19][:-2]); assert arm[:4].hex()=='20121010'; arm[3]=cap
        frames[19]=seal(arm); frames=frames[:22]+[seal(bytes([0x22,2,off,n])) for off,n in ((0,cap),(cap-1,1),(cap,1))]+[base[21]]
    out=Path('cap'+str(cap)); out.mkdir(exist_ok=True)
    (out/'requests.hex').write_text(''.join(f.hex()+'\n' for f in frames))
    (out/'requests.vh').write_text('localparam integer CAP=%d,NREQ=%d;\ninitial begin\n'%(cap,len(frames))+''.join(f"req[{i}]=224'h{f.hex():0<56}; nreq[{i}]={len(f)};\n" for i,f in enumerate(frames))+'end\n')
