#!/bin/sh
# Run from any directory; preserve every attempt in a new folder.
set -eu
B=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
S=${SRC:-/home/dev/protocol-emulator-asic-qwen/evidence/G5/glasgow-c3-planning/spi-loopback/sim}
A=$(mktemp -d "$B/run.XXXXXXXX"); printf '%s\n' "$A"; cd "$A"
export TMPDIR="$A" PYTHONDONTWRITEBYTECODE=1 LC_ALL=C
unset PYTHONOPTIMIZE
exec 2>commands.log
set -x
run() { timeout -s KILL 20s prlimit --as=536870912 -- "$@"; }
R="$S/rtl"
(cd "$S"; run sha256sum -c "$B/source.sha256") >source-check.stdout 2>source-check.stderr
run iverilog -V >iverilog-version.stdout 2>iverilog-version.stderr
run vvp -V >vvp-version.stdout 2>vvp-version.stderr
run python3 -B "$B/prepare.py" "$S" >prepare.stdout 2>prepare.stderr
run iverilog -g2012 -s tb -I "$A" -o sim.vvp "$R/tt_um_g3_c128_256.v" "$R/g303_nibble_host.sv" "$R/g2_c128.sv" "$R/g2_record_fetch.sv" "$R/g2_ac_scalar_decode.sv" "$R/g2_ac_serial_payload.sv" "$R/g2_ac_pins.sv" "$B/tb.sv" >compile.stdout 2>compile.stderr
run vvp -n sim.vvp >native.stdout 2>native.stderr
run python3 -B "$B/check.py" "$S" >check.stdout 2>check.stderr
