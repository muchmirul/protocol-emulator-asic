#!/bin/sh
set -eu
cd "$(dirname "$0")"
export TMPDIR="$PWD" PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
timeout -s KILL 20s prlimit --as=536870912 -- sha256sum -c source.sha256 >input-hashes.stdout 2>input-hashes.stderr
timeout -s KILL 20s prlimit --as=536870912 -- iverilog -V >iverilog-version.stdout 2>iverilog-version.stderr
timeout -s KILL 20s prlimit --as=536870912 -- vvp -V >vvp-version.stdout 2>vvp-version.stderr
timeout -s KILL 20s prlimit --as=536870912 -- python3 -B extract.py >extract.stdout 2>extract.stderr
timeout -s KILL 20s prlimit --as=536870912 -- iverilog -g2012 -s tb -o sim.vvp rtl/tt_um_g3_c128_256.v rtl/g303_nibble_host.sv rtl/g2_c128.sv rtl/g2_record_fetch.sv rtl/g2_ac_scalar_decode.sv rtl/g2_ac_serial_payload.sv rtl/g2_ac_pins.sv tb.sv >compile.stdout 2>compile.stderr
timeout -s KILL 20s prlimit --as=536870912 -- vvp -n sim.vvp >native.stdout 2>native.stderr
timeout -s KILL 20s prlimit --as=536870912 -- python3 -B check.py >check.stdout 2>check.stderr
