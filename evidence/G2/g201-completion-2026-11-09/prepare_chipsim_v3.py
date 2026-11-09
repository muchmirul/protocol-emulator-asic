"""Rebind the reviewed linked-capture plan to a fresh output directory."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json

ROOT=Path(__file__).resolve().parent
OLD=Path('/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z')


def bind(path):
    path=Path(path)
    return dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def save(path,value):
    with path.open('x') as out:
        json.dump(value,out,indent=2)
        out.write('\n')


def main():
    ready=json.loads((OLD/'chipsim-prep/readiness-v4.json').read_text())
    case=ready['cases'][0]
    oldplan=case['command_plan']
    assert bind(oldplan['path'])['sha256']==oldplan['sha256']
    plan=json.loads(Path(oldplan['path']).read_text())
    oldattempt=plan['attempt_path'];newattempt=str(ROOT/'chipsim-linked-v3')
    assert not Path(newattempt).exists()
    plan=json.loads(json.dumps(plan).replace(oldattempt,newattempt))
    oldfixture=str(OLD/'chipsim-prep/fixture')
    newfixture=str(ROOT/'chipsim-fixture-v3')
    oldclosure=str(OLD/'chipsim-prep/linked-source-closure-v4.json')
    newclosure=str(ROOT/'chipsim-source-closure-v3.json')
    plan=json.loads(json.dumps(plan).replace(oldfixture,newfixture).replace(oldclosure,newclosure))
    planpath=ROOT/'chipsim-command-plan-v3.json'
    save(planpath,plan)
    for item in case['files']:
        assert bind(item['path'])['sha256']==item['sha256'],item['path']
        newpath=item['path'].replace(oldfixture,newfixture).replace(oldclosure,newclosure)
        if newpath!=item['path']:
            item.update(**bind(newpath),snapshot_relative='snapshot/'+newpath.lstrip('/'))
        if item.get('role')=='command_plan':
            item.update(**bind(planpath),snapshot_relative='snapshot/'+str(planpath).lstrip('/'))
    case.update(attempt_path=newattempt,command_plan=bind(planpath),
                command_plan_sha256=hashlib.sha256(json.dumps(plan['commands'],sort_keys=True,separators=(',',':')).encode()).hexdigest())
    ready['owner_scope']=bind(ROOT/'restart-authority-and-source-baseline.json')
    ready['state']='NEW_EXACT_REVIEWED_LINKED_CAPTURE'
    ready['acceptance']['source_closure']=bind(ROOT/'chipsim-source-closure-v3.json')
    readypath=ROOT/'readiness-chipsim-v3.json';save(readypath,ready)
    reviewpath=ROOT/'chipsim-exact-plan-review-v3.json'
    save(reviewpath,dict(created_utc=datetime.now(timezone.utc).isoformat(),
         scope='Fresh native/debug A scalar capture and existing independently prepared validator',
         plan=bind(planpath),source_count=len(case['files']),
         basis='All existing source/tool/fixture identities rehashed. Validator unchanged; new closure binds the fixture EOF correction with6/6 native parser tests. All candidate/program/timing/tool caps unchanged; fresh output paths/current authority.',
         limits='Unchanged signal/event/object caps; all36 native ports, full raw/portable object/event/source correspondence and UI/portable roundtrip must actually pass.',
         preserved_preflight_failure='Initial metadata preparation used str instead of Path for hashing; no capture attempt was created; original logs retained.',
         review_type='Current-agent execution preflight; original independent validator/source reviews retained'))
    grant={key:case[key] for key in ('case_id','attempt_path','cwd','command_plan_sha256','files')}
    grant.update(schema='g201-completion-exact-go-v1',status='GO_EXACT_SINGLE_USE',
                 claim_rule='x-mode .claim alongside grant before first program command; fail closed if exists; no reuse/retry',
                 readiness=bind(readypath),runner=ready['runner'],review=bind(reviewpath),owner_scope=ready['owner_scope'])
    save(ROOT/'grant-chipsim-v3.json',grant)
    print('Linked capture prepared:',case['case_id'],len(case['files']),'verified inputs')


if __name__=='__main__':
    main()
