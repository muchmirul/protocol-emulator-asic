#!/usr/bin/env python3
"""Strict finite C128 raw source emitter for narrow independent defect regressions."""
import argparse,hashlib,json,re
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('case',type=Path);p.add_argument('program',type=Path);p.add_argument('prefix',type=Path);a=p.parse_args()
 c=json.loads(a.case.read_text());program=json.loads(a.program.read_text())
 if c['branch']!='C128' or c['capacity_bytes'] not in (128,256) or set(program)!={'raw_record_words_hex'}:raise ValueError('explicit C128 raw source required')
 words=program['raw_record_words_hex']
 if not isinstance(words,list) or not 1<=len(words)<=c['capacity_bytes']//16 or any(not isinstance(w,str) or re.fullmatch('[0-9a-fA-F]{32}',w)is None for w in words):raise ValueError('raw word width/extent')
 words=[w.lower() for w in words];image=b''.join(int(w,16).to_bytes(16,'little') for w in words)
 if words!=[w.lower() for w in c['manual_record_words_hex']] or image.hex()!=c['manual_image_hex'].lower():raise ValueError('raw public source differs from independently frozen case image')
 metadata={'source_kind':'raw_record_words_hex','record_bits':128,'raw_source_sha256':hashlib.sha256(a.program.read_bytes()).hexdigest(),'official_assembler_accepted':False,'format':'C128-v0-raw-source','producer':'explicit raw source, not official assembler accepted','capacity_bytes':c['capacity_bytes'],'size_bytes':len(image),'row_count':len(words),'image_sha256':hashlib.sha256(image).hexdigest(),'source_sha256':hashlib.sha256(a.program.read_bytes()).hexdigest(),'case_sha256':hashlib.sha256(a.case.read_bytes()).hexdigest(),'rows':[{'index':i,'byte_offset':16*i,'word_hex':w,'bytes_hex':int(w,16).to_bytes(16,'little').hex(),'kind':'RAW_SOURCE','raw_kind':int(w,16)>>124,'raw_subop':(int(w,16)>>111)&31} for i,w in enumerate(words)]}
 outputs={'.bin':image,'.hex':''.join('%02x\n'%b for b in image).encode(),'.rows.hex':('\n'.join(words)+'\n').encode(),'.meta.json':(json.dumps(metadata,indent=2)+'\n').encode()}
 if any(Path(str(a.prefix)+suffix).exists() for suffix in outputs):raise ValueError('refuse existing raw output')
 for suffix,data in outputs.items():
  with Path(str(a.prefix)+suffix).open('xb') as out:out.write(data)
 return 0
if __name__=='__main__':raise SystemExit(main())
