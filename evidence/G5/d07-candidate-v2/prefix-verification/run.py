#!/usr/bin/env python3
"""Replay SPI prefix and same-run permission checks using only the local source snapshot."""
import argparse, hashlib, json, resource, subprocess, time
from pathlib import Path

root=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("output", type=Path, help="new directory for binary, logs and manifest")
out=p.parse_args().output.resolve()
out.mkdir(parents=True,exist_ok=False)
sources=root.parents[3]/"candidates/d07-v2/src"
files=sorted(sources.glob("*.sv"))+sorted(sources.glob("*.v"))
if len(files)!=7: raise SystemExit("expected seven snapshot files")
bench=root/"prefix_tb.sv"
manifest={"limits":{"wall_seconds":20,"address_space_bytes":512<<20}, "sha256":{}, "invocations":[]}
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
for f in files+[bench, root/"fault_monitor.svh",Path(__file__).resolve()]:
    manifest["sha256"][(f.name if f.parent==sources else str(f.relative_to(root)))]=digest(f)
expected=json.loads((root.parent/"candidate-source-sha256.json").read_text())
assert {p.name:digest(p) for p in files}==expected
def memlimit(): resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))
def run(name,cmd,expected=None):
    cmd=list(map(str,cmd)); log=out/(name+".log"); t=time.monotonic()
    # GNU timeout starts a process group including Icarus compiler helpers.
    with log.open("wb") as f:
        rc=subprocess.run(["timeout","--signal=KILL","20s",*cmd],cwd=out,stdout=f,stderr=subprocess.STDOUT,preexec_fn=memlimit).returncode
    passed=(rc==0 and (expected is None or expected in log.read_text().splitlines()))
    manifest["invocations"].append(dict(name=name,argv=cmd,log=log.name,log_sha256=digest(log),status=rc,seconds=round(time.monotonic()-t,3),passed=passed))
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(name, "PASS" if passed else "FAIL",flush=True)
    if not passed: raise SystemExit(log.read_text()[-2000:] or "failed with no tool output")
binary=out/"prefix.vvp"
run("compile",["iverilog","-g2012","-I",root,"-s","prefix_tb","-o",binary,bench,*files])
for cap,mode,trial in [(c,m,0) for m in [1,2] for c in [0,1,15,16]]+[(15,1,1),(15,1,2)]:
    run(f"cap{cap}-mode{mode}-trial{trial}",["vvp",binary,f"+CAP={cap}",f"+MODE={mode}",f"+TRIAL={trial}"],f"PASS cap={cap} mode={mode} trial={trial}")
