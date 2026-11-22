"""Offline only. Prepare the stock C3 plan and use its unmodified commands/tools."""
from pathlib import Path
from importlib.metadata import version
import json, os, subprocess, hashlib
from fixture import Fixture, HERE

os.environ['GLASGOW_TOOLCHAIN'] = 'builtin'
plan = Fixture().assembly.artifact()
out = HERE / 'build'
plan._inner.extract(out)
plan.archive(HERE / 'plan.zip')
env = os.environ | plan.toolchain.env_vars
with (HERE / 'build.log').open('w') as log:
    subprocess.run(['sh', 'build_top.sh'], cwd=out, stdout=log, stderr=subprocess.STDOUT,
                   env=env, check=True, timeout=180)
image = plan.bitstream_id + (out / 'top.bin').read_bytes()
(HERE / 'c3-fetch.bin').write_bytes(image)
meta = {'framework_id':plan.bitstream_id.hex(), 'bytes_including_header':len(image),
        'bitstream_sha256':hashlib.sha256(image).hexdigest(),
        'versions':{p:version(p) for p in ['glasgow','amaranth','yowasp-yosys','yowasp-nextpnr-ice40']},
        'toolchain':plan.toolchain.versions}
(HERE / 'build-info.json').write_text(json.dumps(meta, indent=2)+'\n')
print(json.dumps(meta, indent=2))
