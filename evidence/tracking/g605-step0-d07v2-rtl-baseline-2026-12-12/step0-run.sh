#!/usr/bin/env bash
# ============================================================================
# G6.05 STEP 0 — D07-v2 RTL baseline (per g605-d07v2-gls-plan-2026-12-12 plan §2)
# DRAFT, AUTHORIZATION-HELD (2026-12-12). NOT executed at prep time: the G5.03
# one-shot is SPENT and G6 execution is gated on owner G5.07 acceptance.
#
# Re-runs the frozen G4.01–G4.04 scenario corpus (34 scenarios, 145 runs —
# T3.1's 15-case core = g404 s3-full-baseline, plus T1.2/T1.3/T2.x/T3.2/T3.3
# directed coverage) against the D07-v2 RTL (candidates/d07-v2/src, DUT swap),
# at the GLS clock period, and produces:
#   runs/step0-d07v2-<date>/
#     g401/ g402/ g403/ g404/   staged harness trees (D07-v2 rtl/, pinned tb,
#                               clock-patched gen where period=499950005)
#     terminals-d07v2.json      per-run WAITEND terminals (D07-v2)
#     delta-vs-b17.json         field-level diff vs b17-reference.json (145 runs)
#     staged-gen-patches.json   clock-patch record (pre/post sha, exact lines)
#     receipt-<date>.json       go ref, period, per-scenario rc/pass, totals
#
# Usage: step0-run.sh --go "<reference>" [--period 499950005|50ns] [--dry-run]
#   --period 499950005 (default): spec 49.9950005 ns; realized 49995 ps at the
#     1 ps grid (-0.01 ppm; tick-based terminals are period-invariant — see plan)
#   --period 50ns: G4 RTL convention cross-check (proves tick-table invariance)
#   --dry-run: preflight + staging + patch record only; NO iverilog/vvp
# Exit: 0 = all scenarios PASS; 1 = any scenario FAIL (all results retained);
#       3 = not invoked with --go.
# ============================================================================
set -euo pipefail

GO_REF=""; PERIOD=499950005; DRY=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --go) GO_REF="${2:-}"; shift 2 ;;
    --period) PERIOD="${2:-}"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    *) echo "unknown arg: $1" >&2; exit 3 ;;
  esac
done
[[ -n $GO_REF ]] || { echo "DRAFT, authorization-held. Usage: step0-run.sh --go \"<reference>\" [--period 499950005|50ns] [--dry-run]" >&2; exit 3; }
[[ $PERIOD == 499950005 || $PERIOD == 50ns ]] || { echo "period must be 499950005 or 50ns" >&2; exit 3; }

QWEN=/home/dev/protocol-emulator-asic-qwen
PKG=$QWEN/evidence/tracking/g605-step0-d07v2-rtl-baseline-2026-12-12
D07=$QWEN/candidates/d07-v2/src
DATE=$(date +%Y%m%d)
SUFFIX=""; [[ $PERIOD == 50ns ]] && SUFFIX="-50ns-crosscheck"
WORK=$QWEN/runs/step0-d07v2-$DATE$SUFFIX
[[ -e $WORK ]] && { echo "work dir already exists: $WORK" >&2; exit 1; }
mkdir -p "$WORK"

echo "=== preflight: toolchain (read-only) ==="
command -v iverilog >/dev/null || { echo "FAIL: iverilog not on PATH" >&2; exit 1; }
command -v vvp >/dev/null || { echo "FAIL: vvp not on PATH" >&2; exit 1; }
iverilog -V | head -1

echo "=== preflight: live sha verification vs pins.json ==="
python3 - "$PKG/pins.json" "$D07" <<'PY'
import sys, json, hashlib, pathlib
pins = json.loads(pathlib.Path(sys.argv[1]).read_text())
d07 = pathlib.Path(sys.argv[2])
qw = pathlib.Path("/home/dev/protocol-emulator-asic-qwen")
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
bad = []
for name, h in pins["dut"].items():
    f = d07 / name
    if not f.is_file() or sha(f) != h: bad.append(f"DUT {name}")
