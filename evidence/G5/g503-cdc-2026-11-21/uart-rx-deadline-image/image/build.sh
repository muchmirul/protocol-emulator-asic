#!/bin/sh
# Offline assembly and legality check only. Supply a nonexistent output directory.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
root=${QWEN_REPO:-/home/dev/protocol-emulator-asic-qwen}
root=$(CDPATH= cd -- "$root" && pwd)
asm=$root/examples/g2-connected-model/candidate-c/assemble.py
validator=$root/evidence/G3/g303-2026-11-12/tools/assembler.py
golden=$root/evidence/G4/g401-uart-2026-11-16/tools/goldens/uart_rx
out=${1:?usage: build.sh NEW-SCRATCH-DIRECTORY}
mkdir -- "$out"
cd -- "$out"
cp -- "$here/program.json" .
printf '%s  %s\n' 2a4aa29d7991dff221676094aa6576c0438672f1b42213aa481fa21d7ff41c4e "$asm" 2f2cc8bee5d93c5539b736f64926fa1c6a22ed7e5f1e79dfbe245806c687b1d6 "$validator" \
    c49ac0508107476bcce1b80c43e4b42b8ade234116033f051967289ba8ba7859 "$golden/program.json" b7f6bbb9b2cb6b65c45a64b2109956cbea5771d64e7ad205fa6aa2fa5c017396 "$golden/image.bin" \
    c6237ee5ba82c761c80e03cee5ae909b67cc1be5a2597f8c5760781b53c27223 program.json | sha256sum -c -
python3 --version
python3 -B "$asm" "$golden/program.json" --capacity 256 --output-prefix control
cmp "$golden/image.bin" control.bin
python3 -B "$asm" program.json --capacity 256 --output-prefix image
python3 -B "$validator" validate image.bin --capacity 256
printf '%s  %s\n' bb1fc9d49806d8a8cc68fd5fbf165808902817fcf95f681f05b3221e20c4194e image.bin | sha256sum -c -
python3 -B -c 'from pathlib import Path; from binascii import crc_hqx; print("CRC16 old/new =", *(f"{crc_hqx(Path(n).read_bytes(), 0xffff):04x}" for n in ("control.bin", "image.bin")))'
