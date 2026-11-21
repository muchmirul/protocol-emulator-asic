#!/usr/bin/env python3
"""Run a capped, top-level bad image-checksum acceptance test on B17."""
import binascii
import difflib
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FREEZE = ROOT / 'evidence/G4/g407-freeze-20261118/freeze-manifest.json'
FIXTURE = ROOT / 'evidence/G5/g501-adversarial-seeded-2026-11-19/out/h1-uart-midrun/scenario.json'
HOST = 'g303_nibble_host.sv'
CHECK = '     else if(img_crc != crc_stored) d_status = S_IMGCRCE;\n'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def crc(data):
    return binascii.crc_hqx(data, 0xffff)


def pack(op, data=()):
    payload = bytes([op, len(data), *data])
    return ' '.join(f"begin_frame(8'h{b:02x});" for b in payload + crc(payload).to_bytes(2, 'little'))


def make_includes(dest):
    frames = [x for x in json.loads(FIXTURE.read_text())['items'] if x['type'] == 'frame']
    assert [x['op'] for x in frames[:22]] == [0, 1, 16] + [17]*16 + [18, 32, 33]
    meta = frames[2]['payload']
    image = bytearray()
    for write in frames[3:19]:
        data = bytes(write['payload'])
        assert int.from_bytes(data[:2], 'little') == len(image)
        image.extend(data[2:])
    expected = int.from_bytes(bytes(meta[7:9]), 'little')
    assert len(image) == int.from_bytes(bytes(meta[3:5]), 'little') == 256
    assert crc(image) == expected == 0x03d6
    bad = meta.copy()
    bad[7] ^= 1
    lines = [f'if(bad_crc) begin {pack(16, bad)} end', f'else begin {pack(16, meta)} end',
             'reply(bad_crc ? "bad_begin" : "good_begin");']
    for index, write in enumerate(frames[3:19]):
        lines += [pack(17, write['payload']), f'reply(bad_crc ? "bad_write_{index}" : "good_write_{index}");']
    (dest / 'load_uart.svh').write_text('\n'.join(lines) + '\n')
    for name, code, data in [('commit', 18, []), ('status', 1, []), ('arm', 32, frames[20]['payload']),
                              ('start', 33, frames[21]['payload']), ('recover', 2, [])]:
        (dest / f'{name}.svh').write_text(pack(code, data) + '\n')
    return {'image_sha256': hashlib.sha256(image).hexdigest(), 'bytes': len(image),
            'computed_image_crc': expected, 'declared_bad_crc': expected ^ 1}


def read_log(log):
    counted = {}
    replies = {}
    for line in log.splitlines():
        if line.startswith('REPLY '):
            _, label, *values = line.split()
            b = bytes(int(v, 16) for v in values)
            assert len(b) == b[1]+5 and crc(b[:-2]) == int.from_bytes(b[-2:], 'little'), line
            replies.setdefault(label, []).append(b.hex())
        elif line.startswith('PHASE '):
            m = re.fullmatch(r'PHASE (pre|bad|good) run=(\d+) drive_edges=(\d+)', line)
            counted[m[1]] = {'runs':int(m[2]), 'drive_edges':int(m[3])}
    return replies, counted


def decode_b17_status(data):
    # Wire fields are packed from a four-bit state, not byte-aligned as in G1.03.
    assert len(data) == 16
    v = int.from_bytes(data, 'little')
    return (v & 0xf, (v >> 4) & 0xff, (v >> 12) & 0xff,
            (v >> 44) & 0xffff, (v >> 80) & 0x1fffff)


