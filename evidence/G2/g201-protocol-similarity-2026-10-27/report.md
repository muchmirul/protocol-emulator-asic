# Protocol similarity from actual ChipSim studies

Date: 2026-10-27. Owner-requested search: similarities/differences → required
connections → logic → timing. **Reference-study evidence, not a selected shared
architecture, full G1 compliance or G2 acceptance.** G2.01 remains In progress.

## 1. Result

Three isolated SystemVerilog reference studies were compiled and simulated by
`chipsim hdl run` with instrumented Icarus. All **13 selected bounded cases** have
`ok:true`, complete native debug captures and no capture-limit warnings. An
additional SPI wrong-data checker case fails as intended. Earlier failed runs
are retained, not counted as successes.

The parent independently decoded the **actual recorded pin levels**, compared
received state and checked timing/ownership. This did not reuse the producer's
byte indexing or the I2C controller's phase flag. Independent source review and
combined ChipSim source/elaborated-RTL/waveform inspection supplement those
checks. They are AI/bounded digital checks, not formal or owner approval.

**Main finding:** the protocols share data selection, pin drive, pin observation,
receive-state update, condition evaluation and timed sequencing needs. But they
connect these roles differently. SPI requires simultaneous TX/RX; UART RX needs
start-relative sampling; I2C requires shared low/release ownership and actual-line
feedback. Similar roles alone do not prove one physical block can serve all three.

## 2. What ran

Paths below are relative to `examples/g2-protocol-similarity/`.

| Study | Selected native runs | Independently observed result |
|---|---|---|
| UART TX | `uart/runs/tx-02` | Actual TX pin decoded A6, LSB-first, start + 8 data + stop |
| UART RX | `uart/runs/rx-03` | Separate RX pin decoded 5B from a +1% baud peer; published only at valid stop |
| UART short false start | `uart/runs/rx_false_start-03` | 1736.111ns low rejected at half-bit check; later real frame published 5B |
| UART invalid stop | `uart/runs/rx_bad_stop-03` | Partial 5B assembled, framing fault asserted, published byte remained 00/invalid |
| SPI modes 0–3 | `spi/runs/mode0-r2` through `mode3-r2` | MOSI A6 and MISO 3D concurrently; 16 SCLK edges, exactly 8 captures each direction |
| I2C Fast/Standard | `i2c/runs/fast-04`, `standard-02` | START, A4(address52/W), ACK, A6, ACK, repeated START, A5(address52/R), ACK, 3C, final NACK, STOP |
| I2C stretch, both rates | `i2c/runs/fast-stretch-02`, `standard-stretch-02` | Same bytes; own SCL release precedes actual high by 1000ns; progress waits |
| I2C stuck-low | `i2c/runs/fast-stuck-02` | Fault after 1.1ms reference wait; controller releases both outputs, actual SCL stays low because peer holds it |

SPI `spi/runs/negative-wrong-data-r1` deliberately expects 00 instead of actual
MISO 3D. It fails at physical sample 3, 2750ns. This tests checker sensitivity;
it is not a passing protocol case or a newly discovered protocol failure.

## 3. Similarities: required source → destination connections

These are **functional connection requirements**, not an approved block inventory,
port count, arbitrary routing fabric, ISA or three dedicated peripherals.

| Connection/role | UART | SPI controller | I2C controller |
|---|---|---|---|
| Payload source → bit selection → pin driver | TX data, LSB-first, with start/stop levels | TX data → MOSI, MSB-first | Address/data → SDA **low or release**, MSB-first |
| Pin → observation → receive-state update | RX → bit-center sample → partial byte | MISO → selected-bit capture → partial byte, while MOSI runs | SDA → data or ACK sample → partial byte/status |
| Pin observation → condition → sequence progress | Falling start, half-bit validation, stop-level decision | Baseline controller does not wait for target clock/ready; received data still needs a valid capture window | Actual SCL high after release; SDA ACK/NACK and idle-line conditions |
| Timing/phase state → output/capture control | TX bit boundaries; RX centers relative to observed start | SCLK level/edge, CS, MOSI change, MISO capture association | SCL low/release, actual-high interval, SDA changes, START/STOP/free waits |
| Partial state → complete result/validity | Eight bits are not valid until stop is high | Byte complete after eighth permitted capture | Byte data and ninth ACK/NACK phase are distinct; final framing follows |
| Enable/safety → output policy | Push-pull TX in reference; RX input only | Distinct SCLK/CS/MOSI outputs and MISO input | Open-drain SDA/SCL: never drive high; own release is not proof of actual high |

