# G5.04 — Native branch and READ_RX fault injections

**G504-20261121-native-branch-data · 2026-11-21T03:55:24Z · OPEN.** Two one-line RTL faults exercised in three test cases, with clean, mutant and restored runs (nine simulations). Frozen baseline `baseline-hw-v0.1` (`57c21a7`) unchanged. The [independent review](independent-coverage-review.md) preceded the new tests; its branch and data gaps are narrowed by the results below. No owner approval, held-out choice, or package qualification is inferred.

## Results

| Case and deliberate change in scratch RTL | Clean and restored | Mutant — named failure and corroboration |
|---|---|---|
| I²C ACK, invert the conditional successor in `g2_ac_scalar_decode.sv` | Peer ACK 0, one captured `05`, row 8 retires to byte PC `90` (row 9), digital STOP observed, DONE reason `01` at tick 676. | Same peer ACK and capture; PC `e0` (row 14), no digital STOP, reason `02` at tick 596. Checker reports wrong reason/timing and a differing post-STOP pin state. |
| I²C NACK, same successor mutation | Peer NACK 1, one captured `05`, row 8 retires to PC `e0`, no digital STOP, DONE reason `02` at tick 596. | Same peer NACK and capture; PC `90`, one digital STOP, reason `01` at tick 676. Checker reports wrong reason and timing. |
| UART READ_RX, XOR bit 0 in the host's response capture from `core_rxdata` | Exact 16-byte reply matches peer input, terminal reason `01` and tick 28,084. | Exactly 16 returned payload bytes differ by bit 0, with identical observed UART pin event sequence and terminal. Only legacy error is the named READRX mismatch. CRC remains **valid** after mutation but its value changes: wire bytes `ef ad` → `b8 b8` (little-endian). The data mismatch is not a CRC failure. |

Branch evidence uses the actual committed core PC sampled after the edge and separate digital peer observations, not an edited terminal message. The two peer polarities use identical load frames then independent reset/simulation, so missing STOP cannot bias the next polarity. Absence of STOP on the *clean* NACK path remains a known fixture gap from G5.03; this comparison demonstrates path sensitivity, not a workload-legal NACK exit.

The data case checks all 16 decoded response bytes, status and exact length, independently of the legacy checker’s truncated mismatch preview. The bench captured transferred response bytes from the two handshakes per byte; Python `binascii.crc_hqx` independently accepted every response in all nine runs (213 frames). The raw UART pad value/OE event log matched across data variants (82 events). This demonstrates a readout-path fault with unchanged simulated UART pin timing, not arbitrary RX-core, buffer, or pad correctness.

## Source identity and reproduction

[Runner](run_native_faults.py), [native results and source receipts](results/observations.json), [branch diff](results/branch-i2cack.patch), [data diff](results/data.patch), and [run log](results/run-summary.log). All seven sources from the freeze manifest hash-verified before and after; each scratch mutant differed by exactly one file. The bench instantiates the six-file B17 host/core stack, **not** the TT wrapper, and uses the inherited one-edge digital pad stand-in. Hash-matched copied sources were compiled in fresh restore directories; restored source and bench identities, observations and checker outputs equal the clean results. No `must_detect` annotation was used; simulator, framing and CRC errors are not counted as successful detections.

1. From the repo root, use `python3 -B evidence/G5/g504-sensitivity-2026-11-21/native-faults-2026-11-21/run_native_faults.py /tmp/<new-empty-directory>` with Icarus 12.0 and Python 3.12, original source paths present. Each compile and simulation starts sequentially with a 12-second wall cap and a 512 MiB address-space cap. The verified final run took 7.77 s total and 19,004 KiB peak RSS. No VCD generated or heavy solver or physical run launched.
2. [Attempt history](results/harness-attempts.log): the first clean harness attempt failed on response framing when handshake drive/release overlapped the active sampling region. Drive now starts at falling edge and is held until after the rising edge update. On the second attempt, the inverted ACK path omitted STOP and suppressed the next peer’s START; separating resets gave both polarities a valid observation. Those failed attempts were not counted. Earlier frozen sources, benches and logs were not edited.

## Remaining acceptance work

| Requirement / check | Current disposition |
|---|---|
| REQ-021 / V21-TRACE actual protocol branch and isolated data faults | New native evidence for ACK/NACK branch and host readout data only. Do not infer coverage of other branch classes or physical I/O. |
| Timing fault discrimination | Retained F1 peers shift timing and corrupt later data; the host 65,536-edge check is a real boundary observation, not a timing-mutant kill. An interior/near-boundary native timing fault with a distinct pin/row failure still needs evidence. |
| REQ-021 / V13-LOAD actual validity gating | F2 demonstrates incomplete-COMMIT trap control only. The mutant and clean both had valid clear. Need an observable invalid/stale-image or wrongly asserted-valid control, plus rejected attempt with no RUN/OE and clean recovery. |
| V15-FAULT and D05 named scenarios | Map wrong SPI edge, illegal open-drain high, bounds and watchdog failure to identifiable independent evidence or explicitly record gaps. A watchdog reachability check is not a disabled-watchdog mutation check. D07 reset/deselect/STOP timing remains separate. |
| Exclusions | Peer does not drive controller CS; CS timing is observable and untested extremes remain limited/deferred. Arbitrary PHASE durations and analog pad behavior are not credited by baseline digital scenarios. See independent coverage review. |

**G5.04 stays open.** No G5.05 held-out protocol selected. No changes to RTL, clocks, timers, protocol constants or frozen test programs.
