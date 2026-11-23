#!/bin/bash
# One attempt, one continuous simulation, no reuse or replacing capture.
set -eu
B=$(cd "$(dirname "$0")" && pwd)
S=/home/dev/protocol-emulator-asic-qwen/evidence/G5/glasgow-c3-planning/spi-loopback/sim
L=/tmp/b17-uart-deadline-image-vox5w74i/native.lock
A="$B/capture"
mkdir "$A"; cd "$A"
export TMPDIR="$A" LC_ALL=C PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
exec 2>commands.log
set -x
exec 9<"$L"
if flock -xn 9; then echo "exclusive nonblocking flock acquired: $L" >lock.log; else rc=$?; echo "lock unavailable, stopped, rc=$rc: $L" >lock.log; exit "$rc"; fi
run() {
    local name="$1" rc=0; shift
    /usr/bin/time -o "$A/$name.time" -f 'elapsed_s=%e user_s=%U sys_s=%S maxrss_KiB=%M status=%x' timeout -s KILL 20s prlimit --as=536870912 -- "$@" >"$A/$name.stdout" 2>"$A/$name.stderr" || rc=$?
    echo "$rc" >"$A/$name.exit"; return "$rc"
}
(cd "$S"; run source-check sha256sum -c "$B/source.sha256")
run prepare python3 -B "$B/prepare.py" "$S"
R="$S/rtl"
run compile iverilog -g2012 -s tb -I "$A" -o sim.vvp "$R/tt_um_g3_c128_256.v" "$R/g303_nibble_host.sv" "$R/g2_c128.sv" "$R/g2_record_fetch.sv" "$R/g2_ac_scalar_decode.sv" "$R/g2_ac_serial_payload.sv" "$R/g2_ac_pins.sv" "$B/tb.sv"
run native vvp -n sim.vvp
run check python3 -B "$B/check.py" "$S" .
