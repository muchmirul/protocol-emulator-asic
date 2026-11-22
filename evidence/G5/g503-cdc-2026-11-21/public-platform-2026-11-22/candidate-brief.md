**Scope: independent proposal only; no owner decision or implementation.**

# B17: correct the user-module boundary, not an assumed shuttle mux

**Decision:** proceed with a D07 Option B design brief only. Keep `baseline-hw-v0.1` (`57c21a7`) frozen. In the stopped-clock report, host signals went idle but `uio_oe` stayed `01`; reselecting without reset exposed the old RUN before any clock edge. Those are two different failures.

**Correction sketch.** At the wrapper, disable every protocol OE on reset or deselection without a clock. Asynchronously revoke session permission on either event; do not grant it back on `ena` rising. Keep OEs, RUN and handshakes inactive and clear host/core control and validity on returning clocks. Require a reset sampled while selected before unlocking. Release via at least two synchronizer stages; for a compliant reset, expose EMPTY/ready just after external-release edge 3, with OE still zero. RAM need not be erased: old contents must be inaccessible. For physical STOP, use its setup/hold-qualified level at the host **and the commit sites on the same edge**, not the host’s one-cycle-late `core_stop` pulse. Preserve framed STOP’s CRC check, response and distinct priority.

**Acceptance criteria to agree before implementation** (not results):

1. Drive a pin in RUN, freeze `clk`, then separately assert selected reset and drop `ena`. Throughout each interruption, after digital propagation and with zero rising edges, all eight OEs and host ready/valid/RUN are zero. Observe OEs, not just quiet pin values or handshake bits.
2. Reselect without reset, first without clocks and then with clocks: no OE pulse, RUN, tick progression, pending transfer or host readiness. Positive control: hold selected reset for ≥200 ns **and** ≥4 rising edges; after release, edges 1–2 stay quiet, edge 3 exposes EMPTY/ready, not an old response/image. Only fresh discovery/load/commit/arm/start can drive again.
3. Pair clean and physical-STOP trials at otherwise live pin update, pending START final response, loader write and RX commit edges. Without STOP the intended effect occurs; on the first edge sampling STOP high none commits, OEs clear and STOPPED wins even against new fault or END. Check actual write strobes/counts, not only final state. Holding STOP must preserve the completed RX prefix and its partial indication.
4. Without wire STOP: a valid framed STOP at dispatch aborts execution but returns its normal aligned response; damaged CRC must not act as STOP. Contrast a physical STOP during an outstanding response: it cancels that response without needing link progress.

**Hazard and scope.** A common `!rst_n || !ena` release counter cannot tell reselection from a selected reset. A raw OE AND gate alone may briefly expose stale drive on re-enable. Review the mapped async assertion/synchronous release paths for glitches, pulse width and recovery/removal; do not add STOP synchronizer latency to a contract specifying first-edge veto. This targets digital B17 pins, not pad voltage, board isolation, or no-clock STOP. No constants or interfaces changed. A separate owner grant is needed to implement a candidate; changed hardware needs affected G4/G5 and mapped evidence, then a new G4.07 decision/tag before held-out selection. No release credit here.

Basis: `evidence/G5/g503-cdc-2026-11-21/{d07-reset-stop-2026-11-21/proposal.md,stopped-clock-2026-11-21/report.md,source-receipt.json}`; frozen `tt_um_g3_c128_256.v:18–32`, `g303_nibble_host.sv:75–80,419–445`, `g2_c128.sv:92–103,151–198,368–381`; `docs/reset-recovery.md:44–67`.
