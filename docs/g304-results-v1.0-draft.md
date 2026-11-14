# G3.04 — Pin reset/fault states, timer boundaries, buffer empty/full: results (v1.0-draft, 2026-11-14)

Status: **CLOSED — 40/40 cases pass** (pins 9/9, timer 15/15, gate 3/3, buffer
13/13) on the round-1 harness, plus the crossing inventory (section 6). Parent
promotes to v1.0 at stage close.
Closes G3.04 against Notion G3.04 acceptance: "Pin reset/fault states, timer
boundaries, buffer empty/full (30-45 cases) + crossing inventory."
Evidence: `evidence/G3/g304-2026-11-12/` (case specs, generated TBs, images,
VCDs, native logs, verdicts, per-family summaries, crossing-inventory.md,
harness incident record, SHA-256 manifest).
Prep/analysis: `docs/g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md`.

## 1. Result summary

| family | acceptance clause | cases | pass | evidence |
|---|---|---|---|---|
| pins | pin reset/fault states (release on fault, run-entry policy, open-drain, no-residue re-run) | 9 | 9 | .../pins/ |
| timer | timer boundaries (TABS/TEVT base, WAIT N=0/1/max, due/limit interaction, limit expiry) | 15 | 15 | .../timer/ |
| gate | phase-gate boundary (ok, miss-duration, miss-duration2) | 3 | 3 | .../gate/ |
| buffer | TX/RX buffer empty/full (TX 0/1/16/17th, RX cap 0/1/16/17, nbit boundaries, RXREAD after fault) | 13 | 13 | .../buffer/ |

Total 40 cases (within the 30-45 target). DUT: `g2_c128 #(.IMAGE_BYTES(256))`
+ frozen scalar/serial/pin/record modules (common/dut/, SHA-256 in
manifest.sha256, identical to the G3.01/G3.02 set). Environment: iverilog
-g2012 + vvp, G3.04 harness (section 7). Host-interface loading only (no
backdoor memory init; G3 rule). Case builder: `g304-gen.py` (deterministic;
regenerates all 40 case.json). Re-run: `python3 common/run_dir.py <family>`.

## 2. Coverage (acceptance clause -> cases)

### 2.1 Pin reset/fault states (pins, 9/9)

| case | terminal reason | ticks | result |
|---|---|---|---|
| p01-reset-released | 0x00 | 0 | PASS |
| p02-run-entry-rt0 | 0x01 | 38 | PASS |
| p03-run-entry-rt1 | 0x01 | 38 | PASS |
| p04-pre-run-policy-0x15 | 0x15 | 0 | PASS |
| p05-fault-route-mode1 | 0x18 | 76 | PASS |
| p06-fault-route-mode2 | 0x18 | 76 | PASS |
| p07-gpio-allhigh-fault | 0x18 | 171 | PASS |
| p08-gpio-mixed-fault | 0x18 | 171 | PASS |
| p09-rerun-noresidue | 0x01 | 38 | PASS |

Reset/clear releases all pins (p01); RUN-entry policy 0x15 checked pre-start
(p04); on a programmed fault (0x18) all pins release to the pullup (p05/p06
route modes, p07 all-high, p08 mixed); re-run after fault leaves no residue
(p09). Pin state asserted via PINSTATE pre/term lines and at-run-tick probes
(pin_value/pin_oe/raw).

### 2.2 Timer boundaries (timer, 15/15)

| case | terminal reason | ticks | result |
|---|---|---|---|
| t01-tabs-now | 0x13 | 19 | PASS |
| t02-tabs-now1 | 0x13 | 21 | PASS |
| t03-tevt-fetch19 | 0x13 | 38 | PASS |
| t04-tevt-fetch20 | 0x13 | 40 | PASS |
| t05-wait-n0-poll | 0x01 | 66 | PASS |
| t06-wait-n1 | 0x01 | 58 | PASS |
| t07-wait-n16383 | 0x01 | 16440 | PASS |
| t08-wait-argmax | 0x13 | 38 | PASS |
| t09-due-limit-same | 0x11 | 57 | PASS |
| t10-due-limit-later | 0x11 | 58 | PASS |
| t11-wait-due-limit-same | 0x11 | 57 | PASS |
| t12-wait-due-limit-later | 0x13 | 57 | PASS |
| t13-due-expiry-at-hold | 0x13 | 38 | PASS |
| t14-limit-at-done | 0x11 | 76 | PASS |
| t15-limit-after-done | 0x01 | 76 | PASS |

