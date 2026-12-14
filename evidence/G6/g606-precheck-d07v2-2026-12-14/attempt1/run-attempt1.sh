#!/bin/bash
# G6.06 official Tiny-Tapeout precheck — attempt 1 (2026-12-14)
# Invocation pattern: chipsim scripts/tinytapeout_precheck.py run_precheck()
# (native precheck.py from pinned support tree + klayout CLI routed into the
# pinned LibreLane image; yowasp-yosys from the pinned precheck venv).
set -uo pipefail
export PDK=ihp-sg13cmos5l
export PDK_ROOT=/home/dev/.cache/chipsim/manufacturing/0bb747d594079d6c104c8407a8fc3c4624d527e6e3b76267959cf11c688b991e/pdk
export PATH=/home/dev/protocol-emulator-asic-qwen/evidence/G6/g606-precheck-d07v2-2026-12-14/attempt1/out/bin:/home/dev/.cache/chipsim/manufacturing/0bb747d594079d6c104c8407a8fc3c4624d527e6e3b76267959cf11c688b991e/precheck-venv/bin:"$PATH"
export PYTHONDONTWRITEBYTECODE=1
cd /home/dev/protocol-emulator-asic-qwen/evidence/G6/g606-precheck-d07v2-2026-12-14/attempt1/tt/precheck
exec /home/dev/.cache/chipsim/manufacturing/0bb747d594079d6c104c8407a8fc3c4624d527e6e3b76267959cf11c688b991e/precheck-venv/bin/python precheck.py \
  --gds /home/dev/protocol-emulator-asic-qwen/evidence/G6/g606-precheck-d07v2-2026-12-14/attempt1/submission/tt_um_g3_c128_256.gds \
  --tech ihp-sg13cmos5l
