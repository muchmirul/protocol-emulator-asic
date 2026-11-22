"""Replay the original frozen G4.02 request bytes (not its scripted MISO peer)."""
from pathlib import Path
from binascii import crc_hqx
import json, re
v=json.loads(Path('input/vector.json').read_text()); s=json.loads(Path('input/s1-mode0-16.json').read_text()); o=Path('input/original-tb.txt').read_text()
requests=[i for i in s['items'] if i['type']=='frame']
rows=re.findall(r"fdata\[(\d+)\]=224'h([0-9a-f]{56});",o); lengths=re.findall(r'fcnt\[(\d+)\]=(\d+);',o)
assert len(requests)==len(rows)==len(lengths)==24
all_bytes=[]; image=bytearray()
for i,(req,(j,h),(k,n)) in enumerate(zip(requests,rows,lengths)):
    assert i==int(j)==int(k); data=bytes.fromhex(h)[:int(n)]; op,p=req['op'],bytes(req['payload']); assert data[:-2]==bytes([op,len(p)])+p and int.from_bytes(data[-2:],'little')==crc_hqx(data[:-2],0xffff)
    if op==0x11:
        assert int.from_bytes(p[:2],'little')==len(image); image+=p[2:]
    if op==0x20:
        assert p[:2]==b'\x10\x10' and p[2:]==bytes.fromhex(v['arm_tx_bytes_hex'])
    all_bytes.append(data)
assert bytes(image)==Path('input/img.bin').read_bytes() and len(image)==v['write_image_payload_bytes']==256
Path('requests.hex').write_text(''.join(data.hex()+'\n' for data in all_bytes))
Path('requests.vh').write_text('initial begin\n'+''.join(f"req[{i}] = 224'h{d.hex():0<56}; nreq[{i}] = {len(d)};\n" for i,d in enumerate(all_bytes))+'end\n')
print(f'Original requests {len(all_bytes)}; all CRCs valid; {len(image)} written bytes match img.bin.')
