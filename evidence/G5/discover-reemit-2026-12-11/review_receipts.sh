#!/usr/bin/env bash
# Inspect an existing attempt without compiling, simulating, or writing any files.
set -eu
cd /home/dev/protocol-emulator-asic-qwen
run=runs/discover-reemit-2026-12-11
pkg=evidence/G5/discover-reemit-2026-12-11
cmp -- "$pkg/inputs.sha256" "$run/inputs.expected.sha256"
sha256sum -c "$run/inputs.expected.sha256"
test "$(wc -l < "$run/inputs.pre.log")" -eq 13
cmp -- "$run/inputs.pre.log" "$run/inputs.post.log"
test -s "$run/tb.vvp"
test -s "$run/pins.vcd"
for stage in compile simulation adapter attempt; do
    test "$(cat "$run/$stage.rc")" = 0
    printf '%s rc=0\n' "$stage"
done
# Recheck the retained ledger; this is not another simulator invocation.
timeout --kill-after=2s 30s python3 -B "$pkg/check_reemit.py" "$run/simulation.stdout"
