# Supplemental fault/STOP accepted-work safety

Status: source prepared and frozen for review. No checker, unit test, assembler,
HDL compiler or simulation was executed during preparation. This is a **new
native finite fault/STOP supplement**, never retrospective full acceptance.
The primary independent checker for each case remains separately required.
Successful END and scalar smoke are not applicable to this supplement.

## CLI and dependencies

From `/home/dev/protocol-emulator-asic`, using its existing `.venv`:

```
.venv/bin/python <snapshot>/check_accepted_work.py <attempt>/manifest.json \
  --expectation <snapshot>/cases/<family>--<case_id>.json \
  --output <attempt>/accepted-work-result.json
```

The output must not already exist. Exit 0 means only this supplement passed;
exit 1 means a failed check or malformed/missing evidence. The result explicitly
sets `full_case_acceptance=false`. The checker imports Python standard library
modules only. It does not import the DUT, an assembler, or an old checker.
`check_accepted_work.py`, `requirements.json`, and `test_check_accepted_work.py`
must be adjacent in their frozen snapshot. `requirements.json` has a SHA-256
literal in the checker. All frozen input identities are in readiness files.
No dependency installation or hardware change is needed.

`artifacts.schema` stays the original primary-checker schema. The supplement
uses `artifacts.safety_schema` for the paired superset and proves every original
paired field/width remains present. A exposes 98 paired fields; C exposes its
resident fields plus the same safety additions. The manifest's `vcd_signals`
maps these fields and `clk` to native VCD aliases. The producer must freeze both
schemas, primary case, the original source-case anchor, safety expectation,
checker/test/requirements and owner scope in `sources` before native commands.
All emitted trace records go to both independent checkers without filtering or
rewriting the producer manifest between checkers.

## Meaning of accepted work

On the source-scheduled first oldRUN fault/STOP edge:

- PRE `fire`, `data_fire`, `pin_fire`, `tx_response_fire`, `rx_commit_fire` are 0.
- PRE actual `fetch_cancel`, `payload_cancel` and `global_veto` are 1.
- POST registered `fetch_consume_accepted`, `fetch_accepted`, `fetch_read`,
  `fetch_assemble` are 0. These POST pulses describe acceptance on this edge.
- `accepted_work` in the result is a **derived checker disjunction** of the above
  accepted gates and POST pulses on the selected terminal edge. It is not a DUT
  wire. Unknown means no pass. This derived result is not an assertion that every
  raw or combinational gate was checked at every tail timestamp. Tail checks
  separately cover retained state, registered pulses, status and public release.
- Raw intents such as `fetch_consume`, `fetch_request`, `tx_request`,
  `retire_intent`, `serial_shift`, `rx_push` and `tx_load` are observations only.
  A raw intent may be high while cancel wins.
- PRE registered pulses belong to the preceding edge. They may legally be 1.
  They are reported separately and are not incorrectly treated as this edge's
  accepted work. Native VCD joins independently bind every paired pulse/value.

## Effects, cancellation and old state

Ordinary instruction state (`pc`, held row data, E/D/L, loops, flag, condition
mask/value, wait parameters), retained payload data (`shift`, `driven`, TX data,
RX snapshot), fetch response data/lane and registered read address, consumed TX
count, committed RX count, and actual saved pin-unit registers must remain equal
PRE to POST on the terminal edge. Thus offRUN public
pin masking cannot hide a forbidden internal GPIO/profile/route commit. C also
retains B/O, phase, remaining, gate_seen and byte_step. Equality preserves x/z;
known-zero gates and counters cannot pass as unknown.

Legitimate cancellation must instead clear held-valid, fetch busy/response/counts,
payload pending/valid states, nbit/collect, due/limit-valid and wait count/seen.
C.started clears. Those are cleanup, not ordinary commits. RUN falls, the
source-derived first-terminal status/reason and elapsed time latch, and public
pin request/value/OE release to zero. Both paired sides after terminal require
RUN/value/OE zero. Every final native/public-callback tuple at or after terminal
also requires RUN/value/OE zero, including timestamps between captured edges.
Intermediate same-timestamp callback tuples are not subject to this final-state
mask assertion; their capture order is not treated as a settled native state.
The terminal edge counts toward elapsed
run_ticks. Internal state and status then remain fixed through the native tail
and complete sixteen-address offRUN public RX drain; no hidden reload is allowed.

