# Independent bounded shared-serial-slice acceptance checker

## Authority and scope

Authored independently from `../shared-serial-path-proposal.md`, dated 2026-10-30.
Read active project `AGENTS.md`, `docs/g1-approval.md`,
`docs/workflow-separation.md`, and the parent’s current live Notion capture
`../notion-start.json` (Theses and G2.01) before authoring.
No parent DUT source was inspected to derive the expectations. It was copied
byte-for-byte into run evidence and supplied to native Icarus by filename.
No new ChipSim implementation is used as an oracle. No DUT was authored or edited
by this checker author. Active ASIC RTL/config, G0/G1 evidence, and Notion were
not edited. The archived CPU was not consulted.

This is a candidate **component** acceptance test, not G2.01 acceptance or G1
protocol qualification. The eight-sample sequences test shared-state lifetimes,
not a qualified SPI, UART, or I2C peer. There is no protocol clock/CS/OE/start/stop
controller, physical line, synchronizer, finite control delivery, host, watchdog,
STOP recovery, byte-valid storage policy, or analog model here. UART LSB-first
accumulation is checked as a data primitive only. No protocol timing, area,
physical feasibility, full-chip safety, or human certification follows.

## Declared interface and assumptions

`g2_serial_slice` has the ports stated by the parent: `clk`, `clear_execution`,
`load`, `shift`, `drive`, `lsb_first`, `payload_data[7:0]`, `observed_bit`,
`shift_q[7:0]`, `driven_q`, `conflict`.

- Experimental storage is eight Shift bits and one Driven bit, not approved
  chip allocation. `shift_state` and `driven_state` are the stated internal names.
- Initial zero is tested as an explicitly declared isolated-model scenario,
  never a silicon power-up guarantee.
- Clear is synchronous and dominates other controls. `conflict` is raw
  `load && shift`, including when clear is high. Parent explicitly confirmed
  this interpretation. Conflict suppresses both ordinary state updates.
- Legal load+drive and shift+drive take Driven from the **old** endpoint.
- Inputs are binary and stable around the sampled edge. Unknown outputs fail
  case-inequality checks. X/Z inputs, metastability, and physical edge apertures
  are not tested.
- Testbench `1ns/1ps` and `#1` separations give simulation settling points. They
  are **not** a selected engine period, a mapped G1 schedule, or timing limits.
- One-edge unit tests explicitly inject arbitrary old state hierarchically in
  `unit_edge` only. This is checker access, not any hardware/program/peer path.
  Multi-edge tests never inject or inspect DUT internal state. After the units,
  their first ordinary clear edge establishes their state through public ports.

No approved G1 numerical constant was changed. The checker-specific bounds
below and eight RX patterns are explicit coverage choices.

## Independent expected values

`serial_slice_expectations.sv` treats each byte as a bit list in outgoing order.
A unit shift drops the list head and appends the incoming bit. The multi-edge
invariant is computed directly from the original TX and RX bytes:

`after k captures: outstanding TX[k:8] followed by received RX[0:k]`

This is not an iterative copy of a DUT shift equation and never uses observed
DUT output to compute desired state. All assertions compare full Shift, Driven,
and conflict before the rising edge, after that edge, and after the falling
edge. Actual Driven is collected separately to reconstruct emitted TX.

`expectations_selftest.sv` instantiates **no DUT**. It cross-checks the bit-list
functions against independent integer division/multiplication/remainder
expressions. That check covers every TX, every RX, both orders, and k=0..8, plus
all one-step inputs. It only establishes checker arithmetic sanity.

## Deterministic domains and totals

| Suite | Domain | Count |
| --- | --- | ---: |
| Declared initial zero | No rising edge | 1 assertion |
| `unit_controls` | 256 old Shift × 2 old Driven × 2 orders × 2 incoming × 16 clear/load/shift/drive combinations; payload = complement of old Shift | 32,768 one-edge cases |
| `unit_load_payloads` | 256 old Shift × 256 payload × 2 orders × 2 old Driven × 2 drive enables; load=1, shift=clear=0, incoming=0 | 524,288 one-edge cases |
| `full_duplex_bit_lifetime` | Every TX × RX in 00, FF, AA, 55, 80, 01, A6, 3D × both orders | 4,096 sequences |
| `lsb_first_receive_eight_samples` | Every RX byte, initial Shift=A5, exactly 8 LSB-first samples | 256 sequences |
| Checker-only arithmetic self-test | All function domains described above | 1,181,184 comparisons |

Each full-duplex sequence clears, loads TX, drives the first bit on a separate
edge, then repeats capture/shift and (except after the last bit) next-bit drive.
After each capture the complete outstanding-TX/received-RX invariant is checked.
Driven must hold across capture. Eight emitted bits reconstruct original TX,
and after eight captures Shift equals RX. An additional ordinary hold edge
changes incoming data but must not silently consume a ninth ACK/stop-like bit.
There are 19 rising edges per full-duplex sequence, and 11 per receive sequence.

A normal full run must print exactly these total counts:

