# SPI reference protocol study (private/local)

## Scope and actual result

All four one-byte full-duplex modes passed actual ChipSim instrumented HDL runs.
This is a finite **reference fixture**, not a proposed chip or selected SPI
peripheral. Delays, event processes, indexes, storage and scheduler are fixture
machinery, not free hardware. No archived CPU/toy resource was imported.
No G1 approval, G2 acceptance, resource count, analog/CDC or physical proof follows.
The finite peer models mode behavior with preloaded bytes, not a whole TI device.

Read `summary.json` for machine-readable signals/times/hashes and per-run paths.
Sources: `spi_study.sv`; manifests: `mode0.project.json` through
`mode3.project.json`; negative: `negative-wrong-data.project.json`.
Final source SHA-256: `10920e487bc72c1f761479d4fa3d0cad2b61f4502794e04688dcdb928c79ff32`.
Current Notion rules/task were fetched by parent before delegation; worker read
those saved snapshots. No Notion/root/other-subdirectory edits were made.

## Connections first

Every name below has top prefix `spi_study.` and is in the native waveform.
Pin aliases align conceptually with workload uio0=SCLK,uio1=MOSI,uio2=MISO,
uio3=CSn; this fixture selects no chip pin allocation.

| Connection | Source/drive path | Observation/control/receive path |
|---|---|---|
| CSn controller -> peer | `controller_csn_drive`, `controller_oe` -> `csn_pin` | `peer_csn_observed` starts causal first-bit preload / disables peer output; `controller_csn_observed` gates captures |
| SCLK controller -> both | `controller_sclk_drive`, `controller_oe` -> `sclk_pin` | `peer_sclk_observed` selects peer sample/change; `controller_sclk_observed` selects local receive capture |
| MOSI controller -> peer | `controller_tx_source` A6 -> indexed bit -> `controller_mosi_drive`, `controller_oe` -> `mosi_pin` | `peer_mosi_observed` -> `peer_sample_strobe` -> `peer_rx_partial` -> `peer_rx_complete` A6 / `peer_byte_done` |
| MISO peer -> controller | `peer_tx_source` 3D -> causal index -> `peer_miso_drive`, `peer_miso_oe` -> `miso_pin` | `controller_miso_observed` -> `controller_sample_strobe` -> `controller_rx_partial` -> `controller_rx_complete` 3D / `controller_byte_done` |

These are explicit ideal **binary single-driver mux wires**, not `tri`/electrical
nets. Inactive controller outputs use CSn=1,SCLK=CPOL,MOSI=0; inactive peer MISO
uses0. OEs remain separate and visible. No contention/high-impedance/analog claim.
Peer never reads controller data/scheduler hierarchy: it reads CSn/SCLK/MOSI
pins and its own preloaded 3D. No force/bind, future-aware injection or result repair.

## Logic after connections

MSB first; each endpoint has a distinct TX source and a partial and complete RX
byte. The peer increments its own receive count from observed sample edges;
that count chooses the *next* output bit only on a causal change event.
`peer_change_strobe` marks output valid after65ns even when the value repeats.
`controller_change_strobe` marks MOSI launch; `physical_sample_strobe` marks the
physical sample edge; controller capture strobe occurs75ns later.

| Mode | CPOL | CPHA | Leading edge | Trailing edge |
|---|---:|---:|---|---|
|0|0|0|rising sample|falling change / final return|
|1|0|1|rising change|falling sample|
|2|1|0|falling sample|rising change / final return|
|3|1|1|falling change|rising sample|

CPHA0 preloads MOSI before CS and peer MISO65ns after CS; eighth trailing edge
returns CPOL without ninth sample/change. CPHA1 launches bit7 on first leading
edge and samples bit0 on final trailing edge. Complete bytes publish only at8
samples, not from the known source values. The checker independently shifts
actual MOSI/MISO pins and compares A6/3D, plus endpoint completed bytes.

## Precise fixture constants and measured timing

All selections here are fixture constants, not new approved defaults. No approved
project constant changed. SystemVerilog timescale1ns/1ps, MODE0..3, one8-bit
byte each direction, controller A6, peer3D, initial RX/counters/strobes0,
controller OE0, peer OE0; clock drive initially CPOL, CS drive1, MOSI/MISO drive0.
At200ns controller OE asserts and CSn falls. First SCLK edge750ns;16edges at
500ns intervals end8250ns. CSn rises8800ns, controller OE clears8900ns,
fixture finishes9000ns. CS lead/lag are550ns within500..600. Clock half cycles
are500ns within450..550, i.e.1MHz nominal. Controller driver strobes last1ns.
No free-running clock is used. Manifest wall timeout30,000ms bounds each native
process; it is not a protocol watchdog.