for key, hset in pins["harnesses"].items():
    base = None
    for d in qw.glob("evidence/G4/g40*-*"):
        if d.name.startswith(key + "-"): base = d
    for grp in ["tb", "scenarios", "tools", "rtl_b17_era"]:
        for rel, h in hset[grp].items():
            f = base / rel
            if not f.is_file() or sha(f) != h: bad.append(f"{key} {rel}")
    mf = base / "manifest.sha256"
    if sha(mf) != hset["manifest_sha256"]: bad.append(f"{key} manifest.sha256")
if bad:
    print("PIN MISMATCH:", *bad, sep="\n  "); sys.exit(1)
print(f"pins OK: {len(pins['dut'])} DUT + all harness files verified")
PY

echo "=== staging work trees (DUT swap + clock patch) ==="
PATCHREC=$WORK/staged-gen-patches.json
echo '{"period_mode": "'$PERIOD'", "patches": []}' > "$PATCHREC"
for key in g401 g402 g403 g404; do
  base=$(ls -d "$QWEN"/evidence/G4/${key}-* | head -1)
  dst=$WORK/$key
  mkdir -p "$dst"
  (cd "$base" && tar cf - --exclude=./out --exclude=__pycache__ .) | (cd "$dst" && tar xf -)
  rm -rf "$dst/rtl"; mkdir -p "$dst/rtl/dut"
  cp "$D07/g303_nibble_host.sv" "$dst/rtl/"
  cp "$D07/g2_c128.sv" "$D07/g2_record_fetch.sv" "$D07/g2_ac_serial_payload.sv" \
     "$D07/g2_ac_pins.sv" "$D07/g2_ac_scalar_decode.sv" "$dst/rtl/dut/"
  # verify staged DUT shas against pins.json
  python3 - "$PKG/pins.json" "$dst/rtl" "$D07" <<'PY'
import sys, json, hashlib, pathlib
pins = json.loads(pathlib.Path(sys.argv[1]).read_text())
rtl = pathlib.Path(sys.argv[2])
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
want = pins["dut"]
got = {
  "g303_nibble_host.sv": sha(rtl/"g303_nibble_host.sv"),
  "g2_c128.sv": sha(rtl/"dut/g2_c128.sv"),
  "g2_record_fetch.sv": sha(rtl/"dut/g2_record_fetch.sv"),
  "g2_ac_serial_payload.sv": sha(rtl/"dut/g2_ac_serial_payload.sv"),
  "g2_ac_pins.sv": sha(rtl/"dut/g2_ac_pins.sv"),
  "g2_ac_scalar_decode.sv": sha(rtl/"dut/g2_ac_scalar_decode.sv"),
}
bad = [k for k in want if k in got and got[k] != want[k]]
if bad: sys.exit(f"staged DUT mismatch: {bad}")
print("staged DUT shas OK (6/6; top wrapper excluded — harness instantiates g2_c128 directly)")
PY
  if [[ $PERIOD == 499950005 ]]; then
    python3 - "$dst/tb" "$PATCHREC" "$key" <<'PY'
import sys, json, hashlib, pathlib
tb = pathlib.Path(sys.argv[1]); rec = pathlib.Path(sys.argv[2]); key = sys.argv[3]
gen = tb / f"gen_tb_{key}.py"
t = gen.read_text()
old = '    A(" reg clk=0; always #25 clk=~clk;")'
new = '    A(" reg clk=0;")\n    A(" always begin #24.998 clk=1; #24.997 clk=0; end")  # STEP0: period 49995 ps (spec 49.9950005 ns; TB timescale 1ns/1ps -> fractional-ns delays on the 1 ps precision grid; -0.01 ppm)'
n = t.count(old)
if n != 1: sys.exit(f"clock line not uniquely found in {gen.name} (count={n})")
pre = hashlib.sha256(t.encode()).hexdigest()
gen.write_text(t.replace(old, new))
post = hashlib.sha256(gen.read_bytes()).hexdigest()
doc = json.loads(rec.read_text())
doc["patches"].append({"harness": key, "file": f"{key}/tb/gen_tb_{key}.py",
  "old": old, "new": new, "pre_sha256": pre, "post_sha256": post})
rec.write_text(json.dumps(doc, indent=1) + "\n")
print(f"clock patched: {key} ({pre[:12]} -> {post[:12]})")
PY
  else
    echo "period 50ns: original clock line retained (G4 RTL convention)"
  fi
  # STEP0-LENFIX (owner path A, event D-20261214-step0-owner-path-A): adapt the response
  # parser to D07-v2 spec-correct LEN (G1.03 sec.4: LEN includes STATUS, so RESULT is
  # LEN-1 bytes and the CRC span is 3+(LEN-1)). Staged-copy only; frozen trees untouched.
  python3 - "$dst/tb" "$PATCHREC" "$key" <<'PY'
