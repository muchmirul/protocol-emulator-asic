# Independent pre-implementation review — byte store to held record

Date: 2026-10-30. Input: `record-fetch-contract.md` as read before implementation.
Reviewed against approved `docs/g1-approval.md`, active `AGENTS.md` and
`docs/workflow-separation.md`, and this execution's live Notion capture
`notion-start.json` (Theses and G2.01). No DUT, checker, simulation, or memory
implementation was authored or run for this review. No active RTL or Notion edit.

## Disposition

**Bounded design direction is coherent; acceptance semantics need clarification
before implementation/checker authoring.** The stated read/assembly latency is
internally consistent and does not secretly require a second response stage.
The ambiguity items below are test-oracle blockers, not evidence that a complete
architecture must be rejected or changed. This proposal cannot establish G1
host/COMMIT/reset/safety or G2 acceptance.

## Coherent portions

- Fixed 128/256-byte store variants and 4/8/16-byte record variants are finite
  experimental choices, not runtime resizing or approved chip capacity.
- Byte writes are real sequential transactions. A 9-bit count represents the
  full 256-byte loaded extent without wrap. New loading must invalidate old
  logical extent even though physical array bytes are retained.
- Read and write ownership can be disjoint: writes require execution inactive,
  reads require execution active. There is no implied second memory port or
  required same-edge read/write collision behavior.
- One synchronous read-data register followed by next-edge assembly is sound.
  There is one held record and no hidden queue, response bypass, or concurrent
  replacement. These restrictions have a measurable delivery cost.
- Cancellation can discard all pending work without clearing the memory array.
  Pending-valid and fetch state must prevent an old response from entering a
  new record after cancellation. Invalid data need not be physically erased.
- Opaque record bytes qualify a fetch primitive, not an action decoder or a
  complete loaded-control mapping. A later connection to actions and global
  side-effect veto is still required.

## Latency derivation (no correction required)

Let R = RECORD_BYTES and k be the rising edge that accepts a request using old
idle state. All rows use old state and nonblocking/atomic commit semantics.

| Edge | Memory request / response-register write | Assembly from old response | Record status after edge |
| --- | --- | --- | --- |
| k | None; latch base, start busy | None | invalid |
| k+1 | Read byte 0; register data/lane/valid | None: old response invalid | invalid |
| k+2 | Read byte 1 | Write lane 0 | invalid |
| k+i+1 (0≤i<R) | Read byte i | Write lane i-1 if i>0 | invalid |
| k+R | Read final byte R-1 | Write lane R-2 | invalid |
| k+R+1 | No new read | Write final lane R-1 | valid=1 |
| k+R+2 | No read | No assembly | first edge a consumer can use old valid=1 |

Thus for R=4,8,16, respectively, acceptance→valid costs 5,9,17 edge intervals,
and acceptance→earliest legal consume costs 6,10,18 intervals. If consume is
accepted at k+R+2, no same-edge replacement is permitted. Earliest next request
acceptance is k+R+3, and its first memory request is k+R+4. Minimum acceptance
spacing for back-to-back records is therefore R+3 (7,11,19) cycles, under an
always-available caller and no cancellation/fault. This is not protocol timing
qualification or a universal memory-macro latency guarantee.

## Must resolve before implementation

### 1. A rejected request versus progress of an already accepted request

The phrase “A rejected request ... changes no ... active record” is ambiguous
when a rejection coincides with an existing response assembly. Likewise
“simultaneous ... invalid; no mutation” could accidentally freeze unrelated
runtime progress. Two implementations could differ while claiming compliance.

**Recommended clarification:** rejection causes no requested write, fetch
acceptance, record consumption, or replacement. A previously accepted fetch
continues its scheduled reads/assembly unless cancel/execution-inactive wins.
Example: a spurious fetch_request at k+R+1 is rejected from old busy state, but
final assembly still completes and valid rises on schedule. No delayed repair,
restart, dropped response, or inserted stall follows from the rejected request.
An illegal load attempt during execution similarly must not steal the read port
or suppress valid prior work. Enclosing global fault policy is a separate layer.

### 2. Consume legality and simultaneous request/consume

