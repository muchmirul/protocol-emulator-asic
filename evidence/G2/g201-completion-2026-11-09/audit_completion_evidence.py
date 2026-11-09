"""Read-only final provenance/status audit; no HDL/checker execution or relabeling."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]
findings=[]
checked={}


def read(path):
    return json.loads(Path(path).read_text())


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()


def binding(path):
    path=Path(path)
    return {'path':str(path),'sha256':digest(path),'bytes':path.stat().st_size}


def require(condition,message):
    if not condition:
        findings.append(message)


def verify(item):
    if isinstance(item,dict):
        if isinstance(item.get('path'),str) and Path(item['path']).is_absolute() and 'sha256' in item:
            key=(item['path'],item['sha256'])
            if key not in checked:
                path=Path(item['path'])
                actual=digest(path) if path.is_file() else None
                checked[key]={'path':str(path),'expected':item['sha256'],'actual':actual,'matched':actual==item['sha256']}
                require(actual==item['sha256'],'Binding mismatch: '+str(path))
        for value in item.values():
            verify(value)
    elif isinstance(item,list):
        for value in item:
            verify(value)


def main():
    baseline=read(HERE/'restart-authority-and-source-baseline.json')
    protected=[]
    for path,expected in baseline['protected_source_hashes'].items():
        actual=digest(REPO/path)
        require(actual==expected,'Protected source changed: '+path)
        protected.append({'path':path,'sha256':actual,'matched':actual==expected})
    finite=[]
    for branch,count in [('A',10),('C',29)]:
        index=read(HERE/f'{branch}-finite-results.json')
        require(len(index['cases'])==count,'Finite count mismatch: '+branch)
        for case in index['cases']:
            attempt=Path(case['attempt'])
            manifest=read(attempt/'manifest.json')
            require(digest(attempt/'manifest.json')==case['manifest_sha256'],'Producer changed: '+case['case'])
            require(manifest['native_exit_code']==0,'Native failed: '+case['case'])
            # Source/artifact identity is checked against the immutable producer.
            verify(manifest['sources'])
            verify(manifest['artifacts'])
            primary=read(attempt/'independent-check.json')
            direct=read(attempt/('consumption-result.json' if branch=='A' else 'direct-consumption.json'))
            require(primary['accepted'] and not primary['errors'],'Primary checker failed: '+case['case'])
            require(direct['accepted'] and not direct['errors'],'Direct consumption failed: '+case['case'])
            progress=read(attempt/('completed.json' if branch=='A' else 'progress.json'))
            if branch=='C':
                require(progress['status']=='COMPLETE','C producer incomplete: '+case['case'])
                for receipt in progress['checker_receipts']:
                    verify(receipt)
                    data=read(receipt['path'])
                    require(data['exit_code']==0,'Checker process failed: '+receipt['path'])
            else:
                require(not progress['final_retained_evidence_changes'] and not progress['final_input_identity_changes'],'A final identity audit failed: '+case['case'])
            finite.append({'case':case['case'],'producer':binding(attempt/'manifest.json'),
                           'primary_result':binding(attempt/'independent-check.json'),
                           'direct_result':binding(attempt/('consumption-result.json' if branch=='A' else 'direct-consumption.json'))})
    watchdog=[]
    for branch,member in [('A','a32'),('C','c128')]:
        attempt=HERE/f'native-watchdog-{branch}'/f'{member}-watchdog-2m-v1'
        manifest=read(attempt/'manifest.json')
        verify(manifest['sources']);verify(manifest['artifacts'])
        require(manifest['native_exit_code']==0,'Watchdog native failed '+branch)
        native=read(manifest['artifacts']['watchdog_assertions']['path'])
        verify(native)
        require(native['run_edges']==2000000 and len(native['assertion_groups'])==5,'Watchdog extent '+branch)
        require(all(g['evaluated_run_edges']==2000000 and g['failures']==0 for g in native['assertion_groups'].values()),'Watchdog assertion failure '+branch)
        current=read(HERE/f'watchdog-{branch}-v10-result.json')
        safety=read(HERE/f'watchdog-{branch}-safety-result.json')
        require(current['accepted'] and not current['errors'],'Watchdog v10 failed '+branch)
        require(safety['accepted'] and not safety['errors'],'Watchdog safety failed '+branch)
        verify(read(HERE/f'watchdog-validation-{branch}-v10.json'))
        original=read(attempt/'independent-check.json')
        require(original['accepted'] is False,'Original watchdog failure relabeled '+branch)
        watchdog.append({'branch':branch,'native_run_edges':native['run_edges'],
                          'native_assertion_receipt':manifest['artifacts']['watchdog_assertions'],
                          'producer':binding(attempt/'manifest.json'),
                          'original_failed_check':binding(attempt/'independent-check.json'),
                          'adopted_postrun_check':binding(HERE/f'watchdog-{branch}-v10-result.json'),
                          'validation_provenance':binding(HERE/f'watchdog-validation-{branch}-v10.json'),
                          'safety_supplement':binding(HERE/f'watchdog-{branch}-safety-result.json')})
    for name in ['qualified-reuse-audit.json','startup-audit-result.json','operation-coverage-audit-v1.json']:
        require(read(HERE/name)['accepted'],'Audit failed: '+name)
    require(read(HERE/'checker-baseline32-result.json')['passed']==32,'Reviewed checker suite failed')
    chipsim=read(HERE/'chipsim-linked-result.json')
    require(chipsim['status']=='PASS_BOUNDED_LINKED_WITNESS','ChipSim witness failed')
    require(chipsim['required_public_ports']==36 and chipsim['observed_signals']==511,'ChipSim extent changed')
    package=REPO/'examples/g2-evaluation-harness/validated-g201'
    package_manifest=read(package/'package-manifest.json')
    for item in package_manifest['files']:
        require(digest(package/item['path'])==item['sha256'],'Package changed: '+item['path'])
    result={'created_utc':datetime.now(timezone.utc).isoformat(),'accepted':not findings,'findings':findings,
            'scope':'Current-agent final evidence audit; independently authored primary oracles, retained independent source reviews and native results cited separately. Not independent human certification, full protocol qualification, architecture selection or a G2 pass.',
            'protected_sources':protected,'unique_producer_bindings_checked':len(checked),
            'binding_checks':list(checked.values()),'finite_native_results':finite,
            'watchdogs':watchdog,'package_files':len(package_manifest['files']),
            'package_manifest':binding(package/'package-manifest.json'),
            'supporting_audits':[binding(HERE/n) for n in ['qualified-reuse-audit.json','startup-audit-result.json','operation-coverage-audit-v1.json','chipsim-linked-result.json']]}
    path=HERE/'completion-evidence-audit-v1.json'
    assert not path.exists()
    path.write_text(json.dumps(result,indent=2)+'\n')
    summary={k:v for k,v in result.items() if k in ['created_utc','accepted','findings','unique_producer_bindings_checked','package_files']}
    print(json.dumps(summary,indent=2))
    return 0 if not findings else 1


if __name__=='__main__':
    raise SystemExit(main())
