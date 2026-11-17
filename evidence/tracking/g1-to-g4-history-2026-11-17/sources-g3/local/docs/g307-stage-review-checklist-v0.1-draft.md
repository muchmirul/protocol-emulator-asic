# G3.07 — Stage review checklist (v0.1 pre-gate draft)

Status: **Executed 2026-11-16 — see docs/g307-stage-review-record-v1.0.md**
(pre-gate planning draft 2026-11-10; baselined when G3.07 started,
dependencies G3.05/G3.06 satisfied). WP acceptance (Notion, G3.07): "Stage
checklist reviewed; hardware, software, verification and physical status
reported separately; known limitations and required changes recorded."

## 1. Stage checklist (per WP)

For G3.01 through G3.06, each row: acceptance criterion (Notion) -> evidence
artifact(s) -> committed path -> status (met / met with note / not met).
Not met with no corrective record = stage review fails; not met with a
corrective decision = recorded in section 5.

- G3.01 — operation test suite (matrix executed, legal/boundary/invalid rows).
- G3.02 — reset-safe storage + loader hardware (external-interface load,
  length/address/entry limits, incomplete-image start rejection, reset
  clears validity, pin contract).
- G3.03 — G1.03 loader (golden encodings + error cases, explicit format
  version/byte order, generated images accepted by the real loader model,
  command documentation).
- G3.04 — pin/timer/buffer/crossing (reset and fault pin states, timer
  boundaries, buffer empty/full, asynchronous paths and sync latency
  documented; GAP-5 ena gating resolved).
- G3.05 — end-to-end (reset-load-commit-start-execute-status via external
  interface; framing/timing checkers; no-backdoor constraint satisfied).
- G3.06 — integrated checkpoint (per g306 plan pass criteria or corrective
  decision).

## 2. Four separate status reports (one document each)

1. **Hardware status**: integrated RTL completeness (core + G3.02 storage +
   G3.03 loader + G3.04 paths), reset-safe storage behavior, pin contract
   compliance, GAP-1..5 resolution state.
2. **Software status**: assembler/configuration tool, G1.03 programming
   tool, golden encodings, image format version/byte order, command
   documentation.
3. **Verification status**: G3.01 matrix execution results, G3.04 unit
   suites, G3.05 S1..S10 scenario results, checker independence (separately
   authored checkers + chipsim), no-backdoor evidence (static grep record).
4. **Physical status**: G3.06 checkpoint results (DRC, STA per corner,
   utilization, delta vs G2.05 C128-only), evidence-level labeling.

## 3. Review method

- Agent self-review with the recorded limitation (not independent human
  certification; G0 D07 precedent, G2.07 review-record pattern).
- Cross-check: every claim in the four reports traced to a committed
  artifact; every acceptance criterion in section 1 answered; no orphan
  claims.

## 4. Known limitations register (standing entries at review time)

- REQ-020: all speeds simulated at the internal 20 MHz clock; no on-pad /
  silicon claims (RSK-004).
- Self-review limitation (no independent human certification).
- 49.995 ns screening vs 50 ns release claim split (ADR-003).
- A32/B64 not carried through full PnR (G2.05 scope decision).
- Any items from the G2 gate decision brief still open at G3.07 time
  (e.g., record items if the owner has not applied them).

## 5. Required changes record

List of every item requiring owner action or a future stage: open risks
(RSK-001..012 state at review time), open ADRs, pending record decisions,
deferred work (SRAM, pad characterization), G4 entry prerequisites.

## 6. Outputs

Stage review record (docs/, D03-consistent format) + G3 stage page update +
local-protocol-asic page update + work log entry. Stage gate state change
remains owner action (Notion = decision authority).
