# Qualified paper result — host receiver study (2026-11-25)

**Status: negative/qualified paper result. The paper design in [study.md](study.md) is NOT adopted as contract-conformant.** This note supersedes study.md §7 ("Structurally: feasible and contract-conformant on paper … Adopt the paper design") with the reasons below, per the advisor review of 2026-11-25.

## Findings

1. **LEN>24 immediate blocking (docs/interfaces.md:79).** The contract states: "Invalid `LEN>24` blocks the link immediately (`BAD_LENGTH`)". study.md §3.8 (edge tables in §2.6) admits the paper design "Blocks one edge later than B17 …; one extra nibble may be accepted and is discarded". Discarding a nibble is not equivalent to never accepting it: one extra request nibble enters the acceptance path after an invalid LEN, violating immediate blocking. This is a contract failure unless the design is re-derived so that no nibble is accepted after the invalid-LEN edge.
2. **Raw STOP coincident with the final response handshake (study.md §3.5).** The study documents a host-visible difference in the STOP-coincidence corner and relies on an *added host rule* to resolve it. No governing contract citation establishes that the added host rule is permitted; without one, the corner is not equivalent to B17/contract behavior, and abort priority alone does not preserve the externally visible R_VALID/R_READY handshake.

## Preserved from study.md

- The structural analysis (7-bit input boundary; dispatch moved one edge later; path accounting) stands as **unmeasured paper analysis**.
- §4 cost/time bounds, including the explicit missing proofs of §4.7, stand as written; **no timing closure is claimed and no measurement was made** (paper-only scope).
- B17's 10 ns setup claim remains **unqualified** (28 of 42 setup checks exceed it; no fixed clock offset exists).
- The §5 go/no-go check list remains a useful template for a later contract-conformant design; it carries no implementation authority.

## Boundaries

- **No implementation authority:** this study authorizes no RTL change, synthesis, STA, or simulation.
- **No gate change:** G5.03 status is not changed by this note.
- **No FPGA / Glasgow C3 activity:** unchanged, owner-reserved.
- study.md is preserved as the worker's record and is not edited.

## Provenance

- Produced by the `host-receiver-study` worker (sub-b14b76ad) under the 2026-11-25 owner blanket authorization (commit c09a6a0). The worker session was lost to an infrastructure failure (see the 2026-11-25 "Interrupted worker batch" entry in docs/work-log.md); the draft was recovered from disk, completed by its final flush after the last recorded tool call.
- Qualified by the advisor session (sibling agent `fpga chip js`) review, 2026-11-25. Worker transcript material alone does not establish a new HDL pass; no test-run result is recorded by this package (paper-only).
