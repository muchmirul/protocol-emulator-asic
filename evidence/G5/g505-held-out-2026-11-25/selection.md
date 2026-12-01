# G5.05 — Held-out protocol: selection (REQ-024)

**Package:** G5.05 held-out protocol — candidate analysis and selection (post-freeze).
**Date:** 2026-11-25 (analysis performed 2026-11-25..30 under backend-outage resumes).
**Status:** ANALYSIS ONLY — selection and implementation-plan sketch. No RTL, no
simulation, no synthesis, no gate pass, no publication. Companion file:
`candidate-analysis.md` (full shortlist + scores). Receipt: `tracking-receipt.json`.

## 0. Authorization record

> **Status: PROVISIONAL.** The 1-Wire selection is recorded as PROVISIONAL under the
> owner's 2026-11-25 blanket authorization of the G5.05 post-freeze selection task.
> Owner ratification of the specific 1-Wire choice is PENDING and is NOT recorded; no
> ratification record is cited here (none exists yet). An owner objection to the specific
> choice requires a new selection — PS/2 and JTAG are documented ready alternatives.

Basis: the owner's blanket authorization of 2026-11-25 ("i authorize all", recorded in
`PROJECT_CONTEXT.md` and `docs/work-log.md` at commit `c09a6a0`), item 5: "G5.05 held-out
protocol — post-freeze selection (REQ-024) and implementation on the identical RTL/loader".
That authorization is **task-level**: it authorizes this selection *task* (post-freeze,
REQ-024) and is **not** a separate owner ratification of the specific 1-Wire choice.
The selection is **post-freeze** (G4.07 `baseline-hw-v0.1` =
`57c21a7cb1eef068f5973191520fc33b270c0293`), satisfying the REQ-024 "selected only after
hardware freeze" condition. Implementation is a **later phase** (downstream of G5.04
closure); this package performs **no** implementation and **no** gate pass.

## 1. Recommendation

**Select 1-Wire (Dallas/Maxim single-wire, DS18B20/DS24xx family) as the held-out
protocol — PROVISIONAL, pending owner ratification of the specific choice (see §0)** —
implemented as a **single-RUN bidirectional transaction** on the **identical
frozen B17 RTL/loader**: master reset + presence handshake, 2 command bytes written, 9
response bytes read, within the 256-byte/16-row image, 16-byte TX/RX FIFOs, and the
100 ms RUN watchdog.

**Strong alternatives** (should the owner object to 1-Wire — e.g. on the "not
organizer-named" ground, §5; objection ⇒ re-selection): **PS/2** (organizer-named;
fixed-command + read case; parity limitation) and **JTAG** (organizer-named; open-loop
fixed-transaction case). Both are scored in `candidate-analysis.md` §4.2/§4.3 and are
ready to re-select under the same blanket authorization.

## 2. Rationale

1. **Distinctness (REQ-024 (a)).** 1-Wire is a different *signaling class* from all three
   baselines: a **single time-coded, clock-less, half-duplex** wire with a
   master-initiated **presence-pulse handshake**. It shares no framing mechanism with
   UART (async start/stop), SPI (clocked multi-pin), or I2C (clocked 2-wire,
   START/STOP events). It is unambiguously **not** a rate/mode/length variation of any
   baseline — the one requirement where the other viable candidates (RS-485, LIN, I2S)
   are exposed to a "that's just a UART/SPI variant" objection.
2. **Novelty (REQ-024 (b)).** Not implemented anywhere in the codebase (read-only grep of
   `docs/` + `evidence/`; only UART/SPI/I2C load programs exist).
3. **Post-freeze (REQ-024).** G4.07 is frozen (`baseline-hw-v0.1`); this selection is made
   after the freeze, on the unchanged hardware, under the owner's 2026-11-25 blanket
   authorization.
4. **Identical RTL/loader (REQ-024).** No RTL change. The protocol is a *generic load
   program* on the existing C128 core + nibble host + wrapper: it uses only primitives
   already proven by the G4 goldens — open-drain route pin (I2C SDA), PHASE slot
   templates (SPI/I2C/UART), WAIT+LIMIT handshake (I2C SCL release), LOOP byte loops
   (all goldens), TX/RX FIFOs + READRX (all goldens). A **bidirectional** transaction
   fits in **14 functional rows ≤ the 16-row image maximum** (budget in §3), so it is a
   *generic* program (data comes from the TX FIFO / lands in the RX FIFO), not a
   hard-wired sequence.
