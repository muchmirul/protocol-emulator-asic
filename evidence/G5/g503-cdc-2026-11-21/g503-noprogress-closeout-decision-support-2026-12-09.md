# G5.03 no-progress close-out — decision support — 2026-12-09

**Status:** DECISION-SUPPORT (records-only). Presents the material for the owner's G5.03 no-progress
close-out decision (option 1: accept + document the 1-tick STOP-release difference, vs option 2: relax
`tb_timeout.sv:87` + re-run). This record does **not** close out the check; that is the owner's call. No new
simulation, HDL, native run, checker, mutation, or fixture in this record. Baseline `57c21a7` unchanged. B17
frozen; D07-v2 candidate-scoped (not installed); no push, no C3, no combined-attempt.

## 1. The G5.03 no-progress result on D07-v2 (executed)
- Vehicle: pi-durateam job `f0b25c20-48b9-4e05-93ac-c4b9d3fdc07b` (candidate-scoped; no install). Single guarded
  pass; first outcome retained. Evidence `runs/g503-noprogress-d07v2/run.stdout` (commit `fda4b7a`).
- Result (**3/4 pass**):
  - ✅ IDLE no timeout at +65537
  - ✅ REQUEST at +65535 still ready; accept at +65536 resets count
  - ✅ REQUEST after last progress: blocks exactly at +65536 and ignores requests
  - ❌ physical STOP did not unblock link (`tb_timeout.sv:87`)
- **Interpretation:** the no-progress **block** at +65,536 is **confirmed** on D07-v2 (3/3 block checks pass).
  The single "fail" is the physical-STOP **recovery** witness, resolved by the STOP-release probe (§2).

## 2. STOP-release probe (VERIFIED) — the "fail" is a testbench 0-tick artifact, not a DUT bug
- Vehicle: pi-durateam job `659a2ef7-de2a-4aeb-8f9a-43110b98f0b6` (phase `verified`, rc=0). Artifact
  `evidence/G5/g503-cdc-2026-11-21/stop-probe-2026-12-09/` (commit `4521720`). Evidence
  `runs/g503-stopprobe-d07v2/run.stdout` + `run-manifest.json` (release_cyc=1).
- Measured: link BLOCKED at +65,536; physical STOP asserted/deasserted; **host idle after 1 tick**
  (release_cyc=1); **DISCOVER accepted after STOP** (link genuinely unblocked).
- **Root cause (static analysis + probe, airtight):** `uo_out[7:4]={ALERT,RUNNING,R_VALID,H_READY}`; idle
  (4'b0001) needs `hready=1`.
  - **B17** (`g303_nibble_host.sv` `5d9b29037c15`): `hready = up && !link_blocked && !resp_active &&
    !wire_stop` (no `stop_sampled`) → `hready=1` immediately after STOP deassert → `tb_timeout.sv:87` (0-tick
    check) passes.
  - **D07-v2** (`5a3ece45a995`): adds `reg stop_sampled; always @(posedge clk) stop_sampled <= up &&
    wire_stop;` and `hready = … && !wire_stop && !stop_sampled` → after STOP deassert, `stop_sampled` holds for
    **one cycle**, so `hready=0` for 1 tick (host not idle), then `hready=1` (idle) 1 tick later → the 0-tick
    `tb_timeout.sv:87` check fails; the probe's poll loop captures the release (release_cyc=1).
- **Conclusion:** **NOT a D07-v2 DUT bug.** The D07-v2 reset/STOP path is **substantively correct** (arguably
  safer — `stop_sampled` holds STOP for a full cycle, preventing a STOP glitch from being missed). The link IS
  unblocked (`link_blocked` cleared in `if(wire_stop)`), the host returns to idle in 1 tick, and DISCOVER is
  accepted. `tb_timeout.sv:87` is a **B17-tuned 0-tick artifact** too early for D07-v2's 1-tick `hready`
  recovery.

## 3. The 1-tick STOP-release difference (documented)
- **What:** on D07-v2, after a physical STOP deassert, `hready` (and hence the host-idle state) returns **1
  cycle later** than on B17, because D07-v2 added `stop_sampled` (a 1-cycle registered hold of `wire_stop`).
- **Magnitude:** 1 cycle = 50 ns at the 20 MHz clock. Functionally negligible.
- **Direction:** D07-v2 is **stricter/safer** than B17 (it holds STOP for a full cycle, so a STOP glitch shorter
  than a cycle cannot be missed). This is a conservative change, not a relaxation.
- **Effect:** the only observable difference is that a host that deasserts STOP and immediately (0 ticks) checks
  for idle will see "not idle" for 1 cycle on D07-v2 (whereas it sees "idle" immediately on B17). Any host that
  waits ≥1 cycle (or polls) sees identical behavior.

## 4. Options for the owner's G5.03 no-progress close-out
- **Option 1 — Accept + document the 1-tick STOP-release difference (RECOMMENDED).**
  - Rationale: the D07-v2 behavior is substantively correct (link unblocked, host idle in 1 tick, DISCOVER
    accepted) and arguably safer (holds STOP for a full cycle). The 1-tick delay is functionally negligible
    (50 ns). The no-progress **block** at +65,536 is confirmed (3/3 block checks pass). So the G5.03 no-progress
    check **substantively passes** on D07-v2, with a documented 1-tick STOP-release timing difference.
  - Action: record this difference as a **known B17↔D07-v2 difference** in the G5.03 record (this document +
    work-log + Notion), and treat the no-progress check as **passed with a documented timing difference**. No
    testbench change, no re-run, no new grant needed.
- **Option 2 — Relax `tb_timeout.sv:87` (wait 1 tick / poll for idle) + re-run.**
  - Rationale: produces a clean 4/4 pass on D07-v2 (no documented difference).
  - Action: modify the frozen B17 testbench `tb_timeout.sv:87` (a grant is needed to modify the frozen B17
    artifact), then re-run the full no-progress check on D07-v2. This is a **testbench change** (not a DUT
    change), so it does not affect the D07-v2 candidate.
  - Cost: a grant to modify the frozen testbench + a re-run. The probe already demonstrates the 1-tick release,
    so the re-run would confirm what the probe already showed.

## 5. Recommendation
**Option 1** (accept + document). The D07-v2 reset/STOP path is substantively correct and arguably safer; the
1-tick delay is functionally negligible; the no-progress block at +65,536 is confirmed. Recording the 1-tick
difference as a known B17↔D07-v2 difference and treating the no-progress check as **passed with a documented
timing difference** is the cleanest close-out. Option 2 is available if the owner prefers a clean 4/4 pass (it
needs a grant to modify the frozen testbench + a re-run, and would confirm what the probe already showed).

## Non-claims
No G5.03 no-progress close-out, pass, or acceptance. No new simulation, HDL, native run, checker, mutation, or
fixture in this record (the cited probe/test evidence was produced under the owner's G5.03 grant `c5309d3`,
candidate-scoped). Baseline `57c21a7` unchanged. B17 frozen; D07-v2 candidate-scoped (not installed); no push,
no C3, no combined-attempt.
