# Frozen B17: external reset does not reach the flip-flop reset pins

**In the mapped B17 macro, all 5,611 active-low flip-flop reset pins are tied high.** Neither external reset (`rst_n`) nor deselection (`ena`) reaches a protocol output enable without crossing a flip-flop. The cell timing files therefore cannot establish that either control releases a driven protocol pin when the clock is stopped, as required by `docs/reset-recovery.md` “Reset and selection sequence” (lines 46–50).

## What the saved netlist shows

- All 5,611 `sg13cmos5l_dfrbpq_1.RESET_B` pins have separate nets. Each net connects exactly one `sg13cmos5l_tiehi.L_HI` output and one flop reset pin. None connects to `rst_n` or `ena`. Example: `_57776__5024.L_HI → net5023 → _57776_.RESET_B`; this flop stores `dut.core.begin_load`.
- Starting from either control and tracing connected combinational gates up to, but not through, a flop reaches **2,810 data inputs**, zero `CLK` inputs and zero `RESET_B` inputs. Either control can affect host outputs `uo_out[7:0]` combinationally, but not `uio_oe[7:0]` or `uio_out[7:0]`. A structural path is not proof that every input change propagates or every destination clears.
- There is a functional reset: either control low can force `_62899_.D` low through `_32109_` and `_42748_`. The stored `dut.rst_cnt[0]` changes on a clock edge. Clearing a data input is not asynchronously clearing the corresponding stored bit. A quiet host handshake therefore does not imply that a protocol driver has turned off.

## Why the timing checks are not evidence of asynchronous release

Each of the three corner SDFs has 5,611 recovery and 5,611 removal entries for a rising local `RESET_B` relative to rising `CLK`. Their interconnects match the same 5,611 tie-high/flop pairs at every corner. These checks describe a local reset release **if it happens**. During normal powered operation the ties are constant. The separate macro Liberty arcs on `rst_n` and `ena` specify synchronous setup and hold. For example, the slow corner gives **15.08797 ns** rising setup on `rst_n` and **14.52315 ns** on `ena`. These are neither an asynchronous release-time measurement nor the host nibble's 10 ns setup allowance.

## Decision and evidence boundary

Keep REQ-019 open on B17. This static finding explains the [integrated edge test](../report.md) and [stopped-clock RTL observation](../stopped-clock-2026-11-21/report.md); it is not a new physical observation. The mapped macro provides no clock-independent path from these controls to the protocol output enables. Installed selector isolation, pad drive, reset during power transitions and the board restart sequence still require target-specific evidence. No credit transfers from the D07 candidate. No RTL, timing constraint, constants or platform settings changed; no new EDA, simulation or hardware run.

## Reproduce

From this directory run `python3 -B audit.py | cmp - result.json` with the saved physical archive available. `audit.py` reads the netlist, SDFs and Liberty files from the archived post-route state; it checks the state and Liberty identities against [the earlier receipt](../host-output-budget/inputs.json). The [freeze provenance](../host-output-budget/provenance.json) binds the flow RTL to `baseline-hw-v0.1` (`57c21a7`). `result.json` identifies the netlist and all three SDF and Liberty hashes. The [independent review](independent-review.md) gives source lines and a synchronous-clear example. The archive reader's first failure on outputless clock-load cells is preserved in `extractor-first-failure.txt`; the corrected extraction exited 0. Neither extractor exit is a DUT verdict.