- **557,056 unit cases; 4,352 multi-edge sequences**.
- **637,696 rising edges; 1,917,185 assertion checkpoints**.
- Case identity count (unit cases plus sequences): **561,408**.

The checker hard-fails if these totals differ. These are exhaustive stated unit
domains, not an exhaustive 23-input-bit Cartesian domain or arbitrary trace
proof. Load payloads are fully crossed separately; payload/observation and all
control combinations are not all jointly crossed. Full-duplex RX uses eight
selected patterns, not all 256 RX bytes. No formal proof is claimed.

## Failure names and retained evidence

Failures print suite, phase (`no_rising_edge`, `rising_edge`, or
`falling_edge_hold`), case number, edge number, controls, expected and actual
values. Unit failures also print injected old state. Specific names include
`full_duplex_emitted_byte`, `checker_coverage_totals`, and checker-only
`checker_endpoint`, `checker_list_shift`, `checker_lifetime`.
The process exits nonzero on the first failure. Source hashes/snapshots, commands,
compiler logs, simulator logs, and exit codes are kept under `runs/` with unique
run directories. Never reuse a run name or delete failed results.

## Mismatch sensitivity (no DUT edits)

Two intentional wrong-expectation modes operate the unmodified parent DUT:

1. `+negative=load_bypass`: load old Shift=80 (MSB endpoint=1), then request
   load payload=01 plus drive. The intentionally wrong requirement expects
   Driven=0 from new payload; the contract requires old endpoint=1.
2. `+negative=shift_new`: start from Shift=80, then shift in 0 and drive.
   New Shift=00 but Driven must be old endpoint=1; the intentionally wrong
   requirement expects 0 from the post-shift endpoint.

Each negative run is successful **sensitivity evidence only if** it exits
nonzero at its named `negative_same_edge_*` suite, `rising_edge`, on edge 3
with expected Driven=0 and actual Driven=1. A compile/setup failure is not this
counterexample. `NEGATIVE_EXPECTATION_ACCEPTED` with exit zero means the wrong
requirement was not rejected. Keep these failed logs separate from ordinary
acceptance results. Positive acceptance must pass independently.

Further mutation sensitivity is a plan, not performed by this child: the DUT
owner may supply separately named variants that remove conflict suppression,
make clear asynchronous, reverse insertion, or alter hold behavior. Preserve
original DUT and variants; run this unchanged checker, require a named failure,
and record the exact variant hash. Do not edit DUT merely to claim sensitivity.

## Reproduce through project environment

The project’s documented entrypoint is
`/home/dev/protocol-emulator-asic/scripts/run-tool.sh`.
The exact commands for every performed run are preserved in each run directory.
Use a **new absolute output path** for each rerun. General command forms:

```text
/home/dev/protocol-emulator-asic/scripts/run-tool.sh iverilog -g2012 -Wall -s serial_slice_checker -o NEW_RUN/simulation.vvp CHECKER/serial_slice_expectations.sv CHECKER/serial_slice_checker.sv DUT/g2_serial_slice.sv
/home/dev/protocol-emulator-asic/scripts/run-tool.sh vvp NEW_RUN/simulation.vvp
/home/dev/protocol-emulator-asic/scripts/run-tool.sh vvp NEW_RUN/simulation.vvp +negative=load_bypass
/home/dev/protocol-emulator-asic/scripts/run-tool.sh vvp NEW_RUN/simulation.vvp +negative=shift_new
/home/dev/protocol-emulator-asic/scripts/run-tool.sh iverilog -g2012 -Wall -s expectations_selftest -o NEW_SELFTEST/simulation.vvp CHECKER/serial_slice_expectations.sv CHECKER/expectations_selftest.sv
/home/dev/protocol-emulator-asic/scripts/run-tool.sh vvp NEW_SELFTEST/simulation.vvp
```

`CHECKER` is this directory. `NEW_RUN` and `NEW_SELFTEST` must already exist.
The tools run through the project environment; no project package is imported
into the orchestration kernel. The large exhaustive run does not dump a VCD;
use the parent’s separate bounded source/waveform capture for visual review.

## Actual status — 2026-10-30

- `runs/acceptance-01`: native compile/simulation exit 0; all stated counts
  matched. **557,056 unit cases and 4,352 bounded sequences passed.**
- `runs/selftest-01`: checker-only sanity exit 0; **1,181,184 comparisons passed**.
- `runs/negative-load_bypass-01` and `runs/negative-shift_new-01`: simulator
  exit 1 at the intended named edge-3 failures, with actual Driven=1 versus
  deliberately wrong expected Driven=0. Both failed results are retained.
- Source hashes are unchanged after the runs. Exact values and bounds are in
  `results.json`; commands, snapshots, compiler/simulator logs and exit records
  are in `runs/`. Icarus/vvp version records are alongside this README.
- Compiler warnings are retained: the pure-function expectation package has no
  explicit time unit, and DUT inherits the testbench timescale. No physical or
  protocol timing interpretation is attached to these simulation units.

Only the named bounded component checks passed. Full protocol, timing,
model/implementation correspondence, formal and physical qualification, G1/G2
acceptance, and independent human review remain outside this result.
