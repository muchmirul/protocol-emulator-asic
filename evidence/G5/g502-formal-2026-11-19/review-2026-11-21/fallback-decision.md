# G5.02 method decision — scoped fallback; formal inconclusive

2026-11-21T17:33:04Z. The owner asked the agent to decide the way forward. This records the agent's engineering decision on that delegation, not a signature on any gate. It supersedes **method choice pending** in earlier handoffs. `baseline-hw-v0.1` remains `57c21a7`. Do not spend more solver time on the unqualified model.

Use the simulation/inspection fallback for REQ-022 (Should), with each claim limited to the property, configuration, sequence and observation tested. The five-family [evidence map](../../g504-sensitivity-2026-11-21/traceability-2026-11-21/fallback-evidence-addendum.md) and [formal result classifications](report.md) remain authoritative for scope. In particular:

- The 266 anonymous inputs in the archived 128-byte model have identified lowered-X origins, not a proof that they are masked in every legal execution. Forced-zero initialization and clock/host correspondence remain unqualified.
- In the separate 256-byte core variant all eight cover outputs had **directed simulation** witnesses. They are not eight formal hits. They do not cover the integrated host and pads.
- The `as4` trace shows clear wins over simultaneous STOP. The priority-aware version avoided the bounded counterexample; induction did not close. Do not report unbounded safety or treat a property correction as a DUT fix.
- Subsequent direct OD and sealed-extent tests (`56701b7`, `9e1eaf6`) add specific fault and bounds evidence, not universal properties. The stopped-clock witness in [G5.03](../../g503-cdc-2026-11-21/stopped-clock-2026-11-21/report.md) is **adverse** evidence for reset/deselect at user OE, not a favorable P-OE result.

No Must waived, no acceptance of known discrepancies. Keep B17 immutable and follow option A in the D07 proposal: establish the actual platform boundary before proposing a changed candidate. D07 first-edge physical STOP, reset release/ready, and FAULT invalidation need separate dispositions. G5.04 and held-out selection stay open. Do not update owner status fields. A future proof effort requires a qualified model and a suitable host; physical/solver work stays paused.
