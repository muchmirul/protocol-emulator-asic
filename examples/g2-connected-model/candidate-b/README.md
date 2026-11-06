# Experimental B64 loaded connected model

This directory is a bounded G2 experiment, not a selected architecture, ISA,
resource allocation, complete G1 host/reset implementation or compliance pass.
The user goal authorizes these experiments; hardware selection and reset-release
approval remain separate. Active `src/`, config and Notion are unchanged.

## Authoritative experimental artifacts

- `g2_b64.sv`: fixed connected model. No protocol ID or protocol-specific state
  machine. ACT/DATA/WAIT/BRANCH/SET/TERM are decoded from loaded 64-bit rows.
- `../g2_serial_slice.sv`: shared Shift/Driven old-state datapath, instantiated
  with controls produced by the decoded accepted row. No new-Shift bypass.
- `assemble.py`, `programs/`, `images/`: actual control words, byte images,
  listings and byte counts. Limits are 64 bits/row and128/256-byte capacity.
- `tb_smoke.sv`: **self-check/debug fixture**, not independent protocol evidence.
  It loads bytes through public ports and supplies only causal peer MISO during
  RUN. It never writes DUT arrays/state. Actual pin waveforms must be checked
  independently; parent checker evidence is separate.

The exact proposed bit map is
`/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/candidate-b-control-format.md`.
This implementation adopts that bit map for experiments, not for host architecture
ID assignment. The following composed-model details supersede ambiguity in the
proposal and are the executable contract for this source revision.

## Ports and loading

`clear_execution` is a synchronous fixture lifecycle clear, NOT asynchronous
reset, selection isolation or reset release. Image/TX/RX array contents are never
reset; validity/counts guard all uses. Pulse `begin_load`, then write contiguous
image bytes using `image_we` and address0 upward, then pulse `seal` on a separate
edge. At most one loader command per edge. Consecutive write edges are allowed.
`seal` requires nonzero aligned length. TX writes similarly use sequential indices
starting0; then `arm` sets finite TX count and RX capacity. All commands require
not RUN; `start` separately consumes arm and initializes execution. Invalid
commands cause same-edge `reject_now` and veto every ordinary effect. No framed
host CRC/parser/service bounds/START-response transport is modeled here.

Supply initial V/OE/policy masks at `start`. This fixture start edge is the RUN
entry epoch, not the full G1 final-nibble handshake. The first instruction starts
fetching only AFTER RUN entry, unlike the optional READY prefetch in the proposal.
First executable action occurs at RUN tick10 with the current byte pipeline.
Every program must tolerate/explicitly account for that cold start.

Observe RX only off RUN through `rx_read_address/data/valid`; no uninitialized
byte is exposed. The fixture is a single finite preload/run/drain operation;
there is no host payload service during RUN.

## Explicit memory/fetch and update semantics

Image is one byte-wide registered-read port. Request edge captures addressed
array byte into response data/lane; the following edge's assembler consumes the
OLD response. Eight bytes fill a finite64-bit lookahead slot. The final response
can assemble into a VACANT active slot at that edge, but its action cannot fire
until the following edge. When retiring into a completed old-valid matching
lookahead, promotion is atomic and execution starts no earlier than next edge.
A final response arriving on retirement may only complete lookahead. It requires
another edge with OLD lookahead-valid to promote, and an additional edge before
execution. There is no same-edge retirement/final-fill active bypass. The original
source with that erroneous bypass is retained in runs/g2_b64-before-latefill-review.sv;
parent review required this correction and all affected checks must be rerun.
This two-slot fetch is not a drop-in use of `g2_record_fetch.sv`.

A cold selected successor begins byte requests one edge after selection and
first acts10 edges after selection. Active records predict one successor:
known next/jump/loop/call/return/SET/WAIT target or BRANCH false target. There is
one lookahead slot only. Misprediction cancels stale response validity; no
unbounded queue, dual-target store or loop cache. Already-fetched known backward
loop targets are permitted through this same one slot. Fetch occupancy and
request/response/slot-valid are exported for review.

