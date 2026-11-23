"""Identify the user macro in a frozen Git archive and saved LibreLane final views."""
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
import tarfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_id(path):
    with path.open('rb') as f:
        return {'bytes': path.stat().st_size, 'sha256': hashlib.file_digest(f, 'sha256').hexdigest()}


def gds_hierarchy(path):
    # STRNAME declares a structure. SNAME names the structure used by SREF/AREF.
    data = path.read_bytes()
    offset = 0
    defined, used = set(), set()
    while offset < len(data):
        length, typ = struct.unpack_from('>HH', data, offset)
        assert length >= 4 and length % 2 == 0 and offset + length <= len(data)
        if typ in (0x0606, 0x1206):
            name = data[offset+4:offset+length].rstrip(b'\0').decode('ascii')
            if typ == 0x0606:
                assert name not in defined
                defined.add(name)
            else:
                used.add(name)
        offset += length
    assert typ == 0x0400  # ENDLIB
    return {'structures':len(defined), 'roots':sorted(defined-used), 'undefined_refs':sorted(used-defined)}

with tarfile.open(sys.argv[1]) as archive:
    commit = archive.pax_headers['comment']
    assert commit == '57c21a7cb1eef068f5973191520fc33b270c0293'
    files = {x.name: archive.extractfile(x).read() for x in archive.getmembers() if x.isfile()}
manifest, = [n for n in files if n.endswith('freeze-manifest.json')]
sets = json.loads(files[manifest])['sets']
info = files['info.yaml'].decode()
root_top = re.search(r'^  top_module:\s*"(\w+)"',info,re.M)[1]
module, = re.findall(r'^module (\w+) \(', files['src/project.v'].decode(), re.M)
assert module == root_top
sources, = re.findall(r'^  source_files:\s*\n((?:    - .*\n)+)', info, re.M)
root_sources = re.findall(r'^    - "([^"]+)"',sources,re.M)
assert root_sources == ['project.v']
assert re.search(rb'^PROJECT_SOURCES = project\.v$', files['test/Makefile'], re.M)
assert root_top.encode() in files['test/tb.v'] and b"assign uio_oe = 8'd0;" in files['src/project.v']
run = Path(sets['mapped_physical_hardware']['run_identity']['run_dir'])
stage = run / '72-misc-reportmanufacturability'
state = json.loads((stage/'state_out.json').read_text())
top = json.loads((stage/'config.json').read_text())['DESIGN_NAME']
assert top != root_top
rtl = {p['name']: file_id(Path(p['path'])) for p in sets['rtl_and_reviewed_semantics']['files']}
assert len(rtl) == 7 and all(rtl[p['name']]['sha256']==p['sha256'] for p in sets['rtl_and_reviewed_semantics']['files'])
views = {}
for kind in ('gds','lef','def','nl'):
    p, = (run/'final'/kind).glob('*')
    selected = Path(state[kind])
    ident = file_id(p)
    assert file_id(selected) == ident
    views[kind] = dict(final=str(p.relative_to(run)), state_source=str(selected.relative_to(run)), **ident)
gds = gds_hierarchy(run / views['gds']['final'])
assert gds['roots'] == [top] and not gds['undefined_refs']
lef = (run / views['lef']['final']).read_text(); assert ('MACRO '+top+'\n') in lef
oe = sorted(re.findall(r'^\s*PIN (uio_oe\[\d+\])$',lef,re.M)); assert oe == [f'uio_oe[{k}]' for k in range(8)]
print(json.dumps(dict(commit=commit,tag_inputs={n:digest(b) for n,b in sorted(files.items())},
                      root=dict(top=root_top,source_files=root_sources,uio_oe='constant zero'),
                      macro=dict(top=top,run=str(run),rtl=rtl,final_state=file_id(stage/'state_out.json'),
                                 final_config=file_id(stage/'config.json'), views=views,gds_hierarchy=gds,lef_oe=oe)),indent=2))