import sys, json, hashlib, pathlib
tb = pathlib.Path(sys.argv[1]); rec = pathlib.Path(sys.argv[2]); key = sys.argv[3]
gen = tb / f"gen_tb_{key}.py"
t = gen.read_text()
repls = [
  ("for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end",
   "for(b=0;b<rb1-1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end"),
  ("crc16f(crcvec, 3'd3+rb1[4:0])",
   "crc16f(crcvec, 3'd3+(rb1[4:0]-5'd1))"),
]
pre = hashlib.sha256(t.encode()).hexdigest()
for old, new in repls:
    if old not in t: sys.exit(f"LEN-fix pattern not found in {gen.name}: {old[:40]!r}")
    t = t.replace(old, new)
gen.write_text(t)
post = hashlib.sha256(gen.read_bytes()).hexdigest()
doc = json.loads(rec.read_text())
doc["patches"].append({"harness": key, "file": f"{key}/tb/gen_tb_{key}.py",
  "kind": "step0-lenfix", "repls": repls, "pre_sha256": pre, "post_sha256": post})
rec.write_text(json.dumps(doc, indent=1) + "\n")
print(f"LEN parser patched: {key} ({pre[:12]} -> {post[:12]})")
PY
  # STEP0-G404-CHECKLEN (owner continuation goal 2026-12-14): the g404 checker
  # hardcoded the B17 status-frame LEN==16 convention. D07-v2 spec-correct LEN
  # includes STATUS (G1.03 sec.4), so the STATUS result count is LEN-1. Verify the
  # result count (=16) instead of the raw LEN byte. Staged-copy only; frozen trees
  # untouched. Skips harnesses without this check (only g404 carries it).
  python3 - "$dst/tb" "$PATCHREC" "$key" <<'PY'
import sys, json, hashlib, pathlib
tb = pathlib.Path(sys.argv[1]); rec = pathlib.Path(sys.argv[2]); key = sys.argv[3]
chk = tb / f"check_{key}.py"
if not chk.exists():
    sys.exit(0)
t = chk.read_text()
old = 'if fr["len"] != 16:'
if old not in t:
    print(f"status-len check absent in {chk.name} (skip)")
    sys.exit(0)
new = 'if fr["len"] - 1 != 16:'
oldmsg = "result length={fr['len']} expected=16"
newmsg = "result length={fr['len']-1} expected=16"
pre = hashlib.sha256(t.encode()).hexdigest()
t = t.replace(old, new).replace(oldmsg, newmsg)
chk.write_text(t)
post = hashlib.sha256(chk.read_bytes()).hexdigest()
doc = json.loads(rec.read_text())
doc["patches"].append({"harness": key, "file": f"{key}/tb/check_{key}.py",
  "kind": "step0-g404-checklen", "repls": [[old, new], [oldmsg, newmsg]],
  "pre_sha256": pre, "post_sha256": post})
rec.write_text(json.dumps(doc, indent=1) + "\n")
print(f"status-len check patched: {key} ({pre[:12]} -> {post[:12]})")
PY
done

if [[ $DRY == 1 ]]; then
  echo "=== DRY-RUN complete (no iverilog/vvp invoked) ==="
  echo "work dir: $WORK ($(du -sh "$WORK" | cut -f1))"
  exit 0
fi

