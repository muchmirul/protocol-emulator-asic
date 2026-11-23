# Can STATUS report RUN after normal completion?

**Yes.** On frozen B17, a STATUS dispatched on the core completion edge would return `RUN / reason 00 / 5048 ticks`; dispatched one edge later it would return `RUN / reason 01 / 5049 ticks`. The required terminal snapshot for these examples is `DONE / reason 01 / 5049 ticks`. A valid CRC and a stable reply do not make either early snapshot correct. These two replies are derived from frozen source and saved edge records, not observed collision tests.

### Where the two views diverge

Define **C** as the rising edge on which the core ends normally. [Interfaces §5](../../../../docs/interfaces.md) and [reset/recovery §3](../../../../docs/reset-recovery.md) put normal completion before STATUS on the same edge. The snapshot is taken at dispatch, not at request start or when the host reads the last nibble. A RUN snapshot taken *before* C is allowed to remain RUN throughout a later drain.

The [archived capture](../arm-reload-backpressure/capture/edges.csv) records pre-edge values and a second sample 1 ns later. It contains two normal completions: C=6283 and C=11791. In both, just before C the core was running at tick 5048 with reason `00`. After C it was done, not running, at 5049 with reason `01`, but the **host state was still RUN**. With no dispatch the host state became DONE after C+1. TX consumed and RX count were both 16 throughout. The actual STATUS dispatches were at C+10 (6293 and 11801), not during the transition. Both observed replies were CRC-valid DONE/01 at tick 5049.

The [core](../../glasgow-c3-planning/spi-loopback/sim/rtl/g2_c128.sv) registers the terminal reason, done, running and tick count on the rising edge (367–394). The [host](../../g501-adversarial-seeded-2026-11-19/rtl/g303_nibble_host.sv) packs its **own** registered state together with the **core's** current reason, counts and ticks (259–272). At dispatch it stores that pre-edge body and its CRC (386–388, 499–516). The host's monitor only advances RUN to DONE on an edge with no dispatch and with core `done && !running` already visible (640–647). Later updates do not rewrite this STATUS reply. This is a same-clock ordering issue, not asynchronous sampling or pad delay.

### Place the final STATUS request nibble on four different edges

For each row independently, replace the later STATUS with the **same** eight request nibbles (`01 00 3e 2e`, low nibble first per byte). The final nibble transfers on T. Archived H_READY was high and no request or reply transferred on these eight otherwise idle edges; an in-progress request keeps H_READY high. STATUS is legal in RUN, causes no core action, and has no effect on the normal completion. Assume continuous selection and clock, no reset or STOP, and no other command. This is not a request to insert idle time.

| T | Predicted frozen reply: state / reason / ticks | Assessment |
|---|---|---|
| C−1 | RUN / `00` / 5047 | Pre-completion control: no terminal state is due. |
| C | RUN / `00` / 5048 | Misses the terminal transition on its own dispatch edge. |
| C+1 | RUN / `01` / 5049 | Terminal reason and counts, stale RUN state. Dispatch also suppresses the monitor on this edge. |
| C+2 | DONE / `01` / 5049 | With no dispatch on C+1, DONE has reached the host. Matches the later archived reply byte for byte. |

[Machine-readable results](result.json) include the two sets of pre/post samples and all eight predicted CRC-protected frames in the B17 layout. The calculator changes only the state, reason and tick fields from each observed terminal reply; the image is still valid, the arm has been consumed, no sticky error or buffer metadata changed, and TX/RX counts are checked at all four dispatch positions. This is not evidence that the specified host ABI and frozen packing are the same. CRC checks are applied to the actual B17 wire format, not used as a timing oracle.

**Limit:** this finding concerns successful completion only. It neither proves nor repairs priority on faults, STOP, reset or deselection, and it does not change the host transaction lifetime. Do not impose a two-edge poll delay on the adapter: the original contract includes coincident STATUS. A future authorized correction would need to make both state and terminal fields agree at dispatch, including while the reply is stalled.

**Reproduce:** `python3 -B audit.py` from this directory produces `result.json`; `--require-terminal-order` emits the same JSON and exits 2 on the derived terminal-order failures. [Command exits](commands.json), [input hashes](inputs.json), [independent review](independent-review.md). No new DUT simulation, hardware run, RTL, contract, constant or gate change.
