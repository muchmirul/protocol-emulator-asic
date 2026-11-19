#!/bin/bash
cd /home/dev/protocol-emulator-asic-qwen/evidence/G5/g501-adversarial-seeded-2026-11-19
echo $$ > out/sweep.pid
: > out/sweep-progress.log
echo "sweep start $(date -u +%FT%TZ) (125 scenarios: S1 x100 + S1b x25)" >> out/sweep-progress.log
pass=0; fail=0
for f in scenarios/s1-*.json scenarios/s1b-*.json; do
  s=$(basename "$f" .json)
  t0=$(date +%s)
  out=$(python3 tb/run_g501.py "$f" 2>&1 | tail -2)
  last=$(echo "$out" | tail -1)
  t1=$(date +%s)
  if [ "$last" = "PASS" ]; then pass=$((pass+1)); echo "PASS $s ($((t1-t0))s)" >> out/sweep-progress.log
  else fail=$((fail+1)); echo "FAIL $s ($((t1-t0))s): $last" >> out/sweep-progress.log; fi
done
{
  echo "sweep done $(date -u +%FT%TZ): pass=$pass fail=$fail"
  grep -c '^PASS' out/sweep-progress.log
  grep '^FAIL' out/sweep-progress.log || echo "(no failures)"
} | tee out/sweep-summary.txt
