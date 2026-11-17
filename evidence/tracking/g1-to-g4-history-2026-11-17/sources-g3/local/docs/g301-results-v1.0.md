# G3.01 — Execution state and operation semantics: results (v1.0, 2026-11-12)

Status: **complete — all 176 family cases pass (60/60 + 53/53 + 63/63)**.
Closes G3.01 against the acceptance criteria of the v1.0-baseline operation
test matrix (docs/g301-operation-test-matrix-v1.0-baseline.md). Evidence:
`evidence/G3/g301-2026-11-10/` (case specs, generated TBs, images, VCD
traces, native logs, verdicts, per-family summaries, SHA-256 manifest).

Acceptance (Notion G3.01): "Each approved operation/configuration transition
has matching traces; legal boundary and invalid-operation behavior is
checked; lint/syntax checks pass."

## 1. Result summary

| family | scope (matrix) | cases | pass | evidence |
|---|---|---|---|---|
| f1-ops | section 1: all 28 scalar ops, legal/boundary/invalid | 60 | 60 | evidence/G3/g301-2026-11-10/f1-ops/ |
| f2-flow-timer | sections 2+3: successors, branches, loops, phases/tail, TABS/TEVT/LIMIT/TCLEAR/WAIT, gates, watchdog | 53 | 53 | .../f2-flow-timer/ |
| f3-data-pin-host | sections 4-7: TX/RX/BYTE rows, pins/routes/policy, host transitions, simultaneous effects | 63 | 63 | .../f3-data-pin-host/ |
| smoke | harness bring-up (pre-family, commit 37b0eaa) | 3 | 3 | .../smoke/ |

DUT: `g2_c128 #(.IMAGE_BYTES(256))` with shared scalar decode, serial
payload, and pin model — the G2.04 candidate-C RTL, unchanged (frozen copies
in evidence/G3/g301-2026-11-10/common/dut/, SHA-256 in manifest.sha256).
Environment: iverilog -g2012 + vvp, shared harness (common/gen_tb.py,
run_case.py, run_dir.py). Host-interface loading only across the entire
suite (G3.05 no-backdoor constraint applied preemptively).

## 2. Coverage table (matrix -> cases)

All case names below live in the family directories; each case dir contains
case.json (spec), image.hex, tb.sv, trace.vcd, native.log, verdict.json.

### Section 1 — operation coverage (28 ops)

