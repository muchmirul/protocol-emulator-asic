"""Join the independently prepared finite scalar paths to retained native edges.

This is an additional evidence audit, not an independent behavioral oracle.
Primary behavioral results and the preparation ledger remain unchanged.
"""
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
OLD = Path('/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z')


def read(path):
    return json.loads(Path(path).read_text())


def bind(path):
    path = Path(path)
    return {'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def number(value):
    return int(value, 2)


def edges(path):
    return [r for r in map(json.loads, Path(path).read_text().splitlines()) if r.get('kind') == 'edge']


def main():
    ledger = read(OLD/'independent-coverage-ledger-v2.json')
    cases = {}
    for branch in ['A', 'C']:
        for item in read(HERE/f'{branch}-finite-results.json')['cases']:
            attempt = Path(item['attempt'])
            manifest = read(attempt/'manifest.json')
            cases[item['case']] = {
                'edges': edges(manifest['artifacts']['trace']['path']),
                'rows': [int(s,16) for s in Path(manifest['artifacts']['image_rows']['path']).read_text().splitlines()],
                'manifest': bind(attempt/'manifest.json'),
                'primary': bind(attempt/'independent-check.json'),
            }
    retained = ledger['current_source_A_Nov4_qualified_reuse']
    retained_edges = edges(retained['existing_trace_and_vcd']['trace_binding']['path'])
    output = []
    errors = []
    observed_paths = 0
    for operation in ledger['scalar_operation_rows']:
        row = {'operation': operation['operation'], 'A32': [], 'C128': []}
        for branch in ['A32','C128']:
            key = 'main_11_new_expected_paths' if branch == 'A32' else 'expected_paths'
            for path in operation[branch][key]:
                if 'tick' not in path:
                    continue  # Closed-form watchdog schedule has a separate full-run audit.
                case = cases[path['case_id']]
                found = [e for e in case['edges'] if e['pre']['running']=='1' and number(e['pre']['run_ticks'])+1==path['tick']]
                label = f"{branch}/{operation['operation']}/{path['case_id']}/{path['row']}@{path['tick']}"
                if len(found)!=1:
                    errors.append(label+': no unique RUN edge')
                    continue
                edge = found[0]
                pre,post=edge['pre'],edge['post']
                checks = {
                    'pc': number(pre['pc'])==path['pc'],
                    'held_valid': pre['held_valid']=='1',
                    'exact_loaded_record': number(pre['row'])==case['rows'][path['row']],
                }
                if operation['operation']=='FAULT':
                    checks.update(fault_veto=pre['global_veto']=='1' and pre['fire']=='0',
                                  terminal_fault=post['fault']=='1' and number(post['reason'])==path['reason'],
                                  no_accepted_consumption=post['fetch_consume_accepted']=='0')
                else:
                    checks['eligible_fire'] = pre['fire']=='1'
                    if operation['operation']=='END':
                        checks['normal_terminal'] = post['running']=='0' and post['done']=='1' and post['fault']=='0'
                    else:
                        checks['accepted_consumption'] = post['fetch_consume_accepted']=='1'
                        checks['no_veto'] = pre['global_veto']=='0'
                failures = [k for k,v in checks.items() if not v]
                if failures:
                    errors.append(label+': '+','.join(failures))
                row[branch].append({'case':path['case_id'],'row':path['row'],'pc':path['pc'],'tick':path['tick'],
                                    'edge_id':edge['edge_id'],'passed':not failures,'checks':checks,
                                    'producer':case['manifest'],'primary_check':case['primary']})
                observed_paths += 1
            if branch=='A32' and not row[branch]:
                for old in retained['source_row_pc_tick_record_word_joins']:
                    if old['declared_op']!=operation['operation']:
                        continue
                    edge = next(e for e in retained_edges if e['edge_id']==old['edge_id'])
                    pre,post = edge['pre'],edge['post']
                    passed = (number(pre['pc'])==old['expected_pc_bytes'] and
                              number(pre['run_ticks'])+1==old['expected_tick'] and
                              number(pre['row'])==int(old['pre_record_low32_hex'],16) and
                              pre['fire']=='1' and pre['held_valid']=='1' and pre['global_veto']=='0')
                    if not passed:
                        errors.append('Retained A '+operation['operation']+' mismatch')
                    row[branch].append({'qualified_reuse':True,'row':old['source_row_index'],
                                        'pc':old['expected_pc_bytes'],'tick':old['expected_tick'],
                                        'edge_id':old['edge_id'],'passed':passed,
                                        'producer':retained['producer_manifest'],
                                        'independent_result':retained['independent_result']})
            if not row[branch]:
                errors.append(branch+' missing '+operation['operation'])
        output.append(row)
    result={'created_utc':datetime.now(timezone.utc).isoformat(),'accepted':not errors,'errors':errors,
            'preparation_ledger':bind(OLD/'independent-coverage-ledger-v2.json'),
            'scalar_classes':len(output),'new_expected_paths_joined':observed_paths,
            'scope':'Current-agent evidence joins, supplementing independently authored behavioral checkers. 23 ordinary/normal-terminal classes and one FAULT veto class per A/C; no unreachable fillers, resident microcommands or FAULT retirements credited. B40 has its distinct retained ledger.',
            'classes':output}
    destination=HERE/'operation-coverage-audit-v1.json'
    assert not destination.exists()
    destination.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='classes'},indent=2))
    return 0 if not errors else 1


if __name__=='__main__':
    raise SystemExit(main())