echo "=== run matrix (34 frozen scenarios; DUT = D07-v2 RTL) ==="
FAILS=0; RAN=0
for key in g401 g402 g403 g404; do
  cd "$WORK/$key"
  mkdir -p out  # shell redirect below needs out/ before the runner creates out/<name>/
  for s in scenarios/*.json; do
    name=$(basename "$s" .json)
    RAN=$((RAN+1))
    t0=$(date +%s)
    set +e
    python3 "tb/run_${key}.py" "scenarios/$name.json" "out/$name" > "out/$name.rc.log" 2>&1
    rc=$?
    set -e
    t1=$(date +%s)
    echo "[$key/$name] rc=$rc $((t1-t0))s :: $(tail -1 "out/$name.rc.log" | head -c 200)"
    [[ $rc -eq 0 ]] || FAILS=$((FAILS+1))
  done
done
echo "scenarios run: $RAN; failed: $FAILS"

echo "=== terminals + delta vs B17 reference ==="
python3 - "$WORK" "$PKG/b17-reference.json" <<'PY'
import sys, json, re, pathlib
work = pathlib.Path(sys.argv[1])
b17 = json.loads(pathlib.Path(sys.argv[2]).read_text())
WRE = re.compile(r"^WAITEND\s+(\S+)\s+wt=(\d+)\s+running=(\d)\s+done=(\d)\s+fault=(\d)\s+ticks=(\d+)\s+tx=(\d+)\s+rx=(\d+)\s+reason=([0-9a-fA-F]+)")
term = {}; delta = {}
for key, names in [("g401","g401-uart-2026-11-16"),("g402","g402-spi-2026-11-16"),("g403","g403-i2c-2026-11-17"),("g404","g404-switching-2026-11-17")]:
    base = work / key
    for sp in sorted((base/"scenarios").glob("*.json")):
        sid = f"{key}:{sp.stem}"
        nl = base / "out" / sp.stem / "native.log"
        runs = []
        if nl.is_file():
            for l in nl.read_text().splitlines():
                m = WRE.match(l)
                if m:
                    r = dict(zip(["name","wt","running","done","fault","ticks","tx","rx","reason"], m.groups()))
                    for k in ["wt","running","done","fault","ticks","tx","rx"]: r[k] = int(r[k])
                    runs.append(r)
        term[sid] = runs
        d = {}
        ref_runs = b17["scenarios"].get(sid, {}).get("runs", [])
        for i in range(max(len(runs), len(ref_runs))):
            a = runs[i] if i < len(runs) else None
            b = ref_runs[i] if i < len(ref_runs) else None
            if a is None or b is None:
                d[f"run[{i}]"] = {"b17": b, "d07v2": a, "attribution": ""}
                continue
            f = {}
            if a["name"] != b["name"]: f["name"] = {"b17": b["name"], "d07v2": a["name"]}
            for k in ["wt","running","done","fault","ticks","tx","rx","reason"]:
                if a[k] != b[k]: f[k] = {"b17": b[k], "d07v2": a[k]}
            if f: d[a["name"]] = {"fields": f, "attribution": ""}
        delta[sid] = d
(work/"terminals-d07v2.json").write_text(json.dumps(term, indent=1) + "\n")
nd = sum(1 for s in delta.values() for r in s.values())
doc = {"note": "Every non-empty delta MUST be attributed to a named D07-v2 change (LEN fix, clock field, framed_stop/new-fault/revoke paths, STOP run_ticks edge counting) or Step 0 FAILS. attribution='' = unexplained = FAIL.",
       "scenarios_compared": len(delta),
       "runs_compared": sum(len(v.get("runs", [])) for v in b17["scenarios"].values()),
       "runs_with_delta": nd,
       "delta": delta}
(work/"delta-vs-b17.json").write_text(json.dumps(doc, indent=1) + "\n")
print(f"runs compared: {doc['runs_compared']}; runs with delta: {nd} (all unexplained until attributed)")
PY

echo "=== receipt ==="
python3 - "$WORK" "$GO_REF" "$PERIOD" "$FAILS" "$RAN" "$DATE" <<'PY'
import sys, json, datetime, pathlib
work, go, period, fails, ran, date = sys.argv[1:7]
rec = {
  "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
  "go_reference": go,
  "period_mode": period,
  "realized_period": "49995 ps (spec 49.9950005 ns, -0.01 ppm)" if period == "499950005" else "50000 ps (G4 RTL convention cross-check)",
  "scenarios_run": int(ran),
  "scenarios_failed": int(fails),
  "work_dir": str(work),
  "note": "Failed scenarios retained in out/ (failed results preserved). Attribution of every non-empty delta is required before Step 0 PASS.",
}
(pathlib.Path(work)/f"receipt-{date}.json").write_text(json.dumps(rec, indent=1) + "\n")
print(json.dumps(rec))
PY
[[ $FAILS -eq 0 ]] || { echo "STEP0: $FAILS scenario(s) failed — results retained for review." >&2; exit 1; }
echo "STEP0 complete: $RAN/$RAN scenarios PASS (delta attribution still required for any non-empty deltas)"