5. **Checkable (REQ-024).** Independently checkable under the existing checker
   discipline: a separately-authored TB 1-Wire slave peer (presence pulse, slot timing,
   bit capture/decode) + an independent VCD pad decode (slot widths, reset/presence
   windows, sample points) + data checks (peer-decoded TX command bytes; DUT RX readback
   of the 9 response bytes) + terminal/pin-release checks. This mirrors the G4.01/02/03
   checker structure exactly (`tb/check_g40*.py`).
6. **Physically plausible (REQ-024 + pin budget).** 1 open-drain pin (`uio0`) + a 4.7 k
   pull-up — the open-drain drive is already in the pin model (I2C). Trivially within the
   8-in/8-out/8-bidir + clock/reset set; no transceiver or extra external component.
7. **No ALU dependency.** 1-Wire has **no on-wire parity, no bit-stuffing, no NRZI, no
   core-computed CRC** — the CRC8 (if checked) is a *peer/checker* computation, not a
   core one. This sidesteps the core's no-ALU limit that disqualifies CAN (stuffing+CRC),
   IRDA (NRZI), and weakens PS/2/SWD (parity). 1-Wire is the only viable candidate whose
   *full* bidirectional behavior (not just a fixed-stimulus slice) is expressible.

**Why not the organizer-named examples (primary trade-off).** The organizer's public
announcement names JTAG/SWD/PS/2/CAN as "other interesting protocols to consider". 1-Wire
is **not** on that list. The counter-argument (decisive here): (i) the REQ-024 text — the
selection authority — requires only "at least one previously unimplemented protocol
distinct from UART/SPI/I2C", with no restriction to the named examples; (ii) of the four
named examples, **CAN is not expressible** in the 16-row/100 ms envelope (bit-stuffing +
15-bit CRC, no ALU) and **SWD is the weakest** (7-bit packets + parity); **PS/2** is
viable only for a fixed-command + read slice (parity not computable for arbitrary host TX)
and **JTAG** only as an open-loop fixed-transaction (no TAP-state feedback). 1-Wire is
therefore the *only* candidate whose full bidirectional protocol behavior — not a
fixed-stimulus slice — is expressible and checkable on the identical core, and it is at
least as clearly distinct as any named example. The "not organizer-named" point is carried
as the principal risk (§5) with PS/2 and JTAG held as ready re-selection alternatives.

## 3. Implementation plan sketch (for the later implementation phase)

> This is a **sketch** to bound the implementation phase. It is **not** an implemented or
> verified result. The implementation phase must: (i) fetch/extract/hash-pin the normative
> 1-Wire timing source (datasheet) as G1.02 did for UART/SPI/I2C; (ii) author the program
> `program.json` + assemble via `examples/g2-connected-model/candidate-c/assemble.py`;
> (iii) confirm the row count ≤ 16 and tick budget by assembly; (iv) build the TB peer +
> separately-authored checker; (v) run native (iverilog/vvp, 20 s / 512 MiB, shared lock);
> (vi) record actual results. No step here is claimed done.

### 3.1 Pin and drive policy (BEGIN envelope)
- **DQ = `uio0`, open-drain** (`open_drain` mask bit 0), external 4.7 k pull-up.
- Serial **route pin = `uio0`, mode 2** (open-drain: shift bit 0 → drive Low, bit 1 →
  release) for the write path; a GPIO `pin_cmd` (Low / release) in a phase overrides the
  route for the reset/presence and read paths so the slave can drive.
