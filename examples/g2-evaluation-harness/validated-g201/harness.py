#!/usr/bin/env python3
"""Entry points for the bounded G2.01 evaluation/checking package."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
AC=HERE/'families/ac-execution-independent'
CHECKERS={
    'b64':HERE/'b64/check_trace.py',
    'common':AC/'broad/check_common.py',
    'timing':AC/'broad/check_timing_fault.py',
    'regression':AC/'broad/check_regression.py',
    'resident':HERE/'families/c128-resident-independent/check_resident.py',
    'safety':HERE/'safety/check_accepted_work.py',
    'consumption':HERE/'check_consumption.py',
    'watchdog':AC/'residual-watchdog-validity-host-v7/check_watchdog.py',
}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='command',required=True)
    commands.add_parser('verify',help='verify installed package bytes; no model execution')
    commands.add_parser('cases',help='list frozen bounded case/program definitions')
    check=commands.add_parser('check',help='check an actual producer manifest with one selected checker')
    check.add_argument('family',choices=CHECKERS)
    check.add_argument('arguments',nargs=argparse.REMAINDER)
    for branch in ('a','c'):
        native=commands.add_parser('native-'+branch,help='run a fresh exact reviewed plan through the snapshotting runner')
        native.add_argument('arguments',nargs=argparse.REMAINDER)
    args=parser.parse_args()
    if args.command=='verify':
        manifest=json.loads((HERE/'package-manifest.json').read_text())
        for item in manifest['files']:
            path=HERE/item['path']
            if hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:
                raise SystemExit('Package changed: '+item['path'])
        print('Verified',len(manifest['files']),'package source/data files. This is identity checking, not new HDL coverage.')
        return 0
    if args.command=='cases':
        cases=sorted(str(path.relative_to(HERE)) for path in (HERE/'families').rglob('cases/*.json'))
        print(json.dumps(cases,indent=2))
        return 0
    script=CHECKERS[args.family] if args.command=='check' else HERE/'runners'/('run_'+args.command[-1]+'.py')
    return subprocess.run([sys.executable,'-B',str(script),*args.arguments],check=False).returncode


if __name__=='__main__':
    raise SystemExit(main())
