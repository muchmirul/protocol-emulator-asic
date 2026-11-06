#!/usr/bin/env python3
"""Materialize explicit annotated malformed public bytes. Not a behavioral model."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('expected',type=Path);p.add_argument('prefix',type=Path);a=p.parse_args()
e=json.loads(a.expected.read_text());words=e['raw_words'];data=b''.join(w.to_bytes(4,'little') for w in words)
a.prefix.with_suffix('.bin').write_bytes(data)
a.prefix.with_suffix('.hex').write_text(''.join('%02x\n'%x for x in data))
a.prefix.with_suffix('.rows.hex').write_text(''.join('%08x\n'%x for x in words))
a.prefix.with_suffix('.meta.json').write_text(json.dumps({'role':'explicit raw illegal image','source':str(a.expected),'source_sha256':hashlib.sha256(a.expected.read_bytes()).hexdigest(),'image_sha256':hashlib.sha256(data).hexdigest(),'words':words},indent=2)+'\n')
