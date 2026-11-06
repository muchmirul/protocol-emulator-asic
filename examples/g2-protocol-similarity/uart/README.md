# UART reference connection study

Scope: UART115200 8N1, LSB first, **separate TX and RX**; one finite byte per
case. This studies protocol paths, not a candidate chip, common programmable
network or full G1 implementation. No archived CPU/toy resources were used.
No G1 constants changed. No resource selection, hardware approval or public release.

Read authority: root AGENTS.md; docs/g1-approval.md, workloads.md,
workflow-separation.md, interfaces.md, reset-recovery.md, resource-budgets.md;
parent CONTRACT.md; parent-fetched current Notion Theses and G2.01 snapshots.
The owner requested these isolated simulations; G2.01 remains in progress.

## 1. Connections first

TX top `uart_tx_tb`:

`tx_source_byte[7:0] -> producer.source_byte -> source_byte[k] selector ->
producer.drive_level / tx_drive_level -> tx_pin -> peer_observed_input ->
peer.pin -> peer_received[k] -> peer_checked`.

`request -> producer.request` begins emission. `tx_drive_oe` controls the binary
pin mux: OE ? drive_level : 1. `tx_bit_index`, `tx_busy`, `tx_complete` expose
progress. The source is preloaded 0xA6 and held stable throughout the run;
there is no memory/loader/fetch/control-delivery model. The peer observes only
its input pin, not producer state. Its preloaded expected constant is 0xA6.

RX top `uart_rx_tb`:

`peer_source_byte[7:0] -> peer_drive_level, peer_drive_oe -> rx_pin ->
rx_observed_input -> receiver.observed_input -> sample_strobe + sample_index ->
partial_byte[k] -> received_byte + byte_valid`.

`rx_observed_input` falling edge -> start detection -> half-bit low validation ->
eight data centers -> high-stop decision. A short false start increments
`false_start_count` without publishing; low stop sets sticky `framing_fault`
and discards the partial byte. `start_seen` is a sticky observation marker.
`byte_valid` is sticky complete-byte validity, not a ready/valid handshake.
The peer is a separate finite source in the testbench, never reading receiver
internals. The extra actual-wire checker is distinct from both producer delays
and receiver logic. All module ports are explicit in `uart_reference.sv`.

**Similarity implied by these two paths:** selected source bits must reach a
controlled output, and observed input must reach sampling/storage and decisions.
Both need bit-position progress and timed events. TX is chiefly timed output;
RX adds observed-edge-triggered timing and conditional publication. UART has no
external bit-clock wire and no ACK wire. These facts do not establish a minimal
or common architecture across UART/SPI/I2C.

## 2. Logic and fixture timing

`uart_reference_tx`: request rising -> low start for one bit -> eight selected
source bits -> high stop for one full bit -> complete. OE remains 1; it does
not implement G1 safe lifecycle output release.

`uart_reference_rx`: actual falling edge -> wait half a local bit -> reject if
high; otherwise sample eight actual input values one bit apart, then sample
stop. High stop commits partial to received and sets valid; low stop sets fault
without changing received/valid. After fault no later byte is accepted. No
hierarchical state injection, force/bind, future-aware input or hidden schedule
repair. Blocking assignment ordering and # waits are reference-fixture semantics,
not a synchronous next-state hardware/atomic-action proposal.

All source files use `1ns/1ps`. Local bit = **8680.556 ns**, explicit realization
of 1e9/115200 ns to 1ps: actual 115199.9941017603 baud (-0.00000512%). RX peer bit
= **8594.609 ns**, +1% nominal baud realized as 116352.00624019079 baud
(+1.0000054168%, within the selected 1.5% peer envelope). Rounding of each
requested bit is under 0.5ps. No 20MHz divider/fractional timer is claimed.

Both first sources start after **10053.556ns** idle = one local bit + independent
**1373ns** start phase offset. No shared bit-clock wire exists. RX samples at
0.5,1.5,...,8.5,9.5 local bits after actual start. Strobes are 1ps wide;
subsequent waits compensate this width, so centers do not drift. Digital
monitor timestamps are integer picoseconds to support default ChipSim capture.
Input/output propagation and jitter are zero. The binary released-pin model
returns 1 if OE=0; OEs remain 1 in these cases. No analog wire/CDC/pad model.

False-start case: low pulse **1736.111ns** (< half bit), then **18734.112ns** high
before genuine start at **30523.779ns**. Bad-stop case holds stop low for the
peer's full stop slot, then returns high. No bad byte is published.

