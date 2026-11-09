"""Rebind the ten reviewed A plans to new attempts and the validated checker.

Only preparation. The original plans, grants, attempts and runner stay immutable.
"""
from pathlib import Path
from datetime import datetime, timezone
import copy
import hashlib
import json

ROOT = Path(__file__).resolve().parent
OLD = Path('/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z')
LIB = OLD/'independent/new-checkers/ac-execution-independent'
CORRECTED = ROOT/'checker-complete-v2'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def binding(path):
    return dict(path=str(path), sha256=sha(path))


def save(path, data):
    with path.open('x') as out:
        json.dump(data, out, indent=2)
        out.write('\n')


def map_source(path):
    p = Path(path)
    if p == OLD/'A-prep/revisions/native-v3/run_completion.py':
        return str(ROOT/'run_a_pulsed_fixture.py')
    safety=OLD/'safety-checker/rev3'
    if p.is_relative_to(safety) and (ROOT/'safety-checker-v4'/p.relative_to(safety)).is_file():
        return str(ROOT/'safety-checker-v4'/p.relative_to(safety))
    if p.is_relative_to(LIB) and (CORRECTED/p.relative_to(LIB)).is_file():
        return str(CORRECTED/p.relative_to(LIB))
    return str(p)


def main():
    readiness = json.loads((OLD/'A-prep/revisions/native-v3/readiness.json').read_text())
    (ROOT/'native-A-v5').mkdir()
    (ROOT/'plans-A-v5').mkdir()
    (ROOT/'grants-A-v7').mkdir()
    review_path = ROOT/'native-A-v5-plan-review.json'
    review = dict(created_utc=datetime.now(timezone.utc).isoformat(),
                  scope='Ten existing independently authored A finite cases; fresh paths and corrected common checker; supplemental consumption checks',
                  review_type='Current implementation agent exact-plan/preflight review; existing independent expectations/source reviews retained',
                  hardware_changes=False, numerical_changes=False, old_campaign_reused=False,
                  substitutions='New attempt paths; identical reviewed14-file corrected checker; new direct consumption checker/schema. Public cases/programs/RTL/fixture constants unchanged.',
                  cases=[])
    cases=[]
    for oldcase in readiness['cases']:
        if oldcase['case_id'] not in ('a32-rx-prefix-rx-re','a32-rx-prefix-stop-rx-re'):continue
        oldplan_path=Path(oldcase['command_plan']['path'])
        assert sha(oldplan_path)==oldcase['command_plan']['sha256']
        plan=json.loads(oldplan_path.read_text())
        oldattempt=plan['attempt_path']; attempt=ROOT/'native-A-v5'/(plan['case_id']+'-v1')
        replacements={oldattempt:str(attempt)}
        for f in oldcase['files']:
            assert sha(f['path'])==f['sha256'], ('old direct input drift',f['path'])
            mapped=map_source(f['path'])
            if mapped!=f['path']:replacements[f['path']]=mapped

        def transform(value):
            if isinstance(value,str):
                for old,new in replacements.items():value=value.replace(old,new)
                return value
            if isinstance(value,list):return [transform(v) for v in value]
            if isinstance(value,dict):return {k:transform(v) for k,v in value.items()}
            return value

        plan=transform(plan)
        env=plan['commands'][-1]['env']
        casepath=next(command['argv'][command['argv'].index('--case')+1]
                      for command in plan['commands'] if '--case' in command['argv'])
        extra=dict(label='direct-consumption',role='checker',cwd=plan['cwd'],env=env,
                   argv=['/home/dev/protocol-emulator-asic/.venv/bin/python',
                         str(attempt/'snapshot'/str(ROOT/'check_consumption.py').lstrip('/')),
                         str(attempt/'manifest.json'),'--case',casepath,
                         '--output',str(attempt/'consumption-result.json')],
                   outputs=[str(attempt/'consumption-result.json')])
        plan['commands'].append(extra)
        newplan_path=ROOT/'plans-A-v5'/(plan['case_id']+'.json')
        save(newplan_path,plan)
        files={}
        for f in oldcase['files']:
            p=map_source(f['path'])
            if f['role']=='command_plan':p=str(newplan_path)
            item={**f,'path':p,'sha256':sha(p),'snapshot_relative':'snapshot/'+p.lstrip('/')}
            files[p]=item
        extra_files=[ROOT/'checker-baseline32/check_trace.py',ROOT/'check_consumption.py',ROOT/'test_consumption.py',ROOT/'trace-schema-consumption.json',
                     *[p for p in CORRECTED.rglob('*') if p.is_file() and '__pycache__' not in p.parts]]
        for p in extra_files:
            files.setdefault(str(p),dict(path=str(p),sha256=sha(p),snapshot_relative='snapshot/'+str(p).lstrip('/'),role='checker_dependency'))
        for command in plan['commands']:
            for path in command['outputs']:
                assert Path(path).is_relative_to(attempt)
            assert oldattempt not in json.dumps(command)
        case={**copy.deepcopy(oldcase),'attempt_path':str(attempt),'command_plan':binding(newplan_path),
              'command_plan_sha256':hashlib.sha256(json.dumps(plan['commands'],sort_keys=True,separators=(',',':')).encode()).hexdigest(),
              'files':list(files.values()),'no_execution_performed':True,'native_permission':'Owner restart; new exact plan'}
        cases.append(case)
        review['cases'].append(dict(case_id=case['case_id'],plan=binding(newplan_path),inputs=len(files),
                                   commands=len(plan['commands']),inputs_hashed_before_execution=True))
    readiness.update(cases=cases,runner=binding(ROOT/'run_a_pulsed_fixture.py'),owner_scope=binding(ROOT/'restart-authority-and-source-baseline.json'),
                     state='FRESH_REVIEWED_EXACT_PLANS',scope=review['scope'])
    newready=ROOT/'readiness-A-v6.json';save(newready,readiness);save(review_path,review)
    for case in cases:
        grant={k:case[k] for k in ('case_id','attempt_path','command_plan_sha256','cwd','files')}
        grant.update(schema='g201-completion-exact-go-v1',status='GO_EXACT_SINGLE_USE',
                     claim_rule='x-mode .claim alongside grant before first program command; fail closed if exists; no reuse/retry',
                     readiness=binding(newready),runner=readiness['runner'],review=binding(review_path),
                     owner_scope=readiness['owner_scope'])
        save(ROOT/'grants-A-v7'/(case['case_id']+'.json'),grant)
    print('Prepared',len(cases),'new A plans; cases/programs/RTL unchanged; old campaign untouched.')


if __name__=='__main__':
    main()
