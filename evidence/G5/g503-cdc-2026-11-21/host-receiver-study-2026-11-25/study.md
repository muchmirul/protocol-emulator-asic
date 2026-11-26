> **SUPERSEDED VERDICT (2026-11-25).** The overall feasibility verdict in this file (`structurally feasible and contract-conformant on paper … adopt`) is **not adopted**. The canonical result is [verdict-qualified-2026-11-25.md](verdict-qualified-2026-11-25.md): (1) LEN>24 immediate-blocking failure per docs/interfaces.md:79 (study.md §2.6/§3.8 accepts one extra nibble after an invalid LEN; discarding is not equivalent to never accepting); (2) the §3.5 STOP/final-ACK host rule has no governing contract citation. The study stands as a **negative/qualified paper result**: unmeasured analysis, no timing closure, no implementation authority, no gate change. This file is preserved unedited as the worker's record (banner added by the orchestrator).

# Paper study: host receiver for the B17 host input timing shortfall

**ID:** `G503-D07-host-input-timing` · **Date:** 2026-11-25 · **Baseline:** frozen B17 `57c21a7cb1eef068f5973191520fc33b270c0293` (`baseline-hw-v0.1`).
**Kind:** paper-only design study. **No RTL, no synthesis, no STA, no simulation, no board test, no timing exception** was performed in this study. Nothing here is an implemented or verified revision.
**Status:** planned (design) · verified (hashes of cited sources; cycle-level derivation against the frozen RTL) · not attempted (any measurement) · not accepted (owner review pending).

Decision brief: `evidence/G5/g503-cdc-2026-11-21/host-timing-decision/proposal.md` (SHA-256 `477c73923ad7ea318f7ca93415f5d69ab1792079fe0d484134f6eb4b450967cf`). This study produces exactly the four deliverables named there, for the option "Authorize the host receiver study only": one paper design that accepts the complete request nibble and its valid/ready decision together and dispatches the expensive work from the latched input, compared against B17, with a feasibility verdict for owner review.

## 0. Inputs and cited baseline facts

All seven B17 RTL files were re-verified byte-for-byte against `evidence/G4/g407-freeze-20261118/freeze-manifest.json` (`sets.rtl_and_reviewed_semantics.files`) before use (full hashes in `tracking-receipt.json`; all seven match). The study analyzes `g303_nibble_host.sv` (SHA-256 `5d9b29037c153e718d553506e7579ceac16d752f86402f229dcf5d8472181e10`, 660 lines, frozen B17) plus the reports linked by the decision brief.

### 0.1 Baseline timing facts (cited, not re-derived)

| Fact | Source |
|---|---|
| 28 of 42 input-setup checks exceed 10 ns at the macro; all 42 signed hold checks fit 5 ns. Largest setup: slow rising `ui_in[0]` = 36.19862 ns (26.19862 ns more than offered). Slow `H_VALID` 10.21850/10.26995 ns (rising/falling); slow physical `STOP` 11.14453/11.72214 ns; `R_READY` fits at all three corners. | `host-input-budget/report.md` |
| No fixed capture-clock offset Δ exists: it would need Δ ≥ 26.19862 ns (slow setup) and Δ ≤ 5.75185 ns (fast hold) simultaneously; intersection empty by 20.44677 ns. Even per-corner it is empty at typical and slow. | `host-input-clock-shift/report.md` |
| The final request nibble completes the frame-CRC comparison and selects the rolling image-CRC update (`img_crc[3]` is the reported endpoint). Slow pin-to-D on that path: 39.141719 ns (112 combinational cell arcs; 16+31 XOR/XNOR arcs). The CRC assignment is on the dispatch edge. | `host-write-crc-path/report.md` |
| All 336 clk→`uo_out` macro delays < 15 ns (largest 12.12635 ns, slow, data[0] rising, 300 fF). Macro boundary only; installed pads/package/board not established. | `host-output-budget/report.md` |
| 20 ns high / 20 ns low package clock widths: missing qualification, not an observed violation. Assumed source waveform 24.997499/24.997500 ns. | `clock-pulse-width/report.md` |
| Installed slot identity unknown (no public shuttle slot matched); REQ-019 open. | `slot-identity/report.md` |

### 0.2 Contract facts (cited from `docs/interfaces.md`, rev 0.1)

- Clock 20,000,000 Hz ±100 ppm (50 ns nominal period; the retained P&R model uses 49.9950005 ns). Package-level budget: input setup **10 ns**, input hold **5 ns** around each rising edge; outputs valid within **15 ns** of the generating rising edge; clock high/low each **≥ 20 ns**. "Do not place independent synchronizers on individual nibble bits."
- At rising edge k a request nibble transfers exactly when pre-edge `H_VALID && H_READY` are 1; a response nibble transfers exactly when pre-edge `R_VALID && R_READY` are 1. The producer holds valid and data stable until a transfer; valid may remain high across consecutive transfers with the next nibble presented after the preceding edge. The receiver may pause between nibbles. Low nibble first; little-endian multibyte.
- One request outstanding. After its last nibble, `H_READY=0` until its response drains; `H_READY` rises no earlier than the cycle after the final response transfer. `R_VALID` and response data remain stable under backpressure. Invalid output data when `R_VALID=0` is driven to zero.
- 65,536 consecutive rising edges without progress block the link; a blocked link deasserts both ready/valid, accepts only physical STOP or reset, and does not guess a new frame boundary. A response timeout in START_PENDING cancels the pending start and enters STOPPED while the link stays blocked.
- First response-valid after the last request nibble: **16 cycles** (DISCOVER/STATUS/BEGIN/ARM/READ/RECOVER/START/STOP and ordinary rejections), **256** (WRITE_IMAGE), **512** (COMMIT). "These are implementation requirements, not measured latencies." Image CRC accumulates while ordered blocks are accepted. START does not execute until its complete success response has been accepted. A sane frame is fully received and CRC-checked before any mutation. `LEN>24` blocks the link immediately with no promised response.
- STOP is a synchronous, active-high level, independent of frame parsing and execution; a damaged frame or stalled program cannot prevent it. Host retries are not automatically idempotent: on a lost response the host issues STOP/recover/reload.

### 0.3 Out of scope (stated, not addressed)

- B17's separate mapped reset/deselect/STOP defect (D07): in the mapped B17 macro all 5,611 flop reset pins are tied high; protocol OE release takes the second sampled edge; the 4-edge host-ready hold differs from the specified third-edge ready (`mapped-reset/report.md`, `d07-reset-stop-2026-11-21/proposal.md`). **This study does not claim to fix it.** The paper design keeps the reset/deselect structure of B17 unchanged.
- Installed-pad, selector, package, board-skew, and clock-width qualification (REQ-019/REQ-020) remain independent open items.
- The UART TX16 decision, P1 retry, Glasgow C3 access, waivers, and G5.04 are untouched by this study.

## 1. The paper design (one design)

**Intent (per the decision brief):** accept the complete request nibble and its valid/ready decision together, then do the expensive dispatch work from the latched input. The frozen B17 puts the whole tail of the frame — byte completion, the 16-bit frame-CRC comparison, the opcode/length/state case decode, and the rolling image-CRC extension — on the combinational path *from the input pin* at the final-nibble edge (the 39.141719 ns pin-to-D slow path, ending at `img_crc[3]`). The paper design moves that tail one edge later so it starts from a register instead of a pin, and it registers STOP so no pure input→output path remains.

