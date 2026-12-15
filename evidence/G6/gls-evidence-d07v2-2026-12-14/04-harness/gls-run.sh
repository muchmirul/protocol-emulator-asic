#!/usr/bin/env bash
# G6.05 D07-v2 gate-level simulation runner (attempt1, 2026-12-14).
# Functional zero-delay GLS: iverilog v12 has no SDF annotation support.
# Everything is re-runnable read-only against the frozen inputs.
set -euo pipefail
ATT=/home/dev/protocol-emulator-asic-qwen/runs/gls-d07v2-20261214/attempt1
NL=/home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-20261213/c128/runs/phys-d07v2-01/final/nl/tt_um_g3_c128_256.nl.v
PV=$ATT/harness

# 0) input verification (netlist + 3 SDF corners vs run-artifacts.json pins)
sha256sum "$NL"
for c in nom_fast_1p32V_m40C nom_typ_1p20V_25C nom_slow_1p08V_125C; do
  sha256sum /home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-20261213/c128/runs/phys-d07v2-01/final/sdf/$c/tt_um_g3_c128_256__$c.sdf
done

# 1) cell-model functional variant check (delayed_* direct connect; see report)
diff -u $PV/sg13cmos5l_stdcell.v $PV/sg13cmos5l_stdcell_func.v > $ATT/stdcell_func.diff || true

# 2) FF cell unit test (validates the functional model under iverilog)
cd $ATT/out
iverilog -o cell.vvp $PV/tb_cell.sv $PV/sg13cmos5l_stdcell_func.v $PV/sg13cmos5l_udp.v 2>/dev/null
vvp cell.vvp

# 3) reset/idle timing probe (gate level)
iverilog -o probe.vvp $PV/tb_probe.sv "$NL" $PV/sg13cmos5l_stdcell_func.v $PV/sg13cmos5l_udp.v 2>/dev/null
time vvp probe.vvp | tee probe-run.log

# 4) RTL control run of the same 6-case acceptance tb (validates tb+expectations)
cd $ATT/rtl_control
iverilog -g2012 -o rtl_accept.vvp tb.sv g2_ac_pins.sv g2_ac_scalar_decode.sv g2_ac_serial_payload.sv g2_c128.sv g2_record_fetch.sv g303_nibble_host.sv tt_um_g3_c128_256.v
time vvp rtl_accept.vvp > rtl_accept-run.log 2>&1 || true

# 5) gate-level acceptance run (6 cases + pin X-escape monitor; auto-FAIL contract)
cd $ATT/out
iverilog -o gls_accept.vvp $PV/tb_gls.sv $PV/xmon_gls.sv "$NL" $PV/sg13cmos5l_stdcell_func.v $PV/sg13cmos5l_udp.v 2>/dev/null
time vvp gls_accept.vvp > gls_accept-run.log 2>&1 || true
