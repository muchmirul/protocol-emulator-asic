#!/usr/bin/env python3
"""Capped checker sensitivity on frozen RTL and disposable one-line faults."""
import binascii
import difflib
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
DIGESTS = {
    "evidence/G4/g404-switching-2026-11-17/scenarios/s3-full-baseline.json": "7d819bc2d3ed40eb4a4cb1557958dcb30085ed5612c7e970e093152adbb5a293",
    "evidence/G5/g501-adversarial-seeded-2026-11-19/out/f1-clean/scenario.json": "f18fcde9da93ad278447367065603177cd9a9eb358d6dbd8f43acc44447b170a",
    "evidence/G4/g407-freeze-20261118/freeze-manifest.json": "ca9f768f07dd85534beb9587417f84092f8996d705b84d77f17b331c2bb89f82",
    "evidence/G5/g501-adversarial-seeded-2026-11-19/tb/gen_tb_g501.py": "bfac93652d7464a11fe099caf94f26d1011e18dad4e9dfd75747b6c84611a9d3",
    "evidence/G5/g501-adversarial-seeded-2026-11-19/tb/check_g501.py": "8d4a3ef29eca14def0afa12cf22bd2420d4faa477ba6f79adfef8896feaf9089",
    "evidence/G5/g501-adversarial-seeded-2026-11-19/tb/build_g501.py": "6c50839cfacc50b1267c561ae7d1a37f770ad4afd82c135fe5d28bb0d3ba20ad"
}
G4 = ROOT / next(p for p in DIGESTS if p.endswith('s3-full-baseline.json'))
G5 = (ROOT / next(p for p in DIGESTS if p.endswith('gen_tb_g501.py'))).parent.parent
FREEZE = ROOT / next(p for p in DIGESTS if p.endswith('freeze-manifest.json'))
sys.path.insert(0, str(G5 / 'tb'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f'Expected one anchor: {before}')
    return text.replace(before, after)


MUTANTS = {
    'branch': ('g2_ac_scalar_decode.sv', 'condition_value ? branch_row : next_row',
               'condition_value ? next_row : branch_row'),
    'data': ('g303_nibble_host.sv', "if(core_rxre) resp_ram[3 + a_i - 5'd1] <= core_rxdata;",
             "if(core_rxre) resp_ram[3 + a_i - 5'd1] <= core_rxdata ^ 8'h01;"),
}
RX_EXPECTED = [0, 255, 165, 90, 15, 240, 129, 126, 60, 195, 85, 170, 1, 254, 45, 210]


def scenarios():
    s3 = json.loads(G4.read_text())
    seg = s3['expect']['segments'][11:13]
    assert [s['label'] for s in seg] == ['run_i2cack', 'run_i2cnk']
    assert s3['items'][302:321] == s3['items'][328:347]
    data = json.loads((G5 / 'out/f1-clean/scenario.json').read_text())
    branches = {}
    for label, index in (('i2cack', 0), ('i2cnk', 1)):
        # Fresh reset for each polarity; a broken STOP on one path must not
        # suppress the next peer's START.
        spec = {'name': label + '-isolated'}
        spec['items'] = s3['items'][:2] + s3['items'][300 + 26*index:326 + 26*index]
        spec['peers'] = [p for p in s3['peers'] if p['label'] == label]
        spec['expect'] = {'expect_runstarts': 1, 'segments': [seg[index]]}
        branches['branch-' + label] = spec
    return {**branches, 'data': data}


def instrument(text):
    dump = re.search(r'^  \$dumpfile\([^\n]+\n', text, re.M)
    text = replace_once(text, dump.group(0), '')
    # Drive at a falling edge and release after the rising edge's NBA updates.
    text = replace_once(text, '  gg=0; while(!hready)', '  gg=0; @(negedge clk); while(!hready)')
    text = replace_once(text, '@(posedge clk); hvalid=0;', '@(posedge clk); #1; hvalid=0;')
    for nib in ('lo', 'hi'):
        text = replace_once(text, f"{nib}=rnib; rready=1'b1; @(posedge clk); rready=1'b0;",
                            f"{nib}=rnib; rready=1'b1; @(posedge clk); #1; rready=1'b0;")
    text = replace_once(text, '  rbyte_out={hi,lo};',
                        '  rbyte_out={hi,lo};\n  $display("WIREBYTE %02x", rbyte_out);')
    monitor = """
 always @(raw_pins or pin_oe) begin
   $display("PAD_EVENT t=%0t raw=%b oe=%b", $time, raw_pins, pin_oe);
 end
 always @(posedge clk) begin
   if(dut.core.fire && dut.core.op === 5'h0e && dut.core.pc === 8'h80) begin
     #1;
     $display("BRANCH_PC %02x", dut.core.pc);
   end
 end
"""
    return replace_once(text, '\nendmodule\n', monitor + '\nendmodule\n')


def capped(cmd):
    return subprocess.run(['timeout', '12s', 'prlimit', '--as=536870912', '--', *cmd],
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def observe(spec, log):
    raw = bytes(int(byte, 16) for byte in re.findall(r'^WIREBYTE (\S+)$', log, re.M))
    items = [i for i in spec['items'] if i['type'] == 'frame']
    wire = []
    cursor = 0
    for ix, item in enumerate(items):
        size = raw[cursor + 1] + 5
        frame = raw[cursor:cursor+size]
        cursor += size
        op = int(item['op'], 16) if isinstance(item['op'], str) else item['op']
        if len(frame) != size or frame[0] != (op | 0x80) or frame[2] != 0:
            raise ValueError(f'Unexpected response framing or status for frame {ix}')
        if binascii.crc_hqx(frame[:-2], 0xffff) != int.from_bytes(frame[-2:], 'little'):
            raise ValueError(f'Independent raw response CRC mismatch on frame {ix}')
        if op == 0x22:
            wire.append({'frame': ix, 'len': frame[1], 'status': frame[2], 'data': list(frame[3:-2])})
    if cursor != len(raw):
        raise ValueError('Trailing wire capture')
    pads = '\n'.join(re.findall(r'^PAD_EVENT (.+)$', log, re.M))
    if not pads:
        raise ValueError('Missing digital pad observation')
    return {'frames_recomputed': len(items), 'rx': wire,
            'digital_pin_events_sha256': hashlib.sha256(pads.encode()).hexdigest(),
            'digital_pin_event_count': len(pads.splitlines()),
            'pcs': re.findall(r'^BRANCH_PC (\S+)$', log, re.M),
            'cap': re.findall(r'^CAP (i2cack|i2cnk)=(\d+) sr=([0-9a-f]{2})$', log, re.M),
            'ack': re.findall(r'^ACKS (i2cack|i2cnk)=(\d+) resp=([01])$', log, re.M),
            'stops': re.findall(r'^PEERSTOP (i2cack|i2cnk) #(\d+)$', log, re.M),
            'terminals': re.findall(r'^WAITEND (\w+).*? ticks=(\d+) .*? reason=(\S+)$', log, re.M)}


def check_expected(family, variant, verdict, observed):
    mutant = variant == 'mutant'
    errors = verdict['errors']
    if verdict['pass'] != (not mutant) or bool(errors) != mutant:
        raise ValueError(f'Wrong checker polarity: {errors}')
    if family.startswith('branch-'):
        peer = family.removeprefix('branch-')
        ack = peer == 'i2cack'
        takes_ack_path = ack != mutant
        if observed['pcs'] != (['90'] if takes_ack_path else ['e0']):
            raise ValueError(f'Unexpected branch PC: {observed}')
        if observed['ack'] != [(peer, '0', '0' if ack else '1')]:
            raise ValueError(f'Peer did not exercise requested input: {observed}')
        if observed['cap'] != [(peer, '0', '05')]:
            raise ValueError(f'Peer data/count changed: {observed}')
        if observed['stops'] != ([(peer, '1')] if takes_ack_path else []):
            raise ValueError(f'Unexpected pin STOP observation: {observed}')
        ticks, reason = ('676', '01') if takes_ack_path else ('596', '02')
        if observed['terminals'] != [('run_' + peer, ticks, reason)]:
            raise ValueError(f'Unexpected terminal: {observed}')
        if mutant and not any(f'run_{peer} reason: actual={reason}' in e for e in errors):
            raise ValueError(f'Missing branch diagnostic: {errors}')
    else:
        rx, = observed['rx']
        assert rx['len'] == 16 and rx['status'] == 0
        assert rx['data'] == ([byte ^ 1 for byte in RX_EXPECTED] if mutant else RX_EXPECTED)
        assert observed['terminals'] == [('run_uart_rx', '28084', '01')]
        if mutant and (len(errors) != 1 or not errors[0].startswith('run_uart_rx READRX:')):
            raise ValueError(f'Missing or confounded data diagnostic: {errors}')


def main(out):
    if out.exists() and any(out.iterdir()):
        raise ValueError('Output must be absent or empty')
    out.mkdir(exist_ok=True)
    for location, want in DIGESTS.items():
        if digest(ROOT / location) != want:
            raise ValueError(f'Input changed: {location}')
    entries = json.loads(FREEZE.read_text())['sets']['rtl_and_reviewed_semantics']['files']
    src = {e['name']: Path(e['path']) for e in entries}
    expected = {e['name']: e['sha256'] for e in entries}
    assert len(expected) == 7 and {name: digest(path) for name, path in src.items()} == expected
    import gen_tb_g501
    import check_g501
    results = {}
    for family, spec in scenarios().items():
        which, before, after = MUTANTS['branch' if family.startswith('branch-') else family]
        for variant in ('clean', 'mutant', 'restored'):
            d = out / f'{family}-{variant}'
            d.mkdir()
            files = {name: d / name for name in src}
            for name, source in src.items():
                shutil.copyfile(source, files[name])
            if variant == 'mutant':
                original = files[which].read_text()
                mutant = replace_once(original, before, after)
                files[which].write_text(mutant)
                (out / f'{family}.patch').write_text(''.join(difflib.unified_diff(
                    original.splitlines(True), mutant.splitlines(True), which, which + '.mutant', n=0)))
            compiled = {n: digest(p) for n, p in files.items()}
            assert [n for n in compiled if compiled[n] != expected[n]] == ([which] if variant == 'mutant' else [])
            (d / 'scenario.json').write_text(json.dumps(spec, indent=2) + '\n')
            bench = d / 'tb.sv'
            gen_tb_g501.build(spec, bench)
            bench.write_text(instrument(bench.read_text()))
            exe = str(d / 'sim.vvp')
            c = capped(['iverilog', '-g2012', '-s', 'tb', '-o', exe, str(bench), *map(str, files.values())])
            (d / 'compile.log').write_text(c.stdout)
            if c.returncode:
                raise RuntimeError((family, variant, 'compile', c.returncode, c.stdout[-1800:]))
            run = capped(['vvp', exe])
            (d / 'native.log').write_text(run.stdout)
            if run.returncode:
                raise RuntimeError((family, variant, 'simulate', run.returncode, run.stdout[-1800:]))
            verdict = check_g501.check(spec, d)
            observed = observe(spec, run.stdout)
            result = {'source_sha256': compiled, 'bench_sha256': digest(bench), 'legacy': verdict, 'witness': observed}
            results[f'{family}-{variant}'] = result
            (d / 'observed.json').write_text(json.dumps(result, indent=2) + '\n')
            check_expected(family, variant, verdict, observed)
            print(f'{family}-{variant}: legacy={verdict["pass"]}; {observed}', flush=True)
        A, B, C = (results[f'{family}-{v}'] for v in ('clean', 'mutant', 'restored'))
        assert A == C and A['bench_sha256'] == B['bench_sha256']
    assert (results['data-clean']['witness']['digital_pin_events_sha256'] ==
            results['data-mutant']['witness']['digital_pin_events_sha256'])
    assert {name: digest(path) for name, path in src.items()} == expected
    (out / 'observations.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
