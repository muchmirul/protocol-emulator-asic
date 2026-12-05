# G5.04 Gap B — near-deadline collision check on frozen B17 (2026-12-05)

**Scope / authority:** delegated approval on behalf of the owner (advisor `fpga chip js`,
2026-12-05) under the existing owner-authorized "solve it" (2026-12-04) in-flight record
`0e380c6`: one bounded G5.04 Gap B near-deadline collision check on frozen B17
(`57c21a7`), unchanged bench, one compile + at most one native attempt per CASE 0–4,
stop at first mismatch/incompatibility/cap/missing evidence; no retries, no cap bumps,
no fix or retargeting without review. Envelope: 20 s / 512 MiB per native invocation
under shared `evidence/G5/native.lock` (`flock -n`).

## Preflight (read-only, before execution)

- **Bench:** `evidence/G5/d07-candidate-v1/watchdog-priority/watchdog_tb.sv`,
  SHA-256 `e677c2114b7da5e2a952780707965fbcee21fac7d38128bbf6ba3d9b5d610380` (advisor-pinned),
  **unchanged**. Self-contained oracle: exact CRC-checked SPI0 request/response framing,
  raw core/data_unit event + OE checks at the sampled deadline edge, then settled host
  STATUS (op 0x01) and READ_RX (op 0x22) where reached.
- **DUT inputs (7, all pre-pinned in `provenance.json` before execution):** six DUT/host
  blobs taken from commit `57c21a7` (`evidence/G4/g404-switching-2026-11-17/rtl/`) — all six
  match the G4.07 freeze manifest set `rtl_and_reviewed_semantics`; wrapper
  `tt_um_g3_c128_256.v` byte-identical to the frozen wrapper (SHA-256 `d205a9e0…a751`).
- **D07-v1 delta:** the D07-v1 candidate (`27a4448`) differs from B17 in exactly 3 of the
  7 sources — `g303_nibble_host.sv`, `g2_c128.sv`, `g2_record_fetch.sv`. The D07-v1
  2026-11-22 run (5/5 PASS, `run-artifacts.json`) is **bench precedent, not B17 evidence**.
- **Compatibility (static):** hierarchy `dut.dut` (host) → `.core` (g2_c128) →
  `.data_unit` (g2_ac_serial_payload) resolves on B17; every bench-referenced core signal
  (`running`, `run_ticks` [21-bit reg], `Now = zero_extend(run_ticks)+1`, `reject_now`,
  `reject_reason`, `rx_push`, `reason`, `fault`, `done`) and data_unit signal
  (`raw_rx_full`, `rx_count`, `rx_mem`, `consumed`, `raw_reason`) exists; all frame ops
  dispatched by the B17 host (0x00 DISC, 0x01 STAT, 0x10 BEGIN, 0x11 WRITE, 0x12 COMMIT,
  0x20 ARM, 0x21 START, 0x22 READRX); B17 watchdog line present at `g2_c128.sv:361`
  (`if(running&&Now>=22'd2000000) independent_reason=8'h10;`, final priority); terminal
  arbitration `if(stop) … else if(reject_now)` at `g2_c128.sv:375-380`.
- **ChipSim disposition:** not used — the chipsim hdl adapter has no plusargs support
  (the bench `$value$plusargs("CASE=%d")` and `$fatal`s without it) and the project
  envelope (shared `native.lock` + 20 s + 512 MiB) is enforced externally around native
  invocations; the native Icarus pattern is the established B17 G5.04 evidence pattern
  (Gap C/D/A).
- **Counter deposit:** `core.run_ticks` written directly by the bench (only direct TB
  write to DUT state) is **test-only**: it is not a full elapsed two-million-cycle run,
  not unassisted reachability of the injected state, not normal-END / reset /
  framed-STOP-collision coverage, and not acceptance.

## Results (attempt-1, first and only attempts)

| Case | Scenario | B17 result |
|---|---|---|
| 0 | no overflow; deposit 1,999,998; two native increments | **PASS** — no early watchdog at 1,999,999 (`reject_now=0`, `Now=1,999,999`, running); FAULT `0x10` at exactly 2,000,000, OE `00` (atomic pin release); STATUS state=8 reason=10 ticks=2000000 partial=1 |
| 1 | genuine RX overflow, no deposit | **PASS** — genuine isolated overflow FAULT `0x17` at tick 624 (independent of the watchdog); rx=1 consumed=2; prefix intact via READ_RX |
| 2 | 2,000,000 coincidence (watchdog vs overflow) | **PASS** — `0x10` chosen over `0x17` at the deadline edge; atomic terminal + OE `00`; **no extra accepted RX byte** (rx=1, consumed=2, READ_RX prefix `expected_byte(0)` intact); STATUS state=8 reason=10 ticks=2000000 |
| 3 | physical STOP sampled at the same deadline edge (watchdog + overflow + STOP) | **FAIL on B17** — deadline edge latched FAULT `0x10` (after edge: `running=0 fault=1 reason=10 OE=00 rx=1 consumed=2`); expected STOPPED `0x03` / no-fault terminal **not reached**; bench `$fatal` "terminal expected 03" (`watchdog_tb.sv:130`) at t=95,476 ns; settled STATUS/READ_RX section NOT reached (not recorded) |
| 4 | overflow one tick earlier (1,999,999) | **NOT RUN** — stop-at-first-mismatch rule; at most one attempt per case; no retries |

