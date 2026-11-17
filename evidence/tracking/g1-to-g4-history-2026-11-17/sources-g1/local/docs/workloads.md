# G1.02 — Bounded protocol workloads and timing contracts

> **Owner approval — 2026-10-16:** G1 is approved as a **provisional baseline for G2**.
> See [g1-approval.md](g1-approval.md) for the questionnaire decisions and conditions.
> Resource targets are temporary; detailed timing/electrical/interface proposals
> remain assumptions to test. Material changes need owner review. Pending-approval
> wording in the earlier review text below is historical, not the current status.
> This approval is not hardware verification or public-release permission.

Revision 0.2 review draft, 2026-10-16. **Self-reviewed; ready for owner review, not approved.** These are proposed requirements and arithmetic, not measured hardware capability. No RTL, configuration, tests, git state or Notion state was changed by this work. The latest parent coordination file was read; all constants below use its final decisions, not earlier discussions.

## 1. Main result, reasoning and challenge contribution

**Main result:** three protocol families now have finite operating cases, exact source constraints, environmental limits, fault boundaries and worst-path budgets. UART TX and RX are separate cases. SPI uses a real four-mode peer. I2C has bounded per-event **and aggregate** stretching. There is no architecture-blocking unspecified pulse/response deadline.

**Reason:** a baud rate alone does not determine sampling margin, external response time, bus ownership, finite storage or completion time. Average cycles per bit cannot establish that the shortest critical path works.

**Challenge impact:** these are common workloads for comparing programmable candidate machines. The hardware must expose general pin operations, bounded waits, memory access and input capture sufficient to implement these cases and later programs on unchanged silicon. These examples do not justify hard-wiring three peripheral blocks or claiming arbitrary future protocols. A later protocol still needs a new timing/electrical/storage proof within the same finite hardware resources.

**Approval requested:** adopt this scoped review contract and its project-selected constants, subject to the pad/fixture qualification conditions below. This is not approval of an architecture or proof of protocol hardware. Requirements remain REQ-009/010/011/012/014/015/016/020/023 and their later evidence obligations.

## 2. Authority and source provenance

The relevant Notion G1.02 task was read before research: acceptance is pulse/setup/hold/response limits, UART tolerance, real SPI device timing and I2C stretching/pull-ups, with architecture-needed timing TBDs closed. D02 rev0.1 supplies the contract template and latency inequality; D07/D09 supply change and source rules. Owner-approved G1.01 supplies scope. New constants below are **project choices**, not organizer mandates.

Primary PDFs were fetched **2026-10-16 UTC** with `curl -L --fail`, extracted using `pdftotext -layout`, and retained under `/tmp/g1-sources/`. PDF text/page numbers below refer to the source's printed pages. The machine-readable source manifest includes URLs, revisions, hashes and byte sizes. It is not a claim that the latest vendor revision was searched exhaustively.

