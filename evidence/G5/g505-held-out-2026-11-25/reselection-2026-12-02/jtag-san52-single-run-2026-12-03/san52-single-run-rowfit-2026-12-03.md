# G5.05 — 52-clock JTAG sanity path: single-RUN B17 row-fit audit — NEGATIVE — 2026-12-03

Scope: bounded, paper-only audit of the **literal 52-clock JTAG sanity vector** against the
frozen B17 (C128) core, per the 2026-12-03 PROJECT_CONTEXT authorization ("audit the
existing literal 52-clock JTAG sanity path, starting from declared Test-Logic-Reset,
against the pinned TAP source and the frozen B17 row semantics. Check a single image,
at most 16 rows / 256 bytes, single RUN, no host-timed offload"). Paper-only: no image
assembly, no HDL run, no board, no freeze, no gate/status change. Prior artifacts
preserved unchanged. This record appends one correction to the earlier row-fit audit's
reference characterization (section 2) and the measured paper result (sections 3-6).

**Result: NEGATIVE (row-fit) — no qualified held-out image from this literal vector.**
Exact row counts: the minimum complete-protocol encoding is **24 records (384 B)**
against the 16-record / 256 B budget (does not fit); the stimulus-only encoding is
**14 records (224 B)** (fits the budget but observes no peer response). The lower bound
is tight (section 5). The 24-record encoding's readout is a **modeled RX path**, not an
independent IDCODE data pass under the pinned reference (section 6, first
data-oracle gap). **Neither encoding meets the combined G5.05 requirement.**

---

## 1. The literal 52-clock vector — re-verified under the pinned reference

Vector (52 bits, 8 TMS runs `111|0|11|000000|111|0^34|11|0`), declared start
Test-Logic-Reset:

    1110110000001110000000000000000000000000000000000110

Replayed against the pinned reference (`san52-rowfit-model.py`, `traces/`):

- final state = **Run-Test/Idle**; **5 IR / 33 DR** shift clocks (pre-edge convention,
  including exit edges; 4 IR / 32 DR internal); Update-IR and Update-DR both reached.
- The 53-state trace **matches the corrected-review trace file entry-for-entry** — the
  published `sanity-path-52clock-PASS-standard-table.txt` is self-consistent under the
  pinned reference.
- Canonical path: TLR (c1-c3) -> RTI (c4) -> SDR (c5) -> SIS (c6) -> CIR (c7) ->
  Shift-IR (c8 entry; c9-c12 shifts) -> Exit1-IR (c13) -> Update-IR (c14) -> SDR (c15)
  -> CDR (c16) -> Shift-DR (c17 entry; c18-c49: 32 shifts) -> Exit1-DR (c50) ->
  Update-DR (c51) -> Run-Test/Idle (c52).
- Protocol requirements this path carries: TDI = 0,0,1,0 on internal IR shift edges
  c9-c12 (opcode 0010, N_IR=4, MSB first, host-driven); TDO sampled at rising edges
  c18-c49 = IDCODE 0xC0000001 MSB first = RX bytes `0xC0 0x00 0x00 0x01` (from
  Test-Logic-Reset power-up: exact alignment, no offset).

## 2. Correction — the pinned reference, the draft table, and the 2026-12-03 row-fit audit

Re-reading both pinned sources edge-for-edge (this session, per the standing
"pinned source is authoritative" discipline) found:

1. **The two pinned sources agree on all 32 edges.** `tap_state_transition()`
   (OpenOCD v0.10.0, `sources/openocd-v0.10.0-src-jtag-interface.c`) and
   `urj_tap_state_clock()` (urJTAG, `sources/urjtag-state.c`) are identical on every
   state/TMS edge, including `SDR+1->SIS`, `SDR+0->CDR`, `SIS+1->TLR`, `SIS+0->CIR`,
   `Ex1DR+1->UpDR`, `Ex1IR+1->UpIR`.
2. **The draft oracle table in the 2026-12-03 row-fit audit** (`b17-rowfit-model.py`,
   `TAP16`) differs from the pinned table on **6 edges, not the 2 stated in that
   audit's section 3**: the SDR/SIS pair (`SDR+1->CDR, SDR+0->SIS, SIS+1->CIR,
   SIS+0->TLR` in the draft) plus the two `Exit1-xR+1` edges. The draft table was a
   mis-remembered variant, **not** the IEEE 1149.1 state machine: the standard's
   5-high-TMS reset requirement (TLR after 5 consecutive TMS=1 clocks from any state)
   is satisfiable only with the pinned table (from Shift-DR: Ex1->UpDR->SDR->SIS->TLR
   in 5 steps; under the draft table the TMS=1 orbit SDR->CDR->Ex1DR->Ex2DR->UpDR is
   closed and never reaches TLR).
3. **The "urJTAG discrepancy" recorded in that audit is downgraded**: urJTAG's core
   state clock agrees with OpenOCD; only the SVF runner helper
   (`urj_svf_goto_state()`, `sources/urjtag-src-svf-svf.c`, comment "bypass PAUSE_DR")
   models the two `Exit1-xR+1` edges differently. The discrepancy is one helper
   function in one source, not a source-level conflict.
4. **No prior conclusion changes.** The A/B/VEC verdicts and the SAN path
   characterization were all measured under the pinned table (the remeasurement trace
   is the record of that). The pinned OpenOCD table remains the primary reference
   (owner-adopted), and it is now corroborated 32/32 by the second pinned source.
   Five `short_tms_seqs` entries (IDLE->DRSHIFT `100`, IDLE->IRSHIFT `1100`,
   RESET->DRSHIFT `1110100`, RESET->IRSHIFT `1101100`, DRSHIFT->IDLE `110`,
   LSB-first in source) were re-replayed against the pinned table: 5/5 OK.
   `tap-oracle-16state.py` / `b17-rowfit-model.py` remain retained unmodified as
   drafts of the earlier attempt.

## 3. Frozen B17 row semantics — re-derived from the frozen RTL (2026-12-03)

Transcribed from the G4.07 freeze set (`g2_c128.sv` sha256 `1ff81bd578b7…`,
`g2_ac_serial_payload.sv`, `g2_ac_pins.sv`; paths in `evidence/G4/g407-freeze-20261118/
freeze-manifest.json`):

- **Record = 16 B (128 bits).** kind=[127:124] (0=SCALAR, 1=PHASE, 2=BYTE);
  next_row=[123:120]; alt_row=[119:116]; op=[115:111] (SCALAR); arg=[109:90];
  [108:0] must be 0 for SCALAR.
- **SCALAR (kind0)** — one action per record: `0x01` gpio_write (pin=arg[2:0],
  value=arg[3], oe=arg[4]); `0x03` load_literal (collect=arg[8]); `0x08` rx_push;
  `0x15` END (reason=arg[7:0]). (Profile/tx/serial/timer/wait ops exist but are unused
  here.)
- **PHASE (kind1)** — `remaining = [115:112]+1` = **1..16 pairs** of
  [phase0=[47:0], phase1=[95:48]]; serial_dir=[111]; capture source=[110:107]
  (0->0, 1->1, 2..9->observed_pins[0..7], >9 illegal; static check caps at 10);
  per phase (48 b): duration=[47:32] (nonzero), pin=[15:13] written on **phase entry**
  with value code [12:11] (01=drive 0, 10=drive 1, 11=release, 00=none), gate=[10:8]
  (0=always open), route=[3:2] (must be 0 here: route pin/mode are only set via a
  profile_write SCALAR), sample at origin+[23:16] (255=off), sample_mode [6:5]
  (0=shift in captured bit, 1=shift 0, 2=shift 1, 3=capture only); **on the final
  phase1 (retire) one extra gpio write**: pin=[100:98], value code [97:96];
  successor = (cond([106:102])^[101]) ? alt_row : next_row.
- **Serial engine** — 8-bit shift_data; shift dir=1: `{bit_in, sd[7:1]}` (bit_in ->
  [7]); dir=0: `{sd[6:0], bit_in}`; nbit++ per shift (illegal at nbit==8); load resets
  nbit/collect (illegal while collect active or a push is pending); **rx_push commits
  exactly 1 byte per record**, requires collect && nbit==8, commits on the next tick
  (collect cleared by the commit); RX FIFO capacity is armed by the host (<=16) and is
  readable only when !running.
- **Pins** — gvalue/goe seeded from host initial_value/initial_oe at run start; TCK,
  TMS, TDI are driven gpio pins (drive_allow must cover them); TDO is an input pin
  (observed_pins[3]); no route used in this mapping.
- **Run model** — a RUN starts at host-selected entry_row and follows next_row links
  until END (or stop/fault); the image holds <=16 records (IMAGE_BYTES=256 /
  RECORD_BYTES=16) = the **16-row / 256 B budget**. A SCALAR record produces no TCK
  edge (TCK stays at the last level; every PHASE record ends on phase1, TCK high, so
  interleaved SCALAR records cannot create spurious TAP edges). A TCK cycle = one pair
  (phase0 TCK=0 10 ticks + phase1 TCK=1 10 ticks); the TAP samples TMS at each phase1
  entry (TCK rising edge); the phase1-entry sample captures TDO at that tick = the
  pre-shift MSB (stable before the edge).

## 4. The row tables — simulated, not assumed

`san52-rowfit-model.py` tick-simulates two single-RUN encodings (entry_row=0, records
chained in order; TMS/TDI changes applied by the **retire gpio write** of the record
whose last edge is c-1; sampling PHASE records use capture source 5 = observed_pins[3]
= TDO, sample_mode 0, serial_dir=1 so RX bytes come out in natural MSB-first order).
Full run output: `traces/san52-rowtable-sim-2026-12-03.txt`.

**COMPLETE — 24 records (stimulus + 4-byte IDCODE readout):**

| rec | record | TCK edges | retire gpio |
|---|---|---|---|
| 0 | PHASE(3) | c1-c3 | TMS=0 |
| 1 | PHASE(1) | c4 | TMS=1 |
| 2 | PHASE(2) | c5-c6 | TMS=0 |
| 3 | PHASE(2) | c7-c8 | TDI=0 |
| 4 | PHASE(2) | c9-c10 | TDI=1 |
| 5 | PHASE(1) | c11 | TDI=0 |
| 6 | PHASE(1) | c12 | TMS=1 |
| 7 | PHASE(3) | c13-c15 | TMS=0 |
| 8 | PHASE(2) | c16-c17 | — |
| 9 | load(collect=1) | — | — |
| 10 | PHASE(8, sample TDO, dir=1) | c18-c25 (byte 1) | — |
| 11 | rx_push | — | — |
| 12 | load(collect=1) | — | — |
| 13 | PHASE(8, sample) | c26-c33 (byte 2) | — |
| 14 | rx_push | — | — |
| 15 | load(collect=1) | — | — |
| 16 | PHASE(8, sample) | c34-c41 (byte 3) | — |
| 17 | rx_push | — | — |
| 18 | load(collect=1) | — | — |
| 19 | PHASE(8, sample) | c42-c49 (byte 4) | TMS=1 |
| 20 | rx_push | — | — |
| 21 | PHASE(2) | c50-c51 | TMS=0 |
| 22 | PHASE(1) | c52 | — |
| 23 | END(reason=1) | — | — |

Simulated result: TMS sequence == the literal vector (52/52 edges); state trace == the
canonical 53-state trace; TDI at c9-c12 = 0,0,1,0; loaded IR = 0b0010; final state
Run-Test/Idle; **modeled RX = 0xC0 0x00 0x00 0x01** (IDCODE 0xC0000001, model-level
only — see section 6 for the data-oracle gap; not an independent data pass). 52 TCK
edges, 1162 core ticks (well under the 2,000,000-tick run limit).

**STIM — 14 records (stimulus only, no readout):** records 0-7 as above, then
PHASE(16) [c16-c31], PHASE(16) [c32-c47], PHASE(2, retires TMS=1) [c48-c49],
PHASE(2, retires TMS=0) [c50-c51], PHASE(1) [c52], END. Simulated: TMS == vector,
state trace == canonical, IR = 0b0010, final Run-Test/Idle, **no RX bytes**.

## 5. Why 24 is the minimum (tight lower bound)

- Only PHASE records toggle TCK; each covers <=16 TCK edges. The 52-edge vector is
  partitioned at the 10 control-change points (7 TMS changes at c4, c5, c7, c13, c16,
  c50, c52; 3 TDI changes at c9, c11, c12) into 11 constant (TMS,TDI) segments.
- Each control change needs a write of one pin. A PHASE record's phase-entry writes are
  fixed per phase (both phases must write TCK to toggle it), so changes cannot be done
  inside a record — but the **retire gpio write** (one pin, final phase1) can apply the
  change at the next segment's first edge. All 10 changes merge into the preceding
  record's retire write (every change point has a preceding edge), so changes cost
  **0 SCALAR records**.
- The 4 IDCODE bytes must be pushed to the RX FIFO. load and rx_push are SCALAR-only
  ops (no PHASE-embedded load/push exists in the frozen core); load is illegal while
  collect is active; rx_push commits 1 byte and requires nbit==8. Hence **8 SCALAR
  records** (4 loads + 4 pushes), and they split the 34-edge DR region (c16-c49) into
  PHASE records [2, 8, 8, 8, 8] = 5 (a PHASE record cannot span a SCALAR record).
- The run ends with an END record: **1**.
- Total: PHASE = 10 (one per remaining segment, all <=2 pairs) + 5 (DR region) = 15;
  SCALAR = 8 + 1 = 9; **24 records minimum**, achieved by the COMPLETE table. 24 x 16 B
  = 384 B.

## 6. Verdict and scope (advisor-qualified, 2026-12-03)

- **Exact row counts**: complete-protocol encoding = **24 records (384 B)** — over the
  16-record (256 B) budget; does not fit. Stimulus-only encoding = **14 records
  (224 B)** — fits the row budget but observes no peer response, so it is not a
  held-out protocol execution (recorded to bound the excess precisely; the excess is
  the 8 load/rpush SCALAR records plus the 2 added DR-region PHASE splits).
- **First data-oracle gap (qualifies the modeled RX separately)**: the row-table model
  filters DR shifts to TMS=0 edges and drives the modeled TDO from the MSB (natural
  byte order). The pinned reference host path, OpenOCD v0.10.0 `bitbang_scan`, sets
  TMS=1 for the last scan bit but still transfers that bit, and orders each byte
  bit-0-first. The first concrete divergence is therefore the last scan bit: the
  reference transfers it on the TMS=1 exit edge while the model's TMS=0 filter
  excludes that edge; the within-byte bit order (bit-0-first vs MSB-first) is the
  second divergence. The modeled readout `0xC0 0x00 0x00 0x01` does not reproduce the
  pinned reference's transfer convention; it is a **model-level result, not an
  independent IDCODE data pass** under the pinned reference. (The pinned source retained
  in `jtag-corrected-review-2026-12-03/sources/` covers the TAP state machine
  (`src/jtag/interface.c`), not `bitbang_scan` (`src/jtag/jtag.c`); the bitbang_scan
  convention above is recorded per the advisor's delegated review.)
- **Neither encoding meets the combined G5.05 requirement**: the 24-record encoding is
  over budget and its readout is modeled rather than an independent data pass; the
  14-record encoding has no response observation.
- **No fit claim and no universal infeasibility claim** (standing discipline): a
  different vector with fewer control changes / a shorter DR width could fit the row
  budget, and an encoding matched to the pinned reference's transfer convention could
  close the data-oracle gap; both are out of this scope.
- **No HDL, hardware, gate move, or publication is warranted by this draft.** The
  earlier stop (`6e7b7a1`) remains intact; all evidence is retained. Next eligible step
  per PROJECT_CONTEXT: continue other eligible work (the next paper candidate or an
  independent readiness item) rather than waiting on this candidate.

## 7. Advisor review (fpga chip js, 2026-12-03)

Delegated review on behalf of the owner: the saved paper trace separates a 24-record
stimulus + modeled RX path from a 14-record stimulus-only path (RX empty); neither
meets the combined G5.05 requirement. The modeled RX result is to be qualified
separately: the pinned OpenOCD v0.10.0 `bitbang_scan` sets TMS=1 for the last scan bit
but still transfers that bit, with bit 0 first in each byte; the paper model filters
shifts to TMS=0 and drives the modeled TDO from the MSB — that is not an independent
IDCODE data pass. Report the exact row counts and the first data-oracle gap without
claiming fit or universal infeasibility. No HDL, hardware, gate move, or publication is
warranted by this draft. Continue other eligible work once this record is saved rather
than waiting on this candidate. This review is reflected in the header, section 4, and
section 6 above.

## Artifacts (this directory)

- `san52-single-run-rowfit-2026-12-03.md` — this record.
- `san52-rowfit-model.py` — pinned-table replay + frozen-semantics tick model + both
  row tables (re-runnable: `python3 san52-rowfit-model.py`). Note: its RX path models
  TMS=0-only DR shifts with MSB-first TDO; per the advisor review it is model-level and
  does not implement the pinned `bitbang_scan` transfer convention (section 6).
- `traces/san52-replay-pinned-table-2026-12-03.txt` — literal-vector replay result.
- `traces/san52-rowtable-sim-2026-12-03.txt` — full simulation output for both tables.
