"""Check all 16 C3 applet connectors in the mapped design. No USB access."""
from pathlib import Path
import json
m = json.loads((Path(__file__).parent/'build/top.json').read_text())['modules']['top']
for port in ['a','b']:
    for pin in range(8):
        for sig in ['io', 'oe']:
            name=f'port_{port}_{pin}__{sig}__io'
            bit=m['ports'][name]['bits']
            (cell,)= [v for v in m['cells'].values() if v['type']=='SB_IO' and
                     v['connections']['PACKAGE_PIN']==bit]
            c=cell['connections']
            assert c['OUTPUT_ENABLE'] == (['0'] if sig=='io' else ['1'])
            if sig=='oe': assert c['D_OUT_0']==['0']
            print(f'{name}: SB_IO OE={c["OUTPUT_ENABLE"][0]} OUT={c["D_OUT_0"][0]}')
print('PASS all 16 applet GPIO drivers disabled; 16 translator OE outputs tied low')
