# G5.04 — records-only handoff correction + QUALIFICATION of the live-acceptance review

Date: 2026-12-03
Authority: delegated approval on behalf of the owner (via advisor `fpga chip js`) — a
**records-only handoff correction, NOT gate acceptance and NOT new execution**.
**No new HDL, freeze, status, gate, or publication action. No Notion write (advisor owns
the G5.04 task note; stop at the records handoff). G6/G7 draft workers kept in flight.**

## Verified by the advisor — do NOT duplicate

The advisor verified commit `b820f85` (this review's `report.md`, SHA-256
`010f1f938de3c14545e0d72331fa46b06e422908114a97f8e469e2d693259857`) and the Notion task/index readbacks. Those entries are **preserved
unchanged and are not re-posted or re-stated here**. This file is a new,
append-only companion record; it does not modify `report.md`.

## Qualification (the substantive correction)

The live-acceptance review concluded that the G5.04 evidence "substantively
satisfies the live acceptance at the evidence level." That conclusion is
**qualified** as follows:

1. **Expected-outcome PASS / simulator exit is NOT fault detection.** The selected
   named sensitivity checks are **supported** (they exist and were run), but a test
   reporting "PASS" or a `vvp`/simulator exit-0 is **not, by itself, evidence that a
   fault was detected**. Fault detection is established only by the **independent
   checker/oracle** observing the injected fault (a mismatch, rejection, or state
   change), not by the harness passing or exiting cleanly. The live-acceptance
   review must therefore be read as "the named checks are present and their
   detection is attributed to the independent checker/oracle," **not** as "PASS/exit-0
   proved the fault was caught."

2. **Named sensitivity evidence (cited in addition to the 12/12 directed loader
   matrix).** In addition to the loader/stop 12/12 directed A–E matrix, the
   supported named sensitivity checks are:
   - **uart-sample-shift** — 15/16 clean-oracle mismatches, **MSB-first fixture only**.
   - **image-validity** — clean/restored **bad-CRC rejection vs single-guard
     bypass**; the rejected case is **rejected by the independent checker**.

3. **Keep distinct from capture tampering.** The following are **separate evidence
   categories** and must **not** be conflated with capture tampering (the
   negative-control/tamper-detection checks):
   - **branch clean-identity rejection** (the clean twin of the boundary/branch
     mutant), and
   - **native READ_RX mismatch** (the native-faults READ_RX bit-0 data fault).
   Each is its own check; neither is a "tampered capture" negative control.

4. **The 26-Must matrix tracks UNRESOLVED coverage, not a disposition of it.** The
   matrix records which required scenarios are still open; it does **not** close or
   disposition them. In particular, the following remain **open or require a named
   disposition**:
   - **clock-stretch**, **watchdog/error-priority**, **integrated bounds**, and
     **exceptional-control** gaps;
   - **first-edge OE / per-cycle fetch** is **not qualified**; and
   - the **discarded clean capture** (the 2026-11-30 22:05 first attempt) **remains
     unavailable** (recorded as a first-attempt retention / no-retry exception, not
     retroactively ratified).

## Next decision

The **next decision is owner disposition of the G5.04 scope/gaps** — i.e., what the
owner decides about the open gaps above (close, waive with named rationale, or
defer). This is **separate from G5 stage acceptance** (a distinct gate decision).
**Preserve the G5.05 dependency** (G5.05 depends on G4.07 and G5.04; G5.06 separately depends on G5.02–G5.05) and the **C3 hold**
(Glasgow C3 is owner-reserved; no project FPGA access).

## Non-claims

No G5.04 gate pass, closure, acceptance, or disposition. No new HDL, freeze, native
run, checker, mutation, fixture, status, gate, or publication action. No Notion write
by this record. The frozen baseline `57c21a7` and all prior evidence (including
`report.md` at SHA `010f1f938de3c14545e0d72331fa46b06e422908114a97f8e469e2d693259857`) are unchanged. The G6/G7 draft workers are kept in
flight and are not affected by this record.

## Provenance

- Companion to `report.md` (commit `b820f85`, receipt 37) in this
  directory; `report.md` preserved unchanged (SHA-256 `010f1f938de3c14545e0d72331fa46b06e422908114a97f8e469e2d693259857`).
- Delegated owner approval via advisor `fpga chip js`, 2026-12-03.
- Generated: 2026-12-03, records-only.
