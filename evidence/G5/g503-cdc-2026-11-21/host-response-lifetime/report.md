# How long can one dispatched B17 reply remain pending?

**At most 3,670,016 rising clock edges from dispatch to either the last accepted reply nibble or link blocking.** This is a bound on the lifetime of one reply, not a promise that the host receives it. At 20 MHz it is 183.5008 ms. It assumes a continuous clock, normal selected operation after reset release, a request that actually dispatches, and no intervening reset, deselection or physical STOP. `R_READY` need not be asserted within any particular time. There is no bound from an idle link and no wall-time bound if the clock stops.

## Count the edges, not the attempts to send

The [host source](../../g501-adversarial-seeded-2026-11-19/rtl/g303_nibble_host.sv) is frozen B17 (`57c21a7`); its SHA-256 `5d9b29037c153e718d553506e7579ceac16d752f86402f229dcf5d8472181e10` matches the [freeze inventory](../../../G4/g407-freeze-20261118/freeze-manifest.json). All references below are to that host.

1. **Start at T**, the rising edge accepting the last request nibble. Dispatch requires request acceptance (lines 131–136), so `np_cnt` resets on T. Immediately after T the reply is active at byte 0, low nibble, with a fixed result length L (499–503). `H_READY` is false while the reply is active: an unrelated request cannot reset this timer (127–132).
2. A reply has L result bytes plus five bytes of framing, including CRC. `last_rbyte = 4 + L` is an inclusive byte index. A transfer advances one nibble; accepting the high nibble of that last byte clears `resp_active` (127–132, 537–550). This requires exactly **N = 2(L+5)** accepted nibbles. The last CRC byte may be held back until `action_done`; lack of `R_VALID` does not pause the timer.
3. While the reply is active, the next nibble is accepted within **65,536** edges, or the link blocks on the 65,536th. Acceptance on that edge takes priority; otherwise blocking clears `resp_active` (449–461). This applies even if the engine, rather than the host, holds up transfer. Each acceptance resets the counter; no acceptance can rewind reply position.
4. With k nibbles left, either the first interval ends in blocking, or after at most 65,536 edges there are k−1 left. Induction gives **T + k × 65,536** as the latest endpoint, with no extra edge for either final transfer or blocking. Internal service time is not added again. Whether a new command can start, whether a START takes effect, or how long a blocked link takes to recover is a separate question.

| Dispatched reply | L | N | Upper bound after T (edges) | At 20 MHz |
|---|---:|---:|---:|---:|
| Empty-result ACK or rejection | 0 | 10 | 655,360 | 32.768 ms |
| STATUS or successful READ_RX(16) | 16 | 42 | 2,752,512 | 137.6256 ms |
| DISCOVER (longest) | 23 | 56 | 3,670,016 | 183.5008 ms |

These lengths come from the default, DISCOVER, STATUS and bounded READ_RX decode (228, 245–248, 259–262, 361–373). Even the longest reply needs no more than 183.519152 ms **if** the clock is at least 19,998,000 Hz throughout. This is conditional arithmetic, not a measured oscillator, pad or external-controller guarantee.

**Evidence boundary.** The [saved timeout replay](../timeout-bounds-2026-11-21/timeout-replay.log) witnessed acceptance at +65,536 and blocking at +65,536 after the last acceptance. The [maximum reload capture](../arm-reload-backpressure/report.md) separately witnessed internal completion at T+276, ACK transfers at +277…286 and the next START at +287. Neither exercised 56 successive maximum stalls. The total above is derived from the frozen source; no new simulation, hardware run, formal proof run, protocol revision, timing constant or gate decision.