### 1.1 New storage (7 bits)

| Register | Bits | Role |
|---|---:|---|
| `nib_r[3:0]` | 4 | The accepted request nibble (all four bits together), written on the acceptance edge, consumed one edge later. |
| `accept_r` | 1 | The valid/ready decision for `nib_r`, latched on the same acceptance edge: `accept_r <= (H_VALID && hready)` at the edge. Tells the parser one edge later that `nib_r` holds an accepted nibble. |
| `frame_pending` | 1 | Set when the nibble accepted at this edge is the frame-final nibble (the high nibble of the CRC_HI byte), identified by the final-position lookahead of §1.3; keeps `H_READY=0` from that acceptance edge until dispatch, so one-outstanding holds even though the CRC verdict is one edge late. |
| `stop_r` | 1 | Latched physical STOP. Replaces the raw `ui_in[6]` in the `H_READY`/`R_VALID` output expressions, removing the pure combinational input→output path. The STOP abort branch itself still uses the raw pin, so B17's abort epoch (first stable edge) is preserved exactly. |

No new output registers: `H_READY` and `R_VALID` remain combinational outputs of registered state, as in B17 (so the 15 ns output budget applies from the generating clock edge, as it does today).

### 1.2 Edge behavior

At every rising edge e (non-reset), in priority order:

