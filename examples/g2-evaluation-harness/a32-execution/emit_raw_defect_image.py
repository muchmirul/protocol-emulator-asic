#!/usr/bin/env python3
"""Emit declared narrow A32 raw words, not official assembler-accepted instructions."""
import argparse,hashlib,json,re
from pathlib import Path

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('program',type=Path);parser.add_argument('--capacity',required=True,type=int,choices=(128,256))
 parser.add_argument('--output-prefix',required=True,type=Path);args=parser.parse_args()
 program=json.loads(args.program.read_text())
 if set(program)!={'raw_record_words_hex'}:raise ValueError('explicit raw source schema required; no rows/alias/fallback')
 words=program['raw_record_words_hex']
 if not isinstance(words,list) or not words or any(not isinstance(word,str) or re.fullmatch('[0-9a-fA-F]{8}',word) is None for word in words):raise ValueError('nonempty exact32-bit hex word list required')
 if len(words)*4>args.capacity:raise ValueError('raw image exceeds declared store capacity')
 data=b''.join(int(word,16).to_bytes(4,'little') for word in words)
 paths={key:Path(str(args.output_prefix)+suffix) for key,suffix in {'bin':'.bin','hex':'.hex','rows':'.rows.hex','metadata':'.meta.json'}.items()}
 if any(path.exists() for path in paths.values()):raise ValueError('raw image outputs must be new')
 rows=[]
 for index,text in enumerate(words):
  word=int(text,16)
  rows.append({'index':index,'byte_offset':index*4,'word':word,'word_hex':'%08x'%word,'op':'RAW_RECORD','raw_opcode':word>>27,'next':(word>>21)&63,'stamp':bool((word>>20)&1),'arg':word&0xfffff})
 metadata={'format':'A32-raw-source-v1','source_kind':'raw_record_words_hex','official_assembler_accepted':False,'provenance':'Explicit raw source, not official assembler accepted; selected before producer invocation, never fallback after failure.','source_path':str(args.program.resolve()),'source_bytes':args.program.stat().st_size,'source_sha256':sha(args.program),'raw_source_sha256':sha(args.program),'capacity_bytes':args.capacity,'record_bits':32,'image_bytes':len(data),'image_sha256':hashlib.sha256(data).hexdigest(),'row_count':len(rows),'rows':rows,'labels':{}}
 paths['bin'].write_bytes(data);paths['hex'].write_text(''.join('%02x\n'%byte for byte in data))
 paths['rows'].write_text(''.join('%08x\n'%int(word,16) for word in words));paths['metadata'].write_text(json.dumps(metadata,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'source':{'path':str(args.program),'sha256':sha(args.program)},'outputs':{key:{'path':str(path),'sha256':sha(path)} for key,path in paths.items()},'official_assembler_accepted':False},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