TX reads have a separate byte port and one response latch. A request on active
DATA captures the finite TX entry, response-valid arrives next edge, and old
valid can be consumed the edge after that. Untimed DATA explicitly stalls;
timed DATA faults if data is unavailable at due. RX has a separate one-edge
atomic byte-write/count port, not a hidden delayed consumer of overwritten Shift.
These port/latency choices are **experimental**, not memory/physical results.

All accepted controls read old state. `fire` is gated by combinational
`reject_now`, STOP and synchronous clear. Invalid address/encoding/source/policy
suppresses GPIO, serial, RX/loop/control updates on that SAME edge. Registered
fault flags alone would be too late. Old Shift endpoint drives held Driven;
new Driven Q reaches the selected pin through a declared persistent composer.
For OD route, Driven1 releases rather than drives high. Composed output policy is
checked before any update. GPIO literal value/OE update atomically.

RUN tick/phase counters are21-bit. Short due fields are16-bit; zero means
explicit immediate/untimed. Nonzero due means exact phase-age equality, not
at-or-after scheduling. Late or source-unready timed records fault; no inserted
wait repairs them. WAIT uses actual `observed_pins`, non-destructive predicate,
21-bit deadline and16-bit stable-span plus valid bit. Bounded WAIT expiry wins
success. The independent2,000,000-tick watchdog keeps ticking during all waits.

## Scope and first result

Actual assembled examples: SPI modes0/2 each11 rows/88 bytes, modes1/3 each9 rows/72 bytes; UART TX one byte8 rows/64 bytes; SPI0/2 finite1–16-byte transfer17 rows/136 bytes and SPI1/3 finite transfer16 rows/128 bytes. These counts are actual assembled bytes, not estimates. UART RX and all I2C mappings remain absent. Synthetic33-row overflow evidence is an assembler boundary test, not a failed baseline mapping.

Parent review found two defects in the initial executable model: same-edge final-fill/retirement bypass and unchecked encoded LOOP target when the final iteration chose fallthrough. Both initial sources/results are preserved. `runs/parent-review-regressions.json` records raw loaded-image counterexamples: corrected latefill misses exact due and faults before its pin write; corrupted unused loop target faults ADDRESS_BOUNDS even with valid fallthrough. These are self-authored directed regressions, not independent full-G1 safety evidence.

First self-smoke image `spi-mode0-byte`:11 rows/88 bytes. TX A6 is loaded through
TX port; repeated capture/change rows loop through L0 and assemble causal peer3D.
Initial native run completed at219 RUN ticks, consumed TX1, RX count1/data3D,
DONE reason01. `runs/smoke-mode0-01.log/.vcd` retain the observation. This is a
self-authored smoke result, not independent timing/contract evidence.

SCLK half-cycle10 ticks and CS lead/lag11 ticks are explicit experimental image
constants at nominal20MHz. They do NOT change G1 limits. This fixture uses ideal
resolved binary pins and65ns peer MISO valid delay, zero output pad/front-end
latency; observed_pins enters already conditioned. No synchronization/filter,
spike rejection, clock tolerance sweep, pad/board/physical fit, full host,
asynchronous safety/reset-release, complete prefix-fault matrix or all baseline
workloads is qualified. One-byte smoke does not establish16-byte throughput.

## Reproduce native smoke

From repository root (use the project's environment):

```sh
.venv/bin/python examples/g2-connected-model/candidate-b/assemble.py --help
scripts/run-tool.sh iverilog -g2012 -s tb_smoke -o /tmp/b64-smoke.vvp \
 examples/g2-connected-model/g2_serial_slice.sv \
 examples/g2-connected-model/candidate-b/g2_b64.sv \
 examples/g2-connected-model/candidate-b/tb_smoke.sv
scripts/run-tool.sh vvp /tmp/b64-smoke.vvp \
 +IMAGE=examples/g2-connected-model/candidate-b/images/spi-mode0-byte.hex \
 +VCD=/tmp/b64-smoke.vcd
```

No exact area saving or memory feasibility is inferred from operation count.
The active+lookahead registers alone are128 bits; all phase, loop, assembler,
validity, port, policy and safety state must be itemized. Exceeding the provisional
execution-state allowance must be reported, not hidden or silently approved.
