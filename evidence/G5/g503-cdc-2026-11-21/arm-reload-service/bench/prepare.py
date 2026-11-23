"""Build one continuous sequence from original SPI loopback frames. No DUT state input."""
import json, sys, re
from binascii import crc_hqx
from pathlib import Path
s=Path(sys.argv[1]); frames=list(map(bytes.fromhex,(s/'requests.hex').read_text().splitlines())); orig=(s/'input/original-tb.txt').read_text()
vec=json.loads((s/'input/vector.json').read_text()); image=(s/'input/img.bin').read_bytes()
payloads=[x for x in json.loads((s/'input/s1-mode0-16.json').read_text())['items'] if x['type']=='frame']
words=re.findall(r"fdata\[(\d+)\]=224'h([0-9a-f]{56});",orig); ns=re.findall(r'fcnt\[(\d+)\]=(\d+);',orig)
assert len(frames)==len(words)==len(ns)==len(payloads)==24
for i,(f,(a,word),(b,n),p) in enumerate(zip(frames,words,ns,payloads)):
    assert i==int(a)==int(b) and f==bytes.fromhex(word)[:int(n)] and f[:-2]==bytes([p['op'],len(p['payload'])])+bytes(p['payload']) and int.from_bytes(f[-2:],'little')==crc_hqx(f[:-2],65535),i
assert len(image)==256 and int.from_bytes(frames[1][9:11],'little')==crc_hqx(image,65535)
for i,f in enumerate(frames[2:18]): assert int.from_bytes(f[2:4],'little')==16*i and f[4:-2]==image[16*i:16*i+16]
assert frames[19][4:-2]==bytes.fromhex(vec['arm_tx_bytes_hex']); assert [f[0] for f in frames[18:]]==[0x12,0x20,0x21,1,0x22,0x7f]
# Every second-run TX byte is different at its address, and all 16 are distinct.
tx2=bytes(range(0xb0,0xc0)); assert len(set(tx2))==16 and all(x!=y for x,y in zip(tx2,frames[19][4:-2]))
body=frames[19][:4]+tx2; arm2=body+crc_hqx(body,65535).to_bytes(2,'little'); seq=frames[:23]+[arm2]+frames[20:23]
Path('sequence.hex').write_text(''.join(f.hex()+'\n' for f in seq))
Path('sequence.vh').write_text('localparam integer NF=%d;\nreg [223:0] request [0:NF-1]; integer nbyte[0:NF-1];\ninitial begin\n'%len(seq)+''.join(f"request[{i}] = 224'h{f.hex():0<56}; nbyte[{i}]={len(f)};\n" for i,f in enumerate(seq))+'end\n')
print('PASS original frames, CRCs, ordered image, and distinct ARM2; sequence contains %d requests'%len(seq))