def classify(replies, phases):
    errors = []
    def check(label, op, status, count=1):
        frames = [bytes.fromhex(v) for v in replies[label]]
        assert len(frames)==count and all(b[0] == (op | 0x80) for b in frames), label
        if any(b[2] != status for b in frames):
            errors.append(label + ': unexpected response status')
        return frames[0][3:-2]
    def snapshot(label, want):
        raw = check(label, 1, 0)
        got = decode_b17_status(raw)
        if got[:4] != want:
            errors.append(label + ': unexpected state/flags/reason/accepted')
    for label, count in [('good',2), ('bad',1)]:
        check(label+'_begin', 16, 0, count)
        for index in range(16):
            check(f'{label}_write_{index}', 17, 0, count)
    check('original_commit', 18, 0)
    snapshot('original_ready', (3,1,0,256))
    snapshot('replacement_load',(2,0,0,256))
    check('bad_commit',18,8)
    snapshot('bad_status',(8,4,0,256))
    check('bad_arm',32,4)
    check('bad_start',33,4)
    snapshot('bad_terminal',(8,4,0,256))
    check('recover',2,0)
    snapshot('recovered_empty',(1,0,0,0))
    check('reload_commit',18,0)
    check('good_arm',32,0)
    check('good_start',33,0)
    snapshot('good_terminal',(6,1,1,256))
    assert phases['pre'] == {'runs':0,'drive_edges':0}
    if phases['bad']['runs'] != 0 or phases['bad']['drive_edges'] != 0:
        errors.append('bad phase: invalid image executed')
    assert phases['good']['runs'] == 1 and phases['good']['drive_edges'] > 0
    assert sum(map(len,replies.values())) == 65
    return errors


def capped(args):
    p = subprocess.run(['timeout','12s','prlimit','--as=536870912','--',*args],
                       text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if p.returncode != 0:
        raise RuntimeError((p.returncode,p.stdout[-2400:]))
    return p.stdout


def main(out):
    out.mkdir(exist_ok=True)
    assert not any(out.iterdir())
    assert sha(FREEZE) == 'ca9f768f07dd85534beb9587417f84092f8996d705b84d77f17b331c2bb89f82'
    assert sha(FIXTURE) == '6d366a6a6c624c24a594d4bd08c79f31959c8e5c50a0a22b3204a04a23322b78'
    sources = json.loads(FREEZE.read_text())['sets']['rtl_and_reviewed_semantics']['files']
    expected = {s['name']:s['sha256'] for s in sources}
    assert len(expected) == 7
    def originals():
        return {s['name']:sha(Path(s['path'])) for s in sources}
    assert originals() == expected
    stimulus = make_includes(out)
    variants = {}
    for kind in ('clean','mutant','restored'):
        dest = out / kind
        dest.mkdir()
        for s in sources:
            shutil.copyfile(s['path'], dest / s['name'])
        if kind == 'mutant':
            host = dest / HOST
            text = host.read_text()
            assert text.count(CHECK) == 1
            mutant = text.replace(CHECK, '')
            host.write_text(mutant)
            (out / 'disable-image-crc.patch').write_text(''.join(difflib.unified_diff(
                text.splitlines(True), mutant.splitlines(True), HOST, HOST+'.mutant', n=0)))
        compiled = {s:sha(dest/s) for s in expected}
        assert [s for s in expected if compiled[s] != expected[s]] == ([HOST] if kind == 'mutant' else [])
        sim = dest / 'test.vvp'
        tb = HERE / 'tb_image_validity.sv'
        (dest / 'compile.log').write_text(capped(['iverilog','-g2012','-s','tb_image_validity','-I',str(out),
                             '-o',str(sim),str(tb),*[str(dest/s) for s in expected]]))
        native = capped(['vvp',str(sim)])
        (dest / 'native.log').write_text(native)
        responses, phases = read_log(native)
        errors = classify(responses, phases)
        obs = {'source_sha256':compiled, 'tb_sha256':sha(tb), 'response_frames':sum(map(len,responses.values())),
               'replies':responses, 'phases':phases, 'detector_errors':errors}
        variants[kind] = obs
        (dest / 'observed.json').write_text(json.dumps(obs,indent=2)+'\n')
        if kind == 'mutant':
            assert all(x in errors for x in ('bad_commit: unexpected response status',
                        'bad_status: unexpected state/flags/reason/accepted', 'bad phase: invalid image executed')), errors
            assert bytes.fromhex(responses['bad_commit'][0])[2] == 0
            assert decode_b17_status(bytes.fromhex(responses['bad_status'][0])[3:-2]) == (3,1,0,256,0)
            assert decode_b17_status(bytes.fromhex(responses['bad_terminal'][0])[3:-2]) == (6,1,1,256,29113)
            assert phases['bad']['runs'] == 1 and phases['bad']['drive_edges'] > 0
            assert phases['bad'] == phases['good']
        else:
            assert not errors, (kind,errors)
        print(kind, phases, errors, flush=True)
    assert variants['clean'] == variants['restored']
    assert originals() == expected
    (out/'observations.json').write_text(json.dumps({'stimulus':stimulus,'variants':variants},indent=2)+'\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