- **BEGIN envelope (corrected — advisor note, BADPIN):**
  `drive_allow=0x01, open_drain=0x01, initial_oe=0x00, initial_value=0x00`.
  For an open-drain pin at run start the pin is **released** (OE=0); the pull-up supplies
  the idle High. `initial_value=0x00` is **required**, not optional: the frozen RTL
  rejects any pin with `initial_value` and `open_drain` both set as **BADPIN** — enforced
  at three layers:
  - host BEGIN: `evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/g303_nibble_host.sv:289–292`,
    `(f_payload[12] & f_payload[10]) != 0 ⇒ S_BADPIN` (here `f_payload[12]=initial_value`,
    `f_payload[10]=open_drain`);
  - core start policy: `g2_c128.sv:83–84`, `(initial_value & open_drain) != 0 ⇒ start_policy_bad`;
  - pin runtime veto: `g2_ac_pins.sv:85–86`, `proposed_oe & proposed_value & open_drain ≠ 0 ⇒ reject`.
  Precedent: the proven G4.03 I2C open-drain goldens use
  `ENV=(drive_allow=0x03, open_drain=0x03, initial_oe=0x02, initial_value=0x00)`
  (`evidence/G4/g403-i2c-2026-11-17/tb/build_g403.py`) — i.e. `initial_value=0x00` always,
  with the only initial drive a Low (SDA OE=1, value=0 = drive Low for the pin-init START).
  The 1-Wire case needs no initial drive at all (DQ starts High via the pull-up), so
  `initial_oe=0x00` as well.
- All other `uio` pins unused (released, High via pull-up) — post-run pin-release check
  expects `oe=0, raw=11111111`.

### 3.2 Program structure (16 functional rows = 16 — **estimate**, no pad row remains; §5 risk 3)
One RUN, one 256-byte/16-row image, entry row 0. Direction: master writes 2 command
bytes (0xCC skip-ROM + 0xBE read-scratchpad), reads 9 response bytes (peer scratchpad
preloaded with a known 9-byte pattern, byte 8 = CRC8 over bytes 0–7).

| Row | Kind | Content (sketch) |
|---|---|---|
| 0 | SCALAR | ROUTE: pin=`uio0`, mode 2 (open-drain), active (re-activated per write phase) |
| 1 | SCALAR | LIMITABS (op `5'h11`) L = 40,000 ticks (2 ms), `limit_valid=1` — backstop bound for the presence WAITs (well under the 2,000,000-tick watchdog). **RUN-WIDE** (see §3.4 LIMITABS semantics); must be disarmed by row 5 before the command bytes |
| 2 | PHASE | **Reset**: P0 {duration 14,000 (700 µs), pin_cmd=Low}, P1 {duration 1, pin_cmd=release} |
| 3 | SCALAR | WAIT cond=observed[`uio0`]==0 (presence start = Low), stable_ticks=200 (10 µs debounce), bounded by row-1 limit ⇒ detects the bounded presence pulse; **no slave ⇒ limit expiry ⇒ fault 0x11** (negative, §3.4) |
| 4 | SCALAR | WAIT cond=observed[`uio0`]==1 (presence end = High, slave released), stable_ticks=200, bounded by row-1 limit ⇒ waits out the 60–240 µs pulse; **stuck slave ⇒ limit expiry ⇒ fault 0x11** |
| 5 | SCALAR | **TCLEAR (op `5'h13`), arg[1]=1** (clear `limit_valid`; arg[0]=0 leaves `due_valid`, already 0) — **disarms the RUN-WIDE row-1 limit** after the successful presence handshake, so it cannot fault the ~235 k-tick positive run at 2 ms (§3.4) |
| 6 | SCALAR | LSET L1 = 2 (write byte count) |
| 7 | BYTE | load_kind=TX byte (TX_REQ+TX_LOAD), collect=0, drive_after=0 |
| 8 | PHASE | **Write byte** (rep=7 ⇒ 16 phases = 8 slots of 120 µs): P0 {200 (10 µs), pin_cmd=Low}, P1 {2,200 (110 µs), route_cmd=activate, drive_at=0 (latch bit), sample_mode=shift-0 (advance TX bit, LSB-first)} |
| 9 | SCALAR | LOOP L1 (alt→row 7, next→row 10) |
| 10 | SCALAR | LSET L1 = 9 (read byte count) |
| 11 | SCALAR | LIT_LOAD 0, collect=1 (arm RX collect for first read byte) |
| 12 | PHASE | **Read byte** (rep=7 ⇒ 16 phases = 8 slots of 120 µs): P0 {200 (10 µs), pin_cmd=Low (kills route)}, P1 {2,200 (110 µs), pin_cmd=release, sample_at=200 (20 µs into slot), sample_mode=capture+shift of observed[`uio0`], LSB-first} |
| 13 | BYTE | push_rx=1 + load_kind=literal 0 collect=1 (push completed byte to RX FIFO **and** re-arm collect) |
| 14 | SCALAR | LOOP L1 (alt→row 12, next→row 15) |
| 15 | SCALAR | END reason=0x01 (normal) — last row; **no NOP pad remains** (the TCLEAR row consumed the nominal pad) |

