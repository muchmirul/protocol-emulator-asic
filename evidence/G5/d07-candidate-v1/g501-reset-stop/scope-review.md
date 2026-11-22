# D07 `27a4448` — next offline digital tranche (recommendation, not a run)

Replay **five retained fixtures serially**, not the full 149-case G5.01 sweep. Names below are under `evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/`. Counts and ticks are expectations from retained **B17** verdicts and native logs, not new candidate results.

| Fixture | Frames / run-starts | Distinguishing outcome |
|---|---:|---|
| `h1-midload` | 30 / 1 | Reset after four WRITE frames. Released pins; post-reset STATUS (frame 7) EMPTY, no counts/validity; only fresh load runs, UART 29,113 ticks. |
| `h1-spi-midrun` | 45 / 2 | Selected reset 150 ticks into RUN, no completed byte. Clean interruption, fresh SPI rerun: 5,049 ticks, TX/RX 16/16 and exact capture/readback. |
| `h1-uart-midrun` | 44 / 2 | Same reset at +500; fresh UART TX completes, 29,113 ticks and 16 captured bytes. |
| `h1-i2c-midrun` | 45 / 2 | Same reset at +500; fresh I²C write completes, 27,971 ticks and TX/RX 16/16. |
| `h5-afterstop` | 26 / 1 | **Framed** STOP after UART terminal, not an active physical STOP. Frame 24 ARM→BADSTATE (04), frame 25 STATUS→STOPPED (7), flags 04; no second RUN. |

Use the unchanged `tb/check_g501.py:check(spec, outdir)` on each fresh `native.log`; require zero errors, exact budget IDs/order matching frames, all budgets/CRCs OK and successful simulator exit. Supplement, don't relax: H1 `kind=None` checks only done/fault, not full interrupt state. Require the three `RUNWAIT … running=1` before RESETMID, then `WAITEND … running=0 done=0 fault=0 ticks=0 tx=0 rx=0 reason=00` before the fresh start. Mid-load frame 7 isn't listed in `status_frames`: independently require `len=16`, result `01` then 15 zero bytes. All totals: 190 frames / 8 starts; three starts are intentionally interrupted.

`run_g501.py` defaults to frozen RTL, and `check` hashes `rtl/g303_nibble_host.sv` relative to the checker for its D05 run record. Use a fresh scratch tree with the six compiled sources from `candidates/d07-v1/src` in those slots; record exact hashes/compile argv. The generator instantiates the host, not the TT top. Regenerate **only TB output** into scratch from unchanged JSON with scratch VCD paths; retained `out/*/tb.sv` contains absolute **historical** dump paths. Use prior 512 MiB / 20 s per-invocation ceilings, retain commands/logs/verdicts, stop on first discrepancy. Do not credit the stock run record's default baseline label as candidate provenance.

**Sharper follow-up, if one new bench is preferred:** `evidence/G5/d07-candidate-v1/stop_tb.sv:pending_trial` collides *on* the final START response handshake (expects partial=0), not *after* it. In a separate paired trial first accept the final nibble; witness host ST_RUN/`core_start=1`, core still idle with OE=0. Clean next edge must enter driving RUN; physical STOP sampled on that next edge must suppress start and any OE, select STOPPED/03, partial=1 with zero RX bytes, and leave no delayed RUN/response after sampled-low release. This directly distinguishes `running || core_start || partial_rx` in candidate host line 443 from `running || partial_rx`.

H1 keeps `ena=1`, clocks through the reset and waits eight post-release cycles; H5 holds physical STOP low. These fixtures cannot establish stopped-clock isolation, first-edge STOP or ready on release edge 3. Static review only; no HDL tools run or constants changed. No release, gate, physical or held-out scope.
