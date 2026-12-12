#!/usr/bin/env bash
# ============================================================================
# G6 D07-v2 official-flow LAUNCH — DRAFT, AUTHORIZATION-HELD (2026-12-12)
#
# Gate: owner acceptance of the G5.07 closure record (D-20261211: G6 execution
# granted, after G5.07 closes; D07-v2 install folded into the G6 grant).
# Prerequisite: the INSTALL step has been run (install.sh --go ...) and its
# receipt exists. This script MUST NOT be run until the gate is open AND a
# per-run go is given. Refuses to run unless invoked as:
#   launch.sh --go "<owner go reference>"
#
# What it does (single ~12 h LibreLane run, tag phys-d07v2-01):
#   1. preflight (read-only): pinned image, owner wrapper/venv/librelane,
#      PDK root, repo clean, INSTALLED IMAGE present (project dir + receipt)
#   2. re-verifies every staged file sha (defense against drift since install)
#   3. writes a launch receipt into the qwen repo evidence dir
#   4. execs the flow via the OWNER wrapper (pinned digest + venv + PDK env),
#      explicit OPENROAD_THREADS=8 (G4.06 follow-up; == nproc == G4.06
#      successful-run effective default), log to the project dir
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
IMG=ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a
RUN_TAG=phys-d07v2-01
THREADS=8
# locate the installed project (latest g6-d07v2-<date>/c128)
NEW=$(ls -d "$PHYS"/g6-d07v2-*/c128 2>/dev/null | sort | tail -1 || true)
EVID="$QWEN/evidence/G6"
RECEIPT=$(ls "$EVID"/g6-d07v2-run-*/install-receipt-*.json 2>/dev/null | sort | tail -1 || true)
LOG="$NEW/launch-$RUN_TAG.log"

fail() { echo "PREFLIGHT FAIL: $*" >&2; exit 1; }

echo "=== preflight (read-only) ==="
[[ -n $NEW && -d $NEW ]] || fail "no installed image (run install.sh --go first)"
[[ -n $RECEIPT && -f $RECEIPT ]] || fail "no install receipt under $EVID"
CCRC=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1])).get('compile_rc',''))" "$RECEIPT")
[[ "$CCRC" == "0" ]] || fail "install receipt reports compile_rc=$CCRC (non-zero) — resolve the install failure before launching"
docker image inspect "$IMG" >/dev/null 2>&1 || fail "pinned image $IMG not present"
[[ -x $OWN/scripts/run-tool.sh ]] || fail "owner wrapper missing"
[[ -f $OWN/.venv/bin/activate ]] || fail "owner venv missing"
$OWN/.venv/bin/python -c "import librelane" 2>/dev/null || fail "librelane not importable in owner venv"
[[ -d $HOME/opt/asic-tools/pdk/ihp-sg13cmos5l ]] || fail "PDK root missing"
git -C "$QWEN" status --porcelain | grep -v '^?? evidence/G5/g504-sensitivity-2026-11-21/watchdog-.*build/$' >/dev/null && fail "qwen repo not clean"
echo "preflight OK; installed image: $NEW; install receipt: $RECEIPT"

echo "=== re-verify installed image (shas) ==="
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

echo "=== launch receipt ==="
mkdir -p "$EVID/g6-d07v2-launch-$(date +%Y%m%d)"
LR="$EVID/g6-d07v2-launch-$(date +%Y%m%d)/launch-receipt-$(date +%Y%m%d).json"
cat > "$LR" <<EOF
{
  "timestamp_utc": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "go_reference": "$GO_REF",
  "run_tag": "$RUN_TAG",
  "qwen_repo_tip": "$(git -C "$QWEN" rev-parse HEAD)",
  "install_receipt": "$RECEIPT",
  "image": "$IMG",
  "openroad_threads": $THREADS,
  "project_dir": "$NEW",
  "launch_log": "$LOG",
  "launch_route": "$OWN/scripts/run-tool.sh python -m librelane --docker-no-tty --dockerized --manual-pdk -p ihp-sg13cmos5l --run-tag $RUN_TAG --overwrite <abs>/config.json <abs>/user_config.json"
}
EOF
echo "receipt: $LR"

echo "=== launch (foreground; ~12 h) ==="
cd "$OWN"
OPENROAD_THREADS=$THREADS exec scripts/run-tool.sh python -m librelane \
  --docker-no-tty --dockerized --manual-pdk -p ihp-sg13cmos5l \
  --run-tag "$RUN_TAG" --overwrite "$NEW/config.json" "$NEW/user_config.json" \
  > "$LOG" 2>&1
echo "=== flow finished; log: $LOG ==="
