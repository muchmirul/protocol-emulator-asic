#!/bin/bash
# G5.02 Pono runner — BMC (escalating bounds) + k-induction + covers
# Engine: Pono 2.1.0 (boolector backend). Model: design.btor (yosys 0.33 export).
set -u
B=/home/dev/.local/share/g502-formal
PON=$B/install/pono/bin/pono
EV=/home/dev/protocol-emulator-asic-qwen/evidence/G5/g502-formal-2026-11-19
BTOR=$EV/flow/design.btor
RES=$EV/results
mkdir -p $RES
yosys -V | head -1 > $RES/engine-versions.txt
$PON --version >> $RES/engine-versions.txt 2>&1
cat $RES/engine-versions.txt

# --- BMC at escalating bounds (all assertions + covers, single model) ---
for N in 50 100 200 500 1000; do
  echo "=== BMC bound=$N ==="
  timeout 1800 $PON --bmc --bound $N --witness $BTOR > $RES/bmc-$N.log 2>&1
  echo "rc=$?"
  tail -3 $RES/bmc-$N.log
done

# --- k-induction (unbounded attempt) ---
echo "=== k-induction ==="
timeout 3600 $PON --induction --witness $BTOR > $RES/induction.log 2>&1
echo "rc=$?"
tail -3 $RES/induction.log

# --- per-property extraction ---
for PROP in av1 av2 av3 ab1 ab2 ab3 ab4 ab5 ao1 ao2 ao3 as1 as2 as3 as4 as5 sp1 sp2 sp3 cv_valid cv_bounds cv_oe cv_state cv_state2 cv_state3 cv_stop cv_watch; do
  mkdir -p $RES/$PROP
  : > $RES/$PROP/summary.txt
  for L in $RES/bmc-50.log $RES/bmc-100.log $RES/bmc-200.log $RES/bmc-500.log $RES/bmc-1000.log; do
    grep -E "$PROP" $L | sed "s|^|$(basename $L): |" >> $RES/$PROP/summary.txt
  done
  grep -E "$PROP" $RES/induction.log | sed "s|^|induction.log: |" >> $RES/$PROP/summary.txt
  grep -E "$PROP" $RES/covers.log 2>/dev/null | sed "s|^|covers.log: |" >> $RES/$PROP/summary.txt
done
echo RUNNER_DONE
