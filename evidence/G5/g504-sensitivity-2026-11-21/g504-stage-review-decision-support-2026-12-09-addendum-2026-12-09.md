# G5.04 stage-review — decision-support ADDENDUM (latest G5.03 evidence) — 2026-12-09

**Status:** DECISION-SUPPORT (records-only). Addendum to `g504-stage-review-decision-support-2026-12-09.md`
(commit `acf79a0`). The original is preserved unchanged; this addendum appends the **latest G5.03 evidence**
produced after `acf79a0` — the G5.03 no-progress test (executed) + the STOP-release probe (VERIFIED) — both of
which directly address **Gap 4** (exceptional-control / reset-STOP, DEFER → G5.03 D07-v2). This record does
**not** close the G5.04 gate; it updates the material for the stage-review gate decision.

## 1. What changed since `acf79a0`
`acf79a0` §3 stated the full Gap 4/5 re-evaluation "is part of the G5.03 D07-v2 install+test, blocked on the
owner's install-option decision (a/b/c) + routing." Since then, the **test** half of G5.03 (the no-progress
check, which is candidate-scoped and independent of the wire-compat install defect) was **executed**, and a
**directed STOP-release probe** was run. The **install** half remains blocked on the owner's a/b/c decision.

## 2. G5.03 no-progress test (executed) — 3/4 pass, 1 "fail" (testbench-tuned)
- Vehicle: pi-durateam job `f0b25c20-48b9-4e05-93ac-c4b9d3fdc07b` (candidate-scoped; no install). Single
  guarded pass; first outcome retained.
- Result (`runs/g503-noprogress-d07v2/run.stdout`, commit `fda4b7a`):
  - ✅ IDLE no timeout at +65537
  - ✅ REQUEST at +65535 still ready; accept at +65536 resets count
  - ✅ REQUEST after last progress: blocks exactly at +65536 and ignores requests
  - ❌ physical STOP did not unblock link (`tb_timeout.sv:87`)
- **Interpretation:** the no-progress **block** at +65,536 is **confirmed** on D07-v2 (3/3 block checks pass).
  The single "fail" is the physical-STOP **recovery** witness, which the STOP-release probe (below) resolves.

## 3. G5.03 STOP-release probe (VERIFIED) — NOT a DUT bug; `tb_timeout.sv:87` is B17-tuned
- Vehicle: pi-durateam job `659a2ef7-de2a-4aeb-8f9a-43110b98f0b6` (phase `verified`, rc=0). Artifact
  `evidence/G5/g503-cdc-2026-11-21/stop-probe-2026-12-09/` (commit `4521720`). The probe reaches the blocked
  state (no-progress timeout at +65,536), asserts a physical STOP, deasserts, **polls** (≤16 ticks) for the
  host to return to idle, then verifies DISCOVER is accepted after the STOP.
- Measured (`runs/g503-stopprobe-d07v2/run.stdout` + `run-manifest.json`):
  - ✅ link BLOCKED at +65,536 (no-progress timeout reached)
  - ✅ physical STOP asserted/deasserted
  - ✅ **host idle after 1 tick** (release_cyc=1)
  - ✅ **DISCOVER accepted after STOP** (link genuinely unblocked)
- **Root cause (static analysis + probe, airtight):** `uo_out[7:4]={ALERT,RUNNING,R_VALID,H_READY}`; idle
  (4'b0001) needs `hready=1`.
  - **B17** (`g303_nibble_host.sv` `5d9b29037c15`): `hready = up && !link_blocked && !resp_active &&
    !wire_stop` (no `stop_sampled`) → `hready=1` **immediately** after STOP deassert → the 0-tick
    `tb_timeout.sv:87` check passes.
  - **D07-v2** (`5a3ece45a995`): adds `reg stop_sampled; always @(posedge clk) stop_sampled <= up &&
    wire_stop;` and `hready = … && !wire_stop && !stop_sampled` → after STOP deassert, `stop_sampled` holds
    for **one cycle**, so `hready=0` for 1 tick (host not idle), then `hready=1` (idle) 1 tick later → the
    0-tick `tb_timeout.sv:87` check fails; the probe's poll loop captures the release (release_cyc=1).
- **Conclusion:** **NOT a D07-v2 DUT bug.** The D07-v2 reset/STOP path is **substantively correct**
  (arguably safer — `stop_sampled` holds STOP for a full cycle, preventing a STOP glitch from being missed).
  The link IS unblocked (`link_blocked` cleared in `if(wire_stop)`), the host returns to idle in 1 tick, and
  DISCOVER is accepted. `tb_timeout.sv:87` is a **B17-tuned 0-tick artifact** too early for D07-v2's 1-tick
  `hready` recovery → a **testbench↔D07-v2 tuning issue**, not a DUT failure.

## 4. Effect on Gap 4 (exceptional-control / reset-STOP, DEFER → G5.03 D07-v2)
Gap 4's deferral condition was to re-evaluate the reset/STOP path on D07-v2 (the path was changed in D07-v2).
The latest evidence **substantively addresses** that condition:
- **T5 (pre-STOP per-wait expiry) ESTABLISHED** on D07-v2 (commit `eaeec81`) — the no-progress expiry fires
  correctly before STOP.
- **No-progress block at +65,536 confirmed** on D07-v2 (3/3 block checks pass).
- **Physical STOP releases the link** on D07-v2 (probe VERIFIED: link unblocked, host idle in 1 tick, DISCOVER
  accepted). The reset/STOP path is substantively correct.
- **Residual:** a documented **1-tick STOP-release timing difference** (D07-v2 `stop_sampled` vs B17
  immediate). This is a G5.03 **close-out decision** (owner): (1) accept + document the 1-tick difference
  (recommended; the 1-tick delay is functionally negligible and the behavior is safer), or (2) relax
  `tb_timeout.sv:87` (wait 1 tick / poll) + re-run (needs a grant to modify the frozen B17 testbench).
  **Either way, the D07-v2 reset/STOP path is not a DUT defect.**

## 5. Updated recommendation (for the owner/advisor stage-review gate decision)
The G5.04 stage evidence substantively satisfies the live acceptance; the five 26-Must gaps have a recorded
owner disposition (2 waivers scoped, 3 deferrals with stated conditions). **Gap 4's deferral condition is now
substantially addressed by the D07-v2 requalification evidence** (T5 + no-progress block + STOP-release
probe), leaving only a documented 1-tick timing difference as the residual G5.03 close-out item. The
stage-review gate decision **may be made to CLOSE the G5.04 gate** with the deferrals (Gaps 2, 4, 5) tracked
as carry-forward items to G5.03 / G6 and the waivers (Gaps 1, 3) recorded as scoped. **Closing the gate does
not resolve the deferrals** — it records that the G5.04 stage is complete and the open items are
dispositioned. This is the owner/advisor's call; this record only presents the material.

## Non-claims
No G5.04 gate closure, pass, or acceptance. No new simulation, HDL, native run, checker, mutation, or fixture
in this addendum (the cited probe/test evidence was produced under the owner's G5.03 grant `c5309d3`,
candidate-scoped). Baseline `57c21a7` unchanged. B17 frozen; D07-v2 candidate-scoped (not installed); no push,
no C3, no combined-attempt.
