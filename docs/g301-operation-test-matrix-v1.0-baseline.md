# G3.01 — Operation test matrix (v1.0-baseline, 2026-11-10)

Status: **baseline, in force for G3.01 execution** (promoted from v0.1-draft
on G3.01 start, 2026-11-10, after G2 gate acceptance in session). Every
entry is traceable to the verified architecture spec v1.0-draft, the
operation/configuration contract v1.0-draft, or the RTL named below.
Supersedes docs/g301-operation-test-matrix-v0.1-draft.md (retained for
history). Open items in section 9 are resolved by their tests; outcomes are
recorded in the matrix revision at G3.01 close-out.

Task: G3.01 — Implement execution state and operation semantics (RTL track,
P0, gate critical, dependency G2.07, planned 2026-11-09 to 2026-11-11).
Acceptance (Notion): "Each approved operation/configuration transition has
matching traces; legal boundary and invalid-operation behavior is checked;
lint/syntax checks pass."
Requirements: REQ-002 (post-fabrication reprogramming), REQ-013 (program-load
validity and execution bounds), REQ-015 (defined exceptional behavior).

## 0. Harness and evidence level

- DUT: `g2_c128 #(.IMAGE_BYTES(256))` with the shared scalar decode, serial
  payload, and pin model (G3 core = the G2.04 candidate-C RTL, unchanged;
  RTL provenance: work repo 6293e0c content, verified through HEAD).
- Environment: native iverilog -g2012 + chipsim + an independent checker per
  test family (G2.01 harness pattern).
- One test = one small image (<=16 rows) + the host sequence (clear ->
  begin_load -> image_we[N] -> tx_we[K] -> seal -> arm -> start) + expected
  terminal state (done/fault/reason, counters, pin trace window).
- Evidence per test: VCD trace + checker verdict; results table + SHA-256
  manifest in evidence/G3/g301-<date>/; work-log entry.
- Lint/syntax: iverilog syntax pass on core + decode + payload + pins, plus
  the flow lint checks (G2.05 precedent: 0 errors at synthesis).

## 1. Operation coverage (28 ops; arg layouts verified vs assemble.py + decode)

Each op: legal trace (state effect + successor), boundary points, invalid
points (static_illegal -> 0x13 unless noted).

| op | code | arg layout | legal / boundary points | invalid points (result) |
|---|---|---|---|---|
| NOP | 0x00 | — | arg=0, next | arg!=0 (0x13) |
| GPIO | 0x01 | pin[2:0], value[3], oe[4] | pin 0/7, value 0/1, oe 0/1; routed-pin deactivation | arg > 0x1f (0x13) |
| ROUTE | 0x02 | pin[2:0], mode[4:3], active[5] | mode 1 (drive), mode 2 (open-drain), active 0/1 | mode=3; active=1 with mode=0; arg > 0x3f (0x13) |
| LIT_LOAD | 0x03 | literal[7:0], collect[8] | literal 0x00 / 0xFF; collect 0/1 | arg > 0x1ff (0x13) |
| TX_REQ | 0x04 | — | TX non-empty: byte consumed, shift loaded, nbit=8 | arg!=0 (0x13); TX empty (0x16 data fault) |
| TX_LOAD | 0x05 | collect[0] | collect 0/1 | arg > 1 (0x13); TX empty (0x16) |
| DRIVE | 0x06 | dir[0] | dir 0/1 (MSB/LSB first serial order) | arg > 1 (0x13) |
| SHIFT | 0x07 | src[3:0], dir[4] | src 0..10, dir 0/1 (bit 0 / bit 7) | src > 10; arg > 0x1f (0x13) |
| RX_PUSH | 0x08 | — | RX not full: byte pushed, rx_count+1 | arg!=0 (0x13); RX full (0x17 data fault) |
| DROP | 0x09 | — | byte dropped, nbit reset | arg!=0 (0x13) |
| CMP | 0x0A | cond[4:0], invert[5] | cond 0/1/2/10/11/13/15/18 x invert 0/1 -> F | cond > 18; arg > 0x3f (0x13) |
| CMASK | 0x0B | mask[7:0], value[15:8] | value bits subset of mask | value & ~mask != 0; arg > 0xffff (0x13) |
| LSET | 0x0C | which[0], value[5:1] | value 1 and 16, which 0/1 | value=0; value > 16; arg > 0x3f (0x13) |
| LOOP | 0x0D | which[0] (C128: bit 0 only) | counter 16/2/1: loop-back to this row's ALT, exit to NEXT at counter==1 | counter=0 (0x13 dynamic); arg > 0x1 (0x13) |
| BRANCH | 0x0E | cond[4:0], invert[5] | true -> ALT, false -> NEXT (cond 0/1 x invert) | cond > 18; arg > 0x3f (0x13) |
| TABS | 0x0F | tick[19:0] | tick = Now+k (fires at absolute tick), k=1/65535 | tick <= Now; tick >= 2,000,000 (0x13 dynamic); stamp=1 (0x13) |
| TEVT | 0x10 | offset[19:0] | offset from stamp origin, 0/65535 | stamp=1 (0x13) |
| LIMITABS | 0x11 | tick[19:0] | tick Now+k; expiry -> WAIT 0x11/0x12 | stamp=1 (0x13) |
| LIMITEVT | 0x12 | offset[19:0] | offset from stamp origin | stamp=1 (0x13) |
| TCLEAR | 0x13 | clear_due[0], clear_limit[1] | 01/10/11 clear combinations | arg=0; arg > 3 (0x13) |
| WAIT | 0x14 | cond[4:0], invert[5], stable_ticks[19:6] | N=0 poll (success at first true); N=1/65535 (success at first true + N); limit expiry 0x11 / with WCFG busy 0x12 | cond > 18 (0x13); no valid limit (0x13 dynamic); active due (0x13 dynamic) |
| END | 0x15 | reason[7:0] | 0x01, 0x02 -> done=1, reason=arg | reason not in {0x01,0x02} (0x13) |
| FAULT | 0x16 | reason[7:0] | 0x11/0x12/0x13/0x18 -> fault=1, reason=arg | reason outside that set (0x13) |
| WCFG | 0x17 | busy_reason[0], gate_wait_limit[19:1] | limit 1..; busy 0/1 | arg[19:1]=0 (0x13); busy mismatch with active limit (0x13 dynamic); stamp=1 (0x13) |
| — | 0x18..0x1F | — | — | unconditionally illegal (0x13) |

