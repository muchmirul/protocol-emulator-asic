# Owner decisions — C ORIGIN0 and A/C static-invalid timing

Owner answers to items 1 and 2 of the preceding G2.01 report, verbatim:

> 1. i think for high reliability peformance chip, fault immediately is better.

> 2. reject known immediatlely, we put observability after actions reactions

Current decision source: [All Theses](https://www.notion.so/3fdc71b601838188b94dd4a0235247f6).

## 1. C ORIGIN0 missed deadline

For C PHASE ORIGIN0, reject a missed enabled event/end on the **first clock edge
strictly after its deadline**, even while the gate is false. Do not wait for a
late gate, retime the event or execute a catch-up event. Gate recognition exactly
at the deadline may permit an on-time event/transition only if no earlier enabled
deadline was missed. Existing physical STOP, expiry and simultaneous-fault
arbitration remain in force. The missed-schedule reason is existing hexadecimal
13 ILLEGAL_EXECUTION; it does not override a higher-priority simultaneous reason.
Global veto and terminal output release remain required. Gate expiry, global
limit and RUN watchdog remain independently active. No numerical limit changed.
“Immediate” is synchronous, not an asynchronous response or measured physical
reliability/performance guarantee.

## 2. Known static-invalid resident row

For A/C, reject a known static encoding/reserved-field/target/bounds error as soon
as its complete resident record is OLD held-valid, **including while Now<D**.
Do not defer it until the armed due edge. Do not inspect a future or partially
assembled row as though it were resident. Dynamic source-valid, serial/byte
lifetime, pin-policy and loop/action guards remain eligible-action-edge checks;
no speculative early dynamic-fault rule is approved.

Fault guards use old state before atomic commit. Existing global veto suppresses
all ordinary and automatic effects on a fault edge. Existing STOP and numeric
fault arbitration, terminal release and committed-RX-prefix preservation remain.
Static encoding and bounds errors use their existing reasons, not a new common
reason or priority.

The owner's observability ordering is recorded as observing the resulting state
and reactions after the edge settles, not allowing actions before a known fault.
Keep paired pre/post traces and immediate resolved four-state pin-event callbacks;
observation/checking never schedules or delays hardware actions.

## Status and evidence boundary

Both material timing questions are now resolved. A/C controllers and loaded
execution tests remain unfinished; this record is not implementation or test
evidence. G2.01 stays In progress. No G1 numerical change, source/ISA/width/port
change, architecture selection, reset approval or physical qualification follows.

Earlier reports, audits, wiring drafts and owner-question artifacts showing these
choices as pending are historical snapshots. Their hashes/contents and compiled
inputs remain unchanged. This decision supersedes those pending statuses only.
See `index.json` for the original decision/readback artifact directory.

## Decision integration review and next implementation

Independent read-only review found no new blocking question. Current complete
OLD-held-valid ownership gates static checks; invalidated/final-assembly bits
and C non-SCALAR payload are not scalar controls. Encoding violations use0x13;
address/extent bounds use0x14; keep both flags and existing minimum-reason
arbitration. Fault veto suppresses pending RX commit/TX response too, while legal
automatic stages remain independent of instruction action acceptance. Preserve
acyclic fetch self-reject/cancel and supervisor RUN masking for actual release.
C gate equality cannot rescue an earlier miss; gated ORIGIN0 offset0 misses at B
and faults B+1. These are integration obligations, not additional owner choices.

Separate A/C implementation and independent checker authoring have started.
No new execution result is claimed by starting them. See
[`reports/decision-integration-review.md`](reports/decision-integration-review.md).
