#!/usr/bin/env bash
cd /home/dev/protocol-emulator-asic-qwen/evidence/G4/g401-uart-2026-11-16
for s in g1-base-tx g5a-tx-peer175 g5b-rx-peer173 g5c-tx-peer173 g5d-rx-peer175 g7-reset-interruption g6-framing-error g3-all256-tx g4-all256-rx; do
  t0=$(date +%s)
  out=$(python3 tb/run_g401.py scenarios/$s.json 2>&1)
  rc=$?
  t1=$(date +%s)
  echo "[$s] rc=$rc ${t1}-$((${t1}-${t0}))s :: $(echo "$out" | tail -1 | head -c 300)"
done
echo ALL-DONE