Execution: 1 compile (rc 0, 0.059 s, empty log; vvp SHA-256 `eeb1c73d3dd3efe6dde9800bf2cf8d6e6b47faf04989fd318400eb852b319476`, digest recorded,
binary not committed) + 4 case attempts (0.116–0.161 s each), all inside the envelope,
fresh `attempt-1/` dirs, first logs retained verbatim with digests in `run-record.json`.

## CASE 3 — concrete B17 finding (blocker for the STOP-priority portion of Gap B)

On B17 the sampled physical STOP does **not** win the 2,000,000-deadline collision edge.
Source-level mechanism (frozen B17, verified read-only):

- `g303_nibble_host.sv:69` `wire wire_stop = ui_in[6];` — the physical STOP is a wire input.
- `g303_nibble_host.sv:435-442` `else if(wire_stop) begin … core_stop <= 1; state <= ST_STOPPED; image_valid <= 0; armed <= 0; …` — the host's STOP transfer into the core is **registered** (non-blocking): it takes effect at the *next* posedge.
- `g303_nibble_host.sv:142` `.stop(core_stop)` — the core's `stop` input is that registered wire.
- `g2_c128.sv:361` `if(running&&Now>=22'd2000000) independent_reason=8'h10;` (combinational, final priority in the rejection chain) and `g2_c128.sv:102` `reject_now=!clear_execution&&(reject_reason!=0)`.
- `g2_c128.sv:375-380` `if(stop) … else if(reject_now) …` — the core's internal arbitration is STOP-first, but at the deadline posedge the core still sees `stop=0` (host registration one cycle late) while `reject_now=1` (Now=2,000,000) → the watchdog latches `fault=1, reason=0x10`. On the following edge the core sees `stop=1`, but the stop branch's guard `if(running||(!done&&!fault&&reason==0))` (`g2_c128.sv:377`) is false (fault=1), so the STOPPED/`0x03` terminal is never latched.

The D07-v1 candidate (which differs in exactly these files) passes this case (its
2026-11-22 case3.log: STOPPED `0x03`, no fault). This is therefore consistent with the
known D07 defect family on the frozen baseline: **B17 fails the sampled physical STOP
priority at the watchdog deadline edge; the D07-v1 candidate fix passes it.** This is a
genuine B17 evidence result (negative), not a bench/source/oracle mismatch — all inputs
verified frozen and the bench unchanged. Disposition (fix, waiver, or scope decision)
routes to the owner/advisor; nothing is adapted within this grant.

## Coverage limits (per grant)

- Counter deposit is test-only (see preflight): no full 2M-elapsed run, no
  unassisted-reachability claim, no counter-continuity claim over the injected interval.
- Not normal-END coverage, not reset coverage, not framed-STOP-collision coverage
  (this is a physical wire STOP, `ui_in[6]`).
- CASE 4 not run; the 1,999,999 overflow-priority data point on B17 is therefore absent
  (the D07-v1 precedent has it, but that is not B17 evidence).
- CASE 3 settled host STATUS/READ_RX not reached (raw deadline check failed first).
- Wrapper-simulation level only; no pad/asynchronous timing, no silicon behavior.
- No RTL, freeze, budget/capacity, waiver, gate, or publication change; no C3/hardware.
  B17 baseline `57c21a7` unchanged; D07-v1 remains a candidate (uninstalled).

## Records

- `provenance.json` — inputs pre-pinned before execution (8/8 hashes), exact commands,
  envelope, authority; post-execution append: vvp digest + execution result.
- `attempt-1/compile.log` (empty), `attempt-1/case{0,1,2,3}.log` (verbatim first logs),
  `attempt-1/run-record.json` (rc, durations, log digests, bench verdicts).
- CASE 3 failure preserved as-is; no retry performed (grant rule).

## Disposition (2026-12-05, advisor review — appended; no new execution)

**Not approved:** CASE 4, retries, a waiver, a patch/install/re-freeze, or candidate
substitution under the spent bounded grant. CASE 4 would add a pre-deadline control but
cannot resolve the sampled physical STOP priority failure, so it does not dispose of the
CASE 3 result.

**Advisor verification of this evidence (2026-12-05):** 7/7 frozen sources and the
unchanged bench; all 22 embedded frame CRCs and the 256-byte image CRC; the committed
first logs; and the CASE 3 edge-level failure. The source sequence (host `core_stop`
registered one cycle late; core STOP-first arbitration seeing `stop=0` at the deadline
edge) explains the **core terminal result** (watchdog FAULT `0x10` latched; STOPPED
`0x03` not reached). Do not infer a host wire STATUS result from it.

**Records qualification (append-only; the earlier sections' wording is qualified, not
rewritten):**
- The OE=`00` readings (CASE 0, 2, 3) were **recorded at the bench's +1 ns sample** — a
  sampled value, not a waveform observation and not a settled host STATUS/READ_RX
  observation. The earlier "atomic terminal / atomic pin release" phrasing is the
  characterization supported by that single sample, not by waveform-level or settled-host
  evidence.
- D07-v1 precedents are **candidate-only** evidence. The owner-adopted D07-v2 is also
  **uninstalled**, and its other controls do not establish this exact collision.
- Tree state: the compiled `watchdog.vvp` was committed in `eeb5b4a` and untracked in
  `c4446bd`; it remains on disk locally, **untracked**, digest-matched to the recorded
  `eeb1c73d…` — i.e., **not absent from history** (present at `eeb5b4a`); tracked paths
  are otherwise clean.

**Status:** Gap B remains **open without waiver**. The baseline decision (how the frozen
B17 deadline-edge physical-STOP result is to be handled — e.g., candidate install vs
re-freeze vs scope decision) is **routed to the owner**; no further action under the
spent grant. No files deleted; no push.
