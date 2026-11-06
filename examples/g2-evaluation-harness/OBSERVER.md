# B64 observation fixture

This is a simulation-only adapter for the existing experimental `g2_b64`.
It is not a candidate choice, new ISA, G1 numerical change, protocol mapping,
whole-chip host/reset model, or G2.01 acceptance. Authoritative model sources
remain unchanged. SystemVerilog executes all behavior; Python only assembles
existing encodings and analyzes observations.

## Entry point

Top: `b64_harness_tb`. Compile the unchanged `g2_serial_slice.sv` and
`candidate-b/g2_b64.sv` with `b64_observer.sv` and `b64_harness_tb.sv`, using
`scripts/run-tool.sh iverilog -g2012 -Wall -s b64_harness_tb` from repository root.
Use the project's `.venv/bin/python` for the existing assembler:

```text
.venv/bin/python examples/g2-connected-model/candidate-b/assemble.py  examples/g2-evaluation-harness/programs/observer-witness.json  --capacity 256 --output-prefix <NEW>/witness
scripts/run-tool.sh vvp <NEW>/b64.vvp +image=<NEW>/witness.hex +length=32  +scenario=happy +trace=<NEW>/trace.jsonl +vcd=<NEW>/trace.vcd
```

All plusarg names are lower-case. `image`, `length`, `trace`, and `vcd` are
required. `scenario` defaults to `happy`, or is `timeout`/`stop`. The fixture
checks finite aligned image length (1..256 bytes, multiple of 8), reads exactly
that many bytes through public loader ports, loads TX A6, arms TX count1/RX
capacity1, and starts entry row0. Loader assertions stop malformed/missing files
or a fault before RUN. They do not assert expected DUT output behavior.

Create a unique attempt directory before each run. Keep command, exit, log,
source snapshots/hashes, assembled image, JSONL and VCD even when a tool or check
fails. Do not write into the authoritative model's existing image/run directories.

## Time and event convention

Both new SV files use `1ns/1ps`; the fixture clock period is 50ns (20MHz).
`edge_id` counts every positive clock edge from simulation start, starting1.
The public START edge is the RUN entry epoch, with post `run_ticks=0`; the next
positive edge is execution tick1. No peer stimulus reads DUT PC/fire/ticks.

An edge record captures all `pre` fields in the positive-edge active region,
before nonblocking state commit. It emits at edge+1ps with the settled `post`
fields. Therefore `time_ps` is the settled timestamp, not the pre-edge timestamp.
The conversion is `longint'($realtime * 1000.0)`: integer ps without the 32-bit
`$rtoi` overflow. Its nearest-integer conversion is exact for this short,
1ps-grid fixture; arbitrary long real-time precision is not qualified.

The pin recorder emits an initial snapshot and an immediate snapshot on changes
of DUT value/OE, peer value/OE, raw resolved wire, or observed input. There is no
`#0`, clock sampling, timestamp merge, or X/Z coercion in this path. Same-time
records remain separate. A driver-change callback can precede resolution and
thus show the old raw value; the later raw-change callback records the resolved
value. These are simulator callback snapshots, not settled-only pin records.
`seq` starts0 and orders actual adapter emissions across both record kinds.
It does not establish circuit causal order, source-statement order, delta-cycle
indices, or complete ordering of events that the simulator batches into one
callback. VCD is additional native evidence, not an invented delta-order oracle.

Before clear and outside each field's validity, unknown/stale values are retained.
Do not interpret inactive rows, invalid response data, or unrelated WAIT guards
as accepted work. The observer never writes DUT state and never drives a DUT
control input. The TB uses only public host, STOP, and external-wire inputs.

## Fixed trace fields

`trace-contract.json` defines exact field sets; no optional renaming is used.
Every HDL value is a width-exact binary string including lower-case `x`/`z`.
`kind` is a string; `seq`, `edge_id`, and `time_ps` are JSON integers.

| Field(s) | Width | Meaning |
| --- | ---: | --- |
| `running`, `active_valid`, `look_valid` | 1 | Lifecycle and active/lookahead validity |
| `run_ticks` | 21 | Stored completed RUN tick count; terminal veto can hold it |
| `pc`, `look_pc` | 5 | Active and lookahead row tags |
| pre `row` | 64 | Old active encoded row; valid only with `active_valid` |
| pre `fire`, `reject`, `clear`, `stop` | 1 | Old retirement gate, combinational reject, public synchronous fixture clear/STOP |
| pre `reject_reason`, post `reason` | 8 | Combinational candidate reason / stored terminal reason |
| pre `observed` | 8 | Actual TB resolved inputs, directly connected with no conditioning |
| `shift`, `driven` | 8, 1 | Serial stored state, preserving old/new distinction |
| pre `image_request`, `image_address` | 1, 8 | DUT offered byte-read wire and physical byte address |
| `image_response_valid`, `image_response_lane`, `image_response_pc`, `image_response_data` | 1, 3, 5, 8 | Registered byte response validity, lane/tag/data; shown pre and post |
| pre `tx_request` | 1 | Accepted separate TX read: execution allowed, active DATA/TX_TO_SHIFT, not already requested |
| `tx_pending`, `tx_response_valid` | 1 | Separate TX pipeline occupancy; shown pre and post |
| pre `tx_data` | 8 | Old TX response latch; meaningful with response validity |
| pre `rx_write`, `rx_address`, `rx_data` | 1, 4, 8 | Accepted DATA/SHIFT_TO_RX write, old count index, old Shift byte |
| pre `phase_age`, `due` | 22, 16 | Next edge time minus phase origin; exact due field |
| pre `wait_predicate`, `wait_expired`, `wait_success` | 1 | Raw combinational WAIT guards; interpret only active WAIT |
| pre `next_pc`, `promote` | 6, 1 | Decided successor and accepted OLD-valid lookahead promotion |
| post `rx_count`, `consumed_tx` | 5 | Complete RX bytes and consumed TX bytes |
| post `pin_value`, `pin_oe`, `done`, `fault` | 8, 8, 1, 1 | Settled candidate output intent and terminal flags |
| pin `pin_value`, `pin_oe`, `peer_oe`, `peer_value`, `raw`, `observed` | 8 each | Independent output/peer intent, actual wire and TB input snapshot |