Other fixture constants: TX byte 0xA6, RX byte 0x5B; one frame; TX bounded
simulation timeout120000ns, RX150000ns; manifest wall timeout10000ms; monitor
edge-grid tolerance2ps; RX stop-publication guard9.49..9.51 local bits; final
check10ns after full peer frame and simulation finishes100ns later. TX final
check10ps after complete. None is a new chip default or G1 number.

## 3. Separate checks and actual runs

Actual commands used default **instrumented debug**, no simulation-only fallback:

```sh
/home/dev/.local/bin/chipsim hdl run tx.project.json --out runs/tx-02
/home/dev/.local/bin/chipsim hdl run rx.project.json --out runs/rx-03
/home/dev/.local/bin/chipsim hdl run rx_false_start.project.json --out runs/rx_false_start-03
/home/dev/.local/bin/chipsim hdl run rx_bad_stop.project.json --out runs/rx_bad_stop-03
```

Invoke from this directory (actual invocation used absolute paths). Icarus
Verilog12.0 compile and vvp12.0 native runtime via ChipSim all succeeded;
`result.json` has overall `ok:true` in all final directories. The debugger reports
instrumentation `chipsim-1` with linked source, design connections and events.
Open combined source/waveform with
`/home/dev/.local/bin/chipsim --hdl-debug runs/tx-02/debug.json` (or other case).
Parent independently reviews linked recordings; worker does not claim human review.

Independent TX checker begins on actual falling pin, checks start/data/stop
centers, each observed pin transition against a2ps bit-grid bound, byte0xA6 and
full stop end. Top-level completion check prevents early completion. Independent
RX checker observes start(s), checks every actual sampling timestamp and raw
sample value against separate expected0x5B, checks actual peer pin edges against
its declared grid, counts10 centers (11 with false start), verifies false-start
non-publication before the real start, verifies invalid-stop discard and valid
publication timing, and checks full peer frame/idle before reporting PASS.
Requirements/checkers are separate from producer waveform scheduling.

| Case | Final run | Measured result |
|---|---|---|
| TX clean | tx-02 | A6 decoded; start10053.556ns; complete96859.116ns; frame86805.560ns |
| RX clean, peer+1% | rx-03 | 5B valid at92518.838ns; no fault;10 centers |
| RX false start, then clean | rx_false_start-03 | reject at14393.834ns; real5B valid112989.061ns;11 centers |
| RX invalid stop | rx_bad_stop-03 | fault92518.838ns; partial5B discarded; received00 and valid0 |

Native VCD unique signal IDs: TX28, RX34; positive-time timestamp blocks:
TX29, RX33/37/33 (including #0:30/34/38/34); instrumented event records252/311/340/308. Far below
100k events/512signals/20k VCD timestamps. `measurements.json` lists actual pin
edges and receive events in integer picoseconds, extracted from native VCD;
`summary.json` supplies exact paths, mappings, source hashes and tool outcomes.

### Preserved failures and iterations

All `runs/*-01` compiled and simulated with passing native assertions but failed
overall debug capture: `unsupported signal type or width`; design records name
unsupported realtime monitor state. Files/logs/native VCD/sources are retained.
The fix changed **monitor timestamp variables only** to binary integer picoseconds;
realtime delay parameters remain legal and exactly disclosed. All `*-02` runs
then passed overall capture. RX `*-03` added stronger independent actual-wire
edge-grid/sample-count checks and also passed. There was no debug downgrade.
An early CLI `hdl run --help` probe returned unsupported-option error; it was
not an HDL run, nor protocol evidence. No tool source/config was edited.

## 4. Omissions and limits

No tolerance/jitter/all-phase/pattern sweep, adjacent/16-byte case, break/missing
start/data, missing frames or complete-prefix-after-prior-byte coverage. No
reset/STOP/watchdog/recovery/reload/host/image state machine; invalid-stop discard
is the narrow tested behavior, not the full G1 fault lifecycle. TX and peer OEs
stay enabled even on completion: no safe-DONE/release claim.

All # delays, 1ps strobes, loop indexes, source-byte access and preloaded expected
bytes are finite simulation fixture machinery, **not synthesizable fixed-chip
timing/control/storage resources**. No architecture clock, memories, fetch stalls,
bandwidth, CDC/front end, analog/pad/board effects, electrical qualification,
resource counts, area/STA/physical proof, G1 pass or G2 acceptance established.