The 16 functional rows are a **structural estimate** from the core's primitive model
cross-checked against the G4 goldens — **not** confirmed by an assembled image, and they
**fill the entire 16-row image (no spare row)**. The implementation phase must confirm the
row count ≤ 16, the `next`/`alt` 4-bit reachability, and the tick budget by actual
assembly before any pass claim. Because the image is full, there is **no room** for the
tight per-WAIT bound refinement (which would need +2 rows → 18 > 16, §3.4); a fast
negative fault would require a single-direction case (which has row room) or re-selection.

Loop semantics: `LSET L1=N` runs the body N times (frozen RTL `g2_ac_scalar_decode.sv`:
`successor=(old_loop>1)?branch:next`, counter decremented on fire; matches G4 goldens
L1=16→16 bytes).

### 3.3 Independent data checks
- **TX data:** TB 1-Wire slave peer decodes the 2 command bytes from the pin
  (slot-by-slot) and compares to the expected command pattern: `0xCC` = **Skip ROM**,
  `0xBE` = **Read Scratchpad** (DS18B20 command codes; corrected — 0xBE is Read
  Scratchpad, not "recall"; to be confirmed against the pinned datasheet in the
  implementation phase).
- **RX data:** DUT RX FIFO (9 bytes) read back via the host `READRX` path; compare to
  the peer's preloaded 9-byte scratchpad pattern. The DS18B20 scratchpad is 9 bytes:
  [0] temp low, [1] temp high, [2] config TH, [3] config TL, [4] config (redundant),
  [5] count-remain (0xFF), [6] count-per-C (0xFF), [7] internal (0xFF), [8] CRC8 over
  bytes 0–7. The CRC8 (if checked) is computed by the **peer / independently-authored
  checker**, not the core.
- **Terminal:** `done=1, fault=0, reason=0x01`, `tx=2`, `rx=9`, `run_ticks` within the
  expected budget.
- **Fault path (negative):** a no-slave (no presence pulse) case must fault with
  `reason=0x11` (WAIT limit) bounded by the row-1 limit, retain safe pins — mirroring the
  G4.03 s7 stretch-timeout negative case. A stuck-slave (presence Low never releases)
  case faults the same way on the presence-end WAIT (row 4).

### 3.4 Pin-timing budget (nominal 20 MHz, 50 ns/tick)

**Timing source (TO-PIN).** The 1-Wire bus timing windows below are the standard
Dallas/Maxim 1-Wire specification values as implemented by the DS18B20 (reset 480–940 µs,
presence pulse 60–240 µs, slot 60–120 µs, write-1 master low pulse 1–15 µs, read sample
15–25 µs). **The normative source is NOT yet pinned:** the Microchip (formerly Maxim)
DS18B20 datasheet PDF must be fetched, extracted and hash-pinned in the implementation
phase — exactly as G1.02 pinned the UART/SPI/I2C sources (`docs/workloads.md` §2) —
before the tick budget is a *contract* rather than a *proposal*. Until then the values
below are a *proposal* from the standard windows, and the pulse widths / sample points
are chosen **inside** the windows (not at the min/max edges) so the ±100 ppm,
row-overhead and recovery margins are absorbed by the window slack (analysis below).
**No exact min/max value is committed.**

| Quantity | 1-Wire window | Chosen value (sketch) | Ticks @50 ns | Margin to window edge |
|---|---|---|---|---|
| Reset Low pulse | 480–940 µs | 700 µs (near-center) | 14,000 | +220 µs above min, −240 µs below max |
| Presence pulse (slave) | 60–240 µs | peer-driven (e.g. 120 µs) | 1,200–4,800 | peer-generated; bounded by the WAITs |
| Presence WAIT bound (master) | — | global LIMITABS 2 ms backstop (row 1) | 40,000 | see bounded-pulse analysis |
| Slot (write & read) | 60–120 µs | 120 µs (max slot = most slack) | 2,400 | +60 µs above min, at max |
| Write-1 master low pulse | 1–15 µs | 10 µs (near-center) | 200 | +9 µs above min, −5 µs below max |
| Read sample point | 15–25 µs | 20 µs (center) | 400 (200 into P1) | +5 µs above min, −5 µs below max |
| Per byte (8 slots) | — | 960 µs | 19,200 | — |
| **Total RUN (positive, worst)** | — | reset 700 µs + presence ≤500 µs + 11 bytes × 960 µs + row overhead (16 rows) | ≈ 235,000 (+ ≈ 300) | ✓ « 2,000,000 (100 ms), ~8× margin |
| TX bytes | — | 2 | — | ✓ ≤ 16 |
| RX bytes | — | 9 | — | ✓ ≤ 16 |
| Image rows | — | 16 functional (estimate) = 16, **no pad** | — | ✓ = 16 max (image full) |