`image_request` is the DUT's offered request signal, not a new port. Its request
is accepted only on a RUN edge without clear/STOP/reject. The source's main
sequential priority decides cancellation. `promote` gates old-valid lookahead
handoff by execution permission and either old inactive state, or accepted
non-TERM retirement to a matching tag. It does not label a new final-byte fill
as old-valid promotion. Response lane7 can assemble a vacant active slot, but
cannot execute it on that same edge. The next `pre.row` can join the assembled
bytes to the active identity; post row fields are intentionally absent.

TX request captures its byte into a response latch, later response-valid is
visible, and consumption requires old valid. The trace distinguishes each
edge. `rx_write` observes the existing atomic RX byte port; this first witness
publishes no RX byte, so RX count remains0 and off-RUN RX-valid remains0. No
partial-byte lifecycle or STOP-on-RX-commit coverage is claimed.

## Independent hand expectations and external setup

`programs/observer-witness.json` uses four existing 64-bit rows, 32 encoded bytes:

1. Untimed DATA/TX_TO_SHIFT: byte requests ticks1..8; active post9; separate TX
   request10, response valid post11, DATA fire12 loads A6.
2. ACT due30: GPIO P0 literal value1/OE1, `SHIFT_ONE` and drive. Old A6[7]=1
   becomes Driven1, while Shift becomes4D. Prefetching does not move exact due.
3. WAIT observes actual P2 high for stable-span2, with absolute RUN-entry
   timeout80, success target3. Expiry wins success.
4. TERM COMPLETE: reason01.

`SHIFT_ONE` is an explicit fixture choice requested during planning; an initial
unexecuted SHIFT_ZERO/4C draft was corrected before assembly or simulation.
It is not a DUT-derived expected-value repair or ISA change.

P0..P5 have ideal pullups. Peer initially holds P2 low via OE1/value0; release
means OE0 and actual pullup resolution, not a fabricated high sample. P6 is
externally driven X, P7 is floating Z; neither bit is selected by this program.
The direct raw-to-observed connection has zero frontend/pad delay and no filter.

All stimulus delays below are fixed from the **public START positive edge**:

| Scenario | Setup | Expected accepted actions / terminal |
| --- | --- | --- |
| `happy` | P2 release at35ticks+7ns; reassert low10ns later; permanent release45ticks+7ns | DATA12, ACT30, WAIT48, TERM49; done1/fault0/reason01, stored tick49 |
| `timeout` | Hold P2 low until1ps before tick80, then release | DATA12, ACT30; high is unambiguously old input at expiry80, WAIT cannot fire; fault1/reason11, stored tick79 |
| `stop` | Assert public STOP1ns before tick30, deassert1ns after | DATA12 only; ACT30 GPIO/shift/drive vetoed, ShiftA6/Driven0, reason03, stored tick29 |

The 10ns happy pulse is wholly between clock edges. It must appear in pin
records but cannot supply a sampled stable match. The timeout setup avoids an
active-region race; it is not an exact-simultaneous-edge or analog setup/hold
test, and is not a new G1 timeout value. The fixture ends at100 nominal RUN ticks
plus2ns regardless of DUT output, so stalls are not shortened or completion
used to drive environment behavior. Checker expectations must come from this
static fixture contract, not a DUT-generated schedule.

## Measured boundary

The first fresh native smoke assembled32B and compiled without errors. All
three native runs exited0 with the above terminal/action sequence. The compiler
warned that unchanged `g2_serial_slice` has no explicit time unit/precision; it
contains no delays, and was not edited to suppress the warning. Native exits
alone are not independent verification; parent/checker reports bind exact
source/image hashes and raw traces separately.

No new A/C/reset implementation, architectural decision, active ASIC/config/G1
edit, Notion change, physical job, archive reuse, full host framing, asynchronous
release, watchdog-expiry exercise, input conditioning, protocol compliance,
analog threshold/timing, formal coverage, full RX-prefix safety or physical
area/frequency result is established here. Initial/final response data remains
unknown when invalid; arrays are never cleared for display. These illustrative
constants and ideal wires are experimental assumptions, not changed approved
G1 values or a complete programmer capability specification.