Safety/release is a **required future shared connection**, but these fixtures do
not implement the G1 reset/STOP/watchdog/image lifecycle. UART OEs stay enabled
through completion; do not promote reference completion to G1 DONE behavior.

### Actual visible study paths

Signal names below occur in the saved source and native recording.

| Study | Concrete source → connection → destination |
|---|---|
| UART TX | `tx_source_byte` → transmitter bit selection / `tx_drive_level` + `tx_drive_oe` → `tx_pin` → `peer_observed_input` → `peer_received` |
| UART RX | Peer `peer_drive_level` + `peer_drive_oe` → `rx_pin` → `rx_observed_input` → `receiver.partial_byte` → `received_byte`/`byte_valid`; the same observed input determines false-start/framing decisions |
| SPI TX | `controller_tx_source` → `controller_mosi_drive` + `controller_oe` → `mosi_pin` → `peer_mosi_observed` → `peer_rx_partial`/`peer_rx_complete` |
| SPI RX | `peer_tx_source` → causal `peer_miso_drive` + `peer_miso_oe` → `miso_pin` → `controller_miso_observed` → `controller_rx_partial`/`controller_rx_complete` |
| SPI coordination | Controller SCLK/CS drives → actual `sclk_pin`/`csn_pin` → peer edge/selection observation; selected SCLK phase → controller capture strobe 75ns later |
| I2C drive/resolve | `c_sda_low`/`c_scl_low` and peer `t_sda_low`/`t_scl_low` → independent 0-or-Z drivers → resolved `sda_pin`/`scl_pin` |
| I2C feedback/data | Resolved lines → `c_scl_observed`/`c_sda_observed` → wait/capture/control and `controller_rx_byte`; peer observes only its actual line aliases |

Peers use observed pins and preloaded finite bytes. No hierarchical byte
injection, force/bind, future-aware response or altered waveform is used.

## 4. Differences that must survive any hardware sharing

| Property | UART | SPI | I2C |
|---|---|---|---|
| External bit-clock wire | None | SCLK output | SCL shared low/release line |
| TX/RX relationship | Separate approved TX and RX workloads | **Concurrent** MOSI transmit and MISO receive | Same SDA changes ownership: controller data, target ACK, target data, controller final NACK |
| Output electrical choice | 0/1 push-pull TX | 0/1 outputs; peer controls separate MISO | 0/Z only, plus pull-up and line observation |
| Capture reference | Observed start + local bit timing | Selected CPOL/CPHA edge's valid bit window | Actual SCL high, not intended release time |
| Extra protocol phase | Start validation and stop framing | CPHA0 preload and final return edge; CPHA1 final trailing capture | Ninth clock, repeated START, STOP, stretch and bus-free |
| Can nominal timing alone advance? | TX yes in this case; RX needs start/framing decisions | Baseline timing controls SCLK; capture still has data-window constraints | No: wait must test actual shared SCL; timeout is separate |

Example: in Fast stretch, `c_scl_low` falls to 0 at **9051ns** (controller
releases), but target low keeps `scl_pin=0` until **10051ns**. The wait remains
active. SDA capture/high-time control cannot treat 9051ns as an actual rising
edge. The corresponding Standard case also waits 1000ns.

SPI gives a different lesson: a controller capture **75ns after** the physical
sample edge still reconstructs the correct bit. It is before the next change
edge by 425ns, with the peer's bit already valid. A shared implementation needs
the complete source-time validity window, not an assumed mandatory same-edge
internal update. The 75ns delay is a fixture choice, not a 20MHz implementation.