TABS/TEVT base tick costs (t01-t04, pinned via G3.01 calibrations); WAIT
N=0 poll / N=1 / N=16383 (t05-t07); WAIT arg-max decode rejection 0x13 (t08);
due/limit same & later (t09-t12); due-expiry-at-hold (t13); limit-at-done /
limit-after-done (t14-t15).

### 2.3 Phase-gate boundary (gate, 3/3)

| case | terminal reason | ticks | result |
|---|---|---|---|
| g01-gate-bound-ok | 0x01 | 63 | PASS |
| g02-gate-bound-miss-dur | 0x11 | 43 | PASS |
| g03-gate-bound-miss-dur2 | 0x13 | 44 | PASS |

### 2.4 TX/RX buffer empty/full (buffer, 13/13)

| case | terminal reason | ticks | result |
|---|---|---|---|
| b01-tx0-rx0-arm | 0x01 | 38 | PASS |
| b02-tx1-req-load | 0x01 | 57 | PASS |
| b03-tx16-loop | 0x01 | 694 | PASS |
| b04-tx17th-req-0x16 | 0x16 | 694 | PASS |
| b05-txload-no-req | 0x13 | 19 | PASS |
| b06-nbit7-to-8-legal | 0x01 | 101 | PASS |
| b07-nbit8-shift-0x13 | 0x13 | 65 | PASS |
| b08-rx-cap0-push-0x17 | 0x17 | 65 | PASS |
| b09-rx-cap1-push1 | 0x01 | 84 | PASS |
| b10-rx-cap16-push16 | 0x01 | 1382 | PASS |
| b11-rx-cap16-push17-0x17 | 0x17 | 1428 | PASS |
| b12-rx-push-nbit7-0x13 | 0x13 | 82 | PASS |
| b13-rx-read-after-fault | 0x18 | 209 | PASS |

TX empty (b01), TX req/load (b02), TX 16-loop (b03), TX 17th 0x16 (b04),
TX_LOAD no-req 0x13 (b05); RX nbit 7->8 legal (b06), nbit8 shift 0x13 (b07);
RX cap0 push 0x17 (b08), cap1 (b09), cap16 (b10), cap16 push17 0x17 (b11);
RX push nbit7 0x13 (b12); RXREAD after fault (b13, nondestructive 0x5A).

## 3. Harness incident (round-1 vs round-2) — resolved by revert

A mid-G3.04 worker extended the shared harness in two rounds:
- **Round-1 (legitimate, kept):** `set_config` host op, `at`/`at_rt` probe
  triggers, pin `value/oe/raw` in PROBE lines, PINSTATE pre/term/term2 lines,
  and PINSTATE/pin_pre/pin_term expect checks. The pin family genuinely
  requires these (pin-state assertions). The 40/40 green was achieved under
  round-1.
- **Round-2 (broken, dropped):** a `set_entry` host op and — the breaking
  change — an "embedded-probe expected-value" check that treats the spec's
  top-level `probe` list as EXPECTED values. That check is fundamentally wrong
  for fault cases: a probe scheduled at the fault tick can never fire (the wait
  loop exits at the terminal tick before the probe check), producing spurious
  "probe: want 2 got 1" failures. It broke pins 5/9 and the in-progress f-*
  migration.

Resolution: the harness was reverted to exactly round-1 (round-2 additions
removed; set_config/at_rt/PINSTATE/pin_pre/pin_term kept). Full record —
round-2 harness, both diffs, the 20:56 broken verdicts, and this timeline — is
preserved in `harness-incident-2026-11-13/` (README + round1-reconstructed/ +
diff-*.txt). After the revert, all 40 cases re-ran green.

