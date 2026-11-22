# Which event wins at the run watchdog boundary?

**On D07-v1 the watchdog took priority over receive overflow on the deadline edge, and physical STOP took priority over both.** Five directed tests passed on the seven candidate sources at `27a4448`. The test caught removal of the watchdog even when overflow still stopped the chip: in that case the *reported reason* was wrong.

| Case | Baseline at the sampled RUN edge | Scratch copy with watchdog disabled |
|---|---|---|
| [0](case0.log) — no overflow | Still running at tick 1,999,999; FAULT `10` and OE `00` at 2,000,000 | [Killed](disabled-case0.log): still running, OE `0b`, reason `00` |
| [1](case1.log) — real RX overflow, no counter deposit | FAULT `17` at tick 624 | [Same](disabled-case1.log) |
| [2](case2.log) — RX overflow at 2,000,000 | FAULT `10`, not `17` | [Killed](disabled-case2.log): FAULT `17` instead |
| [3](case3.log) — physical STOP plus both faults | STOPPED `03`, no FAULT; sampled terminal edge counted | [Same](disabled-case3.log) |
| [4](case4.log) — RX overflow at 1,999,999 | FAULT `17`: watchdog did not fire early | [Same](disabled-case4.log) |

The bench loads the retained SPI0 image, arms 16 TX bytes and capacity for one RX byte, and starts via the framed user interface. For cases 1–4 it waits for a real second RX_PUSH, verifies that the original isolated overflow reason is `17` and one completed byte already exists. For cases 2–4 it then changes only `core.run_ticks` between clock edges; overflow is checked again before sampling. In case 0 the deposit is just after START and the next two counter increments are native. The checker reads CRC-valid STATUS after settling; in the populated-prefix tests it also checks the retained byte via READ_RX. The settled terminal reasons, tick counts and released OEs match `docs/reset-recovery.md` §§3–5 for the events tested. Four FAULT snapshots still advertised image-valid; this is the [known invalidation defect](../image-buffer-boundaries/report.md), not a passing FAULT lifecycle.

**Coverage limits:** the artificial counter precondition is not an elapsed two-million-cycle run. It does not establish unassisted reachability of the injected state, counter continuity over the full interval, all simultaneous events, asynchronous pad timing, or silicon behavior. Current priority evidence concerns physical STOP, not a CRC-valid framed STOP on that edge. Full candidate watchdog and remaining error-priority evidence are not closed by this test. No changes to the product watchdog, RTL, baseline or gates. [Independent static review](static-review.md) · [Bench](watchdog_tb.sv) · [mutation](disable-watchdog.patch) · [hashes, commands and exits](run-artifacts.json).