**Margin analysis (±100 ppm, row overhead, recovery).**
- **±100 ppm.** At 20 MHz, 100 ppm = 1 tick per 50 µs. In the *simulation* the TB slave
  peer and the core share the same 20 MHz clock, so there is no master/slave ppm skew;
  ppm shifts all master-generated edges together vs. nominal. The binding margins are the
  *window* margins: the reset (700 µs) sits 220 µs above the 480 µs min and 240 µs below
  the 940 µs max, so a 100 ppm drift (70 ns over 700 µs) cannot push it out of window.
  The write-1 low pulse (10 µs) ends 5 µs before the earliest slave sample (15 µs); with
  ±100 ppm on both (≈1 ns each) the 5 µs gap holds. The read sample (20 µs) is centered
  in the 15–25 µs window with 5 µs on each side. So ±100 ppm is absorbed by the window
  slack.
- **Row overhead.** 19 ticks per row transition (≈14 µs over ~15 rows) is *between* rows,
  not inside a PHASE row, so it does not distort intra-slot timing (slot durations are
  fixed by the PHASE `duration` fields); it adds ≈14 µs to the total run, absorbed by the
  ~8× watchdog margin.
- **Recovery.** The pull-up recovery (DQ rising after the slave releases) is a physical
  RC effect, ideal in the pin model. The design absorbs it: the read sample is 20 µs into
  the slot (10 µs after the master releases at 10 µs), giving the slave + pull-up 10 µs
  to settle; the presence WAITs use a 10 µs `stable_ticks` debounce, long enough to
  reject a recovery glitch.

**Bounded-pulse WAIT check (the presence handshake).** The presence pulse is a *bounded*
Low: it starts (within a bounded delay after the reset release) and ends (after a bounded
duration). Two WAITs detect the start and the end, each bounded by the row-1 limit:
- **WAIT #3 (presence start):** `cond = observed[uio0]==0`, `stable_ticks=200` (10 µs
  debounce). A *legal* pulse: the slave pulls DQ Low within the delay window and holds it
  ≥10 µs ⇒ the condition is stable ⇒ WAIT #3 succeeds. A *no-presence* case: DQ stays
  High (pull-up), the condition never holds ⇒ WAIT #3 is held until the row-1 limit
  expires ⇒ **fault 0x11** (negative).
- **WAIT #4 (presence end):** `cond = observed[uio0]==1`, `stable_ticks=200`. A *legal*
  pulse: after the Low, the slave releases within the 60–240 µs pulse duration ⇒ DQ High
  is stable ⇒ WAIT #4 succeeds ⇒ handshake complete, master proceeds to the command
  bytes. A *stuck-slave* case: DQ stays Low ⇒ WAIT #4 is held until the limit ⇒ **fault
  0x11** (negative).
- **Why the master must wait for the end (WAIT #4):** the command bytes follow
  immediately after the presence; starting them while the slave still holds the presence
  Low would desynchronize the slave's slot state machine (and mask the master's Low for a
  write-0 first bit). WAIT #4 guarantees both sides are in the command phase.
