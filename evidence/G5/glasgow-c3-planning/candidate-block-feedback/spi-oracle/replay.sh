#!/bin/sh
set -eu
cd "$(dirname "$0")"
export TMPDIR="$PWD" PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
timeout -s KILL 20s prlimit --as=536870912 -- sha256sum -c sources.sha256 >source-check.log
(cd frozen && timeout -s KILL 20s prlimit --as=536870912 -- python3 -B extract.py >extract.stdout 2>extract.stderr)
(cd . && timeout -s KILL 20s prlimit --as=536870912 -- python3 -B prepare.py >prepare.stdout 2>prepare.stderr)
(cd . && timeout -s KILL 20s prlimit --as=536870912 -- iverilog -V >iverilog-version.stdout 2>iverilog-version.stderr)
(cd . && timeout -s KILL 20s prlimit --as=536870912 -- vvp -V >vvp-version.stdout 2>vvp-version.stderr)
timeout -s KILL 20s prlimit --as=536870912 -- python3 -B make_expected.py >make-expected.stdout 2>make-expected.stderr
(cd cap16 && timeout -s KILL 20s prlimit --as=536870912 -- iverilog -g2012 -I . -I ../reference -s tb -o sim.vvp ../rtl/g2_ac_pins.sv ../rtl/g2_ac_scalar_decode.sv ../rtl/g2_ac_serial_payload.sv ../rtl/g2_c128.sv ../rtl/g2_record_fetch.sv ../rtl/g303_nibble_host.sv ../rtl/tt_um_g3_c128_256.v ../tb.sv >compile.stdout 2>compile.stderr)
(cd cap16 && timeout -s KILL 20s prlimit --as=536870912 -- vvp -n sim.vvp >native.stdout 2>native.stderr)
(cd cap15 && timeout -s KILL 20s prlimit --as=536870912 -- iverilog -g2012 -I . -I ../reference -s tb -o sim.vvp ../rtl/g2_ac_pins.sv ../rtl/g2_ac_scalar_decode.sv ../rtl/g2_ac_serial_payload.sv ../rtl/g2_c128.sv ../rtl/g2_record_fetch.sv ../rtl/g303_nibble_host.sv ../rtl/tt_um_g3_c128_256.v ../tb.sv >compile.stdout 2>compile.stderr)
(cd cap15 && timeout -s KILL 20s prlimit --as=536870912 -- vvp -n sim.vvp >native.stdout 2>native.stderr)
(cd cap16 && timeout -s KILL 20s prlimit --as=536870912 -- python3 -B ../decode_pins.py >decode.stdout 2>decode.stderr)
(cd cap15 && timeout -s KILL 20s prlimit --as=536870912 -- python3 -B ../decode_pins.py >decode.stdout 2>decode.stderr)
timeout -s KILL 20s prlimit --as=536870912 -- python3 -B check.py >check.stdout 2>check.stderr
