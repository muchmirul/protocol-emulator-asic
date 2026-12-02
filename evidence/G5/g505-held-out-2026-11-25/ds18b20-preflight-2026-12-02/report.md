# DS18B20 1-Wire offline preflight — 2026-12-02

G5.05 held-out protocol preflight for the owner-selected candidate (DS18B20
1-Wire, Run 27 selection `d950b8f`). Offline only: **no HDL run, no hardware,
no gate move**. The selection sketch's unqualified values (120 µs slot, 20 µs
sample) were replaced by pinned-datasheet derivations.

## Scope and authorization

- Authorization: Run 27 owner decisions (`d950b8f`): DS18B20 1-Wire selected
  for preflight under the 2026-11-25 blanket task authorization (`c09a6a0`).
  Ratification of the specific G5.05 choice remains **pending** (provisional).
- Scope (from `selection.md` / `candidate-analysis.md`): pin the datasheet;
  derive worst-case timing (do not inherit unqualified values); verify the
  sequence fits 16 rows / 256 B / TX 16 / RX 16 with the unchanged B17
  assembler; verify release encoding and limit placement; independent pin,
  data and CRC acceptance checks.
- G5.04 dependency retained: this preflight does not close or waive any G5.04
  gap (new-simulation scope).

## Pinned source

| item | value |
|---|---|
| document | Maxim DS18B20 datasheet, revision history through 7/19 (2019) |
| canonical URL | `https://datasheets.maximintegrated.com/en/ds/DS18B20.pdf` |
| fetched from | Wayback raw snapshot `20221031005033id_` (direct vendor fetches failed: 403/timeouts/blocks; no Microchip archive exists) |
| SHA-256 | `066c8a3c7e9222c49e84488840d5cfe9dd109cf0da6ab4a55480cebac8f97f76` |
| bytes | 392,186 |
| manifest | `protocol-source-manifest.json` (G1.02 pattern) |

Extracted timing values (see manifest `extracted_parameters`): reset Low
tRSTL >= 480 µs (Note 13: parasite-power POR if > 960 µs); idle High before
reset tRSTH >= 480 µs; presence delay 15–60 µs, presence pulse 60–240 µs;
write slot 60–120 µs (Fig 16: 60 µs < Tx"0" < 120 µs); write1 Low 1–15 µs;
slave samples 15–30 µs after slot start; read slot init Low > 1 µs; read data
valid 15 µs after slot-start falling edge (tRDV); master read sample window
15–45 µs (Fig 16); slot recovery TREC > 1 µs (Fig 16 + text); CRC8 polynomial
X^8+X^5+X^4+1 (0x31); scratchpad 9 bytes, byte 8 = CRC of bytes 0–7; commands
0xCC (Skip ROM), 0xBE (Read Scratchpad); bytes LSB first.

## Design (re-derived from pinned source)

Clock bounds (G1.02): fmin 19,998,000 Hz, fmax 20,002,000 Hz (50.005/49.995 ns
per tick). Chosen values, with margins at both bounds:

| parameter | design | nominal | window (pinned) | margin |
|---|---|---|---|---|
| reset Low | 14,000 ticks | 700 µs | >= 480 µs, < 960 µs (N13) | 220 µs / 260 µs |
| presence debounce | 200 ticks | 10 µs | pulse >= 60 µs | stable |
| slot (P0+P1) | 250+1,550 = 1,800 ticks | 90 µs | 60–120 µs | 30 µs both sides |
| slot-init Low (P0) | 250 ticks | 12.5 µs | write1: 1–15 µs; read: > 1 µs | 2.5 µs / 11.5 µs |
| read sample | P1 offset 250 (500 ticks from slot start) | 25 µs | >= 15 µs (tRDV), 15–45 µs (Fig 16) | 10 µs / 20 µs |
| presence backstop L | 40,000 ticks | 2.0 ms | worst legal presence 1.51 ms | 0.99 ms |
| run-wide L (re-armed) | 1,048,575 ticks (LIMITABS, E=0) | 52.4 ms | run 8.97 ms | 5.8x |
| watchdog | 2,000,000 ticks (host) | 100 ms | run 8.97 ms | 11.1x |

Mechanism (proven B17 patterns only):
- Row 0 `ROUTE pin=0 mode=2 active=1`: open-drain serial profile (ac-pins:
  mode2 requires OD pin; bit 0 -> drive Low, bit 1 -> release).
- Reset: PHASE pair P0 {14,000, pin_cmd=1 (Low+OE, detaches route)},
  P1 {1, pin_cmd=3 (release)} — pure master Low, then pull-up High.