Define consume acceptance explicitly. Recommended rule: require old
record_valid=1, execution_active=1, no cancel, and no simultaneous
fetch_request. Consume with no old valid record produces an error and does not
consume or suppress otherwise scheduled assembly. In particular, consume on
k+R+1 is early even though final assembly makes valid high after that edge.

For simultaneous fetch_request and consume_record, explicitly reject **both**
and leave a held record valid; do not merely reject the request while consuming
the old record. Existing fetch progress, if any, still follows item 1. Do not
infer success from a combinational record_valid that updates after the edge.

### 3. Exact request_ready / accepted / error contract

Choose and state whether request_ready is resource-only or also includes
address alignment/range and conflicting request inputs. Either is implementable;
independent callers/checkers must know which. Recommended unambiguous form:
request_ready means all request acceptance predicates except fetch_request
itself are true, using current state/input address. It is independent of
fetch_request, false under cancel/inactive/busy/pending/held or simultaneous
consume, and false for invalid executable/alignment/range conditions.

Specify accepted and error observation timing. Recommended: both are registered
reports of the most recent rising-edge decision, each defaulting to zero on the
next edge unless that edge independently triggers it. accepted is set only for
fetch acceptance; error ORs rejected ordinary command events at that edge.
Back-to-back invalid edges may keep error high for multiple cycles: this is
multiple one-cycle reports, not an edge-triggered “only once until low” detector.
No status output should be mistaken for an asynchronous safety mechanism.
If combinational pre-edge events are preferred instead, name that alternative
explicitly and do not mix sampling conventions in the checker.

Holding fetch_request high must be specified as per-edge requests/violations,
not an implicit retry mechanism. Do not add an unmentioned edge detector or
queue; the caller remains responsible for issuing the required pulse.

### 4. Mixed load/runtime/cancel events and error priority

The loading commands' mutual exclusion is clear, but their relationship to
cancel and invalid runtime commands is not. Choose the complete rule, including
cancel+write, begin_load+fetch_request while inactive, and illegal load during
ongoing execution. Suggested minimal separation:

- cancel or execution inactive cancels runtime read/assembly/record state and
  suppresses fetch/consume acceptance that edge;
- loading state/memory are affected only by legal loading commands, not by
  cancel itself; legal loads still require execution inactive;
- illegal loading commands do not mutate the loading domain or steal runtime
  progress; multiple loading commands reject all loading commands that edge;
- specify whether runtime commands suppressed by explicit cancel are ignored
  without error (recommended), and whether a fetch/consume attempted while
  inactive without cancel produces error (recommended).

Also state whether deasserting execution while already loading preserves the
loading session, and interpret “loading requires fresh begin” precisely. A
simple consistent interpretation is: seal ends loading, so any later reload
requires begin_load; cancel alone does not reopen a sealed load or terminate an
already open load. If instead cancellation aborts open loading, state that and
clear the logical extent/permission consistently. No G1 host policy is implied.

### 5. Non-array initial state and invalid-data observability

Memory uninitialized/no array reset is explicit; initial values of loading,
loaded_count, executable_valid, busy, pending-valid, record_valid, and registered
status are not. Without reset input or a declared isolated initialization
scenario, a first begin_load may be gated by unknown state. Define a deterministic
isolated initial control state (for example all validity/busy/loading/count/status
zero), without implying silicon power-up or implementing the pending G1 reset
release proposal. The full subsystem needs a real lifecycle/reset later.

Specify which inactive data bits may remain stale. Recommend that record data is
not a consumable value while record_valid=0, and cancel/consume clear validity
without requiring an uncharged whole-record data clear. However, the required
first-lane timing check needs an explicit observation method: debug read-only
lane/assembly events or a documented read-only internal checker probe. Name the
observable read request address/lane, response valid/lane, and assembly event or
counts. They are verification visibility, not extra protocol-peer controls or
memory-injection access. No hierarchical writes should be allowed in these
fetch tests.

## Required width/resource notes (implementation review checks)

- loaded_count needs 9 bits, including 256. Compare zero-extended write_address
  against that count and guard capacity before array access. Neither truncation
  to 8 bits at 256 nor modulo-128 addressing is legal.
