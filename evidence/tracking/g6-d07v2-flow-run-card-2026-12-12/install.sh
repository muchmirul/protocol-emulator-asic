#!/usr/bin/env bash
# ============================================================================
# G6 D07-v2 INSTALL — DRAFT, AUTHORIZATION-HELD (2026-12-12)
#
# Gate: owner acceptance of the G5.07 closure record. Grant: D-20261211
# ("D07-v2 install folded into the G6 grant; materializes REQ-020 installed
# evidence"). This is the "materialization of the installed image" step
# (G5.07 closure record, clause 4). Refuses to run unless invoked as:
#   install.sh --go "<owner go reference>"
#
# What it does:
#   1. preflight (read-only): candidate file shas, G4.06 flow-file shas,
#      repo clean, target dir absent
#   2. records the PRE pin table: the currently-installed set = frozen B17
#      (the 7 RTL files of the G4.06 flow project, shas read live)
#   3. stages the INSTALLED IMAGE: NEW project dir
#        <phys>/g6-d07v2-<YYYYMMDD>/c128/{config,user_config,info.yaml,
#        constraints/screening.sdc,tt/...,src/<7 D07-v2 files>}
#      (G4.06 project dir untouched; flow files byte-identical)
#   4. verifies all 11 staged shas + tt/ count; records the POST pin table
#   5. compile check: iverilog -g2012 of the 7 installed files (compile only,
#      no simulation; tool identity + version recorded)
#   6. writes install-receipt-<date>.json into the qwen repo evidence/G6/
#      (pre/post pin tables + compile rc + tool identity + repo tip)
#
# After this, launch.sh --go "<reference>" starts the flow. Re-freeze of the
# baseline (if the release target moves from B17) is OWNER-ONLY and is NOT
# done here. B17 stays frozen at 57c21a7.
# ============================================================================
set -euo pipefail

if [[ $# -ne 2 || "$1" != "--go" ]]; then
  echo "DRAFT, authorization-held. Usage: install.sh --go \"<owner go reference>\"" >&2
  exit 3
fi
GO_REF="$2"

QWEN=/home/dev/protocol-emulator-asic-qwen
PHYS=/home/dev/protocol-emulator-asic-g3-physical
G406=$PHYS/g406-hardening-20261118/c128
CAND=$QWEN/candidates/d07-v2/src
DATE=$(date +%Y%m%d)
NEW=$PHYS/g6-d07v2-$DATE/c128
EVID=$QWEN/evidence/G6/g6-d07v2-run-$DATE
mkdir -p "$EVID"
RECEIPT=$EVID/install-receipt-$DATE.json

fail() { echo "INSTALL FAIL: $*" >&2; exit 1; }
FILES="tt_um_g3_c128_256.v g303_nibble_host.sv g2_c128.sv g2_record_fetch.sv g2_ac_scalar_decode.sv g2_ac_serial_payload.sv g2_ac_pins.sv"

echo "=== preflight (read-only) ==="
[[ ! -e $NEW ]] || fail "target project dir already exists: $NEW"
[[ -d $G406/src ]] || fail "G4.06 flow project src missing"
for f in $FILES; do
  [[ -f $CAND/$f ]] || fail "candidate file missing: $CAND/$f"
done
git -C "$QWEN" status --porcelain | grep -v '^?? evidence/G5/g504-sensitivity-2026-11-21/watchdog-.*build/$' >/dev/null && fail "qwen repo not clean"
command -v iverilog >/dev/null || fail "iverilog not on PATH"
TIP=$(git -C "$QWEN" rev-parse HEAD)
IVID=$(iverilog -V | head -1)
echo "preflight OK (tip $TIP)"

echo "=== PRE pin table (currently installed = frozen B17, G4.06 project) ==="
PRE_PINS=""
for f in $FILES; do
  h=$(sha256sum "$G406/src/$f" | cut -d' ' -f1)
  [[ -n $PRE_PINS ]] && PRE_PINS+=$',\n'
  PRE_PINS+="\"$f\": \"$h\""
  echo "  $f $h"
done

echo "=== stage installed image: $NEW ==="
mkdir -p "$NEW/src" "$NEW/constraints"
cp -p "$G406/config.json" "$G406/user_config.json" "$G406/info.yaml" "$NEW/"
cp -p "$G406/constraints/screening.sdc" "$NEW/constraints/"
cp -rp "$G406/tt" "$NEW/tt"
for f in $FILES; do cp -p "$CAND/$f" "$NEW/src/$f"; done

echo "=== POST pin table + sha verification (staged) ==="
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
POST_PINS=""
for f in $FILES; do
  h=$(sha256sum "$NEW/src/$f" | cut -d' ' -f1)
  [[ -n $POST_PINS ]] && POST_PINS+=$',\n'
  POST_PINS+="\"$f\": \"$h\""
done
echo "  OK tt/ ($ttcount files)"

echo "=== compile check (compile only, no simulation) ==="
COMPILE_LOG=$EVID/compile-check-$DATE.log
set +e
(cd "$NEW" && iverilog -g2012 -o /tmp/g6-d07v2-install-check.vvp \
  src/tt_um_g3_c128_256.v src/g303_nibble_host.sv src/g2_c128.sv \
  src/g2_record_fetch.sv src/g2_ac_scalar_decode.sv src/g2_ac_serial_payload.sv \
  src/g2_ac_pins.sv) > "$COMPILE_LOG" 2>&1
CCRC=$?
set -e
echo "  iverilog rc=$CCRC (log: $COMPILE_LOG)"
write_receipt() { # $1=status $2=compile_rc $3=notes
  cat > "$RECEIPT" <<EOF
{
  "timestamp_utc": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "go_reference": "$GO_REF",
  "step": "G6 D07-v2 install (materialization of the installed image)",
  "status": "$1",
  "qwen_repo_tip": "$TIP",
  "installed_image_dir": "$NEW",
  "pre_pins_b17": {
$(printf '%s\n' "$PRE_PINS")
  },
  "post_pins_d07v2": {
$(printf '%s\n' "$POST_PINS")
  },
  "flow_files_byte_identical_to_g406": true,
  "tt_file_count": $ttcount,
  "compile_rc": $2,
  "compile_tool": "$IVID",
  "compile_log": "$COMPILE_LOG",
  "notes": "$3"
}
EOF
  echo "receipt: $RECEIPT"
}

if [[ $CCRC -ne 0 ]]; then
  tail -20 "$COMPILE_LOG" || true
  # retain the staged image, the log, AND a failure receipt; do NOT delete
  write_receipt "FAILED at compile check" "$CCRC" \
    "Install failed at the iverilog compile check; staged image + compile log retained for review. B17 remains frozen (57c21a7); G4.06 project dir untouched; re-freeze is owner-only. launch.sh refuses to proceed on a non-zero compile_rc."
  echo "INSTALL FAILED at compile; receipt + staged image + logs retained for review." >&2
  exit 4
fi

echo "=== receipt ==="
write_receipt "complete" 0 \
  "B17 remains frozen (57c21a7); G4.06 project dir untouched; re-freeze is owner-only."
echo "=== install complete ==="
