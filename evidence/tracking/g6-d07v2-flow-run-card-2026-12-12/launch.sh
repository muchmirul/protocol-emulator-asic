#!/usr/bin/env bash
# ============================================================================
# G6 D07-v2 official-flow launch — DRAFT, AUTHORIZATION-HELD (2026-12-12)
#
# Gate: owner acceptance of the G5.07 closure record (D-20261211 grant line:
# G6 execution granted, after G5.07 closes). This script MUST NOT be run
# until the gate is open AND a per-run go is given. Refuses to run unless
# invoked as:  launch.sh --go "<reason/owner-go reference>"
#
# What it does (single ~12 h LibreLane run, tag phys-d07v2-01):
#   1. preflight (read-only): pinned image, wrapper/venv, PDK root, candidate
#      file shas, G4.06 flow-file shas, repo clean, target dir absent
#   2. stages a NEW project dir in the physical repo (G4.06 dir untouched):
#        <phys>/g6-d07v2-<YYYYMMDD>/c128/{config.json,user_config.json,
#        info.yaml,constraints/screening.sdc,tt/...,src/<7 D07-v2 files>}
#      and sha256-verifies every staged file against the pinned table
#   3. writes a launch receipt into the qwen repo evidence dir
#   4. launches via the OWNER wrapper (pinned digest + venv + PDK env),
#      explicit OPENROAD_THREADS (G4.06 follow-up), log to the project dir
#
# Verified on this host 2026-12-12 (read-only): image d109140b8f17... present;
# owner wrapper `python -m librelane --version` rc=0; nproc=8; PDK root present.
# ============================================================================
set -euo pipefail

if [[ $# -ne 2 || "$1" != "--go" ]]; then
  echo "DRAFT, authorization-held. Usage: launch.sh --go \"<owner go reference>\"" >&2
  exit 3
fi
GO_REF="$2"

QWEN=/home/dev/protocol-emulator-asic-qwen
OWN=/home/dev/protocol-emulator-asic
PHYS=/home/dev/protocol-emulator-asic-g3-physical
G406=$PHYS/g406-hardening-20261118/c128
CAND=$QWEN/candidates/d07-v2/src
IMG=ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a
RUN_TAG=phys-d07v2-01
THREADS=8   # explicit positive integer (G4.06 follow-up); == nproc, == G4.06 successful-run effective default
DATE=$(date +%Y%m%d)
NEW=$PHYS/g6-d07v2-$DATE/c128
EVID=$QWEN/evidence/G6/g6-d07v2-run-$DATE
mkdir -p "$EVID"
RECEIPT=$EVID/launch-receipt-$DATE.json
LOG=$NEW/launch-$RUN_TAG.log

echo "=== preflight (read-only) ==="
fail() { echo "PREFLIGHT FAIL: $*" >&2; exit 1; }
docker image inspect "$IMG" >/dev/null 2>&1 || fail "pinned image $IMG not present"
[[ -x $OWN/scripts/run-tool.sh ]] || fail "owner wrapper missing"
[[ -f $OWN/.venv/bin/activate ]] || fail "owner venv missing"
$OWN/.venv/bin/python -c "import librelane" 2>/dev/null || fail "librelane not importable in owner venv"
[[ -d $HOME/opt/asic-tools/pdk/ihp-sg13cmos5l ]] || fail "PDK root missing"
[[ ! -e $NEW ]] || fail "target project dir already exists: $NEW"
git -C "$QWEN" status --porcelain | grep -v '^?? evidence/G5/g504-sensitivity-2026-11-21/watchdog-.*build/$' >/dev/null && fail "qwen repo not clean"
TIP=$(git -C "$QWEN" rev-parse HEAD)
echo "preflight OK (tip $TIP)"

echo "=== stage $NEW ==="
mkdir -p "$NEW/src" "$NEW/constraints"
cp -p "$G406/config.json" "$G406/user_config.json" "$G406/info.yaml" "$NEW/"
cp -p "$G406/constraints/screening.sdc" "$NEW/constraints/"
cp -rp "$G406/tt" "$NEW/tt"
for f in tt_um_g3_c128_256.v g303_nibble_host.sv g2_c128.sv g2_record_fetch.sv \
         g2_ac_scalar_decode.sv g2_ac_serial_payload.sv g2_ac_pins.sv; do
  cp -p "$CAND/$f" "$NEW/src/$f"
done

echo "=== sha256 verification (staged) ==="
declare -A WANT=(
  [config.json]=75cee057a2d21d68
  [user_config.json]=e59b3e2a16766d8b
  [info.yaml]=b836b13ee19c215d
  [constraints/screening.sdc]=78ac1cd6570f25a6
  [src/tt_um_g3_c128_256.v]=d205a9e07bcdcb10
  [src/g303_nibble_host.sv]=89adb9de0a4b0620
  [src/g2_c128.sv]=c36a5bef01152c15
  [src/g2_record_fetch.sv]=b06f115ea22895b3
  [src/g2_ac_scalar_decode.sv]=a7c3c95166c83d1d
  [src/g2_ac_serial_payload.sv]=647f631c7a39e278
  [src/g2_ac_pins.sv]=00c2aee19a1d8e23
)
for rel in "${!WANT[@]}"; do
  got=$(sha256sum "$NEW/$rel" | cut -c1-16)
  [[ $got == ${WANT[$rel]} ]] || fail "$rel sha $got != ${WANT[$rel]}"
  echo "  OK $rel"
done
ttcount=$(find "$NEW/tt" -type f | wc -l)
[[ $ttcount -eq 21 ]] || fail "tt/ file count $ttcount != 21"
echo "  OK tt/ ($ttcount files)"

echo "=== receipt ==="
cat > "$RECEIPT" <<EOF
{
  "timestamp_utc": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "go_reference": "$GO_REF",
  "run_tag": "$RUN_TAG",
  "qwen_repo_tip": "$TIP",
  "image": "$IMG",
  "openroad_threads": $THREADS,
  "project_dir": "$NEW",
  "launch_log": "$LOG",
  "launch_route": "$OWN/scripts/run-tool.sh python -m librelane --docker-no-tty --dockerized --manual-pdk -p ihp-sg13cmos5l --run-tag $RUN_TAG --overwrite <abs>/config.json <abs>/user_config.json"
}
EOF
echo "receipt: $RECEIPT"

echo "=== launch (foreground; ~12 h) ==="
cd "$OWN"
OPENROAD_THREADS=$THREADS exec scripts/run-tool.sh python -m librelane \
  --docker-no-tty --dockerized --manual-pdk -p ihp-sg13cmos5l \
  --run-tag "$RUN_TAG" --overwrite "$NEW/config.json" "$NEW/user_config.json" \
  > "$LOG" 2>&1
echo "=== flow finished; log: $LOG ==="