- Presence: two `WAIT` rows (cond=Observed[uio0], 200-tick stable) bounded by
  LIMITABS 40,000 (no-presence -> bounded fault at 2.0 ms).
- Write byte: `BYTE load_kind=1` (TX FIFO) + PHASE rep=7:
  P0 {250, pin_cmd=1 (slot-init Low)}, P1 {1,550, route_cmd=1 (attach),
  drive_at=0, sample_at=0, sample_mode=1 (shift0)} — TX16 Design F drive
  pattern (drive old endpoint + shift0 fill, dir=1, LSB first).
- Read byte: LIT_LOAD 0/collect=1 + PHASE rep=7:
  P0 {250, pin_cmd=1 (slot-init Low)}, P1 {1,550, pin_cmd=3 (release),
  sample_at=250, input_src=2 (Observed[uio0]), sample_mode=0, dir=0} —
  uart_rx golden capture pattern (LSB first) with 1-Wire sample timing.
  `BYTE push_rx=1 + literal=255 + collect=1` pushes the completed byte then
  re-arms the accumulator in one row (KIND-2 substate: push S, commit S+1,
  load S+2, retire S+3).
- End: `END reason=1` -> terminal waveform (all uio OE=0, raw=11111111).

## Image

- `program.json` (16 rows, canonical source SHA
  `8bb8b3833352bbf5c3100c4ab8c2d7bfda6446d21e4d5934ebfee0b3937d79d9`,
  file SHA `3a31214f996c12357eecea4c80dcb0f2f1de57e6c359e53875547a1e161d49b8`)
- Assembled with the unchanged B17 assembler
  (`examples/g2-connected-model/candidate-c/assemble.py`, capacity 256):
  accepted. `image.bin` SHA-256
  `aa6832be52ca82113eae168ddfde1e551aae944f046d54c60959184c43dcb979`.
- All 16 rows independently re-decoded from `image.bin` and matched to the
  source (op, operands, phase fields, next/alt).

## Static schedule (19-tick SCALAR / 21-tick BYTE row model, TX16 method)

| event | tick | note |
|---|---|---|
| LIMITABS 40,000 armed | 19 | row 1 |
| reset Low start / end | 57 / 14,057 | 700 µs |
| release | 14,058 | pull-up High |
| WAIT#3 resident | 14,077 | before earliest presence edge 14,358 |
| WAIT#4 done (worst legal slave) | 20,239 | < 40,000 (margin 0.99 ms) |
| LIMITABS re-arm 1,048,575 | 20,258 | absolute from RUN (E=0) |
| write loop (2 bytes x 8 slots x 1,800) | done ~49,236 | 8 slots/byte |
| read loop (9 bytes x 8 slots x 1,800) | done ~179,383 | 9 scratchpad bytes |
| END effect | ~179,402 | run total ~8.97 ms |

## Checks — 28 PASS, 1 FAIL (unresolved item)

`preflight.py` / `preflight-results.json` (29 checks):
- image fit: 16 rows / 256 B / targets in-range — PASS
- FIFOs: TX 2 <= 16, RX 9 <= 16 — PASS
- pin policy: BADPIN rule, route mode2-on-OD, no enabled High on OD — PASS
- reset: 700 µs in [480, 960) µs; tRSTH from load-phase idle — PASS
- presence: WAITs cover 15–60/60–240 µs under L; no-presence bounded at 2.0 ms
  — PASS
- slots: 90 µs in (60,120) µs at fmin/fmax; write1 Low 12.5 µs in [1,15];
  write0 full-slot Low; bit stable across 15–30 µs slave window — PASS
- read: init Low > 1 µs; sample 25 µs in [15,45] µs after tRDV — PASS
- limits: L=40,000 armed before presence; re-armed 1,048,575 after; run
  completes 5.8x under L and 11.1x under the 2 M-tick watchdog — PASS
- data: 0xCC/0xBE, 9-byte scratchpad, CRC8 poly 0x31, LSB first, RX re-arm —
  PASS
- release: END reason=1 terminal waveform — PASS
- hash: image SHA matches assembler meta — PASS
- **TREC: FAIL (unresolved)** — see below.

## Unresolved item: TREC > 1 µs between write slots