## 5. Logic obligations revealed by those connections

These are observations/requirements, **not the final connected hardware
truth/next-state table**. Fixture tasks use source-order blocking assignments;
they do not establish the future chip's atomic old-state semantics.

| Connected input/state + event | Required resulting behavior seen in study |
|---|---|
| Selected TX bit + output phase | Update drive level or low/release intent; retain it between permitted changes |
| Observed RX bit + permitted capture event + partial state | Update the selected receive bit; do not publish an unfinished byte |
| UART start-check event + RX high | Reject short start; no byte-valid update |
| UART stop-check event + partial byte + RX high/low | High permits publication; low raises framing fault and discards partial byte |
| SPI mode + edge count/phase | Choose leading vs trailing sample role; never take a ninth bit; return SCLK to CPOL |
| I2C SCL release + observed SCL still low | Keep waiting; do not start actual-high interval or advance a data capture |
| I2C data/ACK ownership phase | Select controller vs peer low/release responsibility; ACK is observed input, not invented success |
| I2C bounded wait expires with line still low | Fault and release own outputs; do not claim the bus was repaired |

The next hardware proposal must name actual storage, D inputs, selectors,
connected sources, write-enables, hold cases, conflicts and safety priority.
All guards/RHS must read old state and accepted writes commit atomically.
No implicit bypass, free event scheduler or source-code priority is approved.

## 6. Timing on the observed connections

All numbers here are **declared fixture choices or measured digital times**,
not changed G1 constants, proven control/fetch latency or physical pin timing.

| Path | Measured realization | What it tells the search |
|---|---|---|
| UART TX source → output | Bit 8680.556ns; 10-bit frame 86805.560ns; A6 actual start 10053.556ns, complete 96859.116ns | Needs bit selection + timed retention + framing; local baud realization 115199.9941 |
| UART RX pin → sample → complete | Peer bit 8594.609ns (+1.0000054% baud), local bit 8680.556ns; samples at start + (0.5,1.5,…,9.5) bits | Needs phase from observed start; selected one-phase/+1% case, not tolerance/jitter sweep |
| SPI schedule → SCLK/CS | 500ns halves; 550ns CS lead and lag; modes0/2 first/last sample750/7750ns; modes1/3 1250/8250ns | Phase and framing must preserve all16edges and exactly8samples |
| SPI MOSI → peer capture | Minimum measured setup/hold500ns (requirements at least100ns) | TX connection stays stable across receiver's capture window |
| SPI causal edge → peer MISO → controller capture | Peer output-valid65ns after CS/change edge; capture75ns after sample edge; minimum bit-valid-to-capture510ns; next change-edge margin425ns | A distinct input-to-capture path is required even while outputs change |
| I2C actual low/high → next bit | Fast1600/1000ns → 384.615kHz; Standard5400/4900ns → 97.087kHz, excluding stretch/framing | Both are within the approved digital frequency bands; not exactly400/100kHz |
| I2C actual fall → SDA change → actual rise | SDA transitions200ns after fall; minimum measured setup1400ns Fast/5200ns Standard | Drive ownership and actual-line timing must be coordinated |
| I2C own release → actual high | 0ns baseline;1000ns in selected stretch | Observation must control progress; release and observation are different connections |
| I2C unavailable line → fault/release | 1100000ns fixture wait, then own outputs released | Bounded failure does not force the externally held line high |

Independent checks also cover START/repeated-START/STOP waits, terminal bus-free
(1501ns Fast/4901ns Standard through fixture finish), all36data/ACK clocks,
three target ACKs and final controller NACK with their trailing low phases.
Ordinary rise-to-rise periods are checked within each18-clock data train;
the one stretch adds1000ns to one period. START/repeated-START/STOP setup
rises are decoded separately, not counted as data bits or repaired away.

