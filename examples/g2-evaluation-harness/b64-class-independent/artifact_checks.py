"""Independent artifact integrity and four-state helpers; no DUT execution."""
from pathlib import Path
import hashlib, json

class CheckFailure(AssertionError):
    pass

def require(condition, message):
    if not condition:
        raise CheckFailure(message)

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read_json(path):
    return json.loads(Path(path).read_text())

def integer(value, base=10):
    if isinstance(value, int):
        return value
    require(isinstance(value, str), 'numeric type')
    require(not any(c in value.lower() for c in 'xz'), 'unknown numeric value')
    return int(value, base)

def strong_driver(value, enable):
    if enable == '0' or value == 'z':
        return None
    if enable == '1':
        return value
    return 'x'

def resolve_bit(value, oe, peer_value, peer_oe, pullup):
    drivers = [strong_driver(value, oe), strong_driver(peer_value, peer_oe)]
    drivers = [d for d in drivers if d is not None]
    if not drivers:
        return '1' if pullup else 'z'
    if 'x' in drivers or len(set(drivers)) > 1:
        return 'x'
    return drivers[0]

def resolve_bus(value, oe, peer_value, peer_oe):
    require(all(isinstance(x,str) and len(x)==8 for x in (value,oe,peer_value,peer_oe)), 'pin vector width')
    require(all(set(x) <= set('01xz') for x in (value,oe,peer_value,peer_oe)), 'pin alphabet')
    return ''.join(resolve_bit(v,e,pv,pe,i>=2) for i,(v,e,pv,pe) in enumerate(zip(value,oe,peer_value,peer_oe)))

def verify_inventory(identity):
    entries = identity['files'] + identity.get('native_tool_files', [])
    require(entries, 'empty source/tool inventory')
    snapshots = [x['snapshot'] for x in entries]
    require(len(snapshots)==len(set(snapshots)), 'duplicate snapshot path')
    for entry in entries:
        path=Path(entry['snapshot'])
        require(path.is_file(), 'missing frozen input: '+str(path))
        require(sha(path)==entry['sha256'], 'frozen input digest: '+str(path))
        if 'bytes' in entry:
            require(path.stat().st_size==entry['bytes'], 'frozen input length: '+str(path))
    return entries

def verify_images(prefix, patch=None):
    prefix=Path(prefix)
    image=prefix.with_suffix('.bin').read_bytes()
    hexbytes=bytes(int(x,16) for x in prefix.with_suffix('.hex').read_text().split())
    rows=[int(x,16) for x in Path(str(prefix)+'.rows.hex').read_text().split()]
    metadata=read_json(Path(str(prefix)+'.meta.json'))
    require(image==hexbytes, 'bin/hex byte join')
    require(image==b''.join(w.to_bytes(8,'little') for w in rows), 'bin/rows little-endian join')
    require(metadata['capacity_bytes']==256, 'B256 capacity')
    require(len(metadata['rows'])==len(rows), 'metadata complete row extent')
    for index,row in enumerate(metadata['rows']):
        require(row['row']==index and row['byte_address']==8*index and row['bytes_hex']==int(row['word_hex'],16).to_bytes(8,'little').hex(), 'metadata row address/bytes')
    require(metadata['image_bytes']==len(image) and metadata['row_count']*8==len(image), 'image extent')
    if patch is None:
        require(metadata['sha256']==hashlib.sha256(image).hexdigest(), 'image metadata sha')
        require([int(r['word_hex'],16) for r in metadata['rows']]==rows, 'image metadata rows')
    else:
        # Raw images deliberately bypass encoder rejection. Source and exact patch
        # must remain discoverable; the native byte image is still the authority.
        before=[int(r['word_hex'],16) for r in metadata['rows']]
        require(hashlib.sha256(b''.join(w.to_bytes(8,'little') for w in before)).hexdigest()==metadata['sha256'], 'unpatched metadata sha')
        expected=before.copy()
        for entry in patch['rows']:
            index=entry['row']
            require(expected[index]==int(entry['before'],16), 'raw patch before')
            expected[index]=int(entry['after'],16)
        require(expected==rows, 'raw patch exact changed bits')
        if 'sha256' in patch:
            require(hashlib.sha256(image).hexdigest()==patch['sha256'], 'patched image sha')
    return image,rows,metadata

def parse_vcd(path):
    scopes=[];defs={};widths={};events=[];time=0;in_defs=True
    for line in Path(path).read_text().splitlines():
        line=line.strip()
        if not line:
            continue
        if in_defs:
            parts=line.split()
            if line.startswith('$scope '):
                scopes.append(parts[2])
            elif line.startswith('$upscope'):
                scopes.pop()
            elif line.startswith('$var '):
                code=parts[3];name='.'.join(scopes+[parts[4]])
                defs[name]=code;widths[code]=int(parts[2])
            elif line.startswith('$enddefinitions'):
                in_defs=False
            continue
        if line.startswith('#'):
            time=int(line[1:])
        elif line[0] in '01xz':
            events.append((time,line[1:],line[0]))
        elif line[0] in 'bB':
            value,code=line[1:].split()
            width=widths[code]
            lead=value[0] if value[0] in 'xz' else '0'
            events.append((time,code,value.rjust(width,lead)))
    require(defs and events, 'empty VCD')
    return defs,events


