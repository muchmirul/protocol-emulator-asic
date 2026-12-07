#!/usr/bin/env python3
"""
make_negatives.py — deterministic bounded negative-transform builder for the
offline preflight suite. Reads ONLY the pinned saved B17 GA3 capture
(trace.vcd, native.log) and writes ONLY the distinctly named scratch
copies under scratch/. Every transform is exact and recorded in
<case>/transform.json (input/output paths + SHAs + exact operation).
No HDL, testbench, or trace generation; these are evidence transforms
of the pinned capture for negative-control use.
"""
import hashlib, json, os, sys

ROOT = "/home/dev/protocol-emulator-asic-qwen"
CAP = ROOT + "/evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/measurement/ga3-gate22k-out-of-bound"
HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.join(HERE, "scratch")

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

TRC, LOG = CAP + "/trace.vcd", CAP + "/native.log"
assert sha(TRC).startswith("246e9e90"), "guard: capture trace pin drifted"
assert sha(LOG).startswith("1ba2ea61"), "guard: capture log pin drifted"

trc = open(TRC).read()
logl = open(LOG).read().splitlines(keepends=True)
recs = []

def emit(case, text, operation):
    d = os.path.join(SCR, case)
    os.makedirs(d, exist_ok=True)
    ext = "native.log" if case.startswith("neg-log") else "trace.vcd"
    p = os.path.join(d, ext)
    open(p, "w").write(text)
    rec = {
        "case": case,
        "input": {"path": TRC if ext == "trace.vcd" else LOG, "sha256": sha(TRC if ext == "trace.vcd" else LOG)},
        "output": {"path": p, "sha256": sha(p)},
        "operation": operation,
    }
    json.dump(rec, open(os.path.join(d, "transform.json"), "w"), indent=1)
    recs.append(rec)

# 1. neg-timescale: $timescale section content 1ps -> 1ns (single section replacement)
old_ts = "$timescale\n\t1ps\n$end"
assert trc.count(old_ts) == 1
emit("neg-timescale", trc.replace(old_ts, "$timescale\n\t1ns\n$end"),
     "replace the unique $timescale section content '\\t1ps' with '\\t1ns' (wrong timescale); all other bytes unchanged")

# 2. neg-xz-interrupt: the single alert data event '1-' -> 'x-' (X/Z in relevant interval)
assert trc.count("\n1-\n") == 1
emit("neg-xz-interrupt", trc.replace("\n1-\n", "\nx-\n", 1),
     "replace the unique alert data event line '1-' (t=1,183,075,000 ps, >= T_settle=75,000 ps) with 'x-' (relevant X/Z interruption); all other bytes unchanged")

# 3. neg-missing-init: alert initial '0-' -> 'x-' AND alert data event '1-' -> 'x-' (never known)
assert trc.count("\n0-\n") == 1
t3 = trc.replace("\n0-\n", "\nx-\n", 1).replace("\n1-\n", "\nx-\n", 1)
assert t3 != trc
emit("neg-missing-init", t3,
     "replace the unique alert $dumpvars initial line '0-' with 'x-' AND the unique alert data event line '1-' with 'x-' (required signal never holds a known value); all other bytes unchanged")

# 4. neg-missing-signal: drop the alert $var declaration line (identity missing; dumpvars '0-' then references undeclared code)
decl = "$var wire 1 - alert $end"
assert trc.count(decl) == 1
t4 = trc.replace("\n" + decl + "\n", "\n", 1)
assert t4 != trc
emit("neg-missing-signal", t4,
     "delete the unique declaration line '$var wire 1 - alert $end' (required signal identity missing; the dumpvars line '0-' and data event '1-' then reference an undeclared code); all other bytes unchanged")

# 5. neg-log-misordered-stop: move the STOP triple (BUDGET 20, FRAME 20, RESPEND) to after the PIN probe line
def idx_of(prefix):
    hits = [i for i, l in enumerate(logl) if l.startswith(prefix)]
    assert len(hits) == 1, (prefix, hits)
    return hits[0]
b20, f20 = idx_of("BUDGET 20 "), idx_of("FRAME 20 ")
r20, pin = f20 + 1, idx_of("PIN p_i2c_st ")
assert b20 == f20 - 1 and logl[r20].startswith("RESPEND ") and pin == f20 + 2
out5 = logl[:b20] + [logl[pin]] + [logl[b20], logl[f20], logl[r20]] + logl[pin + 1:]
emit("neg-log-misordered-stop", "".join(out5),
     f"move the 3 lines [BUDGET 20 (line {b20+1}), FRAME 20 (line {f20+1}), RESPEND (line {r20+1})] to immediately after the PIN probe line (line {pin+1}); STOP frame now sits between the PIN probe and the final STATUS frame (misordered STOP landmark); all other lines unchanged")

# 6. neg-log-missing-status: drop the final STATUS triple (BUDGET 21, FRAME 21, RESPEND)
b21, f21 = idx_of("BUDGET 21 "), idx_of("FRAME 21 ")
r21 = f21 + 1
assert b21 == f21 - 1 and logl[r21].startswith("RESPEND ")
out6 = logl[:b21] + logl[r21 + 1:]
emit("neg-log-missing-status", "".join(out6),
     f"delete the 3 lines [BUDGET 21 (line {b21+1}), FRAME 21 (line {f21+1}), RESPEND (line {r21+1})] (final STATUS frame landmark missing); all other lines unchanged")

json.dump({"cases": recs,
           "archived_negative_input": {
               "case": "neg-n1",
               "note": "no scratch copy: the archived pinned malformed N1 (r1 qualification, commit 519f9aa) is used directly as input",
               "path": "/home/dev/protocol-emulator-asic-qwen/evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/checker-qualification-r1-2026-12-07/negative-controls/n1-changed-expiry-edge/derived-trace-malformed-v1.txt",
               "sha256": "bf8039029c13b659dfb1e03e6b2772075e040edb6e19693b17e6f4c08ffc04b7"}},
          open(os.path.join(HERE, "transforms.json"), "w"), indent=1)
print("scratch transforms written:", len(recs))
for r in recs:
    print(" ", r["case"], r["output"]["sha256"][:16])