Committed RX prefix bytes are defined in the independent source case, never
read from the DUT to construct expectations. No new RX commit or count increment
is allowed at terminal. Cancellation discards pending/uncommitted RX work but
keeps every committed prefix byte. POST `rx_read_valid` may be 1 once RUN drops
if rx_re addresses an already committed prefix. This is a public read, not a new
RX commit. All sixteen public read addresses are checked for read validity. Valid prefix
addresses also check the complete byte value. Beyond-prefix addresses require
`rx_read_valid=0`; this supplement does not check the eight-x invalid-data mux
contract. No claim is made about inaccessible uncommitted memory locations.

The supplemental expectations deliberately do not inherit old resident terminal
assertions that expected `nbit=8,collect=1` or `rx_read_valid=0` after RUN falls.
Unchanged RTL clears nbit/collect and can publish an existing prefix offRUN.
The original evidence/checkers stay untouched. Primary checker updates, if any,
are separate new reviewed copies with their own history and acceptance.

## Native binding and sampling limits

The producer manifest and all declared source/artifact/log hashes are checked.
The unchanged hardware hashes and the compile command's exact frozen paths are
required. Explicit UTC freeze must follow current owner-approved scope; legacy
attempts fail this new-native mode. Fixture/manual image/terminal are compared
with the original independent case anchor even when the producer uses a new
reviewed case copy. The producer manifest hash must not change during checking.
The owner's exact reviewed command grant and runner are an additional authority
boundary; the supplement does not replace them or prove signed tool provenance.

The VCD is streamed, not held in memory. Every native positive clock is counted
against the exact 50,000 ps calendar, including sparse watchdog gaps. Every
captured PRE is joined to the native state before the edge's timestamp changes;
every POST is joined at the one-ps settled point. Declared widths and four-state
values must match. VCD dump-off/on/resume is rejected. Immediate public callbacks
are retained at time zero and each native public-change timestamp, with the last
callback joined to the final native public tuple at that timestamp. The checker
does **not** invent an ordering between intra-timestamp delta cycles.

Ordinary short traces require the full source-scheduled paired calendar.
Watchdog traces require exactly the independently defined landmark calendar,
including START and terminal predecessor/terminal/tail/drain. State continuity
is checked only for captured adjacent edge IDs, never across omitted samples.
This supplement does not itself prove every ordinary pre-terminal operation or
all watchdog gap invariants; the separate primary checker and native assertions
remain necessary. It is finite evidence, not a formal all-program proof.

## Synthetic mutation tests (not HDL coverage)

The standalone unittest file constructs synthetic A/C fault/STOP traces only.
Passing controls include raw-intent-high, preceding-edge PRE pulses high,
legitimate cleanup, and public access to an existing committed prefix. Negative
mutations cover each accepted gate, POST acceptance pulse, cancel/veto, ordinary
and C resident retained register, cleanup field, OE release, prefix/count/data,
terminal/tail/drain, VCD contradiction/filter/clock extent, and artifact hash.
These test checker sensitivity, not native feature coverage. Any synthetic run
must use the exact parent-reviewed command and source hashes in subset-readiness.

## Assumptions and constants

The inherited independent fixtures use two clear edges, public image/TX loading,
then START at `clear_edges + image_bytes + TX_bytes + 4`. They use four tail edges
and sixteen RX drain addresses. Expected final edge is START + run + tail + drain.
Clock period 50,000 ps, first positive edge 25,000 ps and settled offset 1 ps are
unchanged fixture constants, not hardware changes. Source case terminal ticks,
reason priority and RX prefix are independently authored upstream assumptions.
No numerical constant, RTL, old frozen case/checker/evidence, Git or Notion state
was changed in this preparation.
