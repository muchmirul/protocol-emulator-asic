# G2.01 memory example — final read-only semantics review

Reviewed the actual fixed-phase memory section in
`docs/g2-state-representation-draft.md` after its extension, including the shared
edge convention, trace, backpressure and rejection cases.
Reviewed file SHA-256: `196b99224b9a2aa2d0960965a8c0a117bd7eee6b37d9a97918b416ed712b85ae`.

**Finding: no concrete blocking semantics defect found.**

- A request is accepted and its address latched at edge 1. WAIT1 advances at
  edge 2. WAIT2 captures `M[old(pending_addr)]` and enters RESPONSE at edge 3.
  Valid rises only after edge 3; earliest legal registered take is edge 4.
  The stated two-cycle response and three-cycle use latency are consistent.
- All cases read old state. Response capture cannot feed a same-edge consumer;
  take cannot free the port for a same-edge replacement request. Earliest next
  request after take at edge 4 is edge 5. The legality predicates reject both
  too-early take and overissue, including simultaneous req/take.
- RESPONSE holds response_data and valid while take=0; dst holds. The delayed
  take at edge 5 is a legal backpressure alternative, not automatic repair.
- Reset dominance, cancellation, array initialization, invalid retained response
  bits and out-of-range source-address handling are explicit. The 52-bit count
  is correct under its stated retained-array-storage condition:
  32+2+8+8+2. It is not presented as area.
- Explicit fixture idle edges are distinct from a future wait instruction.
  No decoder, loader, control delivery, liveness, STOP/watchdog, memory
  technology or candidate is supplied for free. The fixture data and chosen
  timing are labelled illustrative; they change no G1 constants.

**Scope note, not a defect:** the actual revision deliberately uses a fixed
response delay. It demonstrates variable *consumer* waiting/backpressure, not
variable service-ready/response latency. Do not describe this section as
proving variable-ready behavior. A later real memory contract must define that
behavior separately, as the text already says. This is preferable to hiding a
variable-latency service behind an unexplained readiness oracle.

Read `AGENTS.md`, `docs/g1-approval.md`, and
`docs/workflow-separation.md`. The live Notion connection was pending and
exposed no tools in this child review. Parent subsequently confirmed a fresh
read of Notion G2.01 and All Theses: this task is textual representation
semantics only, not acceptance; the runnable harness and three bounded
operation definitions remain incomplete. This review does not independently
certify that source check. No project edit, archived-CPU reuse, test,
simulation, hardware or physical run occurred. This is hand-derived AI
semantics review only, not G2.01 acceptance or human certification.
