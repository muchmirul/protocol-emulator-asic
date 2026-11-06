# Independent bounded record-fetch checker

## Scope and authority

The source is an independent acceptance checker for `record-fetch-contract.md`
(one directory above), not a DUT. It follows the final fail-closed rejection
contract, not the earlier review alternative that continued fetch on errors.
Reviewed project AGENTS/G1/workflow and current captured Notion Theses/G2.01.
Only the implementation author's separate port header was read. No DUT source
was inspected to derive expected behavior; no new ChipSim code is an oracle.
No active ASIC/G1/Notion file is edited. All runs, including failures, are retained.

Six fixed variants are checked: STORE_BYTES=128/256 × RECORD_BYTES=4/8/16.
These are proposed experimental constants, not approved chip allocations.
No G1 constant changes. Testbench `1ns/1ps`/`#1` delays are settling intervals,
not a qualified engine/protocol schedule or physical delay.

No hierarchical DUT read/write is used. Every image byte comes from a real
public write transaction; rejected/canceled transactions never populate the
checker's expected byte list. Initial data may be X. A clear_control edge must
precede operations; tests do not assume power-up initialization. This is not
asynchronous reset, the pending reset-release design, or G1 host COMMIT/CRC.

## Oracle and assertions

The checker keeps a finite list of accepted bytes and load ownership/extent.
For a fetch accepted at edge k, expected events are computed from absolute age:
read lane i at k+i+1, assembly lane i at k+i+2, valid at k+R+1, earliest consume
at k+R+2. This is arithmetic scheduling, not a copied DUT read-response pipeline.
No DUT output supplies the desired schedule, desired loaded byte, or valid state.

The sole use of actual raw record_data in expected values is a hold frame:
copy its complete pre-edge raw bits, replace only the expected assembly lane
with an independently accepted byte, and require all other bits (including X)
to remain bit-identical. Thus cancel/error/clear may clear validity but cannot
silently zero or change data. As every lane assembles it is compared to its
independent expected byte. Held records are checked across control and clock
changes. Invalid bytes are not coerced to zero or treated as valid protocol data.

For every tick, the checker compares all state/registered reports before the
rising edge (synchronous behavior), after the edge, and after the falling edge.
It checks combinational reject_now/request_ready before the rising edge.
Read address, response lane, and assembly lane are checked only when qualified
by their corresponding valid/event signals. Counts are checked throughout:
zero on clear/cancel/error/inactive; R on held and after legal consume; reset on
new fetch. Busy clears only with final assembly or explicit runtime cancellation.

The global five-command exclusion, clear > cancel > error > off-run/active
priority, and preserved load/image metadata on ordinary errors are checked.
Registered accepted/consume/read/assembly/error reports must default low at the
following edge, unless a new corresponding event occurs. Consecutive invalid
requests can therefore keep error high; there is no level-to-pulse edge detector.

## Bounded scenarios per variant

- Preload write/seal/fetch/consume errors, empty seal, out-of-order write,
  misaligned partial seal, correct completion, and post-seal writes/seals.
- Full-capacity image using an odd-multiplier byte pattern (all byte values over
  256 addresses); fetch/consume every aligned entry and compare every lane.
- All 256 fetch addresses, including misaligned, exact final entry, 128-byte
  capacity boundary, and high-address end-sum overflow cases.
- Full open-load capacity, attempted overflow/wrap write, canceled seal, and
  preservation of a valid final entry after errors/cancel.
- For each cut 0..R after acceptance, cancel, execution-inactive, or early
  consume; R includes the edge on which final assembly would otherwise occur.
  Each abort is followed by R+2 idle edges (no leaked events), a fetch at another
  address, and a legal consume.
- Repeated asserted fetch level, error→new request→error without edge detector,
  consecutive inactive errors, request on final assembly, consume+fetch while
  held, held cancel, and held inactive cancellation.
- All 32 command masks on the last-assembly edge; all 32 masks in loading and
  held states; clear/cancel with every mask. Errors veto ALL ordinary effects,
  including final assembly and an otherwise possible consume/write.
- Clear while a response is pending; invalidated image access; shorter new-load
  extent after an older full image; loading flag with execution active but no
  command; cancel masks a write without advancing the open load.

Runs are finite, deterministic and stop on the first named failure. Totals are
printed for edges, comparisons, accepted/consumed/completed records, reads,
assemblies, errors and accepted writes. This is a directed bounded matrix, not
an exhaustive combined state/input proof or arbitrary-sequence formal result.

