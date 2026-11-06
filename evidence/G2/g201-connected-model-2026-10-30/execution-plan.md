# G2 execution plan — 2026-10-30

User goal: complete remaining G2 and use the connected state-transition ChipSim feature described in addthis.md. This record starts work; it is not a completion claim.

## Authority and preserved boundaries

Read live canonical Theses and G2/G2.01–G2.07 at start (`notion-start.json`), and approved G1 local contracts. Preserve active counter RTL/configuration, all G0/G1/previous G2 evidence and existing dirty work. No archived CPU reuse, public push or release. Current acceptance still requires at least three bounded candidate comparisons; retain this scope absent an owner change. Material specification/architecture/reset decisions require owner review. No held-out protocol selection before freeze.

## Work sequence and evidence

1. Establish whether requested ChipSim feature is actually available and identify exact checkout/tool revision. Current checkout HEAD2423e8b has addthis.md as untracked specification, marked not implemented. Independent local availability audit in progress. Do not claim feature use from old table/native-HDL support alone.
2. Complete a requirements-to-connected-path inventory, then propose finite candidate networks from the closed protocol study. Independent read-only requirements and alternative-model proposals in progress. Review semantics before implementation. Model proposals are not selected hardware.
3. If new tooling is available, validate supported atomic old-state/next-state, connection, hold/conflict and source identity behavior through its actual interfaces, including negative cases. If unavailable, record the blocker and obtain location/delivery or explicit tool-implementation direction; do not silently build a separate simulator.
4. After bounded model review and approval boundaries, author executable models and loaded workload mappings, with independently authored contract checks. Preserve failures and unsupported limits. Native HDL remains authoritative where adopted; views must derive from it or have checked correspondence.
5. Compare candidate baseline mappings, control/image/storage/cycle costs and critical-path limits. Derive early synthesis/memory/physical experiments from reviewed model blocks; use official CMOS5L flow for physical claims. Feed failures back to model review.
6. Record provisional choice and unresolved limitations, obtain necessary owner decisions, and perform G2 gate review. Status/acceptance only advance with recorded evidence; tool work is not ASIC acceptance.

## Initial assumptions / constants

Assume the user's goal authorizes remaining G2 engineering, not silent requirement changes or replacement of owner approval. Keep existing candidate-count acceptance until explicitly revised. No approved numeric constant changed. Model-specific experimental capacities/latencies must be documented before use, not inherited from earlier illustrative examples.
