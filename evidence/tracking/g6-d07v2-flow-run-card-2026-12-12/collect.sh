#!/usr/bin/env bash
# ============================================================================
# G6 D07-v2 post-run COLLECTION — DRAFT, AUTHORIZATION-HELD (2026-12-12)
#
# Gate: owner acceptance of the G5.07 closure record (D-20261211: G6 execution
# granted). Run AFTER the flow run finishes (success OR failure — failed runs
# are preserved and flagged, never silently dropped). Refuses to run unless
# invoked as:  collect.sh --go "<reference>"
#
# Archives the phys-d07v2-01 run per the G4.06 precedent (evidence/G4/
# g406-hardening-2026-11-18/: selected reports copied, large outputs hash-only
# in run-artifacts.json, manifest.sha256 over the copied set):
#   evidence/G6/g6-d07v2-run-<date>/
#     reports/            small key reports (metrics, manufacturability,
#                         magic-drc, netgen-lvs, drt end summary, error/warning
#                         logs, resolved.json, flow.log)
#     reports/sta/<stage> *.rpt + or_metrics_out.json + runtime.txt from the
#                         five STA stages (12/31/36/38/43)
#     run-artifacts.json  sha256 + size of the large/identity-critical outputs
#                         (G4.06 9-set + final/ def/nl/odb + 3 corner SDFs)
#     manifest.sha256     over every copied file (relative paths)
#     collection-receipt-<date>.json  run status + collected set + sizes
#
# The full run tree stays in the physical repo (2.8 GB class); nothing is
# deleted or modified by this script.
# ============================================================================
set -euo pipefail

