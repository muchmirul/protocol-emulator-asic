# G2.01 current bounded semantics and evaluation boundary

Date: 2026-11-07. **Preparation; not completion or acceptance.**

This supplements the historical definition review without editing it. The owner
retains A/B/C and requires all three executable and tested. The current models
are experimental members, not a selected ISA, active ASIC or family-wide proof.
Notion G2.01 and the development rules remain the decision authority. Exact
reference file identities are in `semantics-reference-identities.json` in the
new evidence root `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z`.

## Common assumptions and limits

Read `docs/g1-approval.md` with workloads/interfaces/reset-recovery/resource
budgets. UART115200 separate TX/RX, SPI modes0–3 1MHz and Standard/Fast I2C7-bit
finite1–16-byte requirements remain the baseline, not proven model capability.
20MHz±100ppm, image128/256B, TX16/RX16, execution256bits and 40% usable-system
stdcell objective are unchanged provisional targets. Report conflict, not relax.
No complete protocol mapping, host/framing/CRC/COMMIT/recovery, asynchronous
reset/selection, physical clock loss/pad/conditioning or silicon claim follows.

New A/C fixtures use nominal50ns clocks, paired prestate and settled+1ps state,
actual resolved four-state wires through a registered ideal observation front-end,
public ordered byte/TX load, seal/arm/start and offRUN RX reads. The START edge
is fixture RUN epoch0, not the G1 final-success-response-nibble handshake.
Public peer/host stimulus is fixed by time, never candidate PC/fire. No force,
private array writes, hidden payload service or Python hardware model is allowed.
Historical B fixtures retain their declared scenario-specific topology and
observation profile; do not silently make differing fixtures comparable.

## Members and delivery

| Member | Control and image | Real delivery boundary |
|---|---|---|
| A32 | One primary OP00..17 per 32-bit little-endian row; NEXT6, STAMP1, ARG20; 32/64 rows | One held row, one image byte port; request k -> earliest action k+6; retirement p -> successor p+7; cold tick7 |
| B64 | ACT/DATA/WAIT/BRANCH/SET/TERM 64-bit rows;16/32 rows | Active+lookahead64 each, one image byte port; cold/selected uncached successor10ticks; old matching lookahead promotion only, no final-fill/retire bypass |
| C128 | KIND0 SCALAR,1 two resident48-bit PHASE settings,2 bounded BYTE,16B rows;8/16 rows | One held descriptor, one image byte port; request k -> activation k+18; retirement p -> successor p+19; cold tick19 |

A/C exact fields: `evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-ac-control-formats.md`.
B exact fields: historical `candidate-b-control-format.md` (identity in new index),
read with current candidate-b README/source for cold-start/fixture/RX/fetch corrections.
A/C runtime READMEs document implemented old-state rules and later owner decisions;
older prose saying these consumers do not exist is historical, not current status.

A/C scalar operations: NOP, GPIO, ROUTE, LIT_LOAD, TX_REQ, TX_LOAD, DRIVE,
SHIFT, RX_PUSH, DROP, CMP, CMASK, LSET, LOOP, BRANCH, TABS, TEVT,
LIMITABS, LIMITEVT, TCLEAR, WAIT, END, FAULT, WCFG. All explicit targets
are checked even when not taken/terminal. Unused/reserved fields reject.
A has no simultaneous primary DRIVE+SHIFT. C PHASE and B ACT can combine
DRIVE+SHIFT, both reading OLD Shift. A/C GPIO to routed pin detaches;
B GPIO does not detach its persistent route. Do not hide that difference.

