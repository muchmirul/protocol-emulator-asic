# Reset connectivity in physical run `phys-01`

**None of the 5,611 flop `RESET_B` pins is driven by `rst_n` or `ena`. All 5,611 are held inactive by 5,611 separate `sg13cmos5l_tiehi.L_HI` outputs.** No missing, shared, multiply driven, or otherwise driven reset net was found. This is a connectivity result for this mapped macro, not an assurance that an installed system enters a safe state on reset.

## Evidence

Root: `/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/runs/phys-01`. Netlist: `52-openroad-fillinsertion/tt_um_g3_c128_256.nl.v` (SHA-256 `7b0a1e8134a6d5d5ea3140a61bb31f7535aaaf725cd32afe68a0c27b0cbd9439`). Parsed all 106,425 single-cell instances, including fillers. All mapped flops are `sg13cmos5l_dfrbpq_1`. The set of nets on their `RESET_B` pins equals the set on `tiehi.L_HI`; both sets have size 5,611. Each such net has exactly those two pin connections and the netlist has no `assign` alias. Netlist lines **202622–202626**: `_57776_.RESET_B` and `_57776__5024.L_HI` both use `net5023`; the flop's Q is `dut.core.begin_load`.

For each of fast, typical, and slow in `55-openroad-stapostpnr/nom_*`, the `*.sdf` contains exactly the same set of 5,611 `INTERCONNECT tie_instance.L_HI flop_instance.RESET_B` pairs as the netlist. Each SDF contains exactly 5,611 `RECOVERY` and 5,611 `REMOVAL` entries, one pair per matched flop, **all** `(posedge RESET_B) (posedge CLK)`. There are no such checks on the external ports. Across three files this is 16,833 of each check on the same 5,611 physical flops, not 16,833 flops. In the typical SDF check lines **38822**, **475852**, and **475860–475861** for the `_57776_` pair. Its typical recovery is `0.109:0.109:0.109` ns; removal is `-0.090:-0.090:-0.090` ns. These cell-model constraints describe release **if** the local reset toggles. The tie has no logic transition in normal powered operation. They are not measured violations, an external reset-release aperture, or a board pulse-width requirement.

The top-level `*.lib` input pins instead specify `setup_rising` and `hold_rising` relative to `clk`, two timing groups per pin per corner, with rise/fall constraints (transition of *input*). E.g., typical `*.lib` lines **96–143**. Values (ns):

| Corner | Pin | Setup (rise / fall) | Hold (rise / fall) |
|---|---|---|---|
| nom_fast_1p32V_m40C | rst_n | 6.13101 / 6.00345 | -1.21751 / -1.15675 |
| nom_fast_1p32V_m40C | ena | 5.88522 / 5.75076 | -1.18194 / -1.06432 |
| nom_slow_1p08V_125C | rst_n | 15.08797 / 14.75050 | -3.07569 / -2.92321 |
| nom_slow_1p08V_125C | ena | 14.52315 / 14.15068 | -3.01992 / -2.79458 |
| nom_typ_1p20V_25C | rst_n | 9.35337 / 9.11747 | -1.84049 / -1.80439 |
| nom_typ_1p20V_25C | ena | 8.99593 / 8.74280 | -1.84281 / -1.65594 |

These are macro boundary constraints for sampling with a rising clock, not asynchronous flop reset checks. Negative hold is the signed model constraint, not proof that an unclocked or asynchronous control transition is safe.

## Functional path and stopped clock

A concrete synchronous clear exists. `rst_n → hold9675 → input2 → hold9676` and `ena → hold9743 → input1 → hold9744` meet at `_32109_` (NAND2, line **106993**). Either input low drives its output high after propagation. Through `hold9745` and `fanout4002`, this forces NOR3 `_42748_` (line **147841**) low. `hold9926` connects this result to `_62899_.D` (line **228237**, Q = `dut.rst_cnt[0]`); `_62899_.RESET_B` separately uses tie-high `net5828`. The Q bit clears at a valid rising clock edge, not on the control transition alone. This witness does not assert that every flop clears to zero in one edge. Tracing only combinational cells and stopping at every flop, each external control can structurally reach the same 2,810 `D` endpoints, zero `CLK` and zero `RESET_B` endpoints. A structural path does not by itself show that an endpoint is unconditionally cleared.

With the clock stopped, D may change but stored Q does not clear through either external control. A reset pulse wholly between sampling edges need not be captured. On restarting the clock, synchronous reset needs valid sampling edges with controls meeting timing; the abstract timing files do not certify startup sequencing. Combinational outputs need not retain their previous values: each external control reaches `uo_out[7:0]` by combinational paths. Neither reaches `uio_oe[7:0]` or `uio_out[7:0]` without intervening flops. For example, `_34644_` drives `uio_oe[0]` from `dut.core.goe[0]` and two other signals, not from an asynchronous external reset. Nothing here proves prompt high impedance, de-energization, safe pad/board levels, reset behavior during a power ramp, or safety with a missing clock. Those claims need separate installed-system evidence.

Scope: static text inspection of the named netlist and post-PNR timing models only. No project files or constants changed. No new EDA run, simulation, or hardware measurement.
