# Four-case input-prefix checker source preparation

**SOURCE ONLY — NOT IMPORTED, AST-PARSED, COMPILED OR RUN.**
This package is not correctness evidence, runtime readiness, a grant, campaign
release, acceptance or permission to retry the stopped campaign.

## Scope and unchanged inputs

Only the frozen A32/C128 input-prefix variants0/1 are supported. `broad/` keeps
the existing relative layout. `check_trace.py`, canonical79-field
`trace-schema.json`, four cases and two public programs are byte-identical
copies. The old checker/test/primary-schema files and every old consumer,
vendor, grant, plan, STOP and failed attempt remain untouched.

No RTL, model, alias, case, program, encoded image, public stimulus, manual
landmark, profile, G1 or numerical constant changed. New negative test values
are intentional corruptions of synthetic evidence, not new hardware settings.

## Branch-specific raw fire

| Native signal | A32 | C128 SCALAR |
|---|---|---|
| WAIT resident window |21–30|57–66|
| PRE raw fire |0000000001|1111111111|
| WAIT byte-PC → successor |8 → 12|32 → 48|
| success → request → next action |30 → 31 → 37|66 → 67 → 85|

A native fire qualifies retire_candidate; C native fire qualifies action_intent.
No normalized signal is added, no alias is changed, and no X/Z is coerced.
Branch selection comes from exact frozen case/program authority, not observed
values. C PHASE/BYTE semantics and all other cases are excluded.

Every WAIT observation retains explicit OLD running/held/literal row-PC/Now/
static legality/limit/due/stop/clear/reject/veto witnesses. OLD input, count,
false reset, retry, first/retry E, persistent L, no unrelated writes, fetch and
PC/held lifetime remain separate predicates. Native PRE fire is checked on
every RUN edge, including fetch/final fill, ordinary actions and END.

Committed PC/held/literal successor and next fetch are checked independently
of raw fire. **These are retirement consequences only, not full retirement
proof or direct verification of the registered accepted-consume pulse.** END
is separate: rawfire1/global_veto1, unchanged END PC/held0, terminal status,
E stamp, output release, canceled pending validity and frozen tail/no new fetch.
A rawconsume0 and C rawconsume1 at END are source facts, not accepted-work
observations checked by this primary schema.

## Schema and observation limits

The new primary schema still has81 fields. All existing widths, paired keys,
ordered continuity, timing, record bits and previous descriptions are unchanged.
Only its identifier and documentary branch-specific contract are new; the new
checker binds its new hash. Canonical79 and helper bytes are unchanged.

**R07 is NOT ESTABLISHED / a deferred observability gap.** This81-field schema
does not require raw consume/cancel/registered POSTacceptedconsume. No pulse
predicate or pulse mutation is claimed. A future direct pulse claim needs
explicitly reviewed primary-schema observability/integration and independent
verification; existing passive aliases alone do not establish it.

The unchanged VCD helper joins clk and exactly seven public fields: running,
pin_value, pin_oe, peer_value, peer_oe, raw and observed. Fire, PC, held and
consume/cancel internals are not independently VCD-joined. Provenance hashes
are not internal VCD joins. POSTfire remains captured raw native data; finite
raw-fire decision predicates use PRE, not a synthesized retirement receipt.

## Synthetic source and effects

There are32 text-counted `test_` methods, not an AST count or executed tests.
Independent literal A/C tables feed fabricated fixtures, not DUT captures or
a checker predicate. All four execution fixtures compose check_execution
(including check_fetch) with envelope/continuity source checks. New mutants
start from clean fixtures and assert their intended semantic failure labels.
Local WAIT/action fixtures are not sole retirement evidence. All tests and
syntax/import validation remain NOT RUN; no pass/fail result is supplied.

If separately authorized later, test source creates `broad/synthetic-output/`
and temporary subdirectories explicitly beneath it. The new case/program
mutation uses a cases/programs layout inside that temporary directory. The
retained setUp calls mkdir/TemporaryDirectory; other future Python imports may
write pycache unless a reviewed runtime prevents it. The checker CLI reads
manifest-referenced files and writes its explicit output path. No command is
activated or proposed here. Runtime/environment/containment are not frozen
by this source-only closure.

## Consumer boundary

The parent selected39-plan inventory found four direct common invocations,
not38:38 grant inventories merely mention a common copy. Timing imports
check_fetch plus shared helpers; regression/resident reuse provenance/helpers;
short/watchdog use frozen local vendor copies. The new check_fetch adds strict
POSTpc interval checks. No old consumer imports this new path, no hashes or
pointers were repointed, and no API/consumer compatibility is established.
A separate future exact integration review is required. This is not a
universal dependency survey or a repair of PHASE/BYTE/vendor suites.

See `source-diff.patch` and `source-closure.json`; the parent-directory author
handoff gives exact hashes/bytes, line rationale and R01–R13 dispositions.
