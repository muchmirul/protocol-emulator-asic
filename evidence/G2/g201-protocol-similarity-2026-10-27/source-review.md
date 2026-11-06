# Independent source/scope review — protocol similarity studies

Reviewed 2026-10-27. Read CONTRACT.md, root AGENTS.md, G1 approval, workloads,
interfaces, reset/recovery, resource budgets and workflow separation; used the
parent's authoritative pre-work Notion snapshots. Read all five final SV files,
UART/SPI READMEs and summaries, native result/debug status and source identities.
No source/docs/Notion changes and no new simulation. Parent separately decodes pins.

## Verdict

No blocking source defect or hidden privileged **peer stimulus** found for the
exact finite cases declared: UART one-byte separate TX/RX (clean, short false
start, low stop), SPI one byte full duplex in each mode, I2C combined one-write /
one-read transaction plus one short stretch and acquisition stuck-low cases.
This is not full G1 verification or a common fixed-hardware implementation.
The reports' narrow connection-needs conclusions are supported; a claim that one
shared network, selected architecture, achieved speed or G2 acceptance follows
would not be supported.

## Concrete findings / qualifications

1. **I2C checker independence is limited (medium evidence qualification).**
   `i2c/i2c_study.sv:166-172` reads controller-owned `phase` to exclude special
   periods and permits a STRETCH-specific exact long period. The controller
   directly clears checker `have_rise` at line 212. Thus the comment at 141-142
   describes a passive pin-timing checker more strongly than its implementation:
   some classification/reset comes from the producer, not decoded pins. Actual
   data reception and ACK/NACK checks remain causal. This is not a discovered
   bad waveform; independent external decoding must verify repeated START,
   STOP and all ordinary periods before using timing results.

2. **The I2C wait is not G1's deadline-tie policy (out-of-case limitation).**
   `i2c/i2c_study.sv:39-43` races observed-high against a delay, and only sets
   fault at expiry if the line is not high. A high at the exact deadline can
   therefore win (or depend on simulator ordering), unlike the G1 timeout-wins
   requirement (`docs/reset-recovery.md`, timers/priority). Current 1us stretch
   and indefinitely stuck acquisition cases do not exercise that tie. It is
   safe to report those two cases, not a verified 22,000-tick hardware timer or
   exact G1 edge priority. The fixture uses elapsed ns, not the comparison clock.

3. **I2C target scope is a scripted causal transaction, not general target RTL.**
   `i2c/i2c_study.sv:97-102,113-128` expects exactly A4/A6/A5 followed by target
   3C and final NACK; address is 0x52. State follows actual START/clock/data,
   but no alternate length, separate W/R, peer NACK branch, multiple read ACKs,
   recovery or arbitrary target behavior is demonstrated. Stretch begins after
   three observed falls and uses declared `LOW_NS+900` delay (131-137); this
   shares a fixture timing parameter, not future controller state. Its *added*
   observed delay is only 1000ns, not the 1ms/50ms legal bounds. Stuck case
   (202-205) is bus acquisition with controller already released, not a
   mid-transaction failure test. These must remain explicit scope limits.

4. **Ideal pins/observation are not timing/electrical qualification.**
   UART binary muxes (`uart_tx_tb.sv:8-9`, `uart_rx_tb.sv:10-11`) and SPI muxes
   (`spi_study.sv:11-18`) expose intent/pins/observations but cannot model pad
   contention, high impedance or CDC. I2C does model separate low/release
   drivers and resolved tri1 nets (`i2c_study.sv:9-19`), but instantaneous
   pull-up/edges and zero observation delay do not meet/prove G1 threshold
   rise/fall envelopes, filtering or pad limits (`docs/workloads.md:195,215`).
   SPI's 65ns peer valid delay and 75ns delayed capture (58-95) are accounted
   fixture timing, not a proof of the full G1 pad/round-trip/sync/capture path.
   UART exact-edge start recognition (reference:28-31) is ideal phase capture,
   not implementation evidence for oversampling/quantization/CDC.

5. **UART artifact-count prose is inconsistent (low, bookkeeping only).**
   `uart/README.md:123-124` says timestamp blocks TX33 and RX57/63/57. Final
   native VCD files contain 30/34/38/34 `#` blocks including initial #0 and
   terminal timestamps (29/33/37/33 positive-time blocks, matching summary's
   convention). All counts remain far below limits. This does not alter decoded
   protocol results, but the README numbers should not be copied into evidence.

## Supported connections and causal checks

- UART TX: source bits -> drive/OE -> pin -> independent peer samples -> received
  byte (`uart_reference.sv:8-15,74-90`). RX peer does not inspect receiver state;
  actual input -> edge/start validation -> samples/partial -> stop-conditioned
  complete byte (`19-59`, `uart_rx_tb.sv:19-34`). Invalid stop does not publish.
  RX checker uses peer_real_start as a classification flag (45-64), so it is
  not entirely pin-only, though its start timestamp itself comes from the pin
  (74-83). Parent external decode supplies stronger independent confirmation.
- SPI peer uses observed CS/SCLK/MOSI, own sample count and preloaded 3D only
  (`spi_study.sv:58-81`). Receive registers shift observed input, not known source
  bytes (73-75,91-93). CPHA0 first-bit preload/final return and CPHA1 last capture
  are present. Checker shifts actual pins and compares independent constants
  (149-160,194-205); wrong-data negative shows it can fail.
- I2C drive-low controls -> OEs -> wired-AND pins -> actual-high wait/data samples;
  target ACK/read output comes from observed events (36-85,89-138). No drive-high,
  force/bind, hierarchical state assignment or future-aware stimulus found.

## Native evidence checked

Source SHA-256 identities match current source in each selected final run:
UART `tx-02`, `rx-03`, `rx_false_start-03`, `rx_bad_stop-03`; SPI modes0..3 `-r2`;
I2C `standard-02`, `fast-04`, `standard-stretch-02`, `fast-stretch-02`,
`fast-stuck-02`. All compile/simulate stages succeed and overall ok=true;
debug status complete=true, reason=finished, limits=[]. Native instrumentation
is chipsim-1. SPI `negative-wrong-data-r1` shares final source identity, compiles,
then exits 1 as intended; debug is incomplete due simulator exit, not a positive
complete recording. No source-statement/delta-cycle debug or human review inferred.

I2C native logs report Standard ordinary periods 10300ns, Fast 2600ns, one
1000ns observed added wait in each stretch case, and 1100000ns elapsed wait in
stuck acquisition. These are log confirmations, not my independent pin decode.

## G1 comparison and remaining contribution

UART and SPI reports already clearly omit multi-byte/corner sweeps and full
host/reset/STOP/watchdog/recovery. UART OEs remain enabled (reference:5,15;
RX TB:9); this is expressly not G1 DONE release. I2C likewise has no host/image,
clocked safety lifecycle or measured resource implementation. All nonsynthesizable
# delays/tasks/event waits are expected disclosed fixture machinery, not defects.
No constants were changed by this review. No archived implementation was consulted.

The useful common requirement is a source-bit-to-output path plus observed-input-
to-capture/storage/decision paths with finite progress/timing control. Differences
matter: UART's bit timing is local and start-triggered; SPI has concurrent distinct
MOSI/MISO and generated SCLK/CS; I2C needs shared bidirectional low/release plus
resolved-line waits, ACK/NACK and repeated START. Similarities do not establish
shared ports, widths, concurrency, control delivery, memory latency, area or safety.

I2C README/summary were not yet present at initial review; final report review of
those remains pending worker finalization. Source/native-evidence findings above
are complete for the listed source snapshot.
