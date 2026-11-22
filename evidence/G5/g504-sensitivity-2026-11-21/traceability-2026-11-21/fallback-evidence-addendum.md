# G5.02 — Evidence addendum for fallback review

2026-11-21T04:17:30Z. Supplements the [G5.02 qualification report](../../g502-formal-2026-11-19/review-2026-11-21/report.md). Proposed support for the **Should** REQ-022 fallback; not an owner decision or a formal PASS. No new solve was run. The anonymous inputs remain structurally live, the forced-zero assumptions are not validated RTL initialization, the cover outputs were diagnostic reachability checks, and the `as4` priority replay does not close induction.

| Property family | New or clarified evidence | Limit that remains |
|---|---|---|
| P-VALID | [Integrated bad-image witness](../image-validity-2026-11-21/report.md): wrong declared CRC traps before RUN/OE, two commands are rejected, then RECOVER and a correct reload run. Scratch guard removal admits the same image. [Host timeout](../../g503-cdc-2026-11-21/timeout-bounds-2026-11-21/report.md) cancels START_PENDING while pin OE is zero. | Selected predicates and transactions only; bounds/entry/other validity guards and async session invalidation not proven. |
| P-BOUNDS | [G5.01 H2/H4](../../g501-adversarial-seeded-2026-11-19/report.md) show selected capacity and rejected load paths; the full 256-byte checksum case adds an integrated boundary. | Host envelope bounds are not arbitrary runtime fetch-span, RX expected prefix or every accepted TX index. |
| P-OE | [Driving B17 edge witness](../../g503-cdc-2026-11-21/report.md) documents known counterexamples to stronger reset/deselect/STOP OE timing; retain as discrepancies. | Neither G5.01 point samples nor the formal diagnostic justify an always-safe OE claim, open-drain safety at every edge, or platform isolation. |
| P-STATE | No new exhaustiveness claim. Earlier clear/STOP replay matches priority for the narrow conflict; invalid-image and pending-START observations add clean/fault state witnesses. | Wider priority combinations and known G5.03 discrepancies remain open. |
| P-STOP | [Watchdog lineage](../../g503-cdc-2026-11-21/timeout-bounds-2026-11-21/report.md#core-run-watchdog-qualified-legacy-evidence) supersedes the earlier use of the initial rejection alone: the accepted later validator matched the native producer and all five core source hashes. Core-only exact 2M-edge expiry plus 325 independent paired landmarks; initial checker failures preserved. | Not a full integrated watchdog or disabled-watchdog negative, not independent full state at all edges, and not a remedy for first-sampled-edge physical STOP. |

Requested disposition is to record formal as inconclusive and decide whether to use explicitly scoped simulation/inspection where appropriate. **Must** evidence stays separate; no requirement is waived. Full traceability and dependencies are in [the G5.04 map](must-matrix.md).

### Directed P-BOUNDS and P-STATE addendum on frozen B17

Both rejected successors stopped the GPIO action before pin drive or retirement. A legal final row at the exclusive 256-byte end was fetched without wrap. Host and core valid flags nevertheless remained set after FAULT; state guards denied the two fresh attempts (ARM or keyed START). [Report and five integrated cases](../integrated-row-bounds/report.md). This narrows the simulation fallback; it does not close the formal item or satisfy FAULT invalidation.

### Directed initialized RX prefix on frozen B17

[Repeated legal read and two range controls](../single-byte-rx-prefix/report.md): with one stored byte, the host read offset 0/count 1 twice (C3 each time). Offset 0/count 2 and offset 255/count 1 each returned RANGE before a RAM read. No broader buffer or formal claim.