- Perform fetch_address + RECORD_BYTES with at least 9-bit unsigned arithmetic,
  then compare against loaded_count. An 8-bit sum near the endpoint can wrap
  and incorrectly permit an out-of-range entry.
- Issued/assembled counters need representations for 0 through R inclusive,
  i.e. ceil(log2(R+1)) bits. Lane tags only need ceil(log2(R)) bits for 0..R-1.
  A full-count wrap to zero is not an empty record.
- The read-response byte, lane tag, valid, base/current read address and finite
  issued/assembled state must be counted along with record/store bits. Explicit
  busy or a derived equivalent is acceptable, but responsibilities must not
  overlap ambiguously. No physical RAM inference or cost is established yet.
- Full-array preload or implicit zero initialization would violate the proposal.
  Starting a new load changes logical extent; bytes outside it remain unusable
  even if they were written in an earlier load epoch.

## Follow-up checker outline after clarification

For each of the six parameter variants, use causal public requests and ordered
byte writes only. Preserve distinct load epochs and arbitrary data patterns.
Check every lane and every aligned entry, empty/misaligned/endpoint/range errors,
all capacity boundaries, proper seal and post-seal ownership, exact edge counts,
held immutability, early consume/final-assembly conflict, repeated fetch errors
without stalls, both-rejected consume+fetch, and mixed-event cases above.
Cancel before first read, with response 0 pending, at intermediate response,
with final response pending, and with valid held; restart at a different address
so stale bytes cannot accidentally match. Test execution-inactive cancellation
and partial new loads after old full loads. Include a wrong-latency requirement
that fails exactly at its named edge, not from setup/compile failure. Retain all
failures and native source/wave capture separately from exhaustive runs.

No checker or executable result accompanies this document. Once the contract
records the choices above, the primitive is suitable for bounded implementation
and independently authored tests. No approved numerical constant was changed;
the only calculated quantities here are derived latencies for the proposed
experimental R values.

## Follow-up disposition — fail-closed rejection and synchronous clear

Parent's pre-implementation direction on 2026-10-30 replaces the earlier
suggested “continue existing fetch on rejection” alternative. **Fail-closed
rejection is also coherent**, provided its global transaction boundary is
explicit. The earlier items 1/2/4 and checker examples are alternatives, not
requirements to preserve. Use the revised policy below once adopted in the
contract; do not implement both.

### Proposed narrow contract wording

> Add `clear_control`, a synchronous control-state initialization input. At a
> rising edge it dominates every other input, sets loading, loaded_count,
> executable_valid, busy, pending/response validity, record_valid, issued and
> assembled counts, and registered status pulses to zero. Initialize any other
> control/address/lane registers deterministically as stated by the interface.
> It does not write the memory array or require clearing opaque record/response
> data. No operation is permitted before a clear_control edge. No asynchronous
> reset, reset-release or silicon power-up guarantee is implied.
>
> Evaluate all ordinary command legality from the same pre-edge state. If ANY
> asserted ordinary load/fetch/consume command is illegal, reject the entire
> ordinary transaction at that edge: accepted=0; no byte write, memory read
> issue, response assembly, record consume, or new fetch is performed. Set the
> registered error report for that edge. Clear busy, response/pending validity,
> record_valid, and fetch issue/assembly counts. Retain memory bytes and opaque
> record/response data, and retain loading, loaded_count and executable_valid.
> This is cancellation, not a stall or deferred repair. A formerly pending
> response cannot assemble on this edge or a later edge. A former held record
> becomes invalid even though its data bits are unchanged. Reload/recovery and
> global side-effect veto remain the enclosing candidate's responsibility.
>
> A failed seal during an open loading session retains loading/count and the
> already-false executable_valid. An illegal seal outside a loading session
> follows the general retention rule, rather than secretly destroying a prior
> valid image. Any different image-invalidation policy must be explicit.
>
> Simultaneous fetch_request and consume_record is an illegal transaction;
> neither is accepted and the held/pending record is invalidated. consume_record
> is legal only with old record_valid=1, execution_active=1 and no competing
> request. Consume on the last-assembly edge is early and rejects/cancels the
> whole transaction, including that assembly. A repeated request while busy is
> likewise a rejection/cancel, not a retry or a continuation of the old fetch.
>
> For complete priority, use clear_control first, then explicit cancel, then
> ordinary-command rejection, then legal loading/runtime operations. Recommended
> simple cancel convention: explicit cancel suppresses ALL ordinary commands on
> that edge without error, cancels runtime state as above, and retains loading,
> count and image permission. Consequently cancel+write performs no write, and
> cancel+bad request is ignored rather than reported as an ordinary rejection.
> This global cancel masking is a proposed clarification, not assumed original
> wording; record a different load-domain rule explicitly if preferred.
>
> execution_active=0 is not a veto of legal loading commands. It cancels runtime
> state/progress, but fetch_request or consume_record while inactive (without
> higher-priority clear/cancel) is illegal and invokes the transaction rejection
> rule. It does not otherwise open or close a loading session. A new load after
> seal requires fresh begin_load; cancel alone never reopens loading.