1. **Sampling (unconditional):** `stop_r <= ui_in[6]`; `accept_r <= ui_in[4] && hready_pre_e`; if that same product is 1, `nib_r <= ui_in[3:0]`; and `frame_pending` is set by the final-position lookahead of §1.3 (cleared on dispatch, STOP, reset). These are the only paths from host input pins: four data bits into a register input, two small control cones, one direct register input.
2. **Reset** (`rst_n`/`ena` low): top priority, unchanged from B17; additionally clears `nib_r`, `accept_r`, `frame_pending`, `stop_r`.
3. **Physical STOP** (raw `ui_in[6]` at the edge, B17's branch condition verbatim): unchanged abort semantics (clear parse/response/action, `core_stop`, STOPPED, image/arm invalid); additionally clears `accept_r` and `frame_pending` so the latched-but-uncommitted request is never consumed.
4. **No-progress timer:** unchanged (`np_cnt`, K = 65,536, reset by `req_accept`/`resp_accept` edge events — the same events B17 uses); the block additionally clears `accept_r`, so a latched nibble never survives a block (§3.7).
5. **Request parser:** the B17 FSM, consuming `nib_r` one edge after acceptance, gated by `accept_r`. Byte completion uses `byte_done = {nib_r, cur_byte[3:0]}` instead of `{ui_in[3:0], cur_byte[3:0]}`. Every other byte operation (opcode/length capture, payload storage, per-byte CRC extension, `LEN>24` block, dispatch edge) is B17's code with that substitution.
6. **Dispatch edge:** `disp_edge = accept_r && parsing && (nib_phase == 1) && (fbyte == 5'd3 + f_len)` — B17's `disp_edge` with `req_accept` replaced by `accept_r` and the nibble taken from `nib_r`. On it, the frame-CRC comparison, response load, action start, and (for WRITE) the rolling image-CRC extension all execute, one edge after B17's, starting from `nib_r` and registered payload instead of from the pin. It also clears `frame_pending` (which the lookahead set one edge earlier).
7. **Response transfer, action engine, core interface:** unchanged from B17 (the response advance uses `R_READY` at the edge exactly as B17 does — see §1.4).

### 1.3 Why the dispatch must move an edge, and why that is safe

The CRC comparison, which B17 performs combinationally from the pin on the final-nibble edge, is performed from `nib_r` on the next edge. Either outcome (OK dispatch or BAD_CRC response) starts a response and clears `frame_pending`, so `H_READY` never stays low for an unbounded time and no second frame can be accepted in between (one-outstanding is preserved by the position predicate, not by the verdict).

**The final-position lookahead.** One subtlety: at the acceptance edge of the final nibble, B17's raw final-position predicate (`parsing && nib_phase == 1 && fbyte == 3 + f_len` on pre-edge state) does **not** identify it in back-to-back transfer. The final nibble N_L (high nibble of the CRC_HI byte) is consumed one edge after acceptance; in back-to-back, the low nibble of the final byte N_{L−1} is consumed *at* N_L's acceptance edge, so the pre-edge state at that moment still has `nib_phase = 0` (the phase-1 state is only reached after N_{L−1} is consumed, on that same edge). A naive copy of B17's predicate would therefore miss the final nibble, leave H_READY high, and let a new frame's first nibble be accepted on the dispatch edge — a one-outstanding violation with a silently dropped nibble.

The lookahead determines, at the acceptance edge e, whether the nibble being accepted now will be the high nibble of the final byte, from registered state only:

```
final_pos(e) = req_accept(e) && parsing && (fbyte == 5'd3 + f_len)
             && ( (nib_phase == 0 && accept_r)            // back-to-back: the final byte's low
                                                          //   nibble sits in nib_r, consumed at e
               || (nib_phase == 1 && !accept_r) )         // after a gap: the final byte's low
                                                          //   nibble was already consumed
```

Reasoning. The state `{nib_phase=0, fbyte=i}` is entered after consuming byte i−1's high nibble, so the next consumed nibble is byte i's low nibble; if `accept_r=1` that low nibble is in `nib_r` (consumed at e) and the nibble accepted at e is byte i's high nibble. The state `{nib_phase=1, fbyte=i}` is entered after consuming byte i's low nibble, so the next consumed nibble is byte i's high nibble; if `accept_r=0` (a gap) that high nibble is exactly the one accepted at e. In both cases the nibble accepted at e is the high nibble of byte `fbyte`, hence frame-final iff `fbyte == 3 + f_len`. The predicate does not fire on the final byte's low nibble (in that case the accepted nibble is a low nibble, in either sub-case) and never fires when `parsing=0` or when a response is active (then `hready=0`, so `req_accept=0`). Edge tables with and without a gap are in §2.6.

**Delayed LEN>24 block.** The `LEN > 24` check runs on byte 1's high nibble at its *consumption* edge, which is one edge after its acceptance edge (B17 blocks on the acceptance edge). Consequence: in the paper design the link blocks one edge later, and during that one edge H_READY is still high, so one extra request nibble may be accepted; it is latched, then discarded by the block (the link stays blocked, no dispatch, no response, no commit). The lifetime bound shifts by one edge (B17: block within F+3K; paper: within F+3K+1, K = 65,536). No frame can reach its final nibble in this case, so the lookahead never fires for such a frame.

**Why the dispatch must move an edge, and why that is safe (summary).** `frame_pending` deasserts `H_READY` at exactly B17's epoch (the final-nibble acceptance edge) via the lookahead, even though the CRC verdict lands one edge later; the dispatch and the verdict then run from `nib_r` on the next edge, one edge after B17, with no host-visible difference in the H_READY schedule.

### 1.4 Deliberate non-changes and their reasons

- **`R_READY` stays an edge-synchronous input** (not latched). The response-nibble advance must happen on the same edge as response acceptance; latching it and advancing one edge later would re-present the same nibble to the host (double transfer) and corrupt the byte. B17's `R_READY → AND(rvalid) → rbyte D` path already fits 10 ns at all three corners, so nothing is gained by registering it.
- **The STOP abort branch keeps the raw pin** (B17's branch condition). The abort is a control decision that must keep B17's first-stable-edge epoch. Only the *outputs* use `stop_r`, which removes the combinational input→output path without changing when the abort lands.
- **The parser, CRC, action engine, response RAM, no-progress timer, reset structure, and core interface are unchanged.** The paper design is a minimal-diff receiver change: 7 new bits and a one-edge shift of the request-side tail.
- **No per-bit synchronizers** (the four nibble bits are latched into one register group at one edge, preserving multibit coherence, as the contract requires) and **no host guard cycle** (the host contract, including back-to-back transfers and the 10/5 ns windows, is unchanged; the device may pause between nibbles, which it already does during responses).

### 1.5 What the host input boundary becomes

| Pin | B17 path (failing set at slow) | Paper path |
|---|---|---|
| `ui_in[0..3]` (data) | pin → byte completion → 16-bit CRC compare → case decode → `crc16_ext` → `img_crc D` (the 39.141719 ns pin-to-D slow path; worst setup 36.19862 ns) | pin → `nib_r D` (a 4-bit register input) |
| `ui_in[4]` (H_VALID) | pin → `req_accept` → parse-register D's and `disp_edge`-gated dispatch D's (slow 10.21850/10.26995 ns) | pin → `accept_r D` (2-input AND with `hready`), `frame_pending D` (AND with `hready` and position terms), `nib_r` select, `np_cnt` reset (B17 has the same last term) |
| `ui_in[5]` (R_READY) | pin → AND(`rvalid`) → `rbyte D` (fits at all corners) | unchanged (with `rvalid` now built from `stop_r` instead of the raw pin) |
| `ui_in[6]` (STOP) | pin → `H_READY`/`R_VALID`/data-gating (pure combinational input→output) + branch select → state D's (slow 11.14453/11.72214 ns) | pin → `stop_r D` (direct register input) + branch select → state D's (B17-equivalent) |

**Residual combinational paths from the four control/data groups: none reach an output.** Every `uo_out` bit is driven from registered values (`resp_ram`, `rbyte`, `action_done`, `resp_active`, `link_blocked`, `stop_r`, `frame_pending`, `up`, core status). The only input-started paths left are the register inputs listed above. A new register alone is not a timing proof: whether these seven register/control inputs meet 10 ns setup / 5 ns hold at the macro boundary is a measurement, and this study does not measure it (no STA authority). That measurement is the go/no-go check of §5.

## 2. Deliverable 1 — the acceptance boundary

Notation. A request frame has P payload bytes (0–24): bytes OPCODE, LEN, PAYLOAD[P], CRC_LO, CRC_HI, i.e. 4+P bytes = 2(4+P) nibbles, low nibble first. **T** = the rising edge that accepts the frame's final nibble (the high nibble of CRC_HI). A response has L result bytes (0–23): 5+L bytes = N = 2(5+L) response nibbles. **T_R** = the edge of the final response transfer (host accepting every edge; the final nibble may be held longer by `action_done`). K = 65,536.

### 2.1 What the host sees before each rising edge (back-to-back request nibbles)

Before edge k (last 10 ns), the host must hold nibble k and H_VALID stable (setup); it may change them again from +5 ns after edge k, a 35 ns window at the 50 ns contract period (34.995 ns at the model's 49.9950005 ns period). The device's inputs to the host in that window are:

- **H_READY (`uo_out[4]`):** stable — it is updated only within 15 ns after the generating rising edge k−1 (the 15 ns output budget), long before the 10 ns pre-edge k window opens. H_READY is 1 between frames and 0 from the final-nibble edge until the response drains (both designs, §2.4).
- **R_VALID / response data:** 0 during a request phase.

So the host's per-edge decision is unchanged from B17: transfer nibble k iff pre-edge `H_VALID && H_READY = 1`. Back-to-back means valid stays high and each next nibble appears after the preceding edge; nothing in this design changes that.

### 2.2 What counts as one accept

Exactly one 4-bit nibble per rising edge, transferred iff pre-edge `H_VALID && H_READY` are 1 (contract §3; B17 lines 127–136 `req_accept = hvalid && hready`). In the paper design that decision is latched together with the nibble at the same edge: `nib_r` gets the four bits and `accept_r` gets the valid/ready product. The nibble is then consumed by the parser at the next edge. Nothing else counts as an accept: no multi-nibble transfer, no transfer without both terms, no transfer on STOP/reset edges (the stop/reset branches take priority and the accepted nibble, if any was latched that edge, is discarded, §3.5).

### 2.3 Where the nibble and its control are held

| Item | B17 (frozen) | Paper design |
|---|---|---|
| Request nibble, low half | `cur_byte[3:0]`, written on the acceptance edge (nibble phase 0) | `nib_r[3:0]` (complete nibble), written on the acceptance edge |
| Request nibble, high half | combinational `byte_done` on the phase-1 edge, feeding CRC compare and dispatch | `nib_r[3:0]`, read by the parser one edge later |
| Frame state | `parsing`, `nib_phase`, `fbyte`, `cur_byte`, `f_opcode`, `f_len`, `f_payload[0:23]`, `crc_acc`, `crc_lo` | unchanged |
| H_VALID | not held; raw pin read at every edge | `accept_r` (latched valid/ready decision) |
| R_READY | not held; raw pin read at every edge | unchanged (edge-synchronous, §1.4) |
| STOP | not held; raw pin read at every edge (and in outputs) | `stop_r` for outputs; raw pin for the abort branch |
| Response | `resp_ram[0:29]`, `rbyte`, `resp_active`, `resp_len`, `action_done` | unchanged |

### 2.4 When H_READY may deassert

`hready = up && !link_blocked && !resp_active && !frame_pending && !stop_r` (paper; B17 differs only in `!wire_stop` for `!stop_r && !frame_pending`). H_READY may deassert when: reset not yet released (`up`=0, the 4-edge hold, unchanged); a response is outstanding (`resp_active`); the accepted nibble was identified as frame-final by the lookahead (§1.3, `frame_pending` — set at the acceptance edge, one edge before dispatch; this is what holds H_READY low at the same edge as B17's `resp_active`); the link is blocked (`link_blocked`, 65,536 no-progress); physical STOP is latched (`stop_r`). It may reassert no earlier than the cycle after the final response transfer (both designs reassert exactly then, §3.1). The deassert at the final-nibble edge is required by one-outstanding; all other deasserts are the device pausing, which the contract allows ("The receiver may pause between nibbles").

### 2.5 Edge schedules

**(a) Final valid frame** — WRITE of 16 data bytes (P = 19 payload bytes, 46 request nibbles; response L = 0, N = 10), host R_READY = 1 throughout:

| Edge | B17 | Paper |
|---|---|---|
| T | final nibble accepted; CRC compare + dispatch at the edge: WRITE action starts, response loaded, `resp_active`←1, H_READY←0; rolling image CRC extended; core write byte 0 issued | final nibble latched (`nib_r`, `accept_r`); `frame_pending`←1 → H_READY←0; no CRC work at the edge |
| T+1 | first R_VALID (byte 0); core write byte 1 | CRC compare from `nib_r`; dispatch: action starts, response loaded, `resp_active`←1, `frame_pending`←0; core write byte 0 |
| T+2 … T+16 | core writes bytes 1…15 (bytes 0…15 total at T+1…T+16); action_done←1 at T+17 | core writes bytes 1…15 (bytes 0…15 total at T+2…T+17); action_done←1 at T+18 |
| T+18 | final response nibble (held until action_done) accepted → last transfer T_R = T+18 | final response nibble (held until action_done) accepted → last transfer T_R = T+19 |
| T+19 | H_READY reasserts; earliest next request | H_READY reasserts at T+20; earliest next request T+20 |

(General form: first R_VALID at T+1 (B17) / T+2 (paper); all response events shifted +1; T_R and reassert shift +1.)

**(b) Invalid frame** — same shape, frame CRC mismatch (e.g. final nibble `2` instead of `3`, per the archived WRITE witness in `host-write-crc-path/report.md`):

| Edge | B17 | Paper |
|---|---|---|
| T | final nibble accepted; compare fails at the edge → BAD_CRC response loaded, `resp_active`←1, sticky←1 (ALERT←1), H_READY←0; **no dispatch, no action, no commit** | final nibble latched; H_READY←0 via `frame_pending` |
| T+1 | first R_VALID; bytes: OPCODE\|0x80, LEN=0, STATUS=BAD_CRC, CRC_LO, CRC_HI over 5 bytes | compare fails from `nib_r` → same BAD_CRC response, sticky, **no commit** |
| T+1 … T+10 | 10 response nibbles; T_R = T+10 (no hold: action_done already 1) | 10 response nibbles at T+2 … T+11; T_R = T+11 |
| T+11 | H_READY reasserts | H_READY reasserts at T+12 |

Sticky error persists until RECOVER/reset/physical STOP in both designs (contract §4). The host retries per contract (STOP/recover/reload, not blind replay).

**(c) Stalled response** — host drops R_READY after T (no-action response, e.g. STATUS; N = 2(5+L)):

| Edge | B17 | Paper |
|---|---|---|
| T | dispatch; `resp_active`←1; H_READY←0; np_cnt reset by the accept at T | latch; `frame_pending`←1; H_READY←0; np_cnt reset by the accept at T (same event) |
| T+1 | R_VALID←1 (byte 0), no transfer (R_READY=0); np_cnt counts | verdict OK; response loaded; R_VALID←1 at T+2; np_cnt counts (identical value: both reset at T, +1 per edge) |
| T+65,537 | np_cnt pre-edge = 65,535 → `link_blocked`←1, `resp_active`←0, parsing←0; H_READY=0, R_VALID=0, data=0, ALERT=1; only physical STOP or reset unblocks | identical edge, identical effect |

The blocked state is the "sticky link timeout": it holds until STOP/reset and does not guess a new frame boundary (contract §3). No commit, no loss, no double apply: nothing further is dispatched, the host must STOP then re-issue.

### 2.6 The final-nibble edge: no gap and with a gap (lookahead verification)

DISCOVER frame (P = 0: 8 request nibbles N_0…N_7, final byte index 3), back-to-back acceptances at a_0…a_7. Parse state shown is pre-edge (the state the parser sees when consuming `nib_r`).

**No gap (back-to-back).**

| Edge | Event | Pre-edge state (parsing, nib_phase, fbyte, accept_r) | Lookahead fires? | H_READY after |
|---|---|---|---|---|
| a_6 | consume N_5 (CRC_LO high) → fbyte=3, nib_phase=0; accept N_6 (CRC_HI low) into `nib_r` | (1, 1, 2, 1) at a_6's consumption | no (fbyte=2 ≠ 3) | 1 |
| a_7 = T | consume N_6 (CRC_HI low) → nib_phase=1; accept N_7 (CRC_HI high) into `nib_r` | (1, 0, 3, 1) | **yes**: fbyte=3=3+f_len, `nib_phase=0 ∧ accept_r=1` (back-to-back sub-case) | **0** (`frame_pending`) |
| a_8 = T+1 | consume N_7: dispatch (CRC compare, response load, `resp_active`←1, `frame_pending`←0) | (1, 1, 3, 1) | (dispatch edge) | 0 (`resp_active`) |

Note the pre-edge state at T: `nib_phase=0` — B17's raw predicate would not fire; the lookahead's back-to-back sub-case (`nib_phase=0 ∧ accept_r=1`) does. H_READY falls after T, exactly as in B17, so a new frame's first nibble presented at T+1 is not accepted (one-outstanding holds).

**With a gap** (host pauses 4 edges between N_6 and N_7; N_7 accepted at b = a_6+5).

| Edge | Event | Pre-edge state | Lookahead fires? | H_READY after |
|---|---|---|---|---|
| a_6 | accept N_6 into `nib_r` (as above) | (1, 1, 2, 1) | no | 1 |
| a_6+1 | consume N_6 → nib_phase=1, fbyte=3; no accept (pause) → accept_r←0 | (1, 0, 3, 1) | no accept | 1 |
| a_6+2 … a_6+4 | pause; no consumption, state frozen at (1, 1, 3, 0); np_cnt counts | (1, 1, 3, 0) | no accept | 1 |
| b = a_6+5 = T | accept N_7 into `nib_r` | (1, 1, 3, 0) | **yes**: fbyte=3=3+f_len, `nib_phase=1 ∧ !accept_r` (gap sub-case) | **0** (`frame_pending`) |
| b+1 = T+1 | consume N_7: dispatch; `resp_active`←1, `frame_pending`←0 | (1, 1, 3, 1) | (dispatch edge) | 0 (`resp_active`) |

Both sub-cases of the lookahead fire exactly on the final nibble's acceptance edge in both schedules, and on no other nibble (checked over all 8 positions: the predicate is false for N_0…N_5 because `fbyte ≠ 3+f_len`, and for N_6 because the accepted nibble is a low nibble — `nib_phase=1 ∧ accept_r=1` is the excluded combination in the back-to-back case). The same argument holds for P > 0 with the final byte at index 3+P (the state at the final low nibble's acceptance edge is always `{nib_phase=0, fbyte=3+P, accept_r=1}` back-to-back or `{nib_phase=1, fbyte=3+P, accept_r=0}` after a gap, since the final byte's low nibble is always preceded by byte 2+P's high nibble).

**Delayed LEN>24 block (edge table).** Frame with LEN = 32 (illegal). N_3 = LEN byte's high nibble, accepted at a_3, consumed at a_4.

| Edge | B17 | Paper |
|---|---|---|
| a_3 (N_3 accepted) | byte 1 processed at the edge: LEN>24 → `link_blocked`←1, no response; H_READY=0 from a_3 | N_3 latched; H_READY still 1 (lookahead: fbyte=1 ≠ 3+f_len) |
| a_4 | blocked; nothing accepted | N_3 consumed: LEN>24 → `link_blocked`←1, `parsing`←0, no response; if the host presented N_4 at a_4 (H_READY was 1), it is latched and then discarded (link gated from a_5); H_READY=0 from a_4 |
| a_5+ | blocked until physical STOP or reset | identical |

One extra nibble may be accepted in this error case (never dispatched, never answered); the block lands one edge later. This is the only failure case where the paper design accepts a nibble B17 would not; it creates no commit, response, or loss.

### 2.7 Residual combinational paths (data, H_VALID, R_READY, STOP)

- **Data `ui_in[0..3]`:** only `nib_r D`. The byte-completion, CRC-compare, case-decode and image-CRC-extension chain (112 arcs on the reported slow path) is now `nib_r` → … → `img_crc D` / dispatch D's, i.e. register-to-register with the full cycle.
- **H_VALID `ui_in[4]`:** `accept_r D` and `frame_pending D` (small AND cones through `hready`, which is built only from registered state), the `nib_r` select, and the `np_cnt` reset term (B17 already had this last term). No dispatch register is reached from the pin anymore (B17's `req_accept`-gated dispatch D's are now gated by `accept_r`).
- **R_READY `ui_in[5]`:** `rbyte D` through the AND with `rvalid` — unchanged from B17, and `rvalid` is now built from `stop_r` (registered) rather than the raw pin.
- **STOP `ui_in[6]`:** `stop_r D` (direct) and the abort-branch select to state D's (B17-equivalent). No input→output path: `H_READY`/`R_VALID`/data gating use `stop_r`, not the pin. B17's pure combinational STOP→`uo_out[4:0]` path is gone.
- **Input→output combinational paths: none** (B17 had one: STOP → H_READY/R_VALID/data).
- No per-bit independent synchronizers (one register group, one edge, multibit coherence preserved); no host guard cycle (contract windows unchanged; the device-side one-edge pause after a response is ordinary "receiver may pause").

## 3. Deliverable 2 — in-flight work accounting

Events, with their edges (T = final request acceptance; T_R = final response transfer; K = 65,536). "B17" and "paper" columns give the edge on which each event happens; the paper design shifts the request-side tail by exactly one edge and nothing else.

| Event | B17 edge | Paper edge | Notes |
|---|---|---|---|
| Final request accept | T | T | Same edge, same handshake (pre-edge `H_VALID && H_READY`). Paper additionally latches `nib_r` + `accept_r` and sets `frame_pending` via the lookahead. |
| CRC verdict (frame) | T (combinational from the pin) | T+1 (from `nib_r`) | Compare of `{byte_done, crc_lo}` against `crc_acc`. |
| Architectural commit (WRITE: `img_crc` extension, `accepted` advance; core/shadow writes begin) | T (commit at dispatch) | T+1 (commit at dispatch) | Only on `d_status == S_OK`. |
| First R_VALID | T+1 | T+2 | Within the 16/256/512 class bounds measured from T (see §4). |
| Transfer (response nibbles) | T+1 … T_R | T+2 … T_R+1 | One nibble per edge while `R_READY=1`; relative schedule identical. |
| Completion (`resp_active`←0) | T_R | T_R+1 | T_R itself is one edge later in the paper design. |
| Final ACK (last response nibble, held until `action_done`) | max(T+N−1, action_done+1) | max(T+N, action_done+1) | Hold/release gating unchanged (§4.6). |
| Earliest next request (`H_READY` reassert) | T_R+1 | T_R+1 (i.e. one edge later than B17) | Contract minimum respected in both. |

### 3.1 No irreversible write before successful verification

The dispatch edge is conditioned on `d_status == S_OK`, which requires the CRC comparison to pass. Nothing else writes image state: `img_crc` is extended, `accepted` is advanced, and `core_iwe`/`shadow[]` are issued only along the dispatched (CRC-pass) WRITE path; a bad frame takes the BAD_CRC branch with no action, no commit, no core write. The OK response's final nibble is held until `action_done`, so the host never observes OK before the core write has completed. This holds in the paper design with the commit one edge later (T+1 instead of T); the causal order (verdict → commit → core writes → OK release) is unchanged.

### 3.2 Single outstanding

`H_READY = 0` from T (via `frame_pending`, §1.3/§2.6) until the response drains — the same deassert epoch as B17's `resp_active`. No new frame's nibble can be accepted while a response is outstanding, and the lookahead cannot fire during a response (then `hready=0`, so `req_accept=0`). Reassert is no earlier than the cycle after the final response transfer in both designs.

### 3.3 Response stability under backpressure

Unchanged gating: `rbyte` advances only on `resp_accept`; `resp_ram` is written once at dispatch (except READ_RX result bytes, filled by the action engine before `action_done` — the byte-availability margin is preserved: result byte i is written at dispatch+2+i and first presented no earlier than dispatch+6+2i, margin ≥ 6, identical to B17 shifted by one edge). The final nibble is held with `R_VALID=0` (data driven to zero) until `action_done`. Stable under any backpressure duration up to the K-edge block.

### 3.4 START only after the full successful response is accepted

`core_start` pulses only on the response-transfer branch at `rbyte == last_rbyte` with `resp_is_start` (B17 lines 537–550), unchanged logic, one edge later in absolute time. A no-progress block during START_PENDING cancels the start (image/arm invalidated, STOPPED, link blocked) exactly as in B17. The one corner case where this interacts with STOP is §3.5.

### 3.5 STOP: immediate, late, and coincident with the final response handshake

**Immediate STOP (against a latched-but-uncommitted request).** The host asserts STOP (stable before edge e) while a request is in flight. The STOP branch (raw pin, B17's branch condition and priority) fires at e — the first sampled edge, as in B17 — and clears parse/response/action state **and `accept_r`/`frame_pending`**. Any nibble latched in `nib_r` (including one accepted at e itself, when the host also presented a nibble) is therefore never consumed: the STOP branch's clears take effect after e, and the parser at e+1 sees `accept_r=0`. No dispatch, no commit, no response, no loss (the host's STOP is an abort; the host re-issues after STOP release, per contract), no double apply. **The STOP is not turned into a delayed request**: clearing `accept_r` in the STOP branch is what guarantees the latched nibble is discarded rather than parsed after STOP release.

**Late STOP (during response or action).** STOP branch at e clears `resp_active`, `a_op`, `action_done`←1, enters STOPPED, pulses `core_stop` — B17's semantics at B17's epoch (raw pin, so the abort edge is identical to B17's). If e lands during a WRITE action, the core image write is partial; it is architecturally dead — COMMIT is impossible without a new BEGIN plus a full CRC-verified WRITE (same as B17; the `image_valid`/`accepted`/`img_crc` state is either cleared or reset by the next BEGIN). The host re-issues per contract (STOP/recover/reload); a blind re-WRITE without a new BEGIN is rejected `S_RANGE` (offset mismatch), so no double apply.

**STOP coincident with the final response handshake (advisor issue 2 — resolved).** The host asserts STOP (stable in the pre-e setup window) at the same edge e it accepts the final response nibble (pre-edge `R_VALID && R_READY = 1`).

- *B17:* `rvalid` is built from the raw pin, so `R_VALID` is already 0 in the pre-e window; the host does **not** complete the handshake; the STOP branch aborts at e. Host bookkeeping: response incomplete, session aborted.
- *Paper:* `rvalid` is built from `stop_r` (the pin at e−1, still 0), so `R_VALID` is 1 in the pre-e window and the host **does** complete the final response handshake at e; the STOP branch (raw pin, same priority as B17) then aborts at e. The response-transfer branch does not execute, so the device does not record the transfer and — for a START response — does **not** pulse `core_start`.

Reconciliation with the documented contract (not from abort priority alone):

1. The transfer at e is genuine in the paper design: the contract transfers a response nibble exactly when pre-edge `R_VALID && R_READY` are 1, and both held — the device's `R_VALID` output was truthful in the pre-e window (the response nibble was available; `resp_active=1`). Nothing is "indicated but not real"; the real transfer is followed by a real abort.
2. STOP vetoes at its first sampled edge (D07 requirement, contract §1.5/§3): the pending START (if any) is not pulsed and all state is cleared at e. "START does not execute until its complete success response has been accepted" is a necessary condition on START, not an execution guarantee; a coincident STOP veto is consistent with "STOP is independent of frame parsing and execution" and "assert to abort".
3. Host-side rule (stated for the go/no-go regression and for any host implementation): **on asserting STOP, the host must treat the session as aborted from that edge on; a START whose success response completed on the same edge as the STOP assertion must not be assumed to have executed — it was vetoed — and must be re-issued after STOP release** (with a fresh ARM if needed; the device cleared `armed`/`image_valid`). For a mutating command's ACK, the commit is already complete and legitimate (the final nibble is held until `action_done`, so `R_VALID=1` pre-e implies the write applied), and the host that received the OK does not re-issue it.
4. Consequence accounting: no stale commit (the START never begins; any WRITE commit was verified and applied before its ACK), no loss (the host's own STOP is the abort; re-issue is the contract-mandated recovery), no double apply (a re-issued START/WRITE is a fresh dispatch; the device never pulses `core_start` on a STOP-sampled edge).

The host-visible difference from B17 is exactly one edge of `R_VALID` high in this corner case (B17 falls combinationally before e; the paper design falls after e, within 15 ns of e via `stop_r`). It is disclosed here and must be covered by the go/no-go regression (§5, check 4), not assumed away.

### 3.6 Reset / deselect

`reset = !rst_n || !ena` remains the top-priority branch, unchanged; it clears all B17 state plus `nib_r`, `accept_r`, `frame_pending`, `stop_r`. H_READY stays low for the 4-edge post-release hold (`rst_cnt ≥ 4`, unchanged — the 3-edge vs 4-edge discrepancy is a D07 item, not addressed here). A latched-but-uncommitted request is discarded; no response is emitted; `core_clear` pulses as in B17. **The mapped B17 reset defect (all flop reset pins tied high; OE release on the second sampled edge) is a property of the frozen implementation that this RTL-level paper change does not touch; it is not claimed fixed** (D07 proposal governs it).

### 3.7 Timeout with a latched-but-uncommitted request

The no-progress counter is bit-for-bit B17's: reset by the `req_accept`/`resp_accept` edge events (identical events in both designs, since `hready`'s pre-edge value is identical edge-for-edge — `frame_pending` falls and rises exactly where B17's `resp_active` does), counting from `parsing || resp_active`, blocking at K = 65,536. A partial frame whose host goes quiet blocks at the same edge as B17 (T+K or F+K per the archived lifetime accounting, shifted only by the dispatch-edge shift where a dispatch had occurred). The block clears `parsing`, `resp_active` **and `accept_r`**, sets `link_blocked`; the latched nibble and partial frame are discarded. No dispatch is possible from a partial frame (dispatch requires the final nibble consumed with a CRC pass), so no commit, no response, no loss of committed work; only physical STOP or reset unblocks (the link does not guess a boundary). START_PENDING timeouts cancel the start and enter STOPPED with the link blocked, as in B17 and contract §3.

### 3.8 LEN > 24 (edge table in §2.6)

Blocks one edge later than B17 (at the consumption edge of the LEN high nibble); one extra nibble may be accepted and is discarded; no response, no commit; link stays blocked. Lifetime bound F+3K (B17) → F+3K+1 (paper).

## 4. Deliverable 3 — cost and time bounds (or the missing proofs)

### 4.1 Added storage

**7 bits**: `nib_r[3:0]`, `accept_r`, `frame_pending`, `stop_r`. No new output registers (`H_READY`/`R_VALID` stay combinational from registered state, as in B17), no new RAM, no change to `f_payload` (24 B), `resp_ram` (30 B), `shadow` (256 B), counters, or the core. This is a bit count, not an area estimate — no area is claimed.

### 4.2 Added combinational work

- **Removed from the input edge:** the byte-completion → 16-bit CRC compare → opcode/length/state case decode → rolling `crc16_ext` → `img_crc D` chain that the frozen slow path traverses from the pin (39.141719 ns pin-to-D, 112 combinational arcs on that one reported path). The data pins now end at `nib_r D`.
- **Added at the input edge:** the lookahead predicate of §1.3 (a 5-bit `fbyte`/`3+f_len` compare, the `nib_phase`/`accept_r` term, and the `hready` AND) driving `frame_pending D` on the H_VALID pin; the `accept_r` 2-input AND; the `nib_r` select. All small; all unmeasured.
- **Moved one edge later (register-to-register):** the byte-completion/CRC-compare/dispatch chain now starts at `nib_r` instead of the pin. The chain itself is unchanged (same CRC, same decode, same image-CRC extension). It now has a full clock cycle between register output and register input instead of the input-boundary budget — but that fit is **not established here** (no STA authority); it is part of the go/no-go check.
- **Outputs:** `hready` gains one AND term (`!frame_pending`) and swaps `!wire_stop` for `!stop_r`; `rvalid` swaps `!wire_stop` for `!stop_r`. The clk→`uo_out` cones are otherwise B17's; the 15 ns output budget must be re-checked under the go/no-go (B17's 12.12635 ns worst macro point remains the reference, not a claim).

### 4.3 Worst added edges (per event)

| Event | Added edges vs B17 |
|---|---:|
| CRC verdict, dispatch, commit | +1 |
| First R_VALID | +1 (T+1 → T+2) |
| Every response transfer, completion, final ACK, action_done | +1 in absolute time (relative schedule identical) |
| H_READY reassert / earliest next request | +1 (consequential: T_R itself is +1) |
| STOP abort (raw-pin branch) | **0** (same first-sampled-edge epoch as B17) |
| H_READY fall after a fresh STOP assertion | B17: combinational (ns) · paper: ≤1 cycle (`stop_r` at the next edge, then within the 15 ns output budget) — host-visible, disclosed |
| R_VALID during the STOP-coincidence corner | +1 edge high (§3.5) — host-visible, disclosed |
| LEN>24 block | +1 (one extra nibble may be accepted and discarded) |
| 65,536 no-progress block | **0** (identical counter, identical events) |

### 4.4 Comparison against the first-offer bounds

The contract bounds are measured **from the final request acceptance edge T** (not from any new internal stage; T is the same handshake edge in both designs). First R_VALID in the paper design is **T+2 = 2 cycles after T**:

| Class | Bound (from T) | B17 | Paper | Fit |
|---|---:|---:|---:|---|
| DISCOVER/STATUS/BEGIN/ARM/READ/RECOVER/START/STOP, ordinary rejections | 16 | 1 | 2 | yes (paper, by construction) |
| WRITE_IMAGE | 256 | 1 | 2 | yes (paper, by construction) |
| COMMIT | 512 | 1 | 2 | yes (paper, by construction) |

These are cycle-count arguments against the frozen RTL, not measured latencies (contract: "implementation requirements, not measured latencies").

### 4.5 Accounting for the long actions

- **Maximum WRITE (16 data bytes):** action engine issues 16 core writes at one byte/edge; `action_done` at T+17 (B17) / T+18 (paper); final ACK at T+18 / T+19. Finite; within the contract (no completion bound; the first-R_VALID bound is met; "no host command can wait indefinitely for the core or memory" — 17–18 edges is finite).
- **ARM full reload (N = 256 image bytes, K = 16 TX bytes):** A_ARMR runs begin(1) + 256 `image_we` + 16 `tx_we` + seal + arm = 275 edges after dispatch; `action_done` at T+275 (B17) / T+276 (paper). First R_VALID is still T+2 ≤ 16. The final response nibble (ARM response carries 16 result bytes, N = 42 nibbles) is held until `action_done` and released at T+276 / T+277. Finite.
- **READ_RX (16 result bytes):** A_READ runs 18 edges after dispatch (`action_done` at T+17 / T+18); result byte i is written at dispatch+2+i and first presented no earlier than dispatch+6+2i (margin ≥ 6, as in B17); response CRC computed from the captured bytes at dispatch+18. No race introduced (same relative offsets, shifted +1).
- **Timeout priority:** the block is top-priority over parse/dispatch at the next edge (B17's `if(!link_blocked)` structure, unchanged); a latched-but-uncommitted request is cleared at the block edge (§3.7).
- **Hold/release of the last reply nibble:** unchanged gating `!(rbyte == last_rbyte && !action_done)`; held with `R_VALID=0` (data to zero) until `action_done`, released stably, backpressure-safe; release one edge later than B17.

### 4.6 Which legacy epochs differ, and which are contract

| Epoch | B17 | Paper | Status |
|---|---|---|---|
| Final request accept | T | T | **Contract** (handshake) — identical |
| CRC verdict | T | T+1 | Legacy (implementation) — contract requires CRC-checked before mutation; both satisfy |
| Dispatch / commit | T | T+1 | Legacy — both before first R_VALID and before core writes |
| First R_VALID | T+1 | T+2 | **Contract bound** ≤16/256/512 from T — both satisfy; exact epoch is legacy |
| H_READY deassert at final nibble | T | T | **Contract** (one outstanding) — identical |
| H_READY reassert | T_R+1 | T_R+1 (T_R is +1) | **Contract** (no earlier than cycle after final response transfer) — both satisfy |
| STOP abort epoch | first stable edge | first stable edge | **Contract** (synchronous veto at first sampled edge) — identical |
| H_READY fall after fresh STOP | combinational (ns) | ≤1 cycle | Legacy — contract fixes H_READY's meaning, not this latency; disclosed |
| R_VALID under STOP coincidence | 0 pre-e | 1 pre-e (one edge) | Legacy corner — reconciled in §3.5 with the stated host rule; disclosed |
| LEN>24 block | accept edge | +1 (consumption edge) | Legacy — contract: "blocks immediately … no response promised"; one-edge difference noted |
| 65,536 block edge | identical | identical | **Contract** — identical |
| START execution | final success response nibble | same (1 edge later in absolute time) | **Contract** (START after full success response accepted; STOP veto applies) — both satisfy |

### 4.7 Missing proofs (explicit)

- **No measurement of the new input boundary.** Whether `ui_in[0..6]` into `nib_r`/`accept_r`/`frame_pending`/`stop_r`/`rbyte` meet 10 ns setup / 5 ns hold (signed) at the macro at the three retained corners is **unmeasured**. The frozen slow path's 36.19862 ns requirement was dominated by the chain this design removes from the input edge, but the new requirement (macro input buffer + routing + register setup) cannot be computed from the retained reports — the input-buffer portion of the old 39.141719 ns data leg is not separable in them. Neither a pass nor a fail is claimed.
- **No area, slack, or pad estimates** are substituted for a fit result, per the decision brief.
- **No output-budget re-check** of the modified `hready`/`rvalid` cones (macro 15 ns) — required by the go/no-go.
- **No installed-clock, pad, loading, or board-skew qualification** (independently open: clock pulse width, slot identity).
- **No synthesis** of the 7 added bits or the moved chain.

## 5. Deliverable 4 — the later go/no-go check (separate implementation authority)

A post-freeze receiver implementation is a **new hardware revision**: it requires separate owner authorization, affected G4/G5 requalification under a new tag, and review before use for a held-out protocol (per the decision brief; the existing D07-v2 authority does not cover it). Under that separate authority, the implementation must pass all of the following before adoption:

1. **Macro input STA, all seven used host inputs, both polarities, all retained corners.** `ui_in[0..6]` × setup rising/falling and signed hold × {fast 1.32 V/−40 °C, typical 1.20 V/25 °C, slow 1.08 V/125 °C}, against the same 10 ns setup / 5 ns hold macro reference and methodology as `host-input-budget` (one `setup_rising` and one `hold_rising` Liberty group per used input relative to `clk`; signed holds kept signed, not clamped; `--strict` exit 2 on any shortfall). **All 42 setup and 42 hold checks must fit.** Not just bit 0 or the WRITE endpoint — every used input. (This is the check that decides the 10 ns question this study cannot decide.)
2. **Macro output budget.** clk→`uo_out` for all eight outputs × the seven modeled loads (1…300 fF) × three corners < 15 ns, same method as `host-output-budget` (the `hready`/`rvalid` cones changed: `+!frame_pending`, `wire_stop`→`stop_r`).
3. **Cycle-level first-R_VALID measurement.** Simulated, from the final request acceptance edge T: DISCOVER/STATUS/BEGIN/ARM/READ/RECOVER/START/STOP and ordinary rejections ≤ 16; WRITE_IMAGE ≤ 256; COMMIT ≤ 512. Plus the 65,536 no-progress block at the archived bound, and the LEN>24 block within F+3K+1.
4. **Functional regressions.** Handshake: back-to-back with and without gaps (including the §2.6 edge schedules), one-outstanding, backpressure, link block, LEN>24. Error priority per G1.06. Reset/deselect/recovery. STOP: immediate, late, and **the coincident-with-final-response-handshake case — asserting that no `core_start` pulses on any STOP-sampled edge and that the latched request is discarded, per §3.5**. Frame/CRC oracle: the `123456789` → `0x29B1` vector and the archived 27-request/27-response WRITE replay (`arm-reload-backpressure`) with all 16 WRITE byte/address matches. Action engine: maximum WRITE (16 B), ARM full reload (256/16), READ_RX (16 B). The existing G5.01 regression set (149/149 on B17) applies as the baseline suite.
5. **Installed qualification (for any installed claim only, REQ-019/REQ-020).** Package-pin clock widths ≥ 20 ns high/low under the allowed duty/jitter/range; identified pad, loading, board skew, and platform/OE records (selection/isolation paths, restart sequence). Without these, the adoption claim stays at the macro boundary, as in B17's current status.
6. **D07 reset/deselect/STOP defect.** Re-evaluated under the D07 proposal (clock-independent OE release, first-edge STOP veto, ready-edge resolution). **Not claimed fixed by this receiver change.**

**Go** = checks 1–4 all pass (macro boundary + cycle-level + functional), with check 6 dispositioned and check 5 recorded as done or still-open (it gates installed claims only). Proceed to requalification of affected G4/G5 evidence under a new tag, then (separately) the held-out protocol.
**No-go** = any failure of checks 1–4. Then the owner chooses between a revised contract (clock reduction / rebudget through D07 review, per interfaces.md §3: "do not relabel a failed target as passing") and a different design. No waivers, no timing exceptions, no silent budget change.

## 6. Comparison with B17 (edge schedule / storage / handshake / failure cases)

| Aspect | B17 (frozen) | Paper design |
|---|---|---|
| Input→dispatch depth | pin → byte completion → CRC compare → case decode → `crc16_ext` → `img_crc D` (112 arcs on the reported slow path; 39.141719 ns pin-to-D; worst setup 36.19862 ns slow) | pin → `nib_r D` (4-bit register input); chain from `nib_r`, one edge later, register-to-register |
| Input→output combinational | STOP → H_READY / R_VALID / data gating | none |
| Added storage | — | 7 bits |
| One accept | 1 nibble/edge on pre-edge H_VALID&&H_READY | identical |
| Nibble latch | `cur_byte[3:0]` (low phase) + combinational high phase | `nib_r[3:0]` (whole) + `accept_r`, consumed at +1 |
| Control latch | none (raw pins per edge) | `accept_r`, `frame_pending`, `stop_r`; R_READY edge-synchronous as in B17 |
| H_READY deassert | T (`resp_active`) | T (`frame_pending`, lookahead) — same edge |
| H_READY reassert | T_R+1 | T_R+1 (T_R is +1) |
| CRC verdict / dispatch / commit | T | T+1 |
| First R_VALID | T+1 | T+2 (≤16/256/512 from T in both) |
| STOP abort | first stable edge | first stable edge (raw-pin branch) |
| STOP coincidence corner | R_VALID=0 pre-e (host does not complete handshake) | R_VALID=1 pre-e (host completes handshake); abort vetoes at e; host rule §3.5 |
| 65,536 block | K edges, identical events | identical |
| LEN>24 block | accept edge, no extra nibble | +1 edge, one extra nibble discarded |
| Reset/deselect | 4-edge ready hold; mapped defect (D07) | unchanged; D07 defect not claimed fixed |
| Single outstanding / backpressure / START-after-reply | satisfied | satisfied (same epochs except the +1 shift) |
| Failure cases: bad CRC | BAD_CRC at T+1, sticky, no commit | BAD_CRC at T+2, sticky, no commit |
| Failure cases: stalled reply | block at T+K… (identical counting) | identical block edge |
| Failure cases: STOP on latched request | abort at edge, no dispatch | abort at same edge; latched nibble discarded (`accept_r` cleared), no dispatch, no delayed request |

## 7. Feasibility verdict for owner review

**Structurally: feasible and contract-conformant on paper.** The design accepts the complete request nibble and its valid/ready decision together (7 new bits) and dispatches the expensive work from the latched input one edge later. It removes all seven host input pins from the long combinational chain that the frozen slow path traverses (the 36.19862 ns worst-case setup requirement was dominated by that chain), removes the only pure input→output path (STOP), preserves the handshake and every contract epoch — one-outstanding, H_READY deassert at the final-nibble edge, reassert no earlier than the cycle after the final response transfer, first R_VALID within 16/256/512 cycles of the final request acceptance, the 65,536 block, CRC-checked-before-mutation, START after the full successful response, and the STOP veto at the first sampled edge — with a cost of +7 bits, +1 edge of dispatch/first-R_VALID/response latency, and two disclosed one-edge host-visible differences (H_READY fall after a fresh STOP; R_VALID in the STOP-coincidence corner). The two advisor corner cases (final-position lookahead; STOP coincidence) are resolved in §1.3/§2.6 and §3.5 as unmeasured analysis, not timing closure. No host guard cycle, no per-bit synchronizer, no timing exception, no contract change.

**Timing fit: unproven.** Whether the new 7-bit input boundary meets 10 ns setup / 5 ns hold at the macro at the three retained corners is a measurement this study is not authorized to make, and it cannot be derived from the retained reports (§4.7). **Neither a pass nor a fail is claimed for the paper design, and B17's 10 ns claim remains unqualified** (28 of 42 setup checks exceed it; no clock shift exists).

**Verdict.** Adopt the paper design as the basis for the §5 go/no-go check under separate implementation authority. It is the minimal contract-preserving receiver change identified by the decision brief. If the owner declines the implementation, the honest state is unchanged: hold B17 frozen, carry the shortfall and the installed-path unknowns into the gate review, G5.03 remains open. Adoption is not a pass claim; it is a decision to spend implementation + requalification effort on a design whose fit question is now isolated to seven register/control inputs at the macro boundary.

## 8. Assumptions, limitations, and negative results

**Assumptions introduced by this study (stated for owner review):**
- Integer-edge abstraction: schedules are in clock-edge units (period 50 ns nominal per contract; 49.9950005 ns in the retained model). No ns-level waveforms are claimed.
- The host is a well-behaved synchronous adapter per interfaces.md §3 (no per-bit synchronizers, 10/5 ns windows, back-to-back allowed, STOP held as a level).
- The paper design is an RTL-level specification against the frozen B17 host module only; the C128 core, the pin map, the wire formats, and all constants are unchanged.
- The STOP-coincidence host rule in §3.5 is a stated requirement on any host implementation; the contract text implies it (STOP "assert to abort"; D07 first-sampled-edge veto) but does not state it verbatim.
- Mapped-netlist-level properties (tied-high flop reset pins, macro input-buffer delays, pad characteristics) are out of scope for the paper design and are covered by the §5 checks.

**Limitations (disclosed):**
- No simulation, no STA, no synthesis, no board access was performed; the edge schedules are paper derivations from the frozen RTL (verified against its source lines) and the contract, not waveforms or measurements.
- B17 timing numbers are cited from the retained reports, not re-derived; the reports' own limitations (truncated path lists, macro-boundary scope, unsigned installed paths) carry over.
- The lookahead predicate's gate count and the moved chain's register-to-register delay are unmeasured (§4.7).
- The D07 reset/deselect/STOP defect is not addressed and not claimed fixed.

**Negative results preserved:**
- B17 does not meet the 10 ns input-setup budget (28 of 42 checks exceed it; slow rising `ui_in[0]` 36.19862 ns); no fixed capture-clock shift exists (Δ would need ≥ 26.19862 ns and ≤ 5.75185 ns). (Cited from `host-input-budget`, `host-input-clock-shift`.)
- This study does not close G5.03, does not pass any stage gate, and does not authorize any implementation.

**Advisor review (recorded).** A technical review of the in-progress design raised two corner cases: (1) the final-position predicate as first written could not identify the final nibble in back-to-back transfer (pre-edge `nib_phase=0` at that edge) — resolved by the lookahead predicate of §1.3 with edge tables with and without a gap (§2.6); (2) a raw STOP coincident with the final response handshake leaves `stop_r` stale, so the host completes the handshake while the abort branch fires — reconciled with the contract in §3.5 with an explicit host rule, disclosed as a one-edge host-visible difference, and added to the §5 regression. Both resolutions are recorded as unmeasured analysis, not timing closure.