Row-level static checks (kind dependent, verified in the C128 runtime):
SCALAR bits [89:0] must be 0; BYTE bits [101:0] must be 0, alt == next,
load_kind=3 illegal, load_kind=0 requires push_rx=1 and collect=drive_after=0,
literal must be 0 unless load_kind=2, dir requires drive_after; PHASE words
pass `phase_bad` (duration >= 1, spare [1:0]=0, gate <= 4, route_cmd != 3,
origin requires gate != 0, sample_at=255 requires sample_mode=0,
drive_at/sample_at within duration or 255), input_src <= 10, tail_cond <= 18;
kind 3..15 rows illegal. All -> 0x13 when fetched while running.

## 2. Control-flow and successor tests

- Every kind pair transition: SCALAR->SCALAR, SCALAR->PHASE, SCALAR->BYTE,
  PHASE->SCALAR, PHASE->BYTE, BYTE->PHASE (next honored).
- BRANCH true/false x invert -> ALT / NEXT.
- LOOP loop-back via ALT (i2c100 pattern: row N next=exit, alt=body start),
  counters 16 / 2 / 1; counter=0 -> 0x13.
- PHASE tail_cond after the last P1 -> ALT (true) / NEXT (false), x tail_invert;
  tail exit_pin + exit_cmd applied.
- Successor beyond committed image (next or alt) -> 0x14 (static_bounds).
- Entry row beyond committed image at start -> 0x14 (start_bounds).

## 3. Timer / due / limit / gate tests

- TABS: fire at absolute tick; tick in the past -> 0x13; due expiry unhandled
  (due_valid && Now > D) -> 0x13.
- TEVT / LIMITEVT: origin = stamp E (stamp row sets E on fire); offsets 0 and
  65535.
- LIMITABS / LIMITEVT: expiry while WAIT active -> 0x11 (no busy) / 0x12
  (WCFG busy_reason=1).
- TCLEAR: clear due / clear limit / both; arg=0 -> 0x13.
- WAIT: N=0 poll; N>0 exact tick count (success at first true + N, next row
  +19); no limit -> 0x13; active due -> 0x13.
- Gated phase (gate 1 = pin Low, 2 = pin High, 3 = tail, 4 = !tail): requires
  WCFG gate_wait_limit (else 0x13); gate recognized within limit -> proceed;
  gate expiry (Now >= phase entry + gate_wait_limit) -> 0x12.
- Watchdog: spinning program, run_ticks >= 2,000,000 -> 0x10 (one long test,
  ticks recorded).

## 4. Data-path (TX/RX) tests

- TX_REQ: empty -> 0x16; non-empty -> byte consumed, shift register loaded,
  nbit=8; consumed_tx counter.