## Negative expectation and compact waveform modes

`+negative=early_valid` loads one complete record, accepts a fetch, then wrongly
requires record_valid at k+R instead of k+R+1. The correct DUT must exit nonzero
at `negative_one_edge_early_valid` / `deliberately_wrong_valid_at_k_plus_R`, after
normal checks have passed through that edge. A setup/compiler failure is not
sensitivity evidence. `NEGATIVE_EXPECTATION_ACCEPTED` is a sensitivity failure.
No DUT mutation is needed or performed.

`+compact +vcd=ABSOLUTE_PATH` records causal loads for two records, a held/consumed
record, another fetch, and a rejected consume+fetch. The VCD and source snapshots
are native source/wave evidence; parent may link them into the supported ChipSim
review interface. A plain VCD is not itself a verified ChipSim combined session.
Full runs do not need a waveform dump.

## Reproduction

Use the project's environment wrapper, never kernel imports:

```text
/home/dev/protocol-emulator-asic/scripts/run-tool.sh iverilog -g2012 -Wall -s record_fetch_checker -P record_fetch_checker.STORE_BYTES=128 -P record_fetch_checker.RECORD_BYTES=4 -o NEW_RUN/simulation.vvp CHECKER/record_fetch_checker.sv DUT/g2_record_fetch.sv
/home/dev/protocol-emulator-asic/scripts/run-tool.sh vvp NEW_RUN/simulation.vvp
/home/dev/protocol-emulator-asic/scripts/run-tool.sh vvp NEW_RUN/simulation.vvp +negative=early_valid
/home/dev/protocol-emulator-asic/scripts/run-tool.sh vvp NEW_RUN/simulation.vvp +compact +vcd=NEW_TRACE/trace.vcd
```

Use fresh absolute output directories for every run, including failures. Exact
executed commands, source snapshots/hashes, logs and exit statuses are recorded
under `runs/`; `results.json` summarizes only actually completed checks.

## Explicit limits

- Clearing the image array is *not externally distinguishable* after
  clear_control: logical extent/permission is erased and legal reloading writes
  every byte that can later be fetched. This checker verifies metadata
  invalidation and raw record-data retention, but no-array-reset must also be
  checked by source review (or a separately authorized read-only array probe).
  It does NOT claim that clear preserves array bytes from black-box tests.
- Array retention across cancel/error **is** observable and checked by later
  fetches of previously loaded bytes, without a reload.
- Local reject_now and effect veto are checked. A composed consumer must
  actually connect reject_now to same-edge side effects. Registered error alone
  is too late; no full-chip fault-before-action guarantee follows here.
- No finite action decode, protocol peer, physical SRAM macro, area, clock-to-Q,
  G1 wire host/CRC/commit, reset-release, STOP/watchdog, or output safety exists in
  this test. Native digital simulation and independent AI checks are not formal
  proof, physical qualification, human certification, or G2 acceptance.

## Actual results — 2026-10-30

All six native Icarus compile/simulation runs passed with no compiler warnings:

| STORE_BYTES | RECORD_BYTES | Edges | Comparisons |
| ---: | ---: | ---: | ---: |
| 128 | 4 | 2,313 | 78,433 |
| 128 | 8 | 3,183 | 110,935 |
| 128 | 16 | 5,715 | 205,171 |
| 256 | 4 | 2,921 | 99,041 |
| 256 | 8 | 3,743 | 130,007 |
| 256 | 16 | 6,251 | 223,475 |
| **Total** | | **24,126** | **847,062** |

Totals: 1,158 accepted fetches, 594 complete records, 384 legal consumes,
8,466 reads, 8,100 assemblies, 2,102 intentionally rejected transactions, and
5,422 accepted byte writes. Intentional error transactions are checked normal
scenarios, not failed positive runs.

All six wrong-early-valid runs exited 1 at the intended named failure at k+R,
with actual valid=0, R reads issued, and R-1 bytes assembled. Failed logs are
retained separately. Compact 128×4 recording passed 33 edges/1,117 comparisons
and produced `runs/compact-s128-r4-01/trace.vcd`. This native VCD is not itself
an imported/qualified ChipSim combined session; parent owns that integration.

Executed model SHA-256:
`197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150`.
Executed checker, contract and model snapshots/hashes are in each acceptance run.
`results.json` records all bounds, counts and retained failures. No full
protocol, composed-safety, host/reset, physical, G1 or G2 acceptance follows.
