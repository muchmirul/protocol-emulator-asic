#!/usr/bin/env bash
# Proposal only. Do not invoke without the exact native execution grant.
set -eu
cd /home/dev/protocol-emulator-asic-qwen
run=runs/g503-lenfix-wire-boundary-2026-12-09
pins=evidence/G5/g503-cdc-2026-11-21/d07-v2-wire-compatibility/lenfix-wire-boundary-proposal-2026-12-09/inputs.sha256

# Never overwrite an earlier attempt (including one interrupted before compile).
mkdir -- "$run"
cp -- "$pins" "$run/inputs.expected.sha256"
sha256sum -c "$run/inputs.expected.sha256" > "$run/inputs.pre.log" 2>&1

record() {
    local name=$1 rc=0
    shift
    printf '%q ' "$@" > "$run/$name.argv"
    printf '\n' >> "$run/$name.argv"
    "$@" > "$run/$name.stdout" 2> "$run/$name.stderr" || rc=$?
    printf '%s\n' "$rc" > "$run/$name.rc"
    return "$rc"
}

rc=0
if record compile timeout --kill-after=2s 30s iverilog -g2012 -s tb_lenfix_boundary -o runs/g503-lenfix-wire-boundary-2026-12-09/tb.vvp evidence/G5/g503-cdc-2026-11-21/d07-v2-wire-compatibility/lenfix-wire-boundary-proposal-2026-12-09/tb_lenfix_boundary.sv candidates/d07-v2/src/tt_um_g3_c128_256.v candidates/d07-v2/src/g303_nibble_host.sv candidates/d07-v2/src/g2_c128.sv candidates/d07-v2/src/g2_ac_pins.sv candidates/d07-v2/src/g2_ac_scalar_decode.sv candidates/d07-v2/src/g2_ac_serial_payload.sv candidates/d07-v2/src/g2_record_fetch.sv; then
    if test -s "$run/tb.vvp"; then
        record simulation timeout --kill-after=2s 30s vvp runs/g503-lenfix-wire-boundary-2026-12-09/tb.vvp +wave=runs/g503-lenfix-wire-boundary-2026-12-09/pins.vcd && \
            record adapter timeout --kill-after=2s 30s python3 -B evidence/G5/g503-cdc-2026-11-21/d07-v2-wire-compatibility/lenfix-wire-boundary-proposal-2026-12-09/check_boundary.py runs/g503-lenfix-wire-boundary-2026-12-09/simulation.stdout || rc=$?
    else
        printf '%s\n' 'compile exited zero without nonempty artifact' > "$run/artifact.error"
        rc=1
    fi
else
    rc=$?
fi
sha256sum -c "$run/inputs.expected.sha256" > "$run/inputs.post.log" 2>&1 || rc=1
printf '%s\n' "$rc" > "$run/attempt.rc"
exit "$rc"
