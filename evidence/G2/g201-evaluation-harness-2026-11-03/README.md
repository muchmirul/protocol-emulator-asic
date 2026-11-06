# G2.01 harness evidence — 2026-11-03

**G2.01 remains In progress.** Owner family/member and completion-boundary decisions
are pending. This is a verified limited B64 observer package and identity-bound
review of existing A32/B64/C128 definitions, not three executed candidates,
architecture selection or G2 acceptance. No active ASIC/G1/configuration change.

## New measured results

- `native-01/`: sources frozen **before** assembly/compile; 32B image loaded through
  existing public B64 fixture ports. Assembly, compile and all three simulations
  exit0. Happy: DATA12/ACT30/WAIT48/TERM49, done01. High-at-expiry: fault11 at80,
  stored tick79. STOP: reason03 at30, stored tick29, ACT vetoed.
- Final independent checker exits0: happy11,920, timeout11,929, STOP11,660
  checks. Each trace has139 paired edges through the fixed100-tick window. Happy
  has11 pin snapshots, including10ns subclock pulse and real unused X/Z lanes.
- `unittest.log`:14 methods pass. `negative-checks/`:12 deliberately corrupted
  checker inputs are rejected with exit1. They are **not** new HDL simulations.
  They test old-fire, image response, lost pulse, X coercion, STOP effect,
  timeout reason, native failure, unknown cost0, truncated tail, lost ACT callback,
  lost terminal callback, and source snapshot drift. Raw native originals retained.
- Cost documentary validation checks108 identity records/100 unique paths and
  historical267 declared/262 generic-optimized execution +107 support bits.
  Host, conditioning, reset/isolation and physical costs remain unknown/null.
  No new synthesis/physical run or whole-chip total.

`summary.json` binds metrics and limits. Per-scenario `manifest.json` binds image,
frozen build source identity/snapshots, contract, assumptions/cost, checker and
native artifacts. `command-records.json` and per-stage logs keep actual commands
and exits. `source-identity.json` is created before compilation, not reconstructed
from mutable live HDL. This is reproducible local evidence, not signed attestation.

## Contracts and definitions

See `examples/g2-evaluation-harness/README.md` for reproduction;
`trace-contract.json`, `OBSERVER.md`, `common-assumptions.json`, `cost-b64.json`,
`COST.md`, and `bounded-definitions-review.md` in that directory for boundaries.
All three families still share required G1 contracts by reference; this fixture's
nominal20MHz/ideal observed-input/output path is not the approved physical envelope.
A/C7/19 action gaps supersede earlier6/18 estimates; B uses its separate cold10
pipeline. A>=28tick SPI and C19tick Fast-I2C boundary conflicts remain negatives,
not repairs. Proposed A236/C391 state totals are not measured hardware counts.

## Review findings and preserved attempts

Independent review found three real tooling gaps: live-source versus build binding,
post-terminal trace truncation, and missing output-intent callback detection. The
final package fixes them with frozen snapshots, full-window checking and explicit
edge-intent callback joins. No native HDL or expected sequence was changed.
Earlier private native attempts/manifests/versions/mutations remain preserved under
`g201-completion-20261103T082820Z/harness-validation/`; see that prior attempt's
`provenance-gap-disposition.json`. Its original source-binding weakness is not hidden.

A fresh ChipSim instrumented native run matched stock VCD on47 public DUT ports at
421 samples, but the **event collector rejected**12 process events with unelaborated
id `p:`. No events were filtered, no synthetic processes or tool patches added.
This is **invalid capture, not valid PARTIAL**. A source-only failure session has
zero validated events/RTL and cannot review the action in combined debugger mode.
Original raw failure and display-only failed/corrected attempts are retained at:

`/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-completion-20261103T082820Z/b64-chipsim-native-20261103T085709788148Z/`

Open the final native waveform (not combined executed-source view):

```sh
node /home/dev/chipsim-sync-20261027/scripts/chipsim.mjs --vcd \
  evidence/G2/g201-evaluation-harness-2026-11-03/native-01/happy/trace.vcd
```

## Precise limits and review required

A high input is old-visible at expiry80, but WAIT's stability success is0 on that
edge. This checks high-at-expiry rejection, **not** success-versus-expiry tie proof.
TX latency joins are for this untimed fixed witness, not arbitrary held timed DATA.
No RX publication/full prefix, taken branch/call/loop cancellation, UART RX/I2C B
mapping, full host lifecycle, asynchronous safety, filter/pad/CDC/clock corner,
physical timing/area/power or all-candidate pass is established.

Constants introduced only for the fixture: nominal20MHz;256B variant;32B witness;
TX1/RXcapacity1;due30/timeout80;1ps settled sample;10ns pulse;release1ps before expiry;
100-tick observation. All approved numerical contracts remain unchanged. No new
A/C/reset implementation, Evolve search, physical run, archive reuse, public push
or Notion approval/status edit occurred. All13 protected files are unchanged.

Owner decisions still needed:
1. Retain original three families, with existing A32/B64/C128 only as experimental
   bounded members (especially C128's narrower two-phase interpretation)?
2. Accept definitions plus reusable HDL harness for G2.01, leaving A/C execution
   to G2.02/G2.04? This is not a safety waiver or a claim all three were simulated.
