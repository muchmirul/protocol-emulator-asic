"""Prepare fresh C29 plans from the preserved independently authored cases."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parent
OLD = Path('/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z')
LIB = OLD/'independent/new-checkers'
SAFETY = OLD/'safety-checker/rev3'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bind(path):
    return dict(path=str(path),sha256=sha(path))


def save(path,data):
    with path.open('x') as out:
        json.dump(data,out,indent=2)
        out.write('\n')


def mapped(path):
    p=Path(path)
    if p.is_relative_to(LIB) and (ROOT/'checkers-v1'/p.relative_to(LIB)).is_file():
        return ROOT/'checkers-v1'/p.relative_to(LIB)
    if p.is_relative_to(SAFETY) and (ROOT/'safety-checker-v4'/p.relative_to(SAFETY)).is_file():
        return ROOT/'safety-checker-v4'/p.relative_to(SAFETY)
    return p


def main():
    ready=json.loads((OLD/'C-prep/revisions/closure-v4/readiness-short29-v4.json').read_text())
    for name in ('plans-C-v3','native-C-v3','grants-C-v3'):(ROOT/name).mkdir()
    review=dict(created_utc=datetime.now(timezone.utc).isoformat(),
                scope='29 independently authored finite C cases; fresh exact manifests',
                hardware_changes=False,numerical_changes=False,
                review_type='Implementation-agent preflight; existing independent case/semantic checking retained',
                substitutions='Fresh attempt paths and verified checker dependency editions. Historical safety owner scope retained separately from current restart authority.',cases=[])
    commands={};plans=[]
    for ident,oldref in ready['commands'].items():
        if ident in ('c128-input-prefix-0','c128-input-prefix-1','c128-programmed-fault','c128-timing-controls'):continue
        assert sha(oldref['path'])==oldref['sha256']
        plan=json.loads(Path(oldref['path']).read_text());oldattempt=plan['attempt_path'];attempt=ROOT/'native-C-v3'/(ident+'-v1')
        substitutions={oldattempt:str(attempt)}
        for f in plan['files']:
            assert sha(f['path'])==f['sha256'],('old direct input drift',f['path'])
            new=mapped(f['path'])
            if str(new)!=f['path']:substitutions[f['path']]=str(new)

        def transform(value):
            if isinstance(value,str):
                for a,b in substitutions.items():value=value.replace(a,b)
                return value
            if isinstance(value,list):return [transform(x) for x in value]
            if isinstance(value,dict):return {k:transform(v) for k,v in value.items()}
            return value

        plan=transform(plan)
        files={}
        for f in plan['files']:
            p=Path(f['path']);f.update(sha256=sha(p),snapshot_relative=str(p).lstrip('/'));files[str(p)]=f
        extras=[ROOT/'check_consumption.py',ROOT/'test_consumption.py',ROOT/'trace-schema-consumption.json',
                ROOT/'checker-baseline32/check_trace.py']
        for p in extras:
            files.setdefault(str(p),dict(path=str(p),sha256=sha(p),snapshot_relative=str(p).lstrip('/'),role='independent_input'))
        plan['files']=list(files.values())
        destinations={str(attempt/'frozen'/f['snapshot_relative']):f for f in plan['files']}
        for source in plan['manifest_template']['sources']:
            f=destinations[source['path']];source['sha256']=f['sha256']
            if 'bytes' in source:source['bytes']=Path(f['path']).stat().st_size
        known={s['path'] for s in plan['manifest_template']['sources']}
        for p in extras:
            dest=str(attempt/'frozen'/str(p).lstrip('/'))
            if dest not in known:plan['manifest_template']['sources'].append(dict(path=dest,role='independent_input',sha256=sha(p)))
        for item in plan['manifest_template']['artifacts'].values():
            if item['path'] in destinations:
                f=destinations[item['path']]
                if 'sha256' in item:item['sha256']=f['sha256']
                if 'bytes' in item:item['bytes']=Path(f['path']).stat().st_size
        casepath=next((c['argv'][c['argv'].index('--case')+1] for c in plan['checker_commands'] if '--case' in c['argv']),plan['manifest_template']['artifacts']['expectations']['path'])
        environment=dict(plan['checker_commands'][0]['environment'])
        plan['checker_commands'].append(dict(id='direct-consumption',role='checker',cwd='/home/dev/protocol-emulator-asic',
            argv=['/home/dev/protocol-emulator-asic/.venv/bin/python',str(attempt/'frozen'/str(ROOT/'check_consumption.py').lstrip('/')),
                  str(attempt/'manifest.json'),'--case',casepath,'--output',str(attempt/'direct-consumption.json')],
            environment=environment,outputs=[dict(path=str(attempt/'direct-consumption.json'),role='direct_consumption_result')]))
        for command in plan['commands']+plan['checker_commands']:
            assert oldattempt not in json.dumps(command)
            for output in command['outputs']:assert Path(output['path']).is_relative_to(attempt)
        plan.update(status='NEW_EXACT_REVIEWED_PLAN',no_execution_authorized=False)
        path=ROOT/'plans-C-v3'/(ident+'.json');save(path,plan);commands[ident]=bind(path);plans.append(plan)
        review['cases'].append(dict(case=ident,plan=bind(path),inputs=len(files),producers=len(plan['commands']),checkers=len(plan['checker_commands'])))
    ready.update(commands=commands,owner_scope=bind(ROOT/'restart-authority-and-source-baseline.json'),status='NEW_EXACT_REVIEWED_PLANS')
    ready_path=ROOT/'readiness-C-v3.json';save(ready_path,ready);review_path=ROOT/'native-C-v3-plan-review.json';save(review_path,review)
    for plan in plans:
        grant=dict(schema='g201-completion-exact-go-v1',status='GO_EXACT_SINGLE_USE',
                   claim_rule='x-mode .claim alongside grant before first program command; fail closed if exists; no reuse/retry',
                   case_id=plan['case_id'],attempt_path=plan['attempt_path'],cwd='/home/dev/protocol-emulator-asic',
                   readiness=bind(ready_path),runner=ready['runner'],command_plan=commands[plan['case_id']],
                   review=bind(review_path),owner_scope=ready['owner_scope'],runtime_binding=ready['runtime_binding'],files=plan['files'],
                   command_plan_sha256=hashlib.sha256(json.dumps(plan['commands'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest())
        save(ROOT/'grants-C-v3'/(plan['case_id']+'.json'),grant)
    print('Prepared',len(plans),'C plans; old cases/programs/RTL and all original evidence unchanged.')


if __name__=='__main__':
    main()
