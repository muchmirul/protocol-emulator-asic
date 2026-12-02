# UART TX16 Design F — strict static verdict (2026-12-02)

**Verdict: `FAIL_STRICT_STATIC` — first counterexample, byte 0 (0x00).**
This verdict qualifies the `PASS_STATIC` in [report.md](report.md): that pass
covers the RUN-window (window-anchored) calculation only. Under the independent
nominal receiver anchored at the actual first falling edge (detected-start,
nominal 115200 8N1 center samples — the model of
`evidence/G5/g503-cdc-2026-11-21/uart-tx-wire/audit.py`), byte 0 is
misdecoded and its stop sample lands in the next frame's start-low slot. Per
the delegated owner review of 2026-12-02, this image does **not** pass strict
preflight. **No HDL was invoked, no nominal vector was run, and no complement
was run.**

## Pinned image (retained unchanged)

- Commit `4adee8a`; image SHA-256
  `76a9ca7532c5f06166ffdf1d7ddc046b1e6c010008f7208e8096a100276d7686`; CRC16/CCITT-FALSE
  `0x6F6D`; 256 bytes. Retained unchanged per the delegated review.

## Schedule used (from [report.md](report.md), window-anchored)

start0 = 97 (prologue rows 0–4: 19+21+3×19); starts at 1740k for k ≥ 1;
data cells at 174+174k (data0 = 174); stop rise (bit7 = 0 bytes) = 1566;
OE release = 27921.

## Independent nominal receiver (detected-start anchor; static derivation)

T = 1/115200 s = 173.6111… 20 MHz ticks. All values below are exact fractions
of the pinned schedule, not measurements.

| Check (byte 0, start0 = 97) | Value | Result |
|---|---:|---|
| start0 → start1 interval (edge-to-edge) | 1643 ticks = 9.46368T | not 1740; the "15 intervals of 1740" in report.md is the window-grid count |
| bit0…bit6 samples | 357.4167 … 1399.0833 | shifted one cell late (cells 1–7); all zero for 0x00, so no data-bit counterexample |
| **bit7 sample** = 97 + 8.5T | **56617/36 = 1572.6944** | **after the stop rise (1566) → reads HIGH → byte decodes 0x80 ≠ 0x00 — first counterexample** |
| **stop sample** = 97 + 9.5T | **62867/36 = 1746.3056** | **in the next start-low slot [1740, 1914) → framing error** |

Consequence under the audit.py re-arming rule (arm for the next falling edge
only after the previous 9.5T stop sample): the falling edge at 1740 is not
framed as a start (1740 ≤ 1746.3056), so the receiver would emit 15 frames
with byte 0 corrupted and byte 1 (0xff) missing. Bytes at window-boundary
starts (k ≥ 1) have no per-byte center-sample counterexample when framed.

Checks that still pass under the detected-start anchor: first start → OE
release = 27824 ticks = 1.39120 ms ≤ 1.5 ms; final stop driven 255 ticks =
1.4688T ≥ 1T; all edge-to-edge start intervals ≤ 1740 ticks ≤ 10.0905T
(audit.py `max_adjacent` = 1751.8146 ticks).

## Why byte 0 fails: the anchor conflict

- Window-anchored model (committed preflight): the frame window is anchored to
  RUN accept; stop rise ≤ 9.04×Tmax = 2825000/1791 = 1577.3311 ticks; data on
  the 174 grid from data0 = 174. Design F passes this model.
- Detected-start model: byte 0 is anchored to the first falling edge at 97.
  With data0 = 174 the start bit is 77 ticks (0.44T); every byte-0 sample is
  shifted +97 ticks (0.558T) relative to the window-anchored grid, so bit7
  samples 6.69 ticks past the stop rise and the stop samples 6.31 ticks past
  the next start.
- The conflict is parameter-bounded, not unbounded: the data0 values that
  pass both center-sample models simultaneously are **{184, 185}** (start bit
  87–88 ticks, stop rise 1576–1577 ≤ 1577.3311). Their bit0 center-sample
  margin under the detected-start anchor is 0.583–1.583 ticks, below the
  workloads §4.2 0.04T (6.944-tick) sample-placement residual, so neither can
  be shown to pass a §4.2 worst-case sweep; a full 1T start bit (data0 = 271)
  would push the stop rise to 1663 > 1577.3311. On this 16-row structure byte
  0 therefore always has a sub-1T start bit, and whether the official scorer's
  §4.2 sweep accepts one is a contract-interpretation question for the owner
  and stage review. This note is for the owner's next-step decision only; no
  image was built and no trial was run.
- Both drafts share the 97-tick prologue. The conflict is between the
  prologue-fixed first start edge and the 174-grid data anchor, not the Design
  F stop mechanism (its stop slot is a full 174 ticks).

## Disposition (per delegated owner review, 2026-12-02)

- `4adee8a` and its image are retained unchanged; this verdict is recorded
  append-only and supersedes the `PASS_STATIC` label as the current static
  status.
- No HDL, no nominal vector, no complement, no patched image, no extra
  trial, no hardware, no push, no gate move.
- If RTL edge arrivals differ from the reported schedule, reconcile from the
  same pinned image without widening scope; do not shift the independent
  receiver epoch to manufacture a pass.
- Owner decision required: a new image under fresh authorization (different
  frame structure, or a data0 re-derivation with a §4.2 sweep), or TX16
  deferral.

## Provenance

- Static derivation from the pinned image schedule ([report.md](report.md))
  and the nominal receiver model
  (`evidence/G5/g503-cdc-2026-11-21/uart-tx-wire/audit.py`). No HDL
  invocation in this verdict.
- Independently cross-checked by the owner-side review (fpga chip js,
  2026-12-02): bit7 sample 1572.694, stop sample 1746.306, first edge-to-edge
  interval 1643 — matches this derivation exactly.