This recommended narrow rule also means illegal load plus otherwise legal
consume cancels instead of consuming, and illegal runtime request plus legal
write does not partially write. Pending response/final assembly/held record
cases must be tested under this revised policy.

### Pre-edge acceptance versus registered reports

The complete predicate must be declared before coding. Suggested outputs:

- `reject_now`: combinational OR of current ordinary command illegality, qualified
  off by higher-priority clear/cancel. Compute from state and command legality,
  not recursively from request_ready. It includes bad loading commands as well
  as fetch/consume faults.
- `request_ready`: combinational eligibility for the presented fetch address,
  independent of fetch_request itself; false with clear/cancel, inactive,
  invalid executable/range/alignment, busy/pending/held, consume asserted, or
  any bad competing command. Per-edge request acceptance is
  `fetch_request && request_ready && !reject_now`.
- A consumer must qualify any same-edge action with old record_valid,
  execution_active, consume_record, no fetch_request, no clear/cancel, and
  `!reject_now`. A named combinational consume eligibility/accept signal is
  useful; it is not a same-edge response bypass.
- Registered accepted/error are **reports after the edge**, defaulted each edge
  and set only for that edge's accepted/rejected event. Consecutive errors may
  hold error high across consecutive cycles. They are not a sticky fault latch.

**Critical composition boundary:** clearing record_valid or asserting a
registered error after the edge does not stop an external consumer that sampled
old record_valid at that edge. “Failure before any action” therefore requires
an actual pre-edge reject/accept qualifier connected to all side effects, or
must remain explicitly not established. This module alone cannot infer or
retroactively undo a pin/memory/RX action. The same applies to an external
consumer acting during cancel or clear.

### Remaining closure

The parent should adopt the chosen cancel/error/load-domain retention rules,
status timing and pre-edge qualifier interface in the contract, then author the
DUT and independent checker. Add clear-control checks at idle/loading/pending/
held states, with simultaneous commands and without a rising edge. Retain array
contents physically but require a fresh begin/load/seal before execution after
clear. Latencies calculated above remain unchanged for legal, uninterrupted
fetches. No source implementation or simulation has been performed by this
reviewer; this addendum is a contract review, not an executable pass.

## Final revised-contract review — 2026-10-30

Read the revised `record-fetch-contract.md` with global five-command mutual
exclusion, fault-style runtime cancellation, explicit synchronous clear, and
exact ready/registered observation interface. **Coherent for bounded
implementation and independent acceptance testing.** The old recommendations
above are review history; the revised contract is authoritative for tests.
Legal latency remains R+1 to valid, R+2 to earliest consume, R+3 request spacing.

Parent subsequently adds combinational `reject_now` to support pre-edge veto.
The enclosing same-edge fault/side-effect qualification remains separate until
that signal is connected: registered error and post-edge record_valid
invalidation do not themselves veto an external block's use of old valid.
Exact module/debug port widths and whether idle/consume count values are retained
or zero must be supplied before tests constrain those observations. Lane/address
debug values are checked only with their events or valid qualifiers. No
implementation/physical/host/reset qualification follows.
