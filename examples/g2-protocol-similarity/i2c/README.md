# I2C causal connection study

Private supporting study only. Not a selected peripheral, shared programmable network, candidate scheduler, full G1 implementation, or G2 acceptance. No archived CPU/toy code was imported. No baseline project constant changed. New constants below belong only to this fixture.

## Connections first

All names are under `i2c_study`. Both `scl_pin` and `sda_pin` are resolved `tri1` nets with ideal pull-up and two independent low/release drivers. Each of four `*_data` signals is tied to **0**, never driven high. Each `*_oe` is its separate `*_low` intent. Therefore any active driver pulls low; both released means high. There is no external pin stimulus that bypasses this resolution.

| Path | Visible signals / action |
|---|---|
| Controller TX byte to SDA | `send_byte(value)` -> `value[controller_bit]` -> inversion in `pulse` -> `c_sda_low` -> `c_sda_oe` with `c_sda_data=0` -> `sda_pin`; `controller_tx_byte` is a visible mirror of `value`, not the consumed source |
| Target TX byte to SDA | preloaded `target_tx_byte=3C`, `target_bit` -> `t_sda_low` -> `t_sda_oe`, `t_sda_data=0` -> same `sda_pin` |
| SDA raw observation to receive | `sda_pin` -> `c_sda_observed` -> `controller_rx_sample`, `controller_rx_byte`, `controller_ack_sample`; `t_sda_observed` -> `target_rx_byte`, `target_nack_sample` |
| Clock source to pin | controller task -> `c_scl_low`/`c_scl_oe`, `c_scl_data=0` -> `scl_pin`; target independently holds `t_scl_low`/`t_scl_oe`, `t_scl_data=0` |
| Actual clock to decisions | `scl_pin` -> `c_scl_observed` -> `high_wait`, `controller_waiting_high`, `release_time`, `observed_high_time`, `timeout_fault`; `t_scl_observed` -> peer edge waits / sampling / drive decisions |

Observation aliases are direct ideal wires, not synchronizers or filters. Receive/control results are derived from these pin observations, not peer hierarchical injection. Target tasks never read controller `phase` or TX state. Target stretch responds to the third actual SCL fall. The embedded passive timing checker uses actual pin events and literal contract bounds, but is not fully independent: controller `phase` classifies special periods, the controller clears its `have_rise` history across repeated START, and STRETCH selects an exact-period exemption. Parent independently decoded pins, drive ownership and timing without those flags.

## Logic and cases

At both modes: `START A4 ACK A6 ACK repeated-START A5 ACK 3C NACK STOP`. Address is 7-bit `52`; write data `A6`, read data `3C`. Two data bytes total. Target receives and checks all three address/write bytes. It drives ACK only after observing the eighth actual rising/falling edge, checks its ninth high, then observes ninth low before release. Controller samples each ACK; read receives `3C` MSB-first and leaves SDA released for final NACK. Target independently checks NACK. Checks require exactly two STARTs, one STOP, three complete ACK high+low pairs and bus-free completion.

`send_byte`, `receive_byte`, counters, finite storage, forks and `#` delays are simulation machinery. No free-running clock. These delays do not establish any feasible fixed-chip scheduler, memory ports, synchronizer or shared resource implementation. Open-drain logic is low/release, not a direction-only abstraction. Data updates occur 200ns after actual falling SCL and before subsequent rising SCL. SDA while SCL high is classified as START/repeated START/STOP, with exact counts and setup/hold checks.

## Chosen precise fixture constants

All times below are ns, source time unit 1ns / precision 1ps. Log `%t` fields explicitly print ns; VCD timestamps are ps. Initial settle 1ns; final finish delay 1ns. Selected fixture timing is explicit ideal-wire timing inside the approved profile, not new baseline divider values.

| Quantity | Standard | Fast |
|---|---:|---:|
| ordinary wire low | 5400 | 1600 |
| ordinary observed wire high | 4900 | 1000 |
| ordinary period | 10300 | 2600 |
| measured nominal rate kHz | 97.087379 | 384.615385 |
| START hold | 4200 | 750 |
| repeated START setup | 4900 | 750 |
| STOP setup | 4200 | 750 |
| initial/final bus-free | 4900 | 1500 |

