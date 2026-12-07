# Checker-qualification + run-card report — r1 revision of the D07-v2 GA3 single-capture oracle (2026-12-07, offline, records-only)

**Basis:** advisor "fpga chip js" review of first-execution proposal 283206d: **not approved for native execution as submitted**; delegated approval on behalf of the owner for **one offline checker-qualification and run-card follow-up** at a quiet single-writer handoff. This report is that follow-up. **No native execution, no compile, no vvp, no candidate execution, no other workloads, no HDL/baseline edits, no hardware, no push, no disclosure.**

## 1. Handoff preconditions (verified)

- Tracked HEAD = `283206da0885cd2929fe1634b6a21b750060f595`; tracked tree clean (only the two known untracked `build/` dirs from earlier watchdog work).
- Single writer: no active subagents (all 21 listed subagents are completed/error, historical; no running).
- Input pins match: saved B17 GA3 capture `trace.vcd` `246e9e90f6a41500b…`, `native.log` `1ba2ea618099a614…`, `scenario.json` `d91c33d830edfe84…` (full SHAs in `positive-control/capture-pins.json`); D07-v2 6-file compile set and GA3 image pins unchanged from the proposal.

## 2. Defects in the rejected oracle `check_gapA_d07v2.py` (SHA `0751a998…`, preserved, not modified)

All four advisory line references confirmed by read-only inspection:

1. **L128–150** — OE/ALERT search started at bench start (`T0_NS`), not the measured RUN window.
2. **L158–171 (G2)** — checked only the instant before ALERT, not continuous peer-low / sampled-SCL-low through the wait.
3. **L81–84 (`val_before`)** — `bisect_right(ts, t−1)` excluded the last 1 ns in a 1 ps VCD (off-by-one; not strict pre-edge).
4. **L182–184 (G7)** — double-subtracted the RUNSTART tick from an already run-relative value (B17: 22537−22000 = 537, not 537−1125 = −588).

Structural findings applied as well: the result must be **bound to the pinned stimulus** (frame indices vs scenario frame items, CRC command acceptance, per-frame status codes) and **adjudicated with the fixture ABI** (`docs/interfaces.md` STATUS payload: `[0] OK; [1] state; [2] flags; [3] execution_reason; [4] sticky_host_error; [5:6] committed/loading image length; [7:8] accepted image bytes; [9] initialized_TX; [10] consumed_TX; [11] armed_RX; [12] initialized_RX; [13:16] elapsed_RUN_cycles`; state codes EMPTY=1 … DONE=6 STOPPED=7 FAULT=8; flags bit0 image-valid, bit1 tx-armed, bit2 sticky-host-error, bit3 partial-RX), **not by importing B17 payload constants**. WAITEND is recorded as **bench debug**; the settled host observation is the **post-STOP STATUS frame** (the stimulus issues framed STOP `0x7F` after the fault, then STATUS; per ABI, STOPPED retains last-run counts/reason).

## 3. r1 design (separately named, hashed: `check_gapA_d07v2_r1.py`, final SHA-256 `95712e18730d4d2c8042fff55695698c1f0b1d3be58af4ee587f803bc67faca3`)

- Exact integer-ps VCD ticks (1 ps timescale); strict pre-edge = last event **strictly before** t (`bisect_left`); value-at = last event ≤ t.
- **RUN window** [measured RUNSTART tick, $finish] — justified: the run is the only executing interval; load/protocol/stop-phase events are excluded.
- **W1**: T* = unique SCL OE[0] 1→0 in window with peer actively driving low (strict pre-edge). **W4**: exactly one ALERT rise in window; **ALERT − T* = 22,000 × 50 ns exactly** (raw delta). **W5**: **continuity** over the open interval (T*, ALERT): sampled SCL low and peer holds low at **every** instant (value-at T* + every in-interval event + strict pre-edge at ALERT). **W6**: peer released at the ALERT timestamp. **W7**: 0 STRETCHEND, 1 PEERABORT.
- **Stimulus binding (S)**: image bytes exact (224 B / CRC 0x805F / SHA pinned); frame indices exactly 0..n−1 vs the pinned scenario (n=22); every response CRC-ok (command acceptance); every frame status S_OK; BUDGET records exact; pinned `expect.status_frames` decoded and compared.
- **Terminal/host (T)**: WAITEND bench-debug fields recorded (fault=1, reason=11, …); framed STOP (op 0x7F) response S_OK; settled post-STOP STATUS frame: len=16, CRC-ok, decoded via the ABI — assert state=STOPPED (0x7), execution_reason=0x11 (pinned by scenario + image), sticky_host_error=0, consumed_TX=1; record (not assert) flags/dlen/acc/initialized_TX/armed_RX/initialized_RX/elapsed_RUN_cycles; consistency: STATUS elapsed_RUN_cycles == WAITEND.ticks; WAITEND.ticks == ALERT tick (run-relative) + 1; PIN probe released (oe=00 val=00 raw=11111111), run=0, alert=1 (sticky).
- **I1 [inferred, not directly observed]**: E = WAITEND.ticks − 22,000 (single subtraction, run-relative); L = WAITEND.ticks; E_rel vs T*_rel recorded.
- **No B17 absolute constants anywhere** (no 83,075 ns, no grid 536, no 22537).