def verify_producer(build, expected_model, expected_serial):
    build=Path(build)
    identity=read_json(build/'source-identity.json')
    entries=verify_inventory(identity)
    require(identity['image_bytes_parameter']==256,'unchanged B256 parameter')
    matches={}
    for suffix,wanted in [('candidate-b/g2_b64.sv',expected_model),('g2_serial_slice.sv',expected_serial)]:
        candidates=[e for e in entries if e['source'].endswith(suffix)]
        require(len(candidates)==1 and candidates[0]['sha256']==wanted, 'unchanged model binding: '+suffix)
        matches[suffix]=candidates[0]['snapshot']
    manifest=read_json(build/'commands.json')
    require(manifest['status']=='complete' and manifest['success'] is True,'completed successful producer manifest')
    commands=manifest['commands']
    require(commands, 'producer manifest empty')
    for c in commands:
        require(all(k in c for k in ('label','argv','cwd','environment','resource_limits','pre_command_inventory','started_utc','ended_utc','exit_code','stdout','stderr')), 'unfinished producer command')
        require(c['exit_code']==0, 'producer native/assembly failure')
        require(Path(c['stdout']).is_file() and Path(c['stderr']).is_file(), 'missing producer logs')
        require(c['started_utc']<=c['ended_utc'], 'producer command chronology')
        before=read_json(c['pre_command_inventory'])
        require(before['completed_before_command_utc']<=c['started_utc'],'command input frozen too late')
        for r in before['inputs']:
            require(sha(r['path'])==r['sha256'] and sha(r['frozen'])==r['sha256'],'per-command frozen input identity')
            require(Path(r['frozen']).stat().st_size==r['bytes'],'per-command frozen input length')
    compile_commands=[c for c in commands if c['label']=='compile']
    require(len(compile_commands)==1, 'one frozen compile per attempt')
    command=compile_commands[0]
    require(all(path in command['argv'] for path in matches.values()), 'compiled inputs not frozen source')
    require(not any(str(a).startswith('-P') for a in command['argv']), 'unexpected parameter override')
    require(identity['created_before_commands_utc']<=commands[0]['started_utc'],'source inventory after first command')
    artifacts=read_json(build/'artifact-hashes.json')
    for relative,record in artifacts.items():
        path=build/relative
        require(sha(path)==record['sha256'] and path.stat().st_size==record['bytes'],'producer artifact inventory: '+relative)
    return identity,commands


def verify_loaded_image(build, name, case):
    build=Path(build)
    assembled=build/'assembled'/case['program']
    base,base_rows,metadata=verify_images(assembled)
    directory=build/'images'/name
    ledger=read_json(directory/'patch-ledger.json')
    require(ledger['program']==case['program'] and ledger['scenario']==name, 'patch program association')
    require(Path(ledger['assembled_prefix'])==assembled and ledger['assembled_sha256']==hashlib.sha256(base).hexdigest(), 'patch assembled source binding')
    require(ledger['assembled_meta_sha256']==sha(Path(str(assembled)+'.meta.json')), 'patch assembled metadata binding')
    require(ledger['cases_sha256']==sha(ledger['cases_path']), 'patch frozen cases identity')
    require(set(ledger['output_files'])=={'image.bin','image.hex','image.rows.hex','tx.hex'}, 'loaded output inventory exact set')
    for filename,record in ledger['output_files'].items():
        require(sha(directory/filename)==record['sha256'] and (directory/filename).stat().st_size==record['bytes'], 'patched output identity: '+filename)
    image=(directory/'image.bin').read_bytes()
    require(image==bytes(int(x,16) for x in (directory/'image.hex').read_text().split()),'loaded bin/hex join')
    rows=[int(x,16) for x in (directory/'image.rows.hex').read_text().split()]
    require(image==b''.join(w.to_bytes(8,'little') for w in rows),'loaded rows little-endian join')
    expected=base_rows.copy()
    patches=ledger['patches']
    require(len(patches)==len(case['patches']), 'exact number raw field patches')
    for patch,declared in zip(patches,case['patches']):
        for key in ('row','field','lsb','width','value'):
            require(patch[key]==declared[key],'raw patch declared field: '+key)
        row,bit,width,value=(declared[k] for k in ('row','lsb','width','value'))
        mask=((1<<width)-1)<<bit
        require(int(patch['mask_hex'],16)==mask,'raw patch bit mask')
        require(int(patch['before_word_hex'],16)==expected[row],'raw patch ordered before')
        expected[row]=(expected[row]&~mask)|(value<<bit)
        require(int(patch['after_word_hex'],16)==expected[row],'raw patch ordered after')
    require(expected==rows,'raw patch only declared bytes')
    require(ledger['image_bytes']==len(image) and ledger['image_sha256']==hashlib.sha256(image).hexdigest(), 'loaded image ledger binding')
    tx=bytes(int(x,16) for x in (directory/'tx.hex').read_text().split())
    require(tx==bytes(case['tx_bytes']), 'loaded TX file exact bytes')
    return image,rows,metadata