- Mode0/2 physical sample times:750,1750,...,7750ns; capture825,...,7825ns.
- Mode1/3 physical samples:1250,2250,...,8250ns; capture1325,...,8325ns.
- CPHA0 peer bit7 valid265ns (CS+65), subsequent bits1315,...,7315ns.
- CPHA1 peer valid815,1815,...,7815ns (causal leading edge+65).
- Peer OE clears40ns after CSn rises. Inactive fallback masks an undriven pin;
  no peer-data use occurs with OE0.
- MOSI minimum measured setup/hold on changed bits:500ns/500ns (checker>=100).
  Repeated bits stay stable longer. Final hold remains valid through CS end.
- Minimum actual MISO transition age at delayed capture510ns; valid-event age
  is510ns (first CPHA0 capture560ns). Capture is425ns before the next change
  edge. For CPHA1 final sample/capture there is no next clock edge; capture is
  before CS deassertion with475ns remaining. Thus the75ns delayed read is not
  silently equated to the physical sample instant; checker confirms validity.

## Independent assertions and tests

`spi_pin_checker` is separate from both producer scheduling and receive logic.
It measures actual pins, not scheduled bit values, and checks:

-16clock edges, exactly8physical sample edges and8captures per endpoint;
- mode-specific first-bit validity; peer tVALID exactly65ns from observed CS/change
  with OE active; no9th capture; CPHA0 eighth trailing return and CPHA1 final sample;
-450..550ns half cycles and500..600ns CS lead/lag;
- MOSI setup/hold>=100ns, including final hold;
- delayed capture+75ns, within actual valid interval and before next change/CS;
- independently decoded MOSI=A6/MISO=3D and both completed receive bytes.

Final runs `runs/mode0-r2` through `runs/mode3-r2` each have overall `ok:true`,
native compile/simulate success and complete debug captures without limits.
Each includes `result.json`, `diagnostics.json`, `cli-result.json`, `trace.vcd`,
`waveform.json`, `events.jsonl`, `design.jsonl`, `debug.json`, `artifacts.json`
and copied source/manifest snapshots. Event counts797/796/797/796; each VCD70
 timestamps and77declarations, safely below declared capture limits.

`runs/negative-wrong-data-r1` is **EXPECTED FAILURE** (exit1/overall `ok:false`):
manifest overrides only independent checker expected byte to00 while peer still
sends3D. At physical sample3=2750ns the pin is1, and the checker fails. No DUT
repair or expected-value downgrade occurred. Native log and partial trace/debug
are retained. This negative shares the final source hash. Earlier successful
`runs/mode{0..3}-r1` remain; r2 strengthened peer-valid assertions and changed no
waveform scheduling. No compile, runtime or capture failure was discarded.
A preliminary CLI `hdl run --help` attempt was rejected (not a simulation run).

Actual invocation, repeated per mode with fresh output directory:

```sh
/home/dev/.local/bin/chipsim hdl run /home/dev/protocol-emulator-asic/examples/g2-protocol-similarity/spi/mode0.project.json --out /home/dev/protocol-emulator-asic/examples/g2-protocol-similarity/spi/runs/mode0-r2
/home/dev/.local/bin/chipsim --hdl-debug /home/dev/protocol-emulator-asic/examples/g2-protocol-similarity/spi/runs/mode0-r2/debug.json
```

Default debug backend is the actual pinned instrumented Icarus12.0/vvp.
Native debug supports source locations/process activations/signal updates and
elaborated RTL, not source-statement or delta-cycle stepping. Captures report
`Source outside the project snapshot: -`; final status is complete/finished,
limits empty. Parent will independently review source/RTL/waves and decoded pins.

## Similarities and omissions

Common connection needs: source-byte bit selection -> output drive/OE -> physical
pin observation -> timed bit capture -> partial/complete RX data and completion
control. Unlike one-wire half duplex, SPI here uses separate concurrent MOSI/MISO
paths and a controller-generated clock plus CS. Phase/polarity change edge
selection, not those connections. Clock/data deadlines still constrain any later
shared hardware mapping; testbench delay arithmetic is not an implementation.

Only one nominal one-byte transaction per mode is covered. Omitted:16-byte
transfers,10..11us byte service gaps,2..3us intertransaction gaps, abort/recovery,
watchdog/safety, source error/jitter sweeps,450/550ns corners, all data patterns,
TI firmware qualification, real pad/board/translator delays, loading, thresholds,
CDC/metastability, synchronization and physical timing/resource costs. No new
G1 numbers, hardware selection, full G1 pass or fixed programmable network proof.
No public release/push.