- **LIMITABS semantics (RUN-WIDE) and the TCLEAR disarm (blocker fix).** LIMITABS (op
  `5'h11`) sets `L` and `limit_valid=1` (`g2_c128.sv:402–403`). The limit is **RUN-WIDE**:
  it faults `0x11` whenever `running && limit_valid && Now >= L`
  (`g2_c128.sv:358–360`) — **not** only while a WAIT is held. A successful WAIT does
  **not** clear `limit_valid` (the `5'h14` path, `g2_c128.sv:405–409`, only updates
  `wait_seen`/`wait_count`); only **TCLEAR** (op `5'h13`) with `arg[1]=1` clears it
  (`g2_c128.sv:404`). **Consequence (the blocker):** without a disarm, the row-1
  40,000-tick (2 ms) limit would fault `0x11` at 2 ms **even in the ~235 k-tick positive
  run** (which runs well past 2 ms). **Fix:** row 5 is a **TCLEAR (`arg[1]=1`)**
  immediately after the successful presence handshake (WAIT #4), which clears
  `limit_valid` and disarms the run-wide limit before the command bytes run. This
  consumes the nominal NOP pad row, so the image is now **16 functional rows with no
  spare** (§3.2). (The G4.03 I2C goldens use the same single-`LIMITABS`-bounds-the-WAIT
  pattern, e.g. 100,000 ticks; their positive runs end *before* the limit, so they need
  no explicit TCLEAR — our longer bidirectional run does.) A *tight* per-WAIT bound
  (no-presence fault at ≈300 µs) remains the correct refinement — stamp (`stamp=1` ⇒
  `E=Now`) then `LIMITEVT(N)` (`L = E + N`) before each WAIT — but that costs **+2 rows →
  18 > 16** and is **not** in the selected (full) 16-row case; it would need a
  single-direction case (which has row room) or re-selection.

**Explicit limitations (carried in the package, not footnotes).**
1. **The draft 120 µs slot is EXACTLY its own quoted max — no slow-clock or
   inter-byte overhead margin.** The slot is set to the 120 µs maximum of the 60–120 µs
   1-Wire window. Because the slot is the *maximum*, there is **no downward margin**
   against a slow core clock, and because consecutive slots back-to-back with only the
   ~19-tick row overhead between bytes, there is **no inter-byte recovery margin** baked
   into the slot itself. The ±100 ppm analysis in this section assumes the nominal 20 MHz
   clock; a slower clock (or added per-byte overhead) would push the slot above 120 µs,
   out of the 1-Wire window. This is a **limitation of the draft sketch**, to be resolved
   by the implementation phase against the pinned timing source (which may specify a
   slower nominal slot, e.g. 60 µs, with different margins).
2. **The 20 µs read sample point is NOT qualified against a pinned manufacturer source
   (TO-PIN).** The 20 µs read sample (center of the 15–25 µs window) and the 10 µs
   write-1 low pulse are *proposals* from the standard 1-Wire windows, **not** values
   qualified against the pinned DS18B20 datasheet. Until the normative source is
   fetched/extracted/hash-pinned in the implementation phase (see the TO-PIN note above),
   these sample/pulse values — and therefore the read/write data-integrity margins — are
   **unqualified**. The ±100 ppm margin analysis is only as strong as the source it
   quotes.

### 3.5 TB peer + checker (sketch)
- **TB peer (1-Wire slave):** on RUN entry, after the master's reset Low + release, assert
  the presence Low for the programmed 60–240 µs; then, per slot, sample the master's bit
  at 15–25 µs (write direction) or drive the response bit (read direction) with the
  programmed scratchpad/ROM pattern; emit a decoded-byte log line.
- **Independently-authored checker** (re-parses `native.log` + `trace.vcd` from scratch,
  no shared state with the TB/generator — per `evidence/G4/g40*/tb/check_g40*.py`):
  (i) every response frame CRC ok; (ii) per-run terminal `done/fault/reason/tx/rx/ticks`;
  (iii) peer-decoded TX command bytes vs pattern; (iv) DUT RX readback vs peer pattern
  (+CRC8 in the checker); (v) independent VCD decode of `uio0`: reset-Low window ∈
  [480,940] µs, presence window ∈ [60,240] µs, each slot ∈ [60,120] µs, write-1 low pulse
  ∈ [1,15] µs, sample placement ∈ [15,25] µs; (vi) post-stop pin release
  (`oe=0, raw=11111111`, not running, no alert); (vii) negative case: no-presence ⇒
  `reason=0x11` bounded by the limit.

## 4. What this selection does NOT do
- No RTL change, no synthesis, no STA, no simulation, no board/Glasgow access
  (owner-reserved), no gate pass, no publication. All of that belongs to the later
  implementation phase (downstream of G5.04 closure) under separate authorization.
- Does not change G4.07 freeze status, the B17 baseline, or any requirement state.
- Does not claim 1-Wire is implemented or verified — only *selected* and *sketched*.

## 5. Risks and unknowns
1. **Not organizer-named (principal risk).** 1-Wire is not in the announcement's
   "JTAG, SWD, PS/2, CAN bus" example list. Mitigation: the REQ-024 text (selection
   authority) imposes no such restriction and 1-Wire is at least as clearly distinct as
   any named example; PS/2 and JTAG are documented ready re-selection alternatives under
   the same authorization (objection ⇒ new selection, per §0).
2. **Timing source TO-PIN (normative).** §3.4 uses the standard Dallas/Maxim 1-Wire
   windows with the pulse widths / sample points chosen *inside* the windows (not at the
   min/max edges) and a ±100 ppm / row-overhead / recovery margin analysis, but **no
   exact min/max value is committed** and **no normative source is pinned yet**. The
   Microchip DS18B20 datasheet PDF must be fetched, extracted and hash-pinned in the
   implementation phase (as G1.02 did for UART/SPI/I2C, `docs/workloads.md` §2) before
   the tick budget is a *contract* rather than a *proposal*. Web search and direct
   datasheet fetch were unavailable at analysis time (no Serper key; Microchip 403;
   Maxim read-timeout), so pinning is deferred to the implementation phase by design.
3. **Row-count is a structural estimate, not an assembled/verified fact.** The 16/16-row
   fit (16 functional rows, **no pad**, §3.2 — including the TCLEAR row required to
   disarm the RUN-WIDE LIMITABS) is from the core's primitive model cross-checked
   against the G4 goldens; it must be confirmed by actual assembly (row count,
   `next/alt` 4-bit reachability, tick budget) before any pass claim. The bidirectional
   case **uses the entire 16-row image**, so there is no room for a tight per-WAIT bound
   (which would need +2 rows → 18 > 16, §3.4); if a fast negative fault is required,
   fall back to a single-direction case (write-only ≈9 rows / read-only ≈10 rows, which
   have room) or re-select PS/2/JTAG.
4. **RUN-watchdog vs device conversion.** A full DS18B20 *convert-then-read* needs a
   ~750 ms conversion wait > the 100 ms single-RUN watchdog, so the selected case reads a
   **preloaded** scratchpad/ROM (the 1-Wire *link* protocol — reset/presence/command/data
   slots — is what is demonstrated; the ~750 ms conversion is a device application-layer
   operation out of scope for one RUN). A multi-RUN convert+read is possible but is not
   the selected acceptance case. Disclosed, not a defect.
5. **Open-drain rise via external pull-up** is assumed (4.7 k, as in all G4 evidence) and
   is a pad/board property, not a core property (REQ-020: no pad-level silicon claim is
   made; all speeds are simulated at the internal 20 MHz clock).
6. **Peer models the slave.** The TB 1-Wire slave is a checker peer (like the G4 UART/SPI/
   I2C peers); it establishes protocol behavior in simulation, not physical 1-Wire device
   conformance. Physical plausibility on the 8/8/8 set is argued, not measured.
7. **Loop-semantics dependence.** The plan relies on `LSET L1=N ⇒ N iterations` (verified
   against the frozen RTL decode and the G4 goldens). The implementation phase must re-
   confirm this against the assembled image behavior before relying on the row budget.

## 6. Verdict
**Select 1-Wire — PROVISIONAL, pending owner ratification of the specific choice** — as
the REQ-024 held-out protocol, to be implemented in a later phase on the identical frozen
B17 RTL/loader as a single-RUN bidirectional reset/presence + 2-write + 9-read
transaction (16 functional rows = the full 16-row image, **estimate**, no pad; ≈235
k-tick budget), independently checked (data + pin timing + terminal + negative
no-presence/stuck fault), with the TCLEAR row that disarms the RUN-WIDE LIMITABS after
the presence handshake. **PS/2** and **JTAG** are documented ready alternatives should the
owner object (objection ⇒ re-selection). This is a **PROVISIONAL** selection and plan
sketch under the 2026-11-25 blanket authorization — **no implementation, no simulation,
no gate pass** has occurred, and **no owner ratification of the specific choice has been
recorded**.