- TX_LOAD: collect 0/1; empty -> 0x16.
- RX_PUSH: space -> rx_count+1; full (16) -> 0x17.
- DROP: partial byte dropped.
- BYTE row: load_kind 1 (TX) and 2 (literal) with 16-byte boundary images;
  load_kind 0 (push_rx only) and its illegal combinations; dir 0/1 bit order
  (verified G2.04: dir=0 + MSB-first peer -> stored == literal); push_rx;
  literal with load_kind != 2 -> 0x13; dir without drive_after -> 0x13.
- 16-byte boundary: TX full 16 (17th request -> 0x16), RX full 16
  (17th push -> 0x17).

## 5. Pin / route / policy tests

- GPIO: drive Low / High / release on all 8 pins; oe 0 (release).
- Routed pin: output continuously reflects `driven` (not the proposed value);
  GPIO write to a routed pin deactivates the route (G2.04 behavior).
- ROUTE: mode 1 continuous drive; mode 2 open-drain (driven=0 -> Low,
  driven=1 -> release); mode=3 -> 0x13; active=1 with mode=0 -> 0x13.
- Pin policy (pin_policy -> 0x15): drive beyond drive_allow; High drive on an
  open-drain pin.
- Phase route_cmd 0..2 (3 -> phase_bad 0x13).
- Config (contract section 3): initial_value/oe, drive_allow, open_drain via
  CFG0/CFG1/CFG2 before seal; per-protocol presets (SPI0 0A/0B/0B/00,
  SPI3 0B/0B/0B/00, I2C 00/02/03/03).

## 6. Configuration-transition tests (REQ-013)

- Legal 9-step sequence -> done=1, reason=0x01 (baseline i2c100 image).
- begin_load while running -> abort, reason 0x03 (execution stopped).
- begin_load after clean done -> reason 0x03 marker; start/arm before the new
  load completes -> 0x13 (host_illegal).
- tx_we after seal -> host_illegal -> reject 0x13.
- image_we after seal (loading=0) -> rejected.
- start without seal or without arm -> 0x15 (start_policy_bad).
- Two host commands in one cycle -> 0x13 (host_illegal).
- rx_re while running -> 0x13 (host_illegal).
- Host STOP while running -> reason 0x03, done=0, fault=0 (verified 2026-11-10
  in the RTL terminal chain: stop precedes end_intent; terminal states
  preserved if already done/fault).
- clear_execution: full state reset (running/done/fault/reason/armed/due/
  limit/started/wait counters/phase state; image store untouched).

## 7. Simultaneous-effect tests (G3.01 problem statement)

- STOP + row fire in the same cycle: STOP wins (fire vetoed by the terminal
  chain), reason 0x03.
- Reject + fire in the same cycle: reject_now vetoes fire; fault=1 with
  reject_reason.
- clear_execution + fire: clear wins (global veto), full reset.
- END (end_intent) + STOP in the same cycle: STOP precedes END in the chain
  -> 0x03, not done.
- WAIT success and limit expiry on the same tick: pin down which effect wins
  (retire_intent vs independent_reason priority) and record the outcome.
- Host command + row fire in the same cycle: command accepted, fire proceeds
  per the fire/reject/veto logic; no double action.

## 8. Lint / syntax

- iverilog syntax pass on core + decode + payload + pins at the G3.01 commit.
- Flow lint checks (G2.05 precedent: 0 unmapped / 0 latches / 0 lint errors).

## 9. Acceptance mapping

- "Each approved operation/configuration transition has matching traces":
  section 1 (all 28 ops, legal column) + section 6 (all host transitions).
- "Legal boundary and invalid-operation behavior is checked": section 1
  boundary/invalid columns + sections 2-7 (0x10..0x18, 0x03, boundaries).
- "Lint/syntax checks pass": section 8.

Open items to pin down at G3.01 start (each resolved by its test, outcome
recorded in the matrix revision): the same-tick WAIT-success/limit-expiry
priority (section 7); gate-expiry reason when a WAIT is also active (0x11 vs
0x12 interplay with busy reason).

## Close-out note (2026-11-12, G3.01 complete)

Section 9 open items resolved by their tests (full coverage:
docs/g301-results-v1.0.md; evidence: evidence/G3/g301-2026-11-10/):

1. Same-tick WAIT success + limit expiry: reject_now blocks fire — the
   fault wins (0x11 without WCFG busy, 0x12 with busy_reason=1). Legal
   pattern is WAIT -> TCLEAR -> continue (f2-wait-legal-pattern).
2. Gate expiry with a WAIT active: refined to 0x11 (busy_reason=0) / 0x12
   (busy_reason=1) per the minimum-code fault model; phase_missed (gate not
   recognized within the phase duration) preempts gate_expired (0x13).

Result: 176/176 family cases pass (f1 60/60, f2 53/53, f3 63/63); lint
exit 0. This note closes the matrix for G3.01; it remains the baseline
record.