| op | legal / boundary | invalid |
|---|---|---|
| NOP | f1-nop-ok | f1-nop-arg (0x13) |
| GPIO | f1-gpio-p0-lo, f1-gpio-p0-hi, f1-gpio-p7-hi, f1-gpio-oe0 (release), f1-gpio-routed (deactivation) | f1-gpio-arg (0x13) |
| ROUTE | f1-route-m1 (drive), f1-route-m2-low + f1-route-m2-rel (open-drain) | f1-route-a1m0, f1-route-m3, f1-route-arg (0x13) |
| LIT_LOAD | f1-lit-00, f1-lit-ff (collect) | f1-lit-arg (0x13) |
| TX_REQ | f1-tx-req, f3-txreq-nonempty (byte consumed, nbit=8) | f1-tx-req-arg, f1-tx-req-empty + f3-txreq-empty (0x16) |
| TX_LOAD | f3-txload-collect0, f3-txload-collect1 | f1-tx-load-arg, f1-tx-load-noresp, f3-txload-empty (0x16), f3-txload-no-req |
| DRIVE | f1-drive-noshift (dir latch, serial order via f1-shift-dir*) | f1-drive-arg (0x13) |
| SHIFT | f1-shift-dir0 (MSB-first), f1-shift-dir1 (LSB-first), f1-shift-full | f1-shift-src11 (src>10 -> 0x13) |
| RX_PUSH | f1-rx-push, f3-rxpush-space (rx_count+1) | f1-rx-full, f3-rxpush-full-17th (0x17), f1-rx-nocoll |
| DROP | f1-drop, f3-drop-partial (partial byte, nbit reset) | f1-drop-arg (0x13) |
| CMP | f1-cmp-true, f1-cmp-false, f1-cmp-inv, f1-cmp-l0 (loop0==0), f1-cmp-nbit (nbit==8&&collect), f1-cmp-obs (observed bits), f1-cmp-tx (TX-not-empty), f1-cmp-cmask + f1-cmp-cmask-neg (cond 15) | f1-cmp-cond19 (cond>18 -> 0x13) |
| CMASK | f1-cmask-subset (value subset of mask) | f1-cmask-arg (0x13) |
| LSET | f1-lset-which1 (which 0/1; value 1..16 used throughout f2 loops) | f1-lset-0 (value=0 -> 0x13), f1-lset-17 (value>16 -> 0x13) |
| LOOP | f2-loop-c16, f2-loop-c2 (loop-back via ALT), f2-loop-c1 (exit at counter==1) | f2-loop-c0 (counter=0 -> 0x13), f1-loop-arg (0x13) |
| BRANCH | f2-branch-true, f2-branch-false | f2-branch-true-inv, f2-branch-false-inv, f1-branch-arg (0x13) |
| TABS | f2-tabs-schedule (fire at absolute tick, k=1 and 65535) | f2-tabs-past (tick<=Now -> 0x13), f2-tabs-due-expiry (0x13), f1-tabs-stamp (stamp=1 -> 0x13) |
| TEVT | f2-tevt-off0, f2-tevt-off25, f2-tevt-off65535 (offsets from stamp origin) | (stamp=1 covered by f1-tabs-stamp pattern) |
| LIMITABS | f2-limitabs-wait-0x11 (expiry -> 0x11) | (stamp=1 pattern as above) |
| LIMITEVT | f2-limitevt-wait-0x11, f2-limitevt-wait-0x12 (busy) | — |
| TCLEAR | f2-tclear-due, f2-tclear-limit, f2-tclear-both (01/10/11) | f2-tclear-arg0 (arg=0 -> 0x13) |
| WAIT | f2-wait-n0 (poll, first-true), f2-wait-n1 + f2-wait-n2 (first-true + N, +1 tick per N unit), f2-wait-obs, f2-wait-legal-pattern (WAIT then TCLEAR) | f1-wait-cond19 (0x13), f2-wait-nolimit (0x13), f2-wait-activedue (0x13) |
| END | f1-end-02 (done=1, reason=0x02; 0x01 is the terminal of every legal run) | f1-end-03 (reason outside {0x01,0x02} -> 0x13) |
| FAULT | f1-fault-0x13 (fault=1, reason=0x13) | f1-fault-0x01 (reason outside set -> 0x13) |
| WCFG | (gate_wait_limit used across f2-gate-*; busy 0/1 across f2-limitevt-*) | f1-wcfg-nolimit (arg[19:1]=0 -> 0x13), f1-wcfg-mismatch (0x13), f1-wcfg-stamp (stamp=1 -> 0x13) |
| 0x18..0x1F | — | f1-op-0x18 (unconditionally 0x13) |

Row-level static checks (SCALAR/BYTE/PHASE field rules, kind 3..15):
exercised through the BYTE-row rejects in f3 (f3-byte-nopush-raw13,
f3-byte-dir-nodrive-raw13, f3-byte-lit-lk1-raw13, f3-byte-lk0-*-reject,
f3-phase-routecmd3-reject) and the op-level rejects above.

### Section 2 — control flow and successors

| point | cases |
|---|---|
| all six kind-pair transitions (next honored) | f2-kp-ss, f2-kp-sp, f2-kp-ps, f2-kp-pb, f2-kp-sb, f2-kp-bp |
| BRANCH true/false x invert | f2-branch-true, f2-branch-false, f2-branch-true-inv, f2-branch-false-inv |
| LOOP counters 16/2/1 and 0 | f2-loop-c16, f2-loop-c2, f2-loop-c1, f2-loop-c0 |
| PHASE tail_cond after last P1, x tail_invert, exit pin/cmd | f2-tail-true, f2-tail-false, f2-tail-true-inv, f2-tail-false-inv, f2-exit-cmd |
| successor beyond committed image (0x14) | f2-succ-out |
| entry row beyond committed image at start (0x14) | f2-start-out |
| row-fire tick model calibration (Now = 20 + 19*i) | f3-calib-row1-tick, f3-calib-row2-tick, f3-calib-row3-tick |

### Section 3 — timer / due / limit / gate

