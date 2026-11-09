"""Post-run audit of the synchronous fixture's initial-clear and RUN window.

This closes only the finite tight-F1 observation checks, not asynchronous reset,
clock loss, reload/recovery or arbitrary lifecycle behavior.
"""
import json
import hashlib
from pathlib import Path


def check(edges, start, terminal, clear_edges=2):
    errors=[]
    if not edges:
        return ['missing native edge capture']
    for position,e in enumerate(edges,1):
        pre,post=e['pre'],e['post']
        if e['edge_id']!=position:
            errors.append('missing/duplicated native edge')
        if pre.get('clear')!=str(int(position<=clear_edges)):
            errors.append(f'edge {position}: public clear schedule')
        wanted_pre=str(int(start<position<=terminal))
        first_unknown=position==1 and pre.get('clear')=='1' and pre.get('running')=='x'
        if pre.get('running')!=wanted_pre and not first_unknown:
            errors.append(f'edge {position}: unexpected PRE RUN outside/inside declared window')
        if post.get('running')!=str(int(start<=position<terminal)):
            errors.append(f'edge {position}: unexpected POST RUN outside/inside declared window')
        if pre.get('clear')=='1':
            for field in ('running','done','fault','reason','run_ticks'):
                value=post.get(field)
                if not isinstance(value,str) or not value or set(value)!={'0'}:
                    errors.append(f'edge {position}: clear POST {field} must be known zero')
    return errors


def bound(item):
    path=Path(item['path'])
    if hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:
        raise ValueError('bound evidence changed: '+str(path))
    return path


def audit(manifest_path):
    m=json.loads(Path(manifest_path).read_text());a=m['artifacts']
    cfg=json.loads(bound(a['config']).read_text());cfg=cfg.get('fixture',cfg)
    expected=json.loads(bound(a['expectations']).read_text())
    expected=expected.get(m['branch'],expected)
    expected=expected.get('expected',expected)
    terminal=expected.get('terminal_tick')
    if terminal is None:
        terminal=expected['terminal'].get('tick',expected['terminal'].get('run_ticks'))
    if not isinstance(terminal,int):
        raise ValueError('missing independent expected terminal')
    start=6+len(bound(a['image_bin']).read_bytes())+len(cfg.get('tx_bytes',[]))
    records=[json.loads(line) for line in bound(a['trace']).read_text().splitlines() if line.strip()]
    edges=[r for r in records if r.get('kind')=='edge']
    errors=check(edges,start,start+terminal,cfg.get('clear_edges',2))
    return dict(accepted=not errors,errors=errors,branch=m['branch'],case=m['case'],
                edges=len(edges),start_edge=start,terminal_edge=start+terminal,
                scope='Synchronous fixture tight-F1 only; exact first PRE X exception and clear POST zeros')
