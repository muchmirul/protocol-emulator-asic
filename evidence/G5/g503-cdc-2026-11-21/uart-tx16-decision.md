# Owner decision requested: a separate UART TX16 program on frozen B17

**Decision pending.** Keep G5.03 open. Choose **hold** (no build or run), or **authorize TX16 only** as described below. The separate UART RX authorization is not authorization for TX. Neither choice changes gate status. The proposed increment addresses only the transmit side of REQ-016; no installed target is needed to answer this digital question.

## Why start with TX16?

The [archived B17 TX16 run](uart-tx-wire/report.md) finished in 1.454700 ms from first start to OE release, within 1.5 ms. Eight asymmetric bytes arrived bit-reversed. All 15 start intervals exceeded the adjacent-frame envelope. This gives two independently observable failures and a passing deadline control on a pinned revision. A program that fixes only the order is not enough.

The [original program](../../G4/g401-uart-2026-11-16/tools/goldens/uart_tx/program.json) fills the 16-row store. Row 1 sets a loop count of 16; row 8 shifts the data; rows 9–13 drive and hold stop and loop to the next start. The original binary SHA-256 is `a86b709c74422c3c041453b736fc5d8f12a6f9ed6f2f6030c5ed8d78ad5041a5`. Do not infer support for the contract's other lengths from this case.

## What “authorize TX16 only” would permit

Build **one separate TX image** for 16 preloaded bytes and a digital host/pin fixture on B17 `57c21a7cb1eef068f5973191520fc33b270c0293`. Use only existing instructions. Keep the reference source, binary, RTL, clock and requirements unchanged. Save the candidate source, assembled bytes, row listing, SHA-256 and image CRC separately. Check all seven frozen source hashes before running. If the image or the schedule cannot fit the store, report that result rather than expanding the RTL or changing the limit.

Before simulation, calculate an edge schedule from the actual program, including row-fetch, first byte, repeated-byte and terminal paths. At the nominal 20 MHz clock, show one allowed local baud grid and account for every driven transition on it. Budget exactly one start, eight data, and one stop cell per frame; do not insert an idle cell to meet the checker. Run one nominal full-top TX16 vector first (the same preloaded bytes as the saved failure). Only if that passes, run one complement vector with the same image to expose data-dependent shifts. Use the shared nonblocking native lock and 20 s / 512 MiB per invocation; retain and stop at the first strict failure. No retry or broader sweep under this request.

## What would count as a directed pass?

| Check | Required evidence from **each** candidate run |
|---|---|
| Identity and ownership | Decode CRC-checked host WRITE and ARM transfers; reconstruct the candidate bytes and expected payload from what was accepted. Observe resolved `uio0`, DUT OE/value, RUN and terminal. Model only an idle-high pull-up on TX, with no external driver. No forced execution state. |
| Byte order and format | Have a receiver independent of the program and legacy CAP reacquire each falling start; use nominal 115200 baud, sample start at 0.5T, assign 1.5T…8.5T to bits 0…7, and sample high stop at 9.5T. Exactly 16 frames, exact payload, all stop samples high. Preserve first mismatch and raw timestamps. |
| Adjacency and bit placement | Compare transitions to the predeclared ten-cell grid, including the first-to-second and final interval. Check every one of the 15 start spacings and all observable start/data/stop edges. A coarse necessary upper bound is `10.04 / (115200 × 0.995)` seconds = 87.591 µs; staying under it alone does **not** establish grid placement or a full stop. For adjacent equal bits, use program timing in addition to the pin level; do not invent transitions. |
| Last stop, deadline and termination | Separate observed last data-to-stop transition (if present), inferred end of a full stop, DONE and observed OE release. Do not credit an early release masked by the pull-up. Require the complete stop before termination, first start to complete stop and to release ≤1.5 ms for this candidate check, DONE/01 with 16 TX bytes consumed and no RX bytes or host CRC errors. Score elapsed wire time from first start, not ARM or RUN. |

Even two passes would cover **nominal TX16 only**. Other lengths, local/peer frequency corners, bounded edge displacement, phase, front-end timing and pads remain unqualified. [B16 RX bad stop](uart-rx-bad-stop/report.md) and [B17 P1 pre-stimulus failure](uart-p1-mapping/report.md) remain separate. No P1 retry, SPI/I²C change, D07 promotion, board use, re-freeze, or gate acceptance is requested. See [the outstanding owner review](owner-review-after-g502.md) for the reset and target decisions. A broader correction needs its own authorization.