| point | cases |
|---|---|
| TABS fire / past / due-expiry | f2-tabs-schedule, f2-tabs-past, f2-tabs-due-expiry, f2-tabs-due-active |
| TEVT / LIMITEVT offsets 0..65535 | f2-tevt-off0, f2-tevt-off25, f2-tevt-off65535, f2-limitevt-wait-0x11/0x12 |
| LIMITABS/LIMITEVT expiry while WAIT | f2-limitabs-wait-0x11, f2-limitevt-wait-0x11, f2-limitevt-wait-0x12 |
| TCLEAR due/limit/both, arg=0 | f2-tclear-due, f2-tclear-limit, f2-tclear-both, f2-tclear-arg0 |
| WAIT N=0 poll, N>0 exact count, no limit, active due | f2-wait-n0, f2-wait-n1, f2-wait-n2, f2-wait-nolimit, f2-wait-activedue |
| gated phase: gate 1/2/3/4 recognized, no-limit reject, expiry | f2-gate-high-ok, f2-gate-ok, f2-gate-tail, f2-gate-notail, f2-gate-nolimit, f2-gate-expire-0x11, f2-gate-expire-0x12, f2-gate-tail-neg-0x12 |
| watchdog (run_ticks >= 2M -> 0x10) | f2-watchdog-2m |

### Section 4 — data path (TX/RX)

| point | cases |
|---|---|
| TX_REQ empty / non-empty / consumed counter | f3-txreq-empty (0x16), f3-txreq-nonempty, f1-tx-req |
| TX_LOAD collect 0/1, empty | f3-txload-collect0, f3-txload-collect1, f3-txload-empty (0x16), f3-txload-no-req |
| RX_PUSH space / full (17th push -> 0x17) | f3-rxpush-space, f3-rxpush-full-17th |
| DROP partial byte | f3-drop-partial |
| BYTE load_kind 1 (TX) and 2 (literal), 16-byte boundary | f3-byte-tx-16, f3-byte-tx-17th (17th request -> 0x16), f3-byte-lit-16row |
| BYTE dir 0/1 bit order | f3-byte-dir0-msb, f3-byte-dir1-lsb |
| BYTE load_kind 0 legal (push_rx) + illegal combinations | f3-byte-pushrx-legal, f3-byte-lk0-collect-reject, f3-byte-lk0-drive-reject, f3-byte-lk0-nopush-reject, f3-byte-nopush-raw13, f3-byte-dir-nodrive-raw13, f3-byte-lit-lk1-raw13 |

### Section 5 — pin / route / policy

| point | cases |
|---|---|
| GPIO drive Low/High/release on all 8 pins | f3-gpio-all-low, f3-gpio-all-high, f3-gpio-release-p0..p7 (8) |
| routed pin reflects `driven` continuously | f3-route-mode1-continuous |
| GPIO write deactivates route | f3-route-gpio-deactivates |
| ROUTE mode 1 / mode 2 open-drain | f3-route-mode1-continuous, f3-route-mode2-od |
| ROUTE mode=3, active with mode=0 | f3-route-mode3-reject, f3-route-active-mode0-reject (0x13) |
| pin policy (0x15): beyond drive_allow, High on open-drain | f3-pinpolicy-beyond-allow-spi0, f3-pinpolicy-high-on-od-i2c |
| phase route_cmd 3 -> phase_bad | f3-phase-routecmd3-reject |
| per-protocol CFG presets | G2.02-G2.04 protocol images (SPI0/SPI3/I2C) re-run through the shared harness; config registers exercised by f3-config-legal-9step (i2c100 image) |

### Section 6 — configuration transitions (REQ-013)

| point | cases |
|---|---|
| legal 9-step sequence -> done=1, reason=0x01 | f3-config-legal-9step |
| begin_load while running -> abort 0x03 | f3-config-beginload-midrun |
| begin_load after clean done -> new load session | f3-config-beginload-after-done |
| arm/start before seal completes (host_illegal) | f3-config-arm-before-seal, f3-config-start-before-seal (0x13) |
| tx_we after seal | f3-config-txwe-after-seal (0x13) |
| image_we after seal | f3-config-imagewe-after-seal (rejected) |
| start without seal/arm (start_policy_bad) | f3-config-start-no-arm, f3-config-start-policy-bad (0x15) |
| two host commands in one cycle | f3-config-dual-cmd (0x13) |
| host STOP while running -> 0x03, done=0, fault=0 | f3-config-stop-midrun (probe at stop tick) |
| clear_execution full reset | f3-config-clear-restart (probe after clear + full re-run to done) |

### Section 7 — simultaneous effects

