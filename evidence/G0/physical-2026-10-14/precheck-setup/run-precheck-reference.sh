#!/bin/bash
set -euo pipefail
if [ "$#" != 1 ]; then printf 'Usage: bash %s /absolute/path/tt_um_protocol_emulator.gds
' "$0" >&2; exit 2; fi
GDS=$(realpath "$1")
test -f "$GDS"
test -s /home/dev/protocol-emulator-asic/evidence/G0/physical-2026-10-14/precheck-setup/klayout-pinned-path.txt
test -s /home/dev/protocol-emulator-asic/evidence/G0/physical-2026-10-14/precheck-setup/magic-pinned-path.txt
export PDK=ihp-sg13cmos5l
export PDK_ROOT=/home/dev/opt/asic-tools/pdk
export PATH=/home/dev/protocol-emulator-asic/evidence/G0/physical-2026-10-14/precheck-setup/bin:"$PATH"
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR=/home/dev/protocol-emulator-asic/evidence/G0/physical-2026-10-14/precheck-setup/tmp
cd /home/dev/protocol-emulator-asic/evidence/G0/physical-2026-10-14/precheck-setup/reference-work/precheck
exec /home/dev/opt/asic-tools/precheck-protocol-emulator-asic-venv/bin/python precheck.py --gds "$GDS" --tech "$PDK"