The pinned datasheet requires a minimum 1 µs recovery (TREC) between
consecutive write slots (Fig 16: `1µs < TREC < ∞`; text: "a minimum of a 1µs
recovery time between individual write slots"). The encoded PHASE pair
repeats [P0 init-Low][P1 bit] with a **0-tick gap**, so a write slot that
follows a write0 slot has TREC = 0: the master holds Low continuously across
the boundary (write0 = Low for the full 90 µs; the next slot's init Low
follows immediately).

Derivation of inexpressibility within budget:
- A TREC-compliant slot needs three electrical periods: [recovery High]
  [slot-init Low] [bit High/Low].
- A PHASE row expresses exactly two periods per slot (phase0/phase1 pair,
  uniform across the 8 slots; the pin state is constant within a phase —
  one drive event per phase entry, latched Driven).
- Three periods per slot requires 3 PHASE rows per byte loop:
  ROUTE, LIMIT, reset, WAIT, WAIT, LIMIT, LSET, TXLOAD, writeA, writeB,
  writeC, LOOP, LSET, LIT, readA, readB, readC, LOOP, END = **19 rows >
  the 16-row / 256 B budget**.
- Folding TREC into the slot tail is impossible for write0 (the Low must
  span the slot per the datasheet) and the slot-init Low cannot be merged
  with the bit period (different pin commands, same pin).

Severity assessment (evidence, not speculation):
- The DS18B20's own sampling requirement is met: the bit is stable across
  the 15–30 µs window of every slot, at both clock bounds.
- Write1 slots end High for 77.5 µs (P1 tail), which is their own TREC;
  all read slots end with the slave's release (pull-up High). Only write
  slots that follow a write0 slot are exposed (TREC = 0).
- The exposed transitions are write slots following a write0 slot:
  0xCC (LSB-first 0,0,1,1,0,0,1,1) -> 4 of 8 slots; 0xBE (0,1,1,0,1,1,1,0)
  -> 2 of 8 slots.
- Whether the DS18B20 edge-detects each slot start (making TREC functionally
  required) or tracks slots by fixed offsets from the first slot is not
  specified in the pinned datasheet. The 1-Wire spec 05705 (not pinned) or
  silicon behavior would be the tie-breaker.

Options (owner decision required before the implementation phase):
1. Accept TREC=0 as encoded, with the above severity note (proceed to HDL
   verification; if the peer misdecodes, the VCD + checker will localize it).
2. Pin the 1-Wire spec 05705 and re-derive TREC compliance from it.
3. Reselect the held-out protocol (PS/2 and JTAG remain the pre-approved
   alternatives).
4. Relax the row budget (requires a G1.02 capacity change — out of scope).

## Host preconditions (implementation phase, not part of this image)

- TX FIFO preloaded: [0xCC, 0xBE]; RX FIFO empty (capacity 16 >= 9).
- Pin policy: drive_allow=0x01, open_drain=0x01, initial_value=0x00,
  initial_oe=0x00; watchdog 2,000,000 ticks.
- Peer: externally powered single-drop DS18B20 on DQ (uio0), 4.7 k pull-up,
  scratchpad preloaded with a 9-byte pattern (byte 8 = CRC8 of bytes 0–7).
- VCD acceptance checks (implementation phase): tRSTH idle High >= 480 µs
  before the first Low edge; reset 700 µs Low; presence pulse in 60–240 µs
  after the 15–60 µs delay; 16 write slots with stable bits at 15–30 µs;
  72 read-slot captures; RX FIFO = the 9-byte pattern with valid CRC; post-run
  oe=0, raw=11111111; END reason 0x01.

## Verdict

**PASS_WITH_UNRESOLVED_ITEMS** — the design fits the 16-row/256 B B17 budget,
assembles with the unchanged assembler, and meets every expressible pinned
timing/pin/data/release requirement; the TREC item is structurally
unresolvable within budget and gates the implementation phase on an owner
decision. No HDL was invoked.

## Artifacts

| file | SHA-256 |
|---|---|
| DS18B20-datasheet-maxim-2019-0719.pdf | 066c8a3c7e9222c49e84488840d5cfe9dd109cf0da6ab4a55480cebac8f97f76 |
| protocol-source-manifest.json | dc2ebaef05e330bc3d9410535cfe1ce8a5ccb30e265c55d3f69a8024cb0dabf5 |
| program.json | 3a31214f996c12357eecea4c80dcb0f2f1de57e6c359e53875547a1e161d49b8 |
| image.bin | aa6832be52ca82113eae168ddfde1e551aae944f046d54c60959184c43dcb979 |
| image.meta.json | bc51ce1ac4b8f8b4b1b557f02743f5729092bdfde75c80b38d5ca0ff081b9550 |
| preflight.py | 077129d89076e2f759ac02bd63cd8c852d588152965e7819d31e7a6e5adb0ec4 |
| preflight-results.json | fc63518b246c82e89588a1582590792c5fcb7b2fd6e6721c590135cd4212c77f |
