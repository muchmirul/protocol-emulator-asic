#!/usr/bin/env python3
"""Map archived anonymous BTOR2 IDs to X operand sites on Yosys 0.33.

Run with a new scratch directory. This does not invoke a solver.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FORMAL = HERE.parent
TOP = 'g2_c128_fml'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def records(text):
    return [row for line in text.splitlines() if (row := line.partition(';')[0].strip())]


def exported(out):
    names = ('g2_c128.sv', 'g2_record_fetch.sv', 'g2_ac_scalar_decode.sv',
             'g2_ac_serial_payload.sv', 'g2_ac_pins.sv')
    files = [FORMAL / 'dut_fml' / name for name in names] + [FORMAL / 'properties_fml.sv']
    flow = ['read_verilog -sv -formal ' + ' '.join(str(f) for f in files),
            f'hierarchy -top {TOP}', 'proc', 'flatten', 'memory', 'opt', 'dffunmap',
            f'write_json {out}/beforeclk.json', 'clk2fflogic', f'write_json {out}/postclk.json',
            'check -assert', f'write_btor {out}/plain.btor', 'setundef -anyseq',
            f'write_json {out}/anyseq.json', f'write_btor -v {out}/anyseq.btor']
    script = out / 'audit.ys'
    script.write_text('\n'.join(flow) + '\n')
    with (out / 'yosys.log').open('w') as log:
        subprocess.run(['timeout','12s','prlimit','--as=536870912','--','yosys','-Q','-s',str(script)],
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    return files


def analyze(out, files):
    def net(name):
        return json.loads((out / f'{name}.json').read_text())['modules'][TOP]

    before_clk, plain, tagged = (net(n) for n in ('beforeclk', 'postclk', 'anyseq'))
    archive = FORMAL / 'flow/design_fml.btor'
    original = records(archive.read_text())
    assert original == records((out / 'plain.btor').read_text())
    verbose = (out / 'anyseq.btor').read_text()
    tag_records = records(verbose)
    original_anon = {int(s[0]) for row in original if (s := row.split())[1] == 'input' and len(s) == 3}
    assert len(original_anon) == 266
    driven = {int(s[3]) for row in tag_records if (s := row.split())[1] == 'next'}
    inited = {int(s[3]) for row in tag_records if (s := row.split())[1] == 'init'}
    free = {int(s[0]) for row in tag_records if (s := row.split())[1] == 'state' and int(s[0]) not in driven}
    assert free == original_anon and not free & inited
    normalized = [row.replace(' state ',' input ',1) if int(row.split()[0]) in free else row for row in tag_records]
    assert normalized == original

    tag_names = {}
    for prev, here in zip(verbose.splitlines(), verbose.splitlines()[1:]):
        line = re.fullmatch(r'\s*(\d+) state \d+\s*',here)
        if line and (node := int(line[1])) in free:
            tag_names[node] = re.search(r'(\$auto\$setundef\S+)$',prev)[1]
    tagged_cells = tagged['cells']
    replacements = {n: cell['connections']['Y'] for n, cell in tagged_cells.items() if cell['type'] == '$anyseq'}
    assert len(set(tag_names.values())) == len(tag_names) == len(replacements) == 266
    assert set(tag_names.values()) == replacements.keys()
    by_bit = {bit:n for n,bits in replacements.items() for bit in bits}

    def undef_sites(module):
        return {(n,p):tuple(i for i,x in enumerate(bits) if x=='x')
                for n,cell in module['cells'].items() for p,bits in cell['connections'].items() if 'x' in bits}

    locations = undef_sites(plain)
    assert locations == undef_sites(before_clk) and not undef_sites(tagged)
    users = defaultdict(list)
    old_to_new, new_to_old = {}, {}
    for name, cell in tagged_cells.items():
        if name in replacements:
            continue
        for port, bits in cell['connections'].items():
            old = plain['cells'][name]['connections'][port]
            assert len(old)==len(bits)
            for i,(a,b) in enumerate(zip(old,bits)):
                if isinstance(a, int) and isinstance(b, int) and b not in by_bit:
                    assert old_to_new.setdefault(a,b)==b and new_to_old.setdefault(b,a)==a
                else:
                    assert a==b or (a=='x' and b in by_bit)
                if b in by_bit:
                    assert a=='x'
                    users[by_bit[b]].append((name,port,i))
    assert not any(bit in by_bit for d in tagged['ports'].values() for bit in d['bits'])
    aliases = defaultdict(set)
    for name, entry in tagged['netnames'].items():
        old = plain['netnames'].get(name)
        if not old:
            continue
        for i, bit in enumerate(entry['bits']):
            if bit in by_bit:
                assert old['bits'][i]=='x'
                aliases[by_bit[bit]].add(name)
    cone = json.loads((FORMAL / 'review-2026-11-21/anonymous-input-audit.json').read_text())
    assert {node for node,name in tag_names.items() if users[name]} == set(cone['bad_or_output_cone_via_state_inputs'])
    region_counts = Counter()
    binding = {}
    for node,name in sorted(tag_names.items()):
        sites = defaultdict(list)
        for cell,port,bit in users[name]:
            sites[cell,port].append(bit)
        descriptors = []
        for (cell,port),bits in sorted(sites.items()):
            prev = plain['cells'][cell]
            region = ('fetch' if 'fetch_unit' in cell else 'serial' if 'data_unit' in cell else
                      'pins' if 'pin_unit' in cell else 'core' if 'dut.' in cell else 'wrapper')
            descriptors.append({'cell': cell.replace(str(ROOT)+'/', ''), 'type':prev['type'], 'port':port,
                                'bit_offsets':bits, 'source':prev['attributes'].get('src','').replace(str(ROOT)+'/', ''),
                                'region':region})
        assert len(descriptors)<=1
        region_counts[descriptors[0]['region'] if descriptors else 'net_alias_only'] += 1
        binding[node] = {'width':len(replacements[name]),'tag':name,'sites':descriptors,
                         **({'net_aliases': sorted(alias.replace(str(ROOT)+'/', '') for alias in aliases[name])} if not descriptors else {})}
    return {'scope': 'Origin audit only; not reachable masking, formal equivalence, or a solver run.',
            'source_sha256':{str(f.relative_to(ROOT)):sha(f) for f in [*files,archive]},
            'canonical_records':len(original), 'input_count':sum(row.split()[1]=='input' for row in original),
            'anonymous_input_count':len(binding), 'region_counts':dict(region_counts),
            'node_bindings':binding}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch', type=Path)
    out = parser.parse_args().scratch.resolve()
    out.mkdir(exist_ok=True)
    assert not any(out.iterdir()), 'Use an empty scratch directory'
    files = exported(out)
    print(json.dumps(analyze(out,files),indent=2))


if __name__ == '__main__':
    main()