B also differs at the decision boundary. Data source capacity, output policy,
encoding/target and loop/flow checks apply whenever OLD active_valid is set,
not only at an A/C eligible edge. Its rejection assignments are source ordered:
host_bad overrides an earlier active-row/WAIT reason, and the RUN watchdog
overrides host_bad. Physical STOP wins terminal reason03. Do not apply the
A/C lowest-new-reason rule to every B combination. B STOP/reject holds prior
run_ticks; an ordinary RUN/normal TERM edge uses run_ticks+1. A/C elapsed
includes its terminal decision edge. Invalid public RX data is0 in B and X
in A/C; invalid read_valid is0 in both. Preserve these branch contracts.
These clarifications are bound in the NEW `shared-profile-v2.json`; the original
preparation profile remains unchanged.

C PHASE repeats1..16 finite pairs; entry, gate and offset events use old complete
descriptor/old observation. ORIGIN0 missed enabled event/end faults at first
strictly later edge even gatefalse; no catch-up. Equality only if no earlier miss.
ORIGIN1 gates first, then O=recognized gate and offset0 may act there. Timeout
wins gate success. BYTE uses explicit snapshot/commit, request/response/load,
optional next-edge DRIVE and next-edge retirement; no new-value endpoint bypass.

## Priority and accepted work — new 2026-11-07 decision

A/C static encoding/target/bounds reject as soon as complete OLD held-valid,
including Now<D. Dynamic source/lifetime/pin/loop guards remain eligible-edge.
STOP beats new faults; simultaneous new reasons choose the lowest hex10..18.
Fault/STOP must veto ordinary/automatic effects before commit and release actual
outputs by RUN0. Earlier committed RXprefix and consumedTX survive. Pending
validity cancels. RUN elapsed includes the terminal decision edge then freezes;
terminal cleanup and elapsed accounting are not ordinary instruction writes.

**Raw intent is not acceptance.** Record raw fetch request/consume, cancel/veto,
accepted registered work and concrete payload/pin effects separately. A raw intent
may stay high on fault; POST accepted-consume must be0. PRE accepted pulse may be
from the preceding edge. New tests/checkers must check the correct edge and
concrete effects. Old raw-false metadata/checker qualifications are immutable and
are not retroactively accepted or rewritten by this decision.

A/C TX response and RX commit normally occur q+1 without requiring action/fire;
fault/STOP on q+1 cancels them. WAIT first true count0, N subsequent consecutive
true edges complete; false clears match span, not L; STAMP records first match
and retry. Exact due misses after D, including fetch stalls. Independent actual
2,000,000-tick RUN watchdog continues through fetch/WAIT. No reduced-limit test
may replace it. Long captures must declare bounded observation/native assertion
limits rather than claim independent every-edge evidence.

## Observability and cost

Short native traces retain every clear/load/RUN/tail/drain edge, immediate pin
callbacks and VCD. Intermediate same-time callback tuples may be transient;
retain all and require final same-time resolution, with independent VCD joins.
No X/Z-to-zero conversion, event filtering or invented elaboration is allowed.
ChipSim is the preferred combined source/RTL/waveform workbench, not an oracle.
A fresh combined capture still needs process-ID/source/signal/event integrity.

Report eight cost categories: execution, image, payload, loader_host, pin_policy,
conditioning, safety_reset, clock_physical. Declared nonarray totals: A358,
B374 (historically optimized369), C515. Arrays add1280/2304bits at128/256B:
A1638/2662, B1654/2678 (declared), C1795/2819. These are storage counts,
not area. Existing execution subtotals use different grouping; do not rank them
as like-for-like costs without reclassification. Full host, conditioning,
asynchronous safety, clock/pad/physical area/delay/power remain unknown/null,
not free. No numeric constant, RTL, ASIC config or physical source is changed.

## Completion evidence still required

Finite class/composition coverage ledger with exact-source B reuse, independently
frozen A/C expectations/checkers and deliberate corruption tests, reviewed exact
native attempts preserving failures, validated combined ChipSim evidence, and
requirement-by-requirement independent review. A witness can reveal a real
constraint failure without needing hardware repair to make the evidence honest.
No broad operation/full baseline/G2 acceptance is inferred from file presence.