| point | cases | outcome |
|---|---|---|
| STOP + row fire same cycle | f3-simul-stop-fire | STOP wins, reason 0x03 |
| END + STOP same cycle | f3-simul-end-stop | STOP precedes END -> 0x03, not done |
| clear + fire same cycle | f3-simul-clear-fire | clear wins (global veto), full reset |
| reject + fire same cycle | f3-simul-reject-fire, f3-simul-reject-fire-control | reject_now vetoes fire, fault with reject_reason |
| WAIT success + limit expiry same tick | f3-simul-wait-limit-same (0x11), f3-simul-wait-limit-busy-same (0x12), f3-simul-wait-limit-control | fault wins over fire (see 3. below) |
| host command + row fire same cycle | f3-simul-hostcmd-fire | command accepted, fire proceeds, no double action |
| TABS same-tick / later fire calibration | f2-simul-same, f2-simul-later | fire at scheduled tick honored |

### Section 8 — lint / syntax

- iverilog -g2012 -Wall syntax pass on core + decode + payload + pins at the
  G3.01 commit: exit 0, no errors (two benign array-sensitivity warnings in
  g2_ac_serial_payload.sv).
- Flow lint checks: G2.05 precedent (0 unmapped / 0 latches / 0 lint errors
  at synthesis) — carried by the unchanged RTL.

## 3. Open items from the matrix (section 9) — resolved

1. Same-tick WAIT success + limit expiry: **reject_now blocks fire — the
   fault wins**. At the tick where the WAIT condition is first true and
   Now >= L: reason 0x11 (no WCFG busy) or 0x12 (WCFG busy_reason=1), never
   a clean pass-through. Pinned by f3-simul-wait-limit-same,
   f3-simul-wait-limit-busy-same; legal pattern (WAIT then TCLEAR then
   continue) pinned by f2-wait-legal-pattern.
2. Gate expiry with a WAIT active: the matrix's single "0x12" is refined to
   **0x11 when busy_reason=0, 0x12 when busy_reason=1** (same minimum-code
   fault model as WAIT/limit expiry). Pinned by f2-gate-expire-0x11 and
   f2-gate-expire-0x12. `phase_missed` (gate not recognized within the phase
   duration) preempts `gate_expired` (0x13 before 0x11/0x12).

## 4. Harness changes since commit 37b0eaa

- gen_tb.py: wait loop bounded by wall ticks (`wt`) instead of running ticks
  so a mid-run clear cannot hang the loop; host-event probes
  (`"probe": 1` on host_events entries) emit a PROBE line at the event tick;
  post_script steps + second wait loop + TERMINAL2 for post-terminal host
  actions.
- run_case.py: parses TERMINAL2 as the final state, parses PROBE lines and
  checks `expect["probe"]` (done/fault/reason/running at the probe tick).
- run_dir.py: excludes summary.json from the case glob; aggregates verdicts.
- .gitignore: excludes compiled sim.vvp and the f1-ops/dbg scratch core.

## 5. Evidence index

- Case specs: `<family>/<case>.json`; runs: `<family>/<case>/` (case.json,
  image.hex/.bin/.lst/.rows.hex/.meta.json, program.json, tb.sv, trace.vcd,
  native.log, verdict.json).
- Family summaries: `<family>/summary.json` + `summary.md` (176/176 pass).
- SHA-256 manifest over DUT, harness, all case specs, verdicts, images,
  traces, summaries, and the baseline matrix:
  `evidence/G3/g301-2026-11-10/manifest.sha256` (894 entries).
- Reproduce: `python3 common/run_case.py <case>.json` or
  `python3 common/run_dir.py <family>/` (iverilog + vvp, ~minutes per family).

## 6. Acceptance mapping

- "Each approved operation/configuration transition has matching traces":
  section 1 table above (all 28 ops, legal column) + section 6 (all host
  transitions) — every case carries a VCD trace and a checker verdict.
- "Legal boundary and invalid-operation behavior is checked": section 1
  boundary/invalid columns + sections 2-7 (0x10..0x18, 0x03, image bounds,
  simultaneous-effect priorities).
- "Lint/syntax checks pass": section 8 (exit 0 at the G3.01 commit).

Limitations: verification level is **Simulated** (iverilog 5.x, -g2012);
no synthesis/PnR evidence at this WP (G3.06 carries the integrated PnR
checkpoint). RTL unchanged from the G2.04 candidate-C selection.
