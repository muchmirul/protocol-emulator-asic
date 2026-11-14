#!/usr/bin/env python3
"""Run all cases in a directory; aggregate verdicts.

Usage: run_dir.py CASEDIR
Writes: CASEDIR/summary.json and CASEDIR/summary.md
Exit 0 iff every case passes.
"""
import json, subprocess, sys
from pathlib import Path

def main():
    casedir = Path(sys.argv[1]).resolve()
    cases = sorted(p for p in casedir.glob("*.json") if p.name != "summary.json")
    results = []
    for c in cases:
        r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "run_case.py"), str(c)],
                           capture_output=True, text=True, timeout=1800)
        vfile = c.parent / c.stem / "verdict.json"
        if vfile.exists():
            v = json.loads(vfile.read_text())
        else:
            v = {"case": c.stem, "pass": False, "error": "no verdict: " + r.stdout[-200:]}
        results.append(v)
        print(f"{'PASS' if v.get('pass') else 'FAIL'} {v.get('case', c.stem)}")
    npass = sum(1 for v in results if v.get("pass"))
    summary = {"total": len(results), "pass": npass, "fail": len(results) - npass, "results": results}
    (casedir / "summary.json").write_text(json.dumps(summary, indent=1))
    lines = [f"# {casedir.name} — {npass}/{len(results)} pass", ""]
    lines.append("| case | verdict | actual | problems |")
    lines.append("|---|---|---|---|")
    for v in results:
        act = v.get("actual", {})
        act_s = f"done={act.get('done')} fault={act.get('fault')} reason={act.get('reason', 0) and '%02x' % act.get('reason', 0) or act.get('reason')}" if act else str(v.get("kind", v.get("error", "")))
        lines.append(f"| {v.get('case','?')} | {'PASS' if v.get('pass') else 'FAIL'} | {act_s} | {'; '.join(v.get('problems', [])) or v.get('error','')} |")
    (casedir / "summary.md").write_text("\n".join(lines) + "\n")
    sys.exit(0 if npass == len(results) else 1)

if __name__ == "__main__":
    main()
