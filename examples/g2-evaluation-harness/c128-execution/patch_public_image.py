#!/usr/bin/env python3
"""Apply declared public byte patches to separate files before public image loading."""
import argparse,copy,hashlib,json
from pathlib import Path

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def artifact(path):return {'path':str(path),'sha256':sha(path)}
def files(prefix):return {key:Path(str(prefix)+suffix) for key,suffix in {'bin':'.bin','hex':'.hex','rows':'.rows.hex','metadata':'.meta.json'}.items()}
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--case',type=Path,required=True);parser.add_argument('--input-prefix',type=Path,required=True)
 parser.add_argument('--output-prefix',type=Path,required=True);parser.add_argument('--receipt',type=Path,required=True)
 args=parser.parse_args();case=json.loads(args.case.read_text())
 if case['branch']!='C128':raise ValueError('this materializer supports C128 only')
 patches=case['producer_patches']
 if not isinstance(patches,list) or not patches:raise ValueError('nonempty declared public byte patch list required')
 source=files(args.input_prefix);destination=files(args.output_prefix)
 if any(path.exists() for path in [*destination.values(),args.receipt]):raise ValueError('postpatch outputs must be new')
 original=source['bin'].read_bytes();data=bytearray(original);metadata=json.loads(source['metadata'].read_text())
 if len(original)%16 or metadata['image_sha256']!=sha(source['bin']):raise ValueError('original assembler binary/metadata mismatch')
 if bytes(int(word,16) for word in source['hex'].read_text().split())!=original:raise ValueError('original byte hex differs')
 original_words=[int.from_bytes(original[offset:offset+16],'little') for offset in range(0,len(original),16)]
 if [int(word,16) for word in source['rows'].read_text().split()]!=original_words:raise ValueError('original row hex differs')
 if [int(row['word_hex'],16) for row in metadata['rows']]!=original_words:raise ValueError('original row metadata differs')
 offsets=set();applied=[]
 for patch in patches:
  if set(patch)!={'byte_offset','value'}:raise ValueError('public patch requires exact byte_offset/value fields')
  offset,value=patch['byte_offset'],patch['value']
  if type(offset)!=int or type(value)!=int or not 0<=offset<len(data) or not 0<=value<=255 or offset in offsets:
   raise ValueError('duplicate/out-of-extent/nonbyte public patch')
  offsets.add(offset);applied.append({'byte_offset':offset,'before':data[offset],'after':value});data[offset]=value
 words=[int.from_bytes(data[offset:offset+16],'little') for offset in range(0,len(data),16)]
 changed_rows=[]
 post=copy.deepcopy(metadata)
 for index,(before,after) in enumerate(zip(original_words,words)):
  if before==after:continue
  row=post['rows'][index];origin=copy.deepcopy(row)
  row.update(original_assembled_fields=origin,word_hex='%032x'%after,bytes_hex=after.to_bytes(16,'little').hex(),kind='RAW_PATCHED',raw_kind=after>>124,next=(after>>120)&15,alt=(after>>116)&15,raw_subop=(after>>111)&31)
  changed_rows.append({'row':index,'before_word_hex':'%032x'%before,'after_word_hex':'%032x'%after})
 post['image_sha256']=hashlib.sha256(data).hexdigest()
 post['producer_patch']={'kind':'declared_public_byte_patches_after_strict_assembly','case':artifact(args.case),'assembled_inputs':{key:artifact(path) for key,path in source.items()},'patches':patches,'applied_bytes':applied,'changed_rows':changed_rows,'source_sha256_unchanged':metadata['source_sha256'],'warning':'This negative image is patched after assembly; it is not a strict assembler-produced legal encoding.'}
 destination['bin'].write_bytes(data)
 destination['hex'].write_text(''.join('%02x\n'%byte for byte in data))
 destination['rows'].write_text(''.join('%032x\n'%word for word in words))
 destination['metadata'].write_text(json.dumps(post,indent=2,sort_keys=True)+'\n')
 receipt={'schema':'g201-c128-public-image-patch-receipt-v1','case':artifact(args.case),'assembler_outputs_preserved':{key:artifact(path) for key,path in source.items()},'postpatch_outputs':{key:artifact(path) for key,path in destination.items()},'declared_patches':patches,'applied_bytes':applied,'changed_rows':changed_rows,'source_sha256_unchanged':metadata['source_sha256'],'hardware_loading':'postpatch bytehex loaded only via public image_we; no DUT RAM access'}
 args.receipt.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
 print(json.dumps(receipt,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