if [[ $# -ne 2 || "$1" != "--go" ]]; then
  echo "DRAFT, authorization-held. Usage: collect.sh --go \"<reference>\"" >&2
  exit 3
fi
GO_REF="$2"

QWEN=/home/dev/protocol-emulator-asic-qwen
PHYS=/home/dev/protocol-emulator-asic-g3-physical
RUN_TAG=phys-d07v2-01
NEW=$(ls -d "$PHYS"/g6-d07v2-*/c128 2>/dev/null | sort | tail -1 || true)
RUNDIR="$NEW/runs/$RUN_TAG"
DATE=$(date +%Y%m%d)
DEST=$QWEN/evidence/G6/g6-d07v2-run-$DATE
RECEIPT=$DEST/collection-receipt-$DATE.json

fail() { echo "COLLECT FAIL: $*" >&2; exit 1; }
[[ -d $RUNDIR ]] || fail "run dir not found: $RUNDIR (did launch.sh run?)"
mkdir -p "$DEST/reports/sta"

echo "=== run status (read-only) ==="
STEPS=$(find "$RUNDIR" -mindepth 1 -maxdepth 1 -type d -regex '.*/[0-9][0-9]-.*' | wc -l)
ERRSIZE=$(wc -c < "$RUNDIR/error.log" 2>/dev/null || echo missing)
if [[ $STEPS -eq 72 && $ERRSIZE -eq 0 ]]; then RUN_OK=true; else RUN_OK=false; fi
echo "steps: $STEPS/72; error.log bytes: $ERRSIZE; run_completed: $RUN_OK"
if [[ $RUN_OK != true ]]; then
  echo "NOTE: run incomplete or error.log non-empty — archiving as-is (failed results retained)."
fi

echo "=== copy selected reports ==="
cp -p "$RUNDIR/final/metrics.json" "$RUNDIR/final/metrics.csv" "$DEST/reports/"
cp -p "$RUNDIR/72-misc-reportmanufacturability/manufacturability.rpt" "$DEST/reports/"
cp -p "$RUNDIR/62-magic-drc/magic-drc.log" "$DEST/reports/"
cp -p "$RUNDIR/66-netgen-lvs/netgen-lvs.log" "$DEST/reports/"
cp -p "$RUNDIR/error.log" "$RUNDIR/warning.log" "$RUNDIR/flow.log" "$RUNDIR/resolved.json" "$DEST/reports/"
# DRT end summary (G4.06 precedent: from the first 'Total wire length' line, capped)
# SIGPIPE-tolerant: head may exit before sed finishes on >200-line sections;
# pipefail would otherwise abort the script (observed 2026-12-13, exit 141).
# The -s guard below still catches a genuinely empty extraction.
{ sed -n '/^Total wire length/,$p' "$RUNDIR/44-openroad-detailedrouting/openroad-detailedrouting.log" | head -200 > "$DEST/reports/drt-end-summary.txt"; } || true
[[ -s $DEST/reports/drt-end-summary.txt ]] || fail "drt-end-summary.txt extraction empty"
# STA stages: small .rpt files + metrics/runtime only (never the multi-MB .log)
for st in 12-openroad-staprepnr 31-openroad-stamidpnr 36-openroad-stamidpnr-1 38-openroad-stamidpnr-2 43-openroad-stamidpnr-3; do
  mkdir -p "$DEST/reports/sta/$st"
  cp -p "$RUNDIR/$st/"*.rpt "$DEST/reports/sta/$st/" 2>/dev/null || true
  cp -p "$RUNDIR/$st/or_metrics_out.json" "$RUNDIR/$st/runtime.txt" "$DEST/reports/sta/$st/" 2>/dev/null || true
done

echo "=== run-artifacts.json (hash the large/identity-critical outputs) ==="
python3 - "$RUNDIR" "$RUN_OK" "${ERRSIZE:-0}" "$NEW" "$RUN_TAG" <<'PY' > "$DEST/run-artifacts.json"
import sys, json, glob, hashlib, pathlib, datetime
run_dir, run_ok, errsize, new, run_tag = sys.argv[1:6]
def h(rel):
    f = pathlib.Path(run_dir) / rel
    if not f.is_file():
        print(f"MISSING (skipped): {rel}", file=sys.stderr)
        return None
    b = f.read_bytes()
    return {"sha256": hashlib.sha256(b).hexdigest(), "size": len(b)}
rels = [
    "final/metrics.json",
    "final/metrics.csv",
    "72-misc-reportmanufacturability/manufacturability.rpt",
    "66-netgen-lvs/netgen-lvs.log",
    "62-magic-drc/magic-drc.log",
    "44-openroad-detailedrouting/tt_um_g3_c128_256.def",
    "44-openroad-detailedrouting/tt_um_g3_c128_256.nl.v",
    "44-openroad-detailedrouting/tt_um_g3_c128_256.odb",
    "final/def/tt_um_g3_c128_256.def",
    "final/nl/tt_um_g3_c128_256.nl.v",
    "final/odb/tt_um_g3_c128_256.odb",
]
art = {}
for rel in rels:
    e = h(rel)
    if e: art[rel] = e
for c in ["nom_fast_1p32V_m40C", "nom_typ_1p20V_25C", "nom_slow_1p08V_125C"]:
    for f in sorted(glob.glob(str(pathlib.Path(run_dir) / "final/sdf" / c / "*.sdf"))):
        e = h("final/sdf/" + c + "/" + pathlib.Path(f).name)
        if e: art["final/sdf/" + c + "/" + pathlib.Path(f).name] = e
e = h("error.log")
if e: art["error.log"] = e
if not art:
    sys.exit("no artifacts hashed (run outputs missing?)")
doc = {
    "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "run": f"{new}/runs/{run_tag} (D07-v2, run tag {run_tag})",
    "artifacts": art,
    "run_completed": run_ok == "true",
    "error_log_bytes": int(errsize or 0),
}
json.dump(doc, sys.stdout, indent=2)
print()
PY
[[ $? -eq 0 ]] || fail "run-artifacts.json generation failed"

echo "=== manifest.sha256 (copied set) ==="
(cd "$DEST" && find reports run-artifacts.json -type f | sort | xargs sha256sum) > "$DEST/manifest.sha256"

echo "=== receipt ==="
NCOPY=$(find "$DEST" -type f | wc -l)
TSIZE=$(du -sh "$DEST" | cut -f1)
cat > "$RECEIPT" <<EOF
{
  "timestamp_utc": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "go_reference": "$GO_REF",
  "run_dir": "$RUNDIR",
  "run_completed": $RUN_OK,
  "steps_found": $STEPS,
  "error_log_bytes": ${ERRSIZE:-0},
  "files_copied": $NCOPY,
  "copied_tree_size": "$TSIZE",
  "note": "Full run tree retained in the physical repo; failed runs preserved as-is."
}
EOF
echo "collection complete: $DEST ($NCOPY files, $TSIZE)"
