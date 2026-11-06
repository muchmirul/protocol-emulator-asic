#!/usr/bin/env python3
"""Apply explicit offline row-bit patches; never import or access the DUT."""
import argparse, hashlib, json
from pathlib import Path

def sha(data): return hashlib.sha256(data).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--cases',type=Path,required=True);p.add_argument('--scenario',required=True);p.add_argument('--assembled-prefix',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 c=json.loads(a.cases.read_text())['scenarios'][a.scenario];base=Path(str(a.assembled_prefix)+'.bin').read_bytes();meta=json.loads(Path(str(a.assembled_prefix)+'.meta.json').read_text())
 assert meta['sha256']==sha(base) and meta['image_bytes']==len(base)
 assert bytes(int(x,16) for x in Path(str(a.assembled_prefix)+'.hex').read_text().split())==base
 assert [int(x,16) for x in Path(str(a.assembled_prefix)+'.rows.hex').read_text().split()]==[int.from_bytes(base[i:i+8],'little') for i in range(0,len(base),8)]
 assert len(meta['rows'])*8==len(base)
 for i,r in enumerate(meta['rows']):
  assert r['row']==i and r['byte_address']==8*i and r['word_hex']==f"{int.from_bytes(base[8*i:8*i+8],'little'):016x}" and r['bytes_hex']==base[8*i:8*i+8].hex()
 image=bytearray(base);ledger=[]
 for patch in c['patches']:
  row,lsb,width,value=(patch[k] for k in ('row','lsb','width','value'));assert 0<=row<len(base)//8 and 0<=lsb<64 and 0<width<=64-lsb and 0<=value<1<<width
  old=int.from_bytes(image[8*row:8*row+8],'little');mask=((1<<width)-1)<<lsb;new=(old&~mask)|(value<<lsb)
  image[8*row:8*row+8]=new.to_bytes(8,'little');ledger.append({**patch,'mask_hex':f'{mask:016x}','before_word_hex':f'{old:016x}','after_word_hex':f'{new:016x}'})
 image=bytes(image);a.output.mkdir();(a.output/'image.bin').write_bytes(image);(a.output/'image.hex').write_text(''.join(f'{v:02x}\n' for v in image));(a.output/'image.rows.hex').write_text(''.join(f"{int.from_bytes(image[i:i+8],'little'):016x}\n" for i in range(0,len(image),8)))
 (a.output/'tx.hex').write_text(''.join(f'{v:02x}\n' for v in c['tx_bytes']))
 receipt={'scenario':a.scenario,'program':c['program'],'cases_path':str(a.cases),'cases_sha256':sha(a.cases.read_bytes()),'assembled_prefix':str(a.assembled_prefix),'assembled_sha256':sha(base),'assembled_meta_sha256':sha(Path(str(a.assembled_prefix)+'.meta.json').read_bytes()),'patches':ledger,'image_bytes':len(image),'image_sha256':sha(image),'output_files':{f:{'sha256':sha((a.output/f).read_bytes()),'bytes':(a.output/f).stat().st_size} for f in ['image.bin','image.hex','image.rows.hex','tx.hex']}}
 receipt['rows']=[{'row':i,'before':f"{int.from_bytes(base[8*i:8*i+8],'little'):016x}",'after':f"{int.from_bytes(image[8*i:8*i+8],'little'):016x}"} for i in range(len(base)//8) if base[8*i:8*i+8]!=image[8*i:8*i+8]]
 (a.output/'patch-ledger.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,sort_keys=True))
if __name__=='__main__':main()
