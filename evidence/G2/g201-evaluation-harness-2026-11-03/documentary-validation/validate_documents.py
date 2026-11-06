#!/usr/bin/env python3
"""Read-only source identity and historical storage accounting validation."""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path('/home/dev/protocol-emulator-asic')
HERE = Path(__file__).resolve().parent
WORK = ROOT / 'examples/g2-evaluation-harness'
COSTROOT = ROOT / 'evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-b-state-cost'
REQUIRED = {'execution','image','payload','loader_host','pin_policy','conditioning','safety_reset','clock_physical'}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def identity(path):
    data = path.read_bytes()
    return {'path': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}


def validate_identities(value, counts):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            path = Path(value['path'])
            path = path if path.is_absolute() else ROOT / path
            data = path.read_bytes()
            require(hashlib.sha256(data).hexdigest() == value['sha256'], 'identity mismatch: '+str(path))
            if 'bytes' in value:
                require(len(data) == value['bytes'], 'byte count mismatch: '+str(path))
            counts.append(str(path))
        for item in value.values():
            validate_identities(item, counts)
    elif isinstance(value, list):
        for item in value:
            validate_identities(item, counts)


def validate_documents(common, cost):
    require(common['schema'] == 'g201-common-assumptions-v1', 'wrong common schema')
    require(cost['schema'] == 'g201-cost-v1', 'wrong cost schema')
    require(common['status'] == cost['status'] == 'draft-for-owner-review', 'scope status')
    require(set(cost['categories']) == REQUIRED, 'missing/extra cost category')
    for name, category in cost['categories'].items():
        require(isinstance(category['present_items'], list), name+' present list')
        require(bool(category['missing_items']), name+' missing list')
        require(category['missing_bits'] is None, name+' unknown missing cost cannot be numeric')
    for name in ['conditioning','clock_physical']:
        category = cost['categories'][name]
        require(not category['present_items'] and category['present_declared_bits'] is None,
                name+' unimplemented must not be zero-cost claim')
    counts = []
    validate_identities(common, counts)
    validate_identities(cost, counts)
    inv = json.loads((COSTROOT/'state-inventory.json').read_text())
    groups = inv['register_groups']
    declared = sum(item['source_bits'] for item in groups[:6])
    optimized = sum(item['optimized_unique_bits'] for item in groups[:6])
    support = sum(item['source_bits'] for item in groups[6:])
    hist = cost['historical_logical_storage']
    require((declared, optimized, support) == (267,262,107), 'historical inventory totals')
    require((hist['declared_execution_bits'],hist['optimized_execution_bits'],hist['support_bits']) ==
            (declared,optimized,support), 'cost execution/support mismatch')
    require(hist['declared_nonarray_bits'] == declared+support == 374, 'declared nonarray mismatch')
    require(hist['optimized_nonarray_bits'] == optimized+support == 369, 'optimized nonarray mismatch')
    for item, group in zip(cost['categories']['execution']['present_items'],groups[:6]):
        require(item['registers'] == group['registers'], 'execution register inventory mismatch')
        require(sum(item['registers'].values()) == item['declared_bits'], 'execution register sum')
    for name,index in [('loader_host',6),('pin_policy',7),('safety_reset',8)]:
        require(cost['categories'][name]['present_items'][0]['registers'] == groups[index]['registers'],
                name+' register inventory mismatch')
    require([item['image_bytes'] for item in hist['variants']] == [128,256], 'image variants')
    generic = []
    for variant in hist['variants']:
        size = variant['image_bytes']
        require(variant['image_raw_bits'] == size*8, 'image raw bits')
        require(variant['tx_raw_bits'] == variant['rx_raw_bits'] == 128, 'payload raw bits')
        raw = size*8+256
        require(variant['raw_store_bits'] == raw, 'raw store bits')
        require(variant['total_declared_logical_stored_bits'] == raw+374, 'declared logical total')
        require(variant['total_optimized_logical_stored_bits'] == raw+369, 'optimized logical total')
        stage_counts = {}
        for stage, expected in [('proc',438),('opt',369)]:
            netlist = json.loads((COSTROOT/f'image-{size}'/f'{stage}-netlist.json').read_text())
            modules = netlist['modules']
            qbits = sum(len(cell['connections']['Q']) for module in modules.values()
                        for cell in module['cells'].values() if 'Q' in cell['connections'])
            require(qbits == expected, f'{size} {stage} Q count')
            memories = {name:cell for name,cell in modules['g2_b64']['cells'].items()
                        if cell['type'] == '$mem_v2'}
            require(set(memories) == {'image','tx','rx'}, 'collected array ownership')
            for name,cell in memories.items():
                pars = cell['parameters']
                width, depth = int(pars['WIDTH'],2), int(pars['SIZE'],2)
                require((width,depth) == (8,size if name=='image' else 16), 'memory dimensions')
                require(int(pars['RD_PORTS'],2) == int(pars['WR_PORTS'],2) == 1, 'memory ports')
                require(set(pars['INIT']) == {'x'}, 'no invented initialized arrays')
            stage_counts[stage] = qbits
        generic.append({'image_bytes':size,'raw_store_bits':raw,'sequential_Qbits':stage_counts})
    require(cost['guardrail_comparison']['declared_excess_bits'] == declared-256 == 11,'declared guardrail')
    require(cost['guardrail_comparison']['optimized_minimum_excess_bits'] == optimized-256 == 6,'optimized guardrail')
    for key in ['total_required_storage_bits','mapped_area_um2','routed_timing','power_W','pass']:
        require(cost['whole_system'][key] is None, 'unknown whole-system '+key)
    require(common['candidate_set']['selected_candidate'] is None, 'candidate selection not authorized')
    require(common['change_boundary']['changed_G1_constants'] == [], 'G1 change not authorized')
    return {'identity_records_checked':len(counts),'unique_paths_checked':len(set(counts)),
            'execution_declared_bits':declared,'execution_optimized_bits':optimized,
            'support_bits':support,'historical_netlists':generic}


common = json.loads((WORK/'common-assumptions.json').read_text())
cost = json.loads((WORK/'cost-b64.json').read_text())
result = {'status':'passed_documentary_checks_only','checks':validate_documents(common,cost)}
negative_results = []
for name in ['missing_conditioning','unknown_cost_coerced_zero','declared_execution_wrong','referenced_hash_wrong']:
    mutated = copy.deepcopy(cost)
    if name == 'missing_conditioning':
        del mutated['categories']['conditioning']
    elif name == 'unknown_cost_coerced_zero':
        mutated['categories']['conditioning']['missing_bits'] = 0
    elif name == 'declared_execution_wrong':
        mutated['historical_logical_storage']['declared_execution_bits'] = 266
    else:
        mutated['sources']['original_b64']['sha256'] = '0'*64
    try:
        validate_documents(common,mutated)
    except AssertionError as error:
        negative_results.append({'mutation':name,'outcome':'rejected','reason':str(error)})
    else:
        raise AssertionError('mutation accepted: '+name)
result['negative_sensitivity_checks'] = negative_results
result['outputs'] = [identity(WORK/name) for name in ['common-assumptions.json','cost-b64.json','COST.md']]
result['limits'] = ['Documentary/source-identity checks only; native SystemVerilog not executed.',
                    'Historical generic netlists re-read, not newly synthesized or physically qualified.',
                    'No G1/architecture/G2.01 approval; unknown whole-system support remains null.']
(HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
