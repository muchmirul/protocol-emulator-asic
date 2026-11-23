# First-byte-ready B17 UART P0 image: two start waits, one shifter

**Offline result:** `image.bin` assembled and passed the raw-row validator: 16 rows, 256 bytes, entry row 0, ARM TX0/RX16. SHA-256 `e6c9004bc8e2e46df659433df4e24b91c8cc32ef91702ce15497e2138ba5f111`, CRC-16/CCITT-FALSE `1f6d` (BEGIN bytes `6d 1f`). See [source](program.json), [all 16 row words and offsets](image.lst), [tool identities and binary delta](build.json). The timing below is calculated from RTL and the previous traces. No simulation, sweep, board operation, or modification to a stored control was performed to produce this image.

## Change from the bit-order-corrected control

The control `9e2181390f3ecd264d3fd2b88d89fc379cd0a133ec973b0e35c37084b222d9ee` ran LIMIT → LSET → LIT_LOAD before it looked at P0. At the recorded immediate start it saw only 99 of the required 156 lows and took a data edge as a start. This separate image performs LIMIT → **first WAIT** → LSET → LIT_LOAD instead. It uses two fetch intervals during the remainder of the first start cell, not before the first low observation. No peer guard is needed.

| Row | Before | Now |
|---:|---|---|
| 0 | Absolute first limit via unstamped `LIMITEVT(201960)`, next 1 | Same limit, next 10 |
| 2 | `LIT_LOAD(0,collect=1)`, next 3 | Same load, next 4 |
| 10 | Unreachable NOP | First `WAIT` for P0 low, `stable_ticks=117`, next 1 |

All other row words are identical. Row 1 initializes L1=16 once. Both paths join row 4; row 3 remains the steady `WAIT` for P0 low with `stable_ticks=155`. Rows 4–9 shift, wait for stop, push, set the absolute later limit, rearm the shifter, and decrement L1. LOOP takes row 3 while old L1>1; otherwise it takes row 15 END/01. Thus the first byte is included in the 16, not extra. No row can consume TX. No GPIO, pin/route command or drive event was added. `drive_at=255` disables serial drive in both phases; entry, exit and route commands are zero. Use the unchanged control's zero drive mask/OE/value/OD and P0 stimulus. This is not a change from P0 to the documented P1 alias.

## Calculated timing at exactly 174 clocks/cell

Assume 8N1, idle high before START-OK, clean transitions away from sampling edges, zero jitter, a continuous clock, and 16 valid adjacent frames. `S` is final START-OK transfer; `R=S+1` is the internal RUN-entry edge. `F` is a frame's falling start and `H` is the first edge on which the selected WAIT observes it low. Time units are clocks. This is not a sweep or evidence of a physical input delay.

The first scalar executes at R+19 and each scalar successor needs 19 clocks to fetch and execute. The first WAIT can therefore see P0 at **R+38**, rather than R+76. First low sets `wait_seen`, zeroes `wait_count`; with continuous low the WAIT retires at H+117 (118 observations). Rows 1, 2 and 4 then execute at H+136, +155 and +174. The steady WAIT instead retires at H+155 (156 observations); row 4 activates 19 clocks later, also **H+174**. Every byte now uses the same schedule relative to its first *observed* low, though the startup observation can be late relative to F.

Row 4 executes four pairs of 174-clock phases. With `sample_at=87`, sample of wire data bit k is **H+261+174k** (k=0…7). `input_src=2` is P0; `dir=1` implements `shift_data ← {sample,shift_data[7:1]}`. Each byte's eighth shift leaves the first sample in bit 0 and the last sample in bit 7. Row 4 retires at H+1566. The first high observation of row 5 is H+1585, and a valid stop retires that WAIT at H+1587 (`stable_ticks=2`, three highs). Push at H+1606 stages the data; the write commits at H+1607, the limit is set at H+1625, the literal reloaded at H+1644 and LOOP executes at H+1663. The next low WAIT is observing (or END executes on byte 16) at **H+1682**.

