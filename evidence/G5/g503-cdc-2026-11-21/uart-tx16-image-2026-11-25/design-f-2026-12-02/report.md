# UART TX16 Design F: corrected replacement image, static preflight PASS

**Verdict:** `PASS_STATIC` — candidate replacement image (one image, per the
authorized scope). The trailing-row stop of the rejected draft is replaced by
a PHASE-exit GPIO stop at the final data-cell boundary. Stop rise for the
worst byte (`0x00`, bit7 = 0) is predicted at **1566 ticks** (78.300 µs)
window-relative, against the latest permitted **1577.331100 ticks**
(78.866555 µs), margin **20294/1791 = 11.331099… ticks** (0.566555 µs). No
HDL compile, no nominal vector, no complement, no hardware, no push. This is
a modeled static result; the nominal full-top vector is the next authorized
step and has **not** been run.

## Provenance

Built from the rejected draft program
(`uart-tx16-image-2026-11-25/program.json`, image
`86a4b0b2ad91e58de6791469fc8385489f8ac83676ab689f8b5438241aa8c532`) with
**three field changes** (three bytes of the 256-byte image):

| Byte | Row | Field | Before | After | Effect |
|---:|---|---|---|---|---|
| 108 | 6 `wait_start` | WAIT `stable_ticks` | 98 | 79 | data0 193 → 174; PHASE retirement 1585 → 1566 |
| 156 | 9 `bits` PHASE | `exit_cmd` | 0 | 2 | exit GPIO write `val1` on P0/route pin at PHASE retirement |
| 222 | 13 `byte_loop` LOOP | `alt` | 3 | 2 | loop target row 2 (ROUTE re-activation every frame) |

Assembled and validated with the unchanged B17 assembler/validator
(`examples/g2-connected-model/candidate-c/assemble.py`,
`evidence/G3/g303-2026-11-12/tools/assembler.py validate`; validator:
`legal: raw rows 16 rows (256 bytes)`). The same assembler reproduces the
rejected draft byte-for-byte from its program (SHA-256 check), so the
encoding is the B17 one. Image: 256 bytes, SHA-256
`76a9ca7532c5f06166ffdf1d7ddc046b1e6c010008f7208e8096a100276d7686`, CRC16/CCITT-FALSE
`0x6F6D` (init `0xFFFF`, poly `0x1021`; check value `123456789` → `0x29B1`).

## RTL basis of the Design F mechanism (B17, 7/7 hash-verified)

- The PHASE exit GPIO fires **on the retirement edge itself**: `g2_c128.sv:279–286`
  — at `phase_finish` with the last repeat, `retire_intent` and
  `gpio_write`/`gpio_value=(held_record[97:96]==2)` are asserted together;
  `exit_cmd=2` → `gpio_value=1`, `gpio_oe=1`, `exit_pin=0`.
- `g2_ac_pins.sv:58–63,121–126` — a GPIO write on the route pin sets
  `next_value[0]=1` and `next_active=0`; `gvalue` and `route_active` are
  updated on the **same** `action_fire` edge, so P0 goes 0→1 exactly at
  retirement with no glitch and no trailing-row overhead. While the route is
  off, P0 = `gvalue` (`g2_ac_pins.sv:91–92`).
- The ROUTE op (row 2, `profile_write`) re-activates the route each frame
  (`g2_ac_pins.sv:48–56`); rows 10/11 (LIT_LOAD `0x80` + DRIVE `dir=0`,
  i.e. `S[7]=1`) re-arm the serial `driven=1` before re-activation, so the
  re-activation edge (1702) produces no transition and the next start is the
  row-4 DRIVE falling edge at 1740 for **every** payload byte (byte-
  independent; the rejected draft's next start was also 1740).
- Data cells are unchanged: PHASE `dir=1` drives `S[0]` (LSB first) at each
  cell entry, right-shift fills `bit_in=0` (`sample_mode=1`), 8 cells of
  exactly 174 ticks; payload is the original 16-byte
  `00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d d2`, one `TX_LOAD` per frame.

## Predicted schedule (20 MHz ticks, window-relative per byte)

| Event | Ticks | Derivation |
|---|---:|---|
| Start low (row 4) | 97 (byte 0), 0 (bytes 1–15) | `19+21+3×19`; loop path rows 2–4 |
| Data slot k, k=0…7 | 174 + 174k | `5×19+79`, then PHASE durations |
| PHASE retirement = stop rise (bit7=0) | 1566 | `174+8×174`; exit GPIO on retirement edge |
| (bit7=1 bytes: high from bit7 drive) | 1392 | line already high; stop slot fully high |
| Rows 10/11 re-arm driven=1 | 1585 / 1604 | `1566+2×19` |
| LOOP (row 13) | 1683 | `1604+2×19+41` |
| Route re-activation (row 2, P0=driven=1, no edge) | 1702 | `1683+19` |
| Next start (row 4 DRIVE) | 1740 | `1702+2×19` |
| END/OE release (terminal) | 1821 | `1683+2×19+100` |
| Stop slot (nonterminal) | [1566, 1740) = 174 ticks | full 1T grid cell (rejected draft: 117) |
| Total (16 frames, OE release) | 27921 ticks = 1.39605 ms | `15×1740+1821`; < 1.5 ms, < 28000 |

## Contract comparison (all window-relative, per byte)

- Stop rise 1566 ≤ (9+0.04)×Tmax = 2825000/1791 = 1577.331100 (Tmax =
  20 MHz / (115200×0.995)); margin 20294/1791 ticks. Rejected draft: 1623,
  excess 81793/1791 ticks.
- Stop slot [1566, 1740) fully high for all 16 bytes; peer 9.5T stop sample
  (59375/36 = 1649.3056 nominal; 2968750/1791 = 1657.5935 slow) inside the
  active stop.
- Data edges exactly on the 174-tick grid from data0 (±0 ticks ≤ ±0.02T);
  peer (i+1.5)T data samples inside the correct cell at both baud extremes
  (tightest: bit 7 sample 1483.11 vs cell [1392, 1566)).
- 15 adjacent start intervals of exactly 1740 ticks (10×174).
- 1.5 ms bound: total 27921 ticks = 1.39605 ms; LIMITEVT 28000 arms with no
  WAIT DUE (waits 79/41/100).
- Final stop high from 1566 until OE release 1821 (terminal iteration: route
  stays off, `gvalue=1`).

## Fidelity of the static checker

`preflight.py` first re-evaluated the **rejected draft** and reproduced the
committed preflight's verdict and numbers exactly: schedule 97 / 193 / 1585 /
1623 / 1702 / 1740 / 1840, total 27940, stop excess 81793/1791 ticks →
`REJECT_STATIC_TIMING` (plus the truncated stop-slot observation, 117 ticks
high). Only then was it applied to Design F.

## Limitations

- Static model from image + RTL; modeled conditions (legal uninterrupted RUN,
  P0 push-pull, no peer drive), not observations. No HDL invoked.
- Peer sampling is window-anchored (frame window = 1740 grid from RUN accept),
  the model used by the committed preflight; a peer that anchors to its
  detected start edge would see a 77-tick (0.44T) start bit for byte 0
  (rejected draft: 96 ticks, 0.55T) — the contract checks do not bound start
  length, and both drafts share that property.
- Nominal full-top vector on frozen B17 not yet run (next authorized step);
  at most one same-image complement after a strict nominal pass.
