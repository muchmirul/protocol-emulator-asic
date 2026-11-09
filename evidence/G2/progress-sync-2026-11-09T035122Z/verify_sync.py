"""Verify documentation reconciliation; no HDL execution or result relabeling."""
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]
COMPLETE=REPO/'evidence/G2/g201-completion-2026-11-09'

def read(path):
    return json.loads(Path(path).read_text())

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def bind(path):
    return {'path':str(path),'sha256':sha(path)}

def main():
    snapshot=read(HERE/'notion-state-summary.json')
    expected={'g201':'Done','g202':'In progress','g203':'In progress',
              'g204':'In progress','g205':'In progress','g206':'In progress',
              'g207':'Blocked','g2':'Blocked'}
    mirror=(REPO/'docs/project-progress.md').read_text()
    states=[]
    for item in snapshot['pages']:
        assert not item['fetch_is_error'],item['key']
        assert item['reported_truncated'] is not True,item['key']
        assert item['reported_unknown_block_count'] in (None,0),item['key']
        key=item['key']
        if key in expected:
            assert item['status']==expected[key],key
            if key!='g2':
                label='G2.'+key[-2:]
                line=next(line for line in mirror.splitlines() if line.startswith('| ['+label+']'))
                assert '| '+item['status']+' |' in line,key
            states.append({'task':key,'notion':item['status'],'local':item['status'],'matched':True})
    assert read(HERE/'notion-local-content-checks.json')['accepted']
    for key in ['g202','g203','g204','g205','g206','g207']:
        receipt=read(HERE/f'notion-write-{key}.json')
        assert receipt.get('isError') is False,key
    baseline=read(COMPLETE/'restart-authority-and-source-baseline.json')['protected_source_hashes']
    for path,digest in baseline.items():
        assert sha(REPO/path)==digest,path
    package=REPO/'examples/g2-evaluation-harness/validated-g201'
    entries=read(package/'package-manifest.json')['files']
    for entry in entries:
        assert sha(package/entry['path'])==entry['sha256'],entry['path']
    # Newly maintained navigation links; older dated technical documents remain history.
    current_docs=[REPO/'docs/project-progress.md',REPO/'PROJECT_CONTEXT.md',REPO/'README.md']
    checked=0
    for path in current_docs:
        text=path.read_text()
        if path.name=='PROJECT_CONTEXT.md':
            text=text.split('## Historical checkpoint')[0]
        text=re.sub(r'!\[[^\]]*\]\([^)]+\)','',text)
        for link in re.findall(r'\]\(([^)]+)\)',text):
            if '://' in link or link.startswith('#'):
                continue
            assert (path.parent/link.split('#')[0]).exists(),(str(path),link)
            checked+=1
    subprocess.run(['git','diff','--check'],cwd=REPO,check=True)
    result={'created_utc':datetime.now(timezone.utc).isoformat(),'accepted':True,
            'scope':'Fresh documentation/property/evidence-reference sync; no simulation or physical execution.',
            'notion_pages_read':len(snapshot['pages']),'downstream_progress_notes_updated':6,
            'task_properties_changed':False,'states':states,
            'protected_source_config_identities_unchanged':len(baseline),
            'reusable_package_identities_unchanged':len(entries),
            'current_local_navigation_links_checked':checked,'git_diff_check':'passed',
            'history_policy':'Original failed results, frozen evidence and historical checkpoints preserved. Old date properties retain their planned schedule; actual completion is recorded in November9 progress notes.',
            'evidence':[bind(COMPLETE/f) for f in ['completion-report.md','A-finite-results.json','C-finite-results.json','watchdog-A-v10-result.json','watchdog-C-v10-result.json','chipsim-linked-result.json','requirement-disposition.json']],
            'local_progress_mirror':bind(REPO/'docs/project-progress.md')}
    path=HERE/'sync-audit.json'
    assert not path.exists()
    path.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['evidence','states']},indent=2))

if __name__=='__main__':
    main()
