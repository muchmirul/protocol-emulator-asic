# G2.01 input-observation example — independent semantics review

Read: `AGENTS.md`, `docs/g1-approval.md`, `docs/workflow-separation.md`, and
`docs/g2-state-representation-draft.md`. Scope: hand-derived drafting review
only. No archive reuse, architecture/backend choice, project edits, tests or
hardware/tool runs. This review does not accept G2.01.

## Suggested example contract

Illustrative state only: `q1`, `q2`, `capture` are one-bit storage, initially 0.
Reset is inactive. All right-hand sides read pre-edge state; all destinations
commit atomically at each rising edge:

```text
q1_next      = sample_at_edge
q2_next      = old(q1)
capture_next = capture_enable ? old(q2) : old(capture)
```

The declared paths are input observation to `q1`, old `q1` to `q2`, and old
`q2` to the registered consumer `capture`. No input-to-consumer or next-state
forwarding path is present. These are illustrative model resources, not a
selection or implementation of actual hardware. A program cannot create paths
or change these transitions. The fixture supplies stable controls; supplying
controls from a real program remains outside this example, not free hardware.

Safe trace assumption: “For this Boolean example, the input makes a clean 0→1
transition before edge 1 and remains 1 through edge 3. Assume its level is
valid for the model's first-stage sample at each listed edge, so
`sample_at_edge=1`. Assume `capture_enable=1` at all listed edges. These are
trace premises, not evidence that an arbitrary asynchronous input meets a
real implementation's sampling requirements.” Initial zeros are also explicit
example premises, not a selected chip reset design.

| Edge | sample_at_edge | Pre-edge (q1,q2,capture) | Post-edge (q1,q2,capture) |
| --- | --- | --- | --- |
| 1 | 1 | (0,0,0) | (1,0,0) |
| 2 | 1 | (1,0,0) | (1,1,0) |
| 3 | 1 | (1,1,0) | (1,1,1) |

An observation named `q2_after_edge2` is 1. A registered consumer enabled at
edge 2 reads `q2_before_edge2=0`, not that new 1. The first possible consumer
commit of this sampled 1 is edge 3, assuming it is enabled then. If disabled,
it holds; no automatic later capture is implied.

## Off-by-one traps and rejected schedule

- Two sampling stages do not make the registered consumer update with the new
  input at edge 2. It updates at edge 3 in this trace.
- Edge 1 to edge 3 is two full edge intervals, not three elapsed periods.
  There are three listed commits. Delay from an external transition cannot be
  stated as a fixed count without its phase and sampling assumptions.
- “Capture the new `q2=1` at edge 2” is a rejected same-edge-bypass schedule:
  it requests `capture_next=q2_next=1` although the declared rule requires
  `capture_next=old(q2)=0`. Reject the requested new-state read/forwarding path;
  do not invent that path, reorder assignments, or silently move capture to
  edge 3. Likewise, assignment-order propagation of 1 through all three
  registers at edge 1 is not these semantics.
- Important distinction: `capture_enable=1` at edge 2 is itself legal. Its
  result is 0. A requirement that its result be 1 fails the timing/behavior
  check; do not label the ordinary enable an illegal control encoding.

## Asynchronous/metastability evidence limits

A clean transition “before the edge” alone is not a quantified setup/hold or
resolution guarantee. This conditional Boolean trace neither represents
metastability nor proves it absent. Two listed sampling stages do not establish
CDC safety, a fixed asynchronous-observation latency, reliability/MTBF, pulse
capture, multi-bit coherence, or pad/protocol timing. Inputs near a sampling
boundary may invalidate this trace's first-stage premise. A later concrete
model must expose the environment assumptions and handling of uncertain
observations; physical conclusions require implementation-specific clock,
pad, timing and metastability evidence. No such evidence was produced here.

No G1 numerical constants were changed. The one-bit widths, initial zeros,
and all-edge consumer enable above are illustrative assumptions only.

## Final review of the written shared-edge/input sections

Reviewed the actual updated `docs/g2-state-representation-draft.md` sections
“Shared edge convention for the new examples” and “Input-observation example”.
The trace, edge counts, rejection of same-edge forwarding, distinction between
legal enable and failed value requirement, and physical-evidence limits are
correct. No blocking transition/trace error found. The input assumptions are
adequately conditional; no actual hardware choice or CDC qualification is made.

One small notation ambiguity should be clarified before executable mapping:
`observed = old(s2)` is written as a combinational connection, but the table's
“observed after edge” is `next(s2)` for that edge (1 at edge 2, while old(s2)
is 0). A continuously recomputed wire should preferably be `observed = s2`
(the current stored value), while the consumer update remains explicitly
`next(captured) = capture_enable ? old(s2) : old(captured)`. Alternatively name
`observed_before_edge = old(s2)` and `observed_after_edge = next(s2)` separately.
These are views, not extra stored bits. The shared prose about wire recomputation
makes the intent clear, so this is a notation cleanup rather than an off-by-one
fault in the trace. No tests or hardware runs were performed.

Parent confirmed fresh authoritative Notion reads and supplied G2.01 acceptance
and owner rules. This textual review is consistent with that narrowed scope:
it does not claim a trace-capable harness, executable candidate definitions, or
G2.01 acceptance. Final reread of the shared-edge/input sections found no new
issue beyond the observation-wire notation ambiguity above. No assumptions or
constants were changed during this review.

Resolution: parent applied the notation correction. A narrow reread confirms
`observed = s2` and current-value input connection equations; the transition
rules retain old-state reads. The noted input-wire ambiguity is resolved.