| Ref | Primary source / exact sections | SHA-256 |
|---|---|---|
| U | [Atmel ATmega328P datasheet](https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-7810-Automotive-Microcontrollers-ATmega328P_Datasheet.pdf), **7810D–AVR–01/15**; §19.4 pp147–148 frame format; §§19.8.1–19.8.3 pp155–158 start/data/stop sampling and Table19-2 mismatch | `fb84858d0b12c695a12b13f0c74b962d81210247d440c7a24c0ed23dfabfdfaf` |
| S | [TI MSP430FR2433 datasheet](https://www.ti.com/lit/ds/symlink/msp430fr2433.pdf), **SLASE59F, December 2019**; §5.3 p16 operating conditions; §5.11.7, Table5-18 p32 and Figures5-14/15 p33 SPI slave timing | `70c1ef07c0fc79ff4625533a9aba76a610f5a757a2857e3d7afa50ab1a6cf1e7` |
| M | [TI MSP430FR4xx/FR2xx family user guide](https://www.ti.com/lit/ug/slau445i/slau445i.pdf), **SLAU445I, March 2019**; §§23.2–23.3.6.1 pp604–610, Figure23-4; §23.4.1/Table23-3 p613 | `51a7bf416ee131898fa0c9da2efa72058caff887112a5da526783e7cd4ebddcf` |
| I | [NXP UM10204](https://www.nxp.com/docs/en/user-guide/UM10204.pdf), **Rev7.0, 1 October 2021**; §§3.1.1–3.1.6,3.1.9–3.1.12,3.1.16; §6.1 Tables10–11 and Figure38 pp43–45; §7.1 equations1–2 p50 | `dc91f00f65584e06ef36e26c93bf9d91a95fb3c8a1830a9223e53caf678b36af` |

ST STM32F030C8 datasheet/reference-manual URLs failed (HTTP/2 error, then HTTP/1.1 30s timeout). Analog Devices UART note fetches also failed. Those documents are **not** claimed read or cited as evidence. `/tmp/g1-sources/retrieval-failures.json` records failures. TI and Microchip/Atmel primary documents replace them. ATmega SPI output-delay values were not used as guaranteed maxima because its selected table lists those delays as typical.

## 3. Shared finite resources, clocks and safety

- One active protocol instance. No simultaneous UART TX/RX requirement; SPI is full duplex within its one instance.
- TX16 and RX16 are separate buffer capacities. Data and program are preloaded before RUN. No host byte service is required during RUN. No circular or indefinite streaming claim.
- Protocol pin aliases, not fixed-function hardware: UART TX=`uio0`, RX=`uio1`; SPI SCLK=`uio0`, MOSI=`uio1`, MISO=`uio2`, CSn=`uio3`; I2C SCL=`uio0`, SDA=`uio1`. All eight uio remain usable by later programs within declared masks/electrical limits.
- In reset/load/stop/fault, all uio output enables are zero. External pull-ups establish idle UART TX and inactive SPI CSn. I2C has external pull-ups and **only low/release**, never drive-high. A forced STOP command/abort is not a promise to emit a protocol STOP waveform.
- **Provisional comparison clock:** 20 MHz, external source within ±100 ppm (±0.01%): `fmin=19,998,000`, `fmax=20,002,000 Hz`. This is a proposed requirement on the source, not a measured oscillator/pad/STA result or changed RTL constant. `Tclk,max=50.0050005 ns`.
- Minimum wire durations must use the fast-clock bound plus output/path uncertainty. Maximum reaction times use the slow-clock bound. The wire constraints themselves are independent of this architecture clock.
- Exact global RUN watchdog: **2,000,000 ticks**, nominal100ms, physical99.990001–100.010001ms at the selected clock bounds. Minimum21 counter bits. Completion must precede expiry; timeout wins a same-cycle conflict. No arbitrary indefinite execution.
- I2C release-to-observed-high wait timer: **22,000 ticks**, nominal1.1ms, physical1.099890–1.100110ms. Environment permits at most1ms added stretch; the extra nearly100µs is intentional margin for rise and observation, not extra legal target stretch. Bus-acquisition timeout uses the same22,000ticks.
- The host worker separately defines partial-command/response timeout65,536ticks. No transaction is allowed to depend on host response while RUN is active.

These values replace open draft timing fields; they are not new hardware feature claims. The 128..256B program-capacity exploration and instruction selection remain G2 work. A candidate that cannot map these finite traces with measured worst-case paths fails comparison rather than being rescued by an unstated relaxed workload.

## 4. UART operating cases U-TX and U-RX (rev0.2)

### 4.1 Format and vendor basis

Selected case: **115200 baud, 8N1, LSB first**, idle high, one low start bit, eight data bits, no parity, one high stop bit. `T0=1/115200=8.680555556µs`; a frame has10bits and lasts86.80555556µs nominal.

U §19.4 explicitly permits this format and a next frame directly after the previous stop. U §§19.8.1–2 describe16× start synchronization and samples8/9/10 majority voting in normal mode. U Table19-2 gives D=8 normal-mode incoming/receiver ratios95.36%..104.58% and recommends at most±2% receiver error when transmitter/receiver share the error allowance. **These are properties/recommendations of that UART, not a universal UART standard or proof of our receiver.** We choose a tighter contract and require our own independent phase proof/checker. An implementation need not copy this UART or literally instantiate16× hardware if it meets the same bounded sample-placement contract.

### 4.2 Selected tolerance and jitter (project restrictions)

In all workloads, **protocol arming means RUN entry**, on acceptance of the final
START-OK response nibble. It does not mean ARM_DATA, which only prepares buffers
and may precede START by an arbitrary idle interval. UART first-start/completion
and I2C bus-acquisition deadlines use this RUN-entry epoch.

| Quantity | Proposed envelope / reason |
|---|---|
| ASIC generated TX baud / RX nominal sample baud |115200±0.5%, including source error and divider error; allows feasible integer/fractional timing without consuming the vendor example's entire tolerance |
| External peer baud |115200±1.5%, total mean frequency error; local RX versus peer TX drift bound `1.015/.995−1=2.0100503%`; reciprocal local TX versus peer RX bound `1.005/.985−1=2.0304569%`. Use the larger bound for both directions |
| Edge jitter |Each actual edge is within±0.02T of that transmitter's ideal grid throughout a frame; the first edge also has this bound. This is bounded phase displacement, **not** an independently accumulating±2% error on every bit |
| Start quantization |≤T/16; equivalent or better start-phase uncertainty required |
| Additional sample-placement residual |≤0.04T, including scheduling/quantization after start detection |
| Threshold/front-end asymmetry not covered above |≤0.02T (173.6ns atT0), conditional measured link/input budget |
| RX initial idle |High for at least one nominal bit before arming; first external start within10ms after armed |
| Transfer size / gaps |1..16 frames; TX emits adjacent frames, RX accepts adjacent frames (no extra inter-frame gap beyond stop); no streaming beyond declared count |

Conservative stop-center phase sum in bit units:

`1/16 + 9.5×0.020304569 + 0.04(edge-to-edge jitter) + 0.04(sample residual) + 0.02(front end) = 0.355393 < 0.5`.

The remaining0.144607T is about1.26µs at nominal baud. This arithmetic motivates the proposed envelope; it is not a proof that an unknown architecture meets its allocations. Checker sweeps both mismatch signs, start phase, maximum bounded jitter, alternating bits, all-zero/all-one bytes and stop transitions. Sampling implementation must demonstrate every relevant decision remains inside the bit, not just average baud accuracy.

### 4.3 Finite completion and errors

U-TX preloads1..16bytes and completes after the last full stop. At slowest selected local baud,16frames take `160/(115200×.995)=1.395868ms`; allow a **1.5ms pin-level complete deadline** after first start including finite scheduling/settling. U-RX preallocates exact count and RX16. A first-start observation deadline of202,000ticks (10.1ms nominal) admits an external start at10ms plus clock/observation margin. Last stop of16frames arrives at most `10ms+160/(115200×.985)=11.410040ms` plus bounded edge/observation effects; selected complete-or-fault deadline **12ms** from arming is comfortably inside global RUN100ms. A valid first frame followed by missing frames also times out at this12ms bound; no unbounded inter-byte wait.

A low stop sample is a framing fault: discard that byte, retain only complete prior RX bytes marked partial, stop the run and release outputs; image is invalidated according to the G1.06 fault contract. No automatic resynchronization within the failed run. Adjacent frames after an invalid stop are not accepted as a new successful message. RECOVER/reload and a fresh idle-high interval are required. A persistent low/break cannot keep the run alive. False start pulses must not create bytes; the clean-line workload excludes arbitrary noise, and error-injection checkers exercise malformed starts/stop/break separately.

Unsupported: RS-232/RS-485 voltage levels without disclosed transceiver, parity/9-bit modes, simultaneous TX/RX, arbitrary baud mismatch, indefinite gaps/streaming, and universal noise immunity.

## 5. SPI operating cases S0..S3 (rev0.2)

### 5.1 Real peer, mode mapping and readiness

Selected peer is **TI MSP430FR2433 eUSCI in four-pin slave mode**,8-bit MSB-first, active-low STE (`UCMODEx=10`). M §§23.2,23.3.2,23.3.4,23.3.6.1 explicitly support independent polarity/phase and concurrent transmit/receive; this does not imply all SPI devices support all modes.

| Conventional mode | CPOL | CPHA | Sample edge | TI UCCKPL | TI UCCKPH |
|---|---:|---:|---|---:|---:|
|0|0|0|leading rising|0|1|
|1|0|1|trailing falling|0|0|
|2|1|0|leading falling|1|1|
|3|1|1|trailing rising|1|0|

TI's phase-bit naming is inverted relative to conventional CPHA: M Table23-3 says UCCKPH=1 captures the first edge;0 changes on the first edge. CPHA=0 requires the first output bit valid before its first sample, not one half-cycle late.

The fixture preloads a finite16-byte transmit pattern and RX capacity, configures the selected mode while reset, then explicitly signals ready **out of band before RUN/CS**. No extra runtime ASIC ready pin or unbounded wait is introduced. It remains awake; firmware must service its buffer within10µs between bytes. This service bound is a **fixture qualification obligation**, not guaranteed by the datasheet. Every byte exchanges MOSI/MISO concurrently. Response is a preloaded pattern, not a claim to compute an arbitrary immediate response to the byte currently arriving.

S §5.3 permits−40..85°C and1.8..3.6V device operation. For this timing fixture use the **3.0V characterized timing point** and20pF maximum SOMI load; logic thresholds/supply tolerance and any level translation must be qualified before connecting ASIC pins. Do not extrapolate a table's2V/3V rows to arbitrary supply/load. The chosen project65ns return-delay allowance is conservative versus40ns in the3V row and equal to65ns in the2V row; it is not a guarantee at an unspecified voltage. No claim that ASIC pads are already3V tolerant is made.

### 5.2 Source limits and selected margins

S Table5-18 provides these **specified min/max**, not typical timing:

| Symbol |3V row|2V row|Project pin-level requirement/allowance|
|---|---:|---:|---|
|STE lead min|45ns|55ns|CSn low at least500ns before first SCLK edge|
|STE lag min|20ns|20ns|CSn low at least500ns after last SCLK edge|
|STE access max|40ns|65ns|65ns external peer output-valid allowance|
|STE disable max|35ns|40ns|40ns before peer high impedance; CSn high gap≥2µs|
|SIMO setup min|4ns|6ns|ASIC MOSI setup≥100ns at peer sample edge|
|SIMO hold min|12ns|12ns|ASIC MOSI hold≥100ns after peer sample edge|
|Clock-change to SOMI valid max,CL=20pF|40ns|65ns|65ns used in return-path arithmetic|
|SOMI hold min,CL=20pF|5ns|5ns|Do not rely on data remaining after the following change edge; capture before it|

Source footnote1 requires half-cycle at least the greater of master-output-delay+slave-setup and master-input-setup+slave-output-delay. The project must satisfy both directions.

**Selected waveform:**1MHz nominal during each byte; mean byte clock error≤±0.5%, each SCLK half-cycle450..550ns, giving bounded duty/edge jitter without an unstated pause within a byte. Clock/data transition time at selected peer thresholds≤50ns (fixture/pad condition). CS lead/lag500..600ns, inter-transaction CS-high gap2..3µs, byte gap with SCLK at CPOL and CSn still low **10..11µs**. Gap is additional idle beyond the eight regular clocks and is not counted as1MHz throughput. Byte count1..16 under one CS. The10µs minimum permits a simple qualified MCU buffer-service loop rather than assuming a preloaded software array is an autonomous hardware FIFO. No early CS deassertion or partial byte is a valid completion.

After an aborted or uncertain transfer, the fixture must reset/reinitialize the
TI SPI module, drain stale RX, reload TX and confirm readiness before another RUN.
SLAU445I§23.3.4.1 says inactive STE halts shifting; it does not reset byte phase.
The ordinary2–3µs CS-high gap is not a substitute for that recovery.

Worst selected16-byte wire duration is bounded by `16×8×1.1µs + 15×11µs + 0.6µs + 0.6µs = 307µs`; **0.35ms** from CS assertion to deassertion is the project complete-or-fault bound. Inter-transaction gap occurs outside that measured transfer. SPI has no universal NACK/acknowledgment; an absent target returning ones is data, not automatically detectable protocol failure. Wrong returned data is a checker/peer-test failure unless a loaded protocol program defines its own check.

### 5.3 Hard input path; not average cycles per bit

For return capture before the next data-change edge, use the **shortest450ns half-cycle**:

`65ns peer tVALID + 100ns external round-trip pad/board/translator allowance + 150ns input synchronization/conditioning + C/fmin + 25ns capture guard ≤450ns`.

This leaves110ns for the critical scheduled capture/action, or at most **2 whole20MHz cycles** (`100.010ns`, leaving9.990ns extra). The150ns synchronization allowance is an end-to-end requirement, not a claim that a nominal3-cycle path is≤150ns at fmin; a path with three50.005ns cycles slightly exceeds it and must use available residual margin explicitly. A conventional slow software loop may fail this bound even though a byte averages160clock cycles. Timed input capture/event hardware may satisfy it without choosing a full architecture now. Alternatively sample earlier in the valid window with a proven dedicated capture mechanism; do not pretend a slow synchronized CPU read taken after the sample edge is equivalent without checking validity.

The100ns external allowance and50ns transition bound are **conditional path requirements** for later pad/board characterization, not measured delays. If exceeded, reject the1MHz claim or revise the operating envelope through review; do not silently consume the peer setup/hold margin. All four mode waveforms, first bit, last edge, CS transitions and gaps need independent checking.

## 6. I2C operating cases I-SW/I-SR/I-SC and I-FW/I-FR/I-FC (rev0.2)

### 6.1 Transaction semantics and finite environment

I §3.1.1 defines open-drain/open-collector wired-AND; §§3.1.3–6 define stable SDA while SCL high, START/STOP,8-bit MSB-first bytes and ninth ACK clock. §§3.1.9–10 define stretching and7-bit address+R/W. The standard permits unrestricted byte counts and does not provide this project's finite stretch/deadline restriction.

Selected controller, one controller on the bus,7-bit unreserved address0x08..0x77. Address source excludes reserved groups from §3.1.12/Table4. No10-bit, general call, arbitration/multi-controller, target role or Hs/Fm+ claim.

- W: `START, address+W, ACK, 1..16 data bytes(each ACK), STOP`.
- R: `START, address+R, ACK, 1..16 data bytes`; controller ACKs all but last, **NACKs last**, then STOP.
- C: `START,address+W,ACK,write bytes, repeated START,address+R,ACK,read bytes,final NACK,STOP`. Each phase≥1 data byte; **write+read total≤16**, not16each. Maximum18 address/data bytes ×9 = **162clock periods**. No STOP between combined phases.
- Address/data NACK terminates with a legal STOP when SCL can be raised, returns DONE with reason PEER_NACK (no address/phase/byte-location diagnostic is promised by host wire revision1), and does not by itself invalidate a safe image. Failure to complete STOP because the bus is stuck is a bus fault.
- Bus must become continuously free within1ms of arming, with required tBUF satisfied before START. Per-target-added stretch≤1ms, **sum of target-added stretches≤50ms per transaction**, including START/repeated-START/STOP-related waits. The sum is an environment/checker bound; no separate50ms hardware timer is mandated. Fixed controller low time is not target-added stretch.
- Controller releases SCL and observes the actual line before starting its high-time accounting; never assumes a release command made the line high. Each wait has22,000tick timeout. Clock-stretch release must leave SDA valid by the applicable setup constraint; stretching is not permission to violate data setup.
- No automatic bus clear in the baseline program. Fault releases both lines; a qualified external supervisor may follow I §3.1.16 (up to9 clocks for SDA stuck, hardware reset/power-cycle if SCL stuck). This is not a guarantee that any target can recover without reset.

### 6.2 Exact normative timing extraction (I §6.1 Table11/Figure38)

All measurements use specified0.3VDD/0.7VDD threshold definitions. Values are standard constraints; they are not wire delays measured on our chip.

|Parameter|Standard-mode|Fast-mode|Units / note|
|---|---:|---:|---|
|fSCL max|100|400|kHz; minimum0, no standard performance floor|
|tLOW min|4.7|1.3|µs|
|tHIGH min|4.0|0.6|µs|
|tHD;STA min|4.0|0.6|µs, START hold|
|tSU;STA min|4.7|0.6|µs, repeated START setup|
|tSU;STO min|4.0|0.6|µs, STOP setup|
|tBUF min|4.7|1.3|µs, STOP-to-START bus free|
|tSU;DAT min|250|100|ns|
|tHD;DAT min|0|0|ns, with Table11 footnote2 falling-edge ordering, not permission to race SDA before SCL low|
|tr min/max|—/1000|20/300|ns|
|tf min/max|—/300|20×(VDD/5.5V)/300|ns bus fall; output-stage max250ns in Table10|
|Cb max|400|400|pF, subject to source voltage/current conditions|
|tVD;DAT max|3.45|0.9|µs, without stretching; footnote3 applies|
|tVD;ACK max|3.45|0.9|µs, without stretching; footnote3 applies|

Footnote2: SCL must fall below0.3VDD before SDA enters its0.3..0.7VDD indeterminate range. If the controller cannot observe the SCL falling edge, it must characterize that transition and insert sufficient SDA delay. Footnote3: a putative max data-hold3.45/0.9µs must be less than tVD by a transition time; these maxima need only be met without stretching, and stretched data must meet setup before clock release. Footnote4: Fast-mode devices used in Standard-mode still need250ns setup; a stretching such device must output next data at least1000+250=1250ns before SCL release under the Standard-mode worst-rise envelope. Our narrower fixture rise does not permit a peer to ignore its applicable spec.

Table10 additionally requires Fast-mode spike suppression up to50ns, Schmitt hysteresis≥0.05VDD, output VOL≤0.4V at3mA forVDD>2V, and appropriate unpowered behavior. **Our controller must meet these interface obligations through qualified pad/adapter/conditioning, not only software timing.** A two-flop synchronizer alone does not prove50ns spike rejection. A digital input filter is possible only if its clock-phase proof rejects every≤50ns pulse while its full observation delay stays within the allocated budget. Analog thresholds/hysteresis and unpowered loading remain qualification conditions.

### 6.3 Selected electrical and pull-up envelope

Proposed common fixture bus supply **3.3V±5%**, total capacitance **20..100pF per line**, passive **2.2kΩ±5% pull-up per line**, external level translation if ASIC electrical compatibility demands it. These are **project fixture conditions**, not a declaration of ASIC pad voltage tolerance. Capacitance includes package, pins, traces, cables, translators and probes; unknown actual capacitance must be measured/justified, not assumed zero.

I §7.1 equations: `Rp(max)=tr(max)/(0.8473Cb)` and `Rp(min)=(VDD(max)−VOL(max))/IOL`.

Using Fast-mode300ns/100pF gives Rpmax3540.66Ω. Using3.465V,0.4V,3mA gives Rpmin1021.67Ω. Selected resistor range2090..2310Ω lies within both. Predicted30–70% passive rise at selected extremes is **35.417..195.726ns**, below selected200ns and standard300ns; sink current atVOL0.4V and worst supply/resistor is1.467mA. This does not prove the pad can sink or that there is no leakage/translation effect. Qualification must show total high-state leakage≤20µA/line (selected budget: ≤46.2mV drop at2310Ω), VOL≤0.4V at the fixture load, VIH/VIL compatibility, and rise/fall at actual thresholds.

Selected falling transition **15..150ns** at3.3V±5%: minimum15ns exceeds Fast-mode formula's worst `20×3.465/5.5=12.6ns`, maximum150ns preserves timing headroom and is stricter than300ns. Selected rising transition **20..200ns**; passive calculation supplies35.4ns minimum for the chosen load range. Do not add a capacitive load or faster active driver without recalculating both minimum and maximum edge restrictions. The pad's unknown edge rate is a pass/fail condition for this fixture, not an architecture-blocking unbounded TBD.

### 6.4 Selected wire profile, scheduling guards and response budgets

100/400kHz retain their selected **maximum target-rate modes**. No-stretch measured SCL rate shall be within **95..100%** of that mode ceiling: Standard95..100kHz (period10..10.526316µs), Fast380..400kHz (period2.5..2.631579µs). This is an additional project performance floor; the I2C standard itself permits slower clocks. Positive source error must not push the actual wire over100/400kHz. G2 must prove this profile including edges/observation; exact nominal divider values are not selected here.

|Project pin requirement|Standard|Fast|Rationale|
|---|---:|---:|---|
|tLOW min|4.9µs|1.4µs|margin above4.7/1.3µs|
|tHIGH min|4.2µs|0.75µs|margin above4.0/0.6µs; observed SCL high, not command release|
|tHD;STA min|4.2µs|0.75µs|not standard equality|
|tSU;STA min|4.9µs|0.75µs|repeated START guard|
|tSU;STO min|4.2µs|0.75µs|STOP guard|
|tBUF min|4.9µs|1.5µs|free-time guard|
|tSU;DAT min|300ns|200ns|buffer above250/100ns|
|SDA-change ordering|SCL confirmed low before SDA transition|same|required to avoid false START/STOP|
|tVD;DAT/ACK project max|3.0µs|0.80µs|leaves0.45/0.10µs before standard3.45/0.9µs maxima|

The period constraint applies **in addition** to low/high minima; simply selecting every minimum is not valid frequency control. A feasible corner illustration is Standard low5.4+high4.6+rise0.2+fall0.15=10.35µs (96.618kHz) and Fast low1.45+high0.80+rise0.20+fall0.15=2.60µs (384.615kHz). These are wire-level budget examples, not copied RTL cycle counts. Faster edges require a cycle-period guard so rate still never exceeds its ceiling. At20MHz±100ppm, a pure full-period divider needs at least201ticks for100kHz or51ticks for400kHz; high/low and observation constraints still must be checked separately.

Conditional end-to-end input observation budget (pad+sync+filter) is **250ns max**, output command-to-threshold-start **100ns max**, SDA transition **200ns max**. One illustrative fastest-mode data-response path is `250ns input observation +4/fmin +100ns output +200ns transition =750.020ns`, within project800ns and normative900ns. Four critical compute cycles are an allocation, not measured execution. It must include branch/memory stalls and all input/filter costs. If data setup depends on a late external event, this same full path must be checked, not an average bit-loop figure.

For high-time scheduling a250ns observation delay plus6compute cycles (300.030ns) plus50ns guard totals600.030ns, within selected750ns pin-high minimum. Counting a full750ns only *after* observing high adds unnecessary delay; implementation must timestamp or compensate bounded observation while still protecting the minimum and period ceiling. Actual unknown pad/conditioning delays cannot be assumed to be zero to reach400kHz.

### 6.5 Completion arithmetic including edges and special phases

For combined max16data+2address bytes,162periods at Standard floor95kHz take `162/95000=1.705264ms`; Fast floor380kHz takes0.426316ms. These measured periods already include rise/fall/observation effects by §6.4, so do not add them twice. Reserve an additional **0.10ms** for initial START, repeated START, STOP, tBUF and finite program control; these are few phases and the100µs allocation is deliberately much larger than their tens of microseconds wire minima. The program must demonstrate this maximum rather than pause arbitrarily.

Worst permitted successful Standard transaction is therefore at most `1ms bus acquisition +50ms total added stretching +1.705264ms clock periods +0.10ms special/control =52.805264ms`, well below the earliest99.990001ms watchdog expiry. Each1ms stretch plus200ns rise+250ns observation is well below the earliest1.099890ms wait timeout. A sequence stretching1ms on all162clocks is outside the **50ms aggregate** environment, even though each individual stretch would satisfy its individual bound. No such sequence is promised success; watchdog still guarantees eventual termination.

## Architecture timing risk retained for G2

A maximum input-observation delay alone is not safe to subtract from a minimum
high interval. G2 must prove capture timestamp or minimum/maximum latency bounds
across filtering, clock and output-delay corners. Waiting the full750ns after an
observation that can arrive250ns late can yield a2.75µs period, below the380kHz
floor. The example pin waveform is not a proved architecture schedule; failure
to meet both minimum high and rate floor rejects a candidate or requires an
owner-reviewed contract change.

## 7. Required evidence, explicit limits and later actions

This work provides source extraction, proposed decisions and arithmetic only. **No new simulation, formal proof, synthesis, STA, routing, ChipSim run or silicon measurement was performed.** Existing G0 counter results are not evidence for these rates. ChipSim combined source/waveforms can support later human review of mapped examples; it cannot authenticate vendor timing, analog pad limits or physical compliance.

The later independent checker must consume these contracts without deriving expected edges from the DUT scheduler. Minimum coverage:

1. UART: lengths1/16, independent bit patterns, both mismatch extremes, all start phases, bounded jitter, adjacent frames, missing start/data, invalid stop and break; verify exact complete prefix/fault behavior.
2. SPI: modes0..3 separately, CPHA first-bit behavior, opposite sample/change edges, all16bytes full duplex, external data valid at65ns corner, minimum half-cycles, CS/gaps/load model and peer-service readiness; detect no assumptions that output data changes on sample edge.
3. I2C:100/400mode W/R/combined, final-read NACK, address/data NACK and legalSTOP, repeatedSTART withoutSTOP, threshold-measured minima/maxima, valid/invalid edge rates,49/50ms aggregate cases,1ms legal stretch vs1.1ms controller wait expiry, busbusy/stuck, all≤50ns Fast spikes with phase sweep, and abort with lines released.
4. Candidate comparison: worst critical paths include memory/branch/stalls, synchronizers/filter, clock extrema and pads. Demonstrate resident program capacity and exact host-independent buffers for all finite workloads.
5. Physical/fixture qualification before external-speed claims: ASIC supply/threshold/drive tolerance, unpowered behavior, translators, total loads, passive rise, fall min/max, path delay, clock accuracy and actual peer firmware timing. A failed condition narrows the external claim or triggers reviewed contract change; it is not waived into I2C compliance.

No architecture-needed timing field is left unconstrained. Some **physical capabilities remain unverified** with concrete acceptance limits, which is honest conditional qualification rather than an unspecified timing TBD. The source-backed wire limits cannot be weakened by those conditions. The selected project envelope can be changed only through review, with affected workloads/checkers/budgets rerun. This report is ready for the requested step-by-step owner decision, not an accepted baseline.
