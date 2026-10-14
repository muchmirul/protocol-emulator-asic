## How it works

js-challenge is the Jane Street protocol-emulator ASIC project. At this scaffold
revision, the hardware is still the official Tiny Tapeout combinational adder
fixture, not a protocol emulator. `uo_out = (ui_in + uio_in) mod 256`.
Bidirectional output data and enables are zero, so the bidirectional pins are
inputs. The fixture ignores clock, reset and enable; it cannot demonstrate
reset recovery, program loading or new protocols on unchanged silicon.

## How to test

Run `scripts/run-tool.sh make -C test` from the repository root. The current
fixture test checks 20 + 30 = 50. For CMOS5L configuration generation use
`scripts/run-tool.sh ./tt/tt_tool.py --ihp --create-user-config`.
Physical reports only apply to their recorded source/module revision.

## External hardware

No external board or silicon measurement is part of this fixture result.
Input/output electrical behavior is not validated by RTL simulation.