## 4. Qualification findings (first-outcome rule — all checker-side, none a B17 or candidate RTL result)

Per the delegated instruction, the **first checker outcome on the saved trace** is recorded, and any failure is a **qualification finding**:

| build | SHA-256 (first 8) | outcome on saved capture | finding (checker-side) |
|---|---|---|---|
| first | `c81f2b41` | FAIL at `R-run` (runstart not found) | log-line regexes `RS/WE/PIN` missing `re.M` |
| second | `593932e9` | crash `KeyError: 'le'` | timescale unit parsed from the wrong line (VCD puts `1ps` on the line after `$timescale`) |
| third | `e3080971` | crash `TypeError` | VCD event lists returned (time,value) tuples where values were used |
| fourth | `6e96c245` | crash `NameError` | bare `t` in edge list-comprehensions (leftover binding) |
| fifth | `5ab35f48` | FAIL at `W7` (PEERABORT counted 0) | `PA`/`STE` count regexes also missing `re.M` |
| **final** | **`95712e18`** | **PASS (rc=0, 28/28 predicates)** | — |

All five intermediate builds preserved in `build-chain/` (non-executable `.py.txt`); the first-build outcome is reproduced in `positive-control/stdout-firstbuild.txt`.

## 5. Acceptance results (advisor's acceptance bar)

| # | requirement | result |
|---|---|---|
| 1 | Saved single GA3 positive reproduces 22,000 edges and expected terminal/host observations | **PASS**: rc=0, 28/28 predicates; delta = 1,100,000,000 ps = 22,000 × 50,000 ps exactly; T* = 83,075,000 ps (recorded); terminal: STOP accepted, settled STATUS state=STOPPED reason=0x11 consumed_TX=1, elapsed==WAITEND.ticks, PIN released + alert sticky (`positive-control/verdict.json`) |
| 2 | Independently changed expiry edge fails with the intended reason | **PASS**: `n1` — alert rise shifted +1 core edge → **W4 FAIL** (delta = 22,001 periods); collateral W5/W6/T5 consistent with the counterfactual |
| 3 | Intervening SCL high (or peer release) fails with the intended reason | **PASS**: `n2` — one-tick sampled SCL-high blip mid-wait → **W5 FAIL only** (continuity violation at 633,075,000 ps) |
| 4 | Bad terminal/status evidence fails with the intended reason | **PASS**: `n3` — terminal STATUS resb[1] corrupted → **T3 FAIL only** (decoded execution_reason 0x12 ≠ 0x11) |

Saved B17 control tests the checker, not D07-v2 or candidate GA4. Negative inputs and verdicts preserved distinctly under `negative-controls/` (derived in bounded scratch; original capture untouched — re-verified by hash before each run).

## 6. Erratum reading correction (recorded)

Advisor: the erratum's phrase "timing/electrical behavior is re-verified by gated native runs" should be read as **digital modeled timing only**; **no physical/electrical carry-forward or closure**. Recorded here; `erratum-qualifications-2026-12-07.md` (commit 18b1457) preserved unmodified.

## 7. Boundary

No native execution of any kind; both B17 captures and both prior commits (`18b1457`, `283206d`) preserved; the rejected `0751a998…` source preserved; no HDL/baseline edits; no push/disclosure; no gate changes, no C3, no installation, no re-freeze, no release. **The combined-transfer attempt remains conditional and unspent; G5.01 acceptance held.** `goal.complete()` not called. Returned for **separate execution review** with the run card (`run-card.md`).