**Still missing from an implementable path:** source storage/read ports,
program load/fetch/decode, control delivery, clocked timer/counter granularity,
input synchronization/filter latency/uncertainty, capture/commit buffering,
output-control latency, clock tolerance, reset/STOP/watchdog and host behavior.
These cannot be taken as zero because the reference uses `#`/`wait`.

## 7. Evidence, failed attempts and limits

- Source/manifests/READMEs/summary files: `examples/g2-protocol-similarity/`.
- Every selected run retains `result.json`, `diagnostics.json`, `debug.json`,
  native `events.jsonl`/`design.jsonl`, source snapshots and `sources/trace.vcd`.
  Some earlier runs also have standalone `waveform.json`; selected instrumented
  runs are checked from native `debug.json`. Same-time events remain separate
  in the debugger; parent decoding uses their final value per timestamp.
- Parent reproducible checker: this evidence directory's `check-native-traces.py`;
  execute using repository `.venv/bin/python`, passing the study root and output
  JSON path. `independent-trace-results.json` stores measured decoded results.
- `final-native-metadata.json` confirms all13selected source hashes match both
  their run snapshots and current study source, and records complete status.
- Portable combined views: `uart-rx.session.json`, `spi-mode0.session.json`,
  `i2c-stretch.session.json` in the study root. Open with
  `chipsim --hdl-debug PATH`. Saved native text/PNG views are review aids.
  Source pane is **BROWSE**, not a claim that its highlighted line just executed;
  hardware is elaborated RTL, not gates/layout. Wave display is event-order,
  not a linear physical-time plot; timing comes from exact native timestamps.
- UART first four `*-01` captures failed on unsupported realtime monitor state,
  although simulation stages completed. Binary picosecond monitor state fixed
  capture; `*-02`/`*-03` retained. No debug downgrade or tool modification.
- I2C `fast-01` failed an un-settled delta-cycle low check; `fast-02` hit native
  simulator `join_detach` assertion. Actual-line wait and nonreentrant static
  wait task corrected the fixture; all old failures remain. Later first-pass
  runs remain beside final runs with stronger wait checks/display units.
- I2C's embedded passive checker has controller-phase dependencies and is not
  fully independent. The separate parent decoder checks pins/ownership/timing
  without those phase flags. Source review records this qualification.
- I2C exact timeout/high-at-expiry priority is **not tested**; the fixture can
  accept high at expiry instead of implementing G1 timeout-wins. Only clear
  1000ns stretch and permanently-low timeout cases are claimed.
- Ideal binary wires have zero modeled propagation/rise/fall (SPI peer-valid
  delay is separately explicit). No pad/RC/threshold/rise/fall/analog/CDC/PVT
  qualification; electrical G1 compliance is **not** established.
- No pattern/tolerance/jitter sweep,16-byte workload, complete protocol-fault
  matrix (including I2C peer-NACK branches, multi-read ACKs, mid-transaction
  stuck/recovery and legal maximum stretch bounds), loader/compiler/shared
  programmable hardware, resource/whole-system
  cost, formal proof, synthesis, CMOS5L/LibreLane result or held-out protocol.
- No active ASIC RTL/configuration, approved G1 constants or acceptance changed.
  Private/local work only. Reset-bit proposal and hardware selection remain
  unapproved; three-candidate comparison scope is unchanged/unresolved.

## 8. Conclusion and next decision

The useful common starting point is a set of **connections**, not three protocol
engines: data→drive, pin→capture, pin→condition, timing/state→drive/capture,
and safety→output-disable. Required differences are output electrical policy,
bit order/framing, simultaneous versus shared-wire data flow, and actual-input
feedback. I2C rules out an output-only fixed schedule; SPI rules out a single
serial TX-then-RX data path for its full-duplex transfer; UART RX rules out a
capture phase unrelated to the incoming start.

Next propose a bounded fixed connection network using these requirements, then
review its actual state/next-state tables and map all workloads with loaded
controls. Derive per-connection timing and total resources, revising the network
if those paths fail. These studies alone do not select or prove that network.