Both low/high minima and 95..100% ceiling rate are checked jointly on ordinary unstretched clocks. Special START/restart/STOP phases are not ordinary period throughput. Peer/controller SDA changes after 200ns actual low, within selected Fast 800ns valid limit; setup bounds are 200ns Fast /300ns Standard. Controller samples in the middle of high, and begins the full high duration only after actual pin-high observation.

Stretch cases: after the third actual falling edge the target asserts SCL low at +100ns, then releases at +(LOW_NS+1000)ns. The controller has already released SCL at +LOW_NS. Thus it waits exactly 1000ns for actual high, which extends low, not high. Both modes assert one observed wait and total 1000ns. Stuck case: target holds SCL low starting at 100ns, indefinitely within this bounded fixture. Reference timeout is 1,100,000ns (nominal 1.1ms), **not** a hardware tick counter; on timeout controller releases both outputs and records fault. Expected-fault run passes only if this occurs. Global fixture fatal deadline 2,000,000ns (2ms), native per-process wallclock bound 30000ms.

Exact timeout-edge priority is **not exercised**: an exactly simultaneous line-high may win in this reference fork, unlike G1 timeout-wins priority. No claim of a compliant hardware watchdog is made.

## Native ChipSim evidence

Run from any directory with `/home/dev/.local/bin/chipsim hdl run ABSOLUTE_MANIFEST --out NEW_DIRECTORY`; default instrumentation retained. Example manifest `fast.project.json`. To review linked source/RTL/waveform: `/home/dev/.local/bin/chipsim --hdl-debug ABSOLUTE_RUN/debug.json`.

| Final manifest | Final native run | Outcome |
|---|---|---|
| standard.project.json | runs/standard-02 | PASS; 5400/4900ns low/high, 10300ns period |
| fast.project.json | runs/fast-04 | PASS; 1600/1000ns low/high, 2600ns period |
| standard-stretch.project.json | runs/standard-stretch-02 | PASS; one 1000ns observed wait, bytes unchanged |
| fast-stretch.project.json | runs/fast-stretch-02 | PASS; one 1000ns observed wait, bytes unchanged |
| fast-stuck.project.json | runs/fast-stuck-02 | PASS expected timeout; own OEs released at 1,101,501ns |

All five final native `result.json` report `ok:true`; debug status complete, finished, no limit failures. Each stores copied source, source SHA-256, compile/runtime commands, native diagnostics, events/design logs, linked `debug.json`, `trace.vcd` and `waveform.json`. `summary.json` records exact identities, final measurements, signal map, event/signal/timestamp counts and artifact paths. Backend: instrumented Icarus Verilog/vvp 12.0, chipsim-1. Parent independently reviewed final pin traces and drive ownership/START/STOP/ninth clocks and measured periods without the controller phase.

Retained failures: `runs/fast-01` asserts before same-delta line resolution; changed to actual-low wait. `runs/fast-02` records native vvp join_detach abort with automatic fork task; high_wait is now static/non-reentrant. No capture downgrade/tool patch. Prior successful superseded runs `fast-03`, `standard-01`, `standard-stretch-01`, `fast-stretch-01`, `fast-stuck-01` remain. Final reruns add normalized ns logging and explicit wait accounting. Native debug reports `Source outside the project snapshot: -`; source locations otherwise complete. Source statement stepping, observed-writer attribution, explicit delta-cycle labeling and live control are unsupported backend capabilities; do not infer them from combined view.

## Similarities and limits

The useful connection primitives are byte/bit selection to drive intent, output enable to resolved pin, raw pin observation to sampling/control, and bounded wait/event state. I2C adds two-way shared-wire ownership and actual-clock observation to these general paths; it cannot treat its driven command as its received input. Peer stretch demonstrates the distinction. This does not select a multiplexer fabric or prove unchanged hardware can implement any other protocol.

Not covered: separate W-only/R-only cases, lengths1..16 sweep, multi-byte read ACK, address/data NACK recovery, 1ms legal stretch, aggregate49/50ms limits, acquisition bus-busy release, exact timeout-boundary priority, reset/reload/physical STOP, injected spikes, all corners, held-out protocol. Analog rise/fall is zero and binary ideal: no physical I2C compliance, pull-up, sink/leakage, pad/voltage/hysteresis/threshold/filter/CDC claim. No synthesis/STA/area/resource/program-size/host interface measurement or new G1 numbers. No selected hardware approval, public release, or G2 acceptance.