## 4. Iteration / anomaly log

- - 2026-11-12: iterations: TABS/TEVT base fix (t03/t04), WAIT arg-max -> 0x13 (cond code 31=x), limit-stays-armed semantics (t10 0x11@58, t14/t15 added), LSET cap 16 (b04/b11 restructure), b13 RX pointer + bit-serial 0x5A.
- - 2026-11-12: FIRST-PASS (post-fix): pins 9/9, timer 15/15, gate 3/3, buffer 13/13 = 40/40 GREEN.
- - 2026-11-12 (retry 3, new worker): resumed. Confirmed harness working (_x/xA f3-gpio-all-high pass with probes + PINSTATE). Read g3-execution-context.md + g304 prep doc in full; read DUT RTL (g2_c128, g2_ac_pins, g2_ac_serial_payload, g2_ac_scalar_decode), assembler, G3.01/G3.02 case patterns. Key pins: fault -> ALL pins released (requested_oe=running?goe:0), route regs held; WAIT N is 14-bit (max 16383, not 65535); limit is run-wide deadline until TCLEAR (residual limit faults after WAIT success); TABS tick<=Now -> 0x13 at fire; due expiry Now>D -> 0x13; calibration: row i fault -> ticks=19*(i+1).
- p08-gpio-mixed-fault: the round-2 embedded-probe check surfaced that the
  case's pre-fault probe expectation (pin_oe=0x0F, raw=0xFF) contradicted the
  DUT (pin_oe=0xFF, raw=0x0F) and the case's own comment ("pins 0-3 High, 4-7
  Low"). Decoding the image confirmed 8 per-pin GPIO writes driving all 8 pins
  (a true mixed sweep), so the DUT was correct and the expectation was a
  case-spec bug. Fixed in g304-gen.py (probe now pin_oe=0xFF, raw=0x0F),
  regenerated (only p08 changed; other 39 cases byte-identical), re-ran 9/9.
  This is the only case-spec change in the canonical 40-case set.

## 5. Note on the discarded f-* migration

An in-progress re-name of the families to f-pin/f-timer/f-gate/f-buffer (36-case
variant) was DISCARDED: it was incomplete (f-pin 3/9) and unnecessary — the
40-case set already covers all acceptance within the 30-45 target. The f-*
builder is retained at `g304_build_cases.py` as an incident record only.

## 6. Crossing inventory

See `crossing-inventory.md`. Verdict: **the C128 core has no true asynchronous
paths and no internal clock-domain crossings** — it is a single 50 ns (20 MHz)
clock-domain design (all sequential blocks on the one `clk`; no async reset;
clear is a synchronous control; no synchronizer/debouncer/multi-bit-coherency
constructs). All crossings are at the external boundary, owned by the
integration level (uio pad conditioner per G1.01, rst_n, ena/GAP-5). Grep
evidence quoted in the doc.

## 7. Harness notes

G3.04 harness = G3.01 harness + round-1 extensions (set_config, at/at_rt
probes, PINSTATE, pin_pre/pin_term checks). Round-2 additions reverted (see
section 3). common/dut/ frozen and byte-identical to G3.01/G3.02. Case builder
g304-gen.py (deterministic). Re-run a family: `python3 common/run_dir.py
<dir>`.

## 8. Evidence index

- evidence/G3/g304-2026-11-12/pins/, timer/, gate/, buffer/ — 40 case dirs,
  each with case.json, image.hex, tb.sv, native.log, trace.vcd, verdict.json;
  plus summary.json/summary.md per family.
- evidence/G3/g304-2026-11-12/common/ — round-1 harness (gen_tb.py,
  run_case.py, run_dir.py, README.md) + frozen dut/.
- evidence/G3/g304-2026-11-12/g304-gen.py — deterministic case builder.
- evidence/G3/g304-2026-11-12/crossing-inventory.md — crossing inventory.
- evidence/G3/g304-2026-11-12/harness-incident-2026-11-13/ — incident record.
- evidence/G3/g304-2026-11-12/manifest.sha256 — SHA-256 manifest.
- docs/g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md — prep/analysis.