| Wire fall F | H−F | Start WAIT retires* | b0, b7 sampled* | Stop observations* | Next WAIT ready* |
|---|---:|---:|---|---|---:|
| S+0.5 = R−0.5 | 38.5 | 155.5 | 299.5, 1517.5 | 1623.5…1625.5 | 1720.5 |
| R+0.5 | 37.5 | 154.5 | 298.5, 1516.5 | 1622.5…1624.5 | 1719.5 |
| R+1000.5 or R+199976.5 | 0.5 | 117.5 | 261.5, 1479.5 | 1585.5…1587.5 | 1682.5 |
| Adjacent later frame, same half-edge phase | 0.5 | 155.5 | 261.5, 1479.5 | 1585.5…1587.5 | 1682.5 |

\* Clocks from **wire fall F**, not from the RUN entry or the observed low. For a non-coincident fall after S, startup's blind interval gives a conservative digital bound 0≤H−F≤39. Once the WAIT is already active the corresponding bound is ≤1. These bounds are source arithmetic, not measured phase coverage.

- **b0 high or low:** even for the earliest start, H+117 is no later than F+156, before b0 starts at F+174. If b0=1, that rise cannot invalidate this start; if b0=0, retirement does not depend on any rise. Every bk sample lies 87 to 126 clocks into its own 174-clock cell, at least 48 clocks before the next ideal boundary under this model.
- **b7 high or low:** b7 ends and stop begins at F+1566. Row 5 first checks at F+1585…1624; all three observations lie inside the high stop, before F+1740. A high b7 cannot cause row 5 to mistake b7 for stop. A low b7 does not delay the stop check past the adjacent start. Even with startup's full 39-clock bound, row 3 becomes ready by F+1721, at least 19 clocks before the next legal adjacent fall. Each subsequent frame takes its own low observation; the initial 38-clock lag does not propagate down the message.
- **Predicted terminal edges** for 16 adjacent valid frames: for F at R−0.5, R+0.5, R+1000.5 or R+199976.5, END at R+27782, +27783, +28783 or +227759, respectively. These match the schedule `H_last+1682`, not an observed result of this build. END is during the last stop, after the three high observations, not an observation that the whole stop lasted 174 clocks.

## Absolute limits, limitations and sources

E is zeroed at RUN and no scalar or phase stamps it. Thus row 0's E+201960 and row 7's E+239950 are absolute from R; repeating row 7 does not extend the later deadline. Expiry vetoes a same-edge action. With idle high always, predict FAULT/11 at R+201960 (S+201961). With one properly received frame then idle, predict FAULT/11 at R+239950 (S+239951). For the late half-edge example H=R+199977; row 7 first executes at R+201602, **358 clocks before** the first limit expires. Even a 10 ms late fall at 20,002,000 Hz corresponds to only 200020 clocks from S; when the WAIT is armed, H−F≤1. There is no assumed long idle after the START response.

This does **not** meet a proof of the workload's ≤T/16 start-phase uncertainty: the startup observation delay can approach 39 clocks, versus 174/16≈10.9. Shortening the initial WAIT also relaxes its low qualification relative to steady-state; it is not a general false-start filter. A bad stop may be accepted after a subsequent rise: WAIT-high is not a framing-fault decision at a single prescribed sample. Baud mismatch, jitter, metastability, front-end/pad effects, malformed frames, arbitrary payload/count settings and P1 are outside these calculations. Independent observations of START/WAIT/shift/stop/write/readback and availability windows would be needed for stronger claims.

Source anchors: compare `evidence/G5/g503-cdc-2026-11-21/uart-first-start-readiness/{report,source-review}.md` and `uart-rx-bit-order-image/image/program.json`. Frozen RTL hashes are in `build.json`: `g2_c128.sv` lines 99–103 (fetch/eligible), 249–258 and 393–408 (absolute limits/WAIT), 278–319, 414–428 (PHASE/retire), 345–360 (fault priority); `g2_record_fetch.sv` lines 145–174 (fetch pipeline); `g2_ac_scalar_decode.sv` lines 56–58,125–129 (branch/P0); `g2_ac_serial_payload.sv` lines 74–86,145–175 (push legality, commit, bit order). `docs/workloads.md` §§4.1–4.3 defines the wider workload; this offline artifact does not close it.
