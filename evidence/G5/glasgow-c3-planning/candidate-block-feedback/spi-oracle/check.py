"""Compare decoded pin windows AND wire replies against the portable vector. Also check DUT RAM read counts."""
import json,re
from binascii import crc_hqx
from pathlib import Path
v=json.loads(Path('expected-vector.json').read_text()); ref=json.loads(Path('frozen/windows.json').read_text()); summary={}
for key,c in v['cases'].items():
    p=Path('cap'+key); cap=int(key); raw=(p/'native.stdout').read_text(); obs=re.findall(r'^REPLY (\d+) ([0-9a-f]+)$',raw,re.M); assert len(obs)==len(c['frames']) and 'COMPLETE\n' in raw
    for i,(row,(idx,reply)) in enumerate(zip(c['frames'],obs)):
        assert int(idx)==i and row['expected_reply_hex']==reply,(cap,i,reply,row)
        for k,s in enumerate([row['request_hex'],reply]):
            b=bytes.fromhex(s); assert len(b)==b[1]+(4 if not k else 5); assert crc_hqx(b[:-2],0xffff)==int.from_bytes(b[-2:],'little')
        if 'expected_RAM_reads' in row: assert f"READ_RX {i} RAM_reads={row['expected_RAM_reads']}\n" in raw
    w=json.loads((p/'windows.json').read_text()); assert w==ref
    s=c['expected_terminal']; assert f"TERMINAL done={s['done']} fault={s['fault']} ticks={s['ticks']} tx=16 rx={cap} reason={s['reason']:02x}\n" in raw
    assert f"COUNTS commits={cap} overflows={16-cap} RAM_reads=16 " in raw
    if cap==15: assert re.search(r'^FIRST_FAULT cycle=\d+ permissions=000000 oe=00 effects=00000000 reason=17 partial=1$',raw,re.M)
    hist=json.loads(Path('source-identities.json').read_text()); prior=Path(f'reference/cap{cap}-mode1-trial0.log').read_text(); assert f'PASS cap={cap} mode=1 trial=0' in prior and f'RX_count={cap} ' in prior
    summary[key]={'result':'PASS','frames':len(obs),'valid_request_crcs':len(obs),'valid_reply_crcs':len(obs),'cs_windows':len(w),'sample_edges':sum(len(row['sample_edges_ps']) for row in w),'same_cs_windows_edges_bits_and_times_as_frozen':True,'mosi_hex':v['pins']['mosi_hex'],'miso_hex':v['pins']['miso_hex'],'readable_prefix_hex':c['expected_readable_prefix_hex'],**s}
result={'mode':'directed RTL simulation only','source_commit':v['commit'],'cases':summary}; Path('result.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result))
