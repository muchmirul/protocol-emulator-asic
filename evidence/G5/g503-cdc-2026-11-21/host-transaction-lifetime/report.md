# How long can a B17 host transaction last from the first accepted nibble?

**4,128,768 more clock edges for any command that would return OK; 4,259,840 if well-framed rejections are included.** At 20 MHz these are **206.4384 ms** and **212.992 ms**. Each deadline is for the final reply transfer **or link blocking**, whichever happens first. A host that never accepts a reply need not receive it. These bounds start earlier than the [3,670,016-edge bound for an already dispatched reply](../host-response-lifetime/report.md).

### Count what remains on each path

Assume the frozen B17 digital host, a continuous clock, selection and reset release complete, ordinary handshakes, and no intervening reset, deselection or physical STOP. Let **F** be the rising edge accepting the first, low opcode nibble of a fresh frame, **T** the edge accepting the high nibble of its last CRC byte, and **E** the last response transfer or link block. Time before F is unbounded. A framed STOP is an ordinary command for this accounting.

Let P be request payload bytes, L returned **result** bytes (B17 wire length, not counting STATUS), and K=65,536. There are `2(P+4)` request nibbles including the one at F, and `2(L+5)` reply nibbles. For a transaction which reaches dispatch, the maximum elapsed rising-edge intervals are:

```
T − F ≤ [2(P+4) − 1] × K
E − T ≤ 2(L+5) × K
```

[The frozen host](../../g501-adversarial-seeded-2026-11-19/rtl/g303_nibble_host.sv) sets `parsing` on F, then advances phase and byte only on request acceptance (lines 464–495). A sane length is at most 24, so the inclusive last byte `3+P` never wraps the 5-bit index (135–136). On T it switches from parsing to a fixed-length reply, with no idle edge (498–503). R_VALID is asserted after T for byte 0; its earliest transfer is T+1, not T. While the reply is active a new request cannot transfer (127–136). Each reply acceptance advances one nibble; the last one clears the reply (537–550). At every stage, acceptance wins on the Kth edge; otherwise lack of progress blocks the link on that edge (449–461). An action that temporarily prevents R_VALID does not pause the timer. Thus a partial request that stops making progress blocks within the same budget: replace its next missing transfer by the block, not by an extra timeout after all possible transfers. The latest block before dispatch is `F+55K = F+3,604,480`: for P=24, accept through nibble 55 at boundary spacing, then omit nibble 56. If LEN exceeds 24, the **fourth** accepted nibble blocks immediately without dispatch or reply; `E−F ≤ 3K = 196,608` even if the sender stops earlier.

| Command or outcome | P | L | Request nibbles **after F** | Reply nibbles | Maximum K-sized intervals |
|---|---:|---:|---:|---:|---:|
| DISCOVER OK | 0 | 23 | 7 | 56 | **63** |
| STATUS OK | 0 | 16 | 7 | 42 | 49 |
| READ_RX(16) OK | 2 | 16 | 11 | 42 | 53 |
| Maximum WRITE or ARM OK | 18 | 0 | 43 | 10 | 53 |
| BEGIN OK | 13 | 0 | 33 | 10 | 43 |
| START OK; RECOVER/COMMIT/framed STOP OK | 2; 0 | 0 | 11; 7 | 10 | 21; 17 |
| Sane outer LEN, rejected command | 0…24 | 0 | 7…55 | 10 | **17…65** |

The [interface specification](../../../../docs/interfaces.md) describes 24 DISCOVER **payload** bytes: one status byte plus 23 result bytes. Frozen B17 transmits all 24, but encodes wire LEN as `0x17` (result only), not the specified `0x18` (status included). The [archived capability decode](../discover-clock-field/report.md) also checks the nominal clock field. Neither finding changes this count of actual handshakes. Only successful DISCOVER, STATUS and READ_RX set nonzero `d_len` (228, 241–262, 361–373). All other commands and rejected paths use L=0. **A 24-byte request cannot return the longest reply.** Adding the independent maxima would give 111 intervals, not a tight bound. At the minimum allowed clock of 19,998,000 Hz, the two correct bounds are less than 206.460 ms and 213.014 ms respectively. This is conditional clock arithmetic, not measured external latency.

### Why the maxima can be reached

From a clean idle link, send DISCOVER with zero payload and a valid CRC. Accept each remaining request nibble on the Kth edge since the previous transfer. Then accept each of the 56 reply nibbles on its Kth edge. This gives `T=F+7K` and `E=F+63K`. For the second bound, send DISCOVER with outer LEN=24 and 24 zero bytes, with the correct frame CRC. It passes the outer length check but is rejected at dispatch with BAD_LENGTH (`02`), not an overlength link block. The ten-nibble reply gives `T=F+55K`, `E=F+65K`. Neither dispatch has an internal action, so both replies are ready in time. Replacing the last acceptance by a stall gives a block on the same final edge. These are **constructed digital schedules**, not stimuli run against the DUT. The checker includes CRCs and bytes for both requests. No pad timing or host-interface qualification follows.

### Evidence and limits

[The archived 27-frame transcript](../arm-reload-backpressure/capture/transcript.json) supplies measured endpoints, not a maximum-stall run. DISCOVER frame 0 transferred from F=13 to E=76, **63 edges elapsed**, including dispatch at 20. The stalled maximum reload (frame 23) took **329 edges**, F=6390, T=6433, E=6719: 53 transfer intervals, one of length 277. All 27 request/reply pairs have valid CRCs. The [earlier timeout log](../timeout-bounds-2026-11-21/timeout-replay.log) separately records acceptance and blocking at a single +65,536 boundary. Neither archive exercised 63 or 65 consecutive maximum gaps.

Reproduce from this directory: `python3 -B check.py | cmp - result.json`, then `sha256sum -c manifest.sha256`. [Inputs and hashes](inputs.json) bind the parser to the B17 freeze; [results](result.json) list all command lengths and the archived endpoints. The analysis concerns a single started transaction, not successful service from idle, recovery, the next command, a peer RUN deadline, or operation without a clock. The [missing timeout diagnostic](../host-timeout-diagnostic/report.md) and [host setup failure](../host-input-budget/report.md) remain open. No RTL, contract, clock or constant changed. [Independent review](independent-review.md) confirmed the bounds and the schedules that attain them. No new simulation or physical run.
