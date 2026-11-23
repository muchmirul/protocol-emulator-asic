"""Match each OE bit across the frozen mapped Verilog, DEF, and LEF."""
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path

identity = json.loads((Path(__file__).resolve().parent.parent / 'identity.json').read_text())
macro = identity['macro']
texts = {}
for kind in ('nl', 'def', 'lef'):
    view = macro['views'][kind]
    raw = (Path(macro['run']) / view['final']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == view['sha256']
    texts[kind] = raw.decode()
nl, de, le = (texts[k] for k in ('nl', 'def', 'lef'))
top = macro['top']
assert f'module {top} (' in nl and f'DESIGN {top} ;' in de and f'MACRO {top}\n' in le
assert 'output [7:0] uio_oe;' in nl

def one(pattern, text):
    result, = re.findall(pattern, text, re.M)
    return result

dbu = int(one(r'^UNITS DISTANCE MICRONS (\d+) ;$', de))
assert one(r'^  ORIGIN ([\d.]+ [\d.]+) ;$', le).split() == ['0.000', '0.000']
lef_size = [Decimal(a) * dbu for a in one(r'^  SIZE ([\d.]+) BY ([\d.]+) ;$', le)]
assert list(map(int, one(r'^DIEAREA \( 0 0 \) \( (\d+) (\d+) \) ;$', de))) == lef_size
rows = []
for i in range(8):
    name = f'uio_oe[{i}]'
    s = re.escape(name)
    inst, pin = one(r'^    - ' + s + r' \( PIN ' + s + r' \) \( (\S+) (\w+) \) \+ USE SIGNAL$', de)
    cell = one(r'^    - ' + inst + r' (\w+) \+ PLACED \(', de)
    ports = one(r'^ ' + cell + ' ' + inst + r' \(([^;]+)\);$', nl)
    assert one(r'\.(\w+)\(' + s + r'\)', ports) == pin
    pin_def = one(r'^    - ' + s + r' \+ NET ' + s + r' \+ DIRECTION OUTPUT \+ USE SIGNAL\n([^;]+);$', de)
    layer, x0, y0, x1, y1, cx, cy = one(r'^        \+ LAYER (\w+) \( (-?\d+) (-?\d+) \) \( (-?\d+) (-?\d+) \)\n        \+ PLACED \( (\d+) (\d+) \) N $', pin_def)
    x, y = int(cx), int(cy)
    rect = [x+int(x0), y+int(y0), x+int(x1), y+int(y1)]
    pin_lef = one(r'^  PIN ' + s + r'\n([\s\S]*?)^  END ' + s + '$', le)
    assert 'DIRECTION OUTPUT ;' in pin_lef and 'USE SIGNAL ;' in pin_lef
    assert one(r'^      LAYER (\w+) ;$', pin_lef) == layer
    coords = one(r'^        RECT ([\d. ]+) ;$', pin_lef).split()
    assert [Decimal(v) * dbu for v in coords] == rect
    assert rect[3] == lef_size[1] and rect[0]+rect[2] == 2*x and rect[1]+rect[3] == 2*y
    rows.append(dict(bit=i, instance=inst, cell=cell, driver_pin=pin, terminal=name,
                     layer=layer, rect_dbu=rect, center_dbu=[x,y]))
print(json.dumps(dict(commit=identity['commit'], macro=top, dbu_per_um=dbu,
                      source_sha256={k:macro['views'][k]['sha256'] for k in texts}, rows=rows), indent=2))
