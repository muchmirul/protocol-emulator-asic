# G1 — Decisions and reasons

> **Owner approval — 2026-10-16:** G1 is approved as a **provisional baseline for G2**.
> See [g1-approval.md](g1-approval.md) for the questionnaire decisions and conditions.
> Resource targets are temporary; detailed timing/electrical/interface proposals
> remain assumptions to test. Material changes need owner review. Pending-approval
> wording in the earlier review text below is historical, not the current status.
> This approval is not hardware verification or public-release permission.

Revision 1.1, 2026-10-16. This is the reasoning record for completing G1. It
retains owner-approved G1.01 scope. New numeric limits are project specification
choices for architecture evaluation, not organizer mandates or achieved results.
Final interpretation and gate disposition live in `g1-review.md` and Notion.
Owner explicitly requested approval before closing remaining G1 tasks; all new
choices below are proposed for that review, not already owner-approved.

| Step | Approach | Why | Alternative not selected / consequence |
| --- | --- | --- | --- |
| G1.01 | Classify every requirement by source and priority; preserve approved UART/SPI/I2C and defer stretch | Prevent confusing external rules with our ambitions, and protect baseline delivery | Implementing all interesting protocols would grow verification and physical risk without proving flexible silicon |
| G1.02 | Define source-backed wire timing plus explicit admissible external inputs; one real four-mode SPI peer; finite transfer cases | A frequency alone omits response, setup/hold and electrical behavior; explicit cases permit falsifiable comparisons | Universal device compatibility or unlimited clock stretching would make finite response/completion claims impossible |
| G1.03 | Separate synchronous nibble-wide host from eight generic protocol pins; preload finite payloads, run, then read results | Fits fixed pins and removes PC scheduling and refill latency from protocol deadlines; generic programs preserve future flexibility | UART host costs more UART logic; SPI host shares timing resources/pins; continuous streaming requires larger buffers and host deadlines; full8bit host leaves insufficient control signals |
| G1.04 | Common 20 MHz provisional comparison point, bounded image/buffers/timers and total-system area accounting | Makes candidate comparisons fair and prevents unbounded memory/frequency assumptions; separate target from measured feasibility | G0's inherited50MHz constraint or tiny counter area cannot establish protocol-core Fmax/capacity; choosing an ISA/SRAM here would preempt G2 |
| G1.05 | Contract-derived independent pin monitors plus architectural model, directed corners, fault tests and targeted formal plan | Prevent common RTL/checker errors and define failure before code exists; keeps requirement traceability complete | Loopback-only tests or code coverage alone can accept two matching bugs; one random seed is not coverage |
| G1.06 | Explicit validity/state/error rules, independent stop/watchdog, reset control not every RAM word, passive safe pins | Prevent execution of partial/uninitialized images and unsafe pin activity without forcing costly RAM reset hardware | Resetting all memory can prevent SRAM use; automatic bus clearing can alter external devices unexpectedly; silently restarting after a fault hides errors |
| G1.07 | Cross-document numeric/source/coverage audit and D07 explicit self-review | Gives G2 a consistent bounded baseline; allows requirements completion without pretending physical implementation is done | Task counts, calendar dates or an AI confidence statement are not gate evidence |

## Acceptance correction — revision 1.1

The user requested correction of the rules audit findings. Baseline examples
alone do not establish new-protocol programmability; allowing only a materially
different baseline case could leave the central claim untested. V02/V24 now
require a previously unimplemented protocol distinct from UART/SPI/I2C, chosen
after hardware freeze, through the same loader on unchanged hardware with an
independent data/pin-timing checker. Baseline variations remain useful stress
cases but cannot alone close this claim. Do not preselect the held-out protocol.
This is an internal verification method, not an organizer-mandated procedure.

V05/V07 and Notion D08 also require team/entry identity and an explicit
one-entry-per-team check. See `g1-correction.md` for sources and change impact.
No numerical bounds changed. G2 must assess how the combined finite image,
buffer, no-streaming, host-pin and timeout limits constrain useful future
protocols; failed mappings require reviewed changes, not silent relaxation.
The host may provide clock/loading/status, not substitute for the ASIC's claimed
timed protocol behavior. No G2 work or hardware qualification is performed here.

## Selected bounds and rationale

- **One active instance**, with UART TX and RX as separate operating cases:
  avoids silently promising simultaneous engines. SPI remains inherently
  full-duplex in its one selected instance. Later concurrency requires change review.
- **Up to16 payload bytes** per finite workload, **TX16/RX16** allocation:
  enough for meaningful multi-byte, repeated-start and adjacent-frame cases,
  small enough to compare compact architectures. Combined I2C write+read counts
  both phases toward16. No unlimited streaming; program execution cannot rely on
  host service while RUN. All byte values still need verification across runs.
- **Image capacity128..256 bytes, transport maximum256**:
  bounds early memory exploration without choosing an ISA or memory technology.
  Mapping must prove each required workload fits the advertised capacity; a
  failing mapping is not excused by silently increasing the budget. Capacity can
  change only through a recorded requirement/architecture review.
- **20 MHz +/-100 ppm comparison clock**:
  a provisional50ns cycle allows useful timing budgets while avoiding borrowing
  G0's50MHz SDC as achieved performance. It is an exploration condition; actual
  attainable clock awaits candidate synthesis/route and later closure. Timing
  computations use fmin/fmax, not only the nominal period. No existing RTL/SDC
  clock is changed in this documentation task.
- **I2C1ms maximum continuous target stretch,50ms aggregate per transaction**:
  finite environment makes completion analyzable. A22,000-cycle wait timeout
  (1.1ms nominal) leaves detection/clock margin above a legal1ms event. An
  environment with1ms stretching on every clock can exceed the aggregate bound
  and is outside this baseline; this is not universal I2C support.
- **2,000,000-cycle run watchdog**:
  nominal100ms at 20 MHz, approximately99.990..100.010ms with clock tolerance,
  comfortably above allowed I2C transfer+aggregate stretching.21bits represent
  this count; no forced architecture timer implementation. The timeout is ticks,
  not an exact100.000ms wall-clock guarantee. It is not guaranteed if the system
  clock stops; external reset then establishes safe outputs.
- **65,536-cycle host gap/backpressure timeout**:
  about3.277ms nominal between active handshakes; local MCU/FPGA adapter handles
  real-time transfer, not an unscheduled desktop thread. Idle may remain idle
  indefinitely; partial frames and pending responses may not hang indefinitely.
- **40% initial total standard-cell area objective** of usable placement area
  after macro/obstruction subtraction:
  leaves room for clock/reset, buffering and routing changes. This is a design
  objective to calibrate with actual candidate placement, not official scoring,
  an area measurement for future hardware or a guarantee of routability.

## Authority and unchanged work

User approved G1.01 scope; remaining numerical choices are engineering proposals
made to execute the user's request to complete G1, checked under D07's explicit
self-review policy and awaiting the owner's requested approval. No independent person or new owner sign-off is invented.
If a candidate cannot meet these conditions, reopen the affected requirement
rather than reinterpreting a failed run as success.

No silicon capability, RTL constant, PDK/tool pin, physical configuration or
user-owned uncommitted file is changed by these specifications. Existing user
work in src/, tests, info.yaml and ChipSim configuration is deliberately not
validated or overwritten. Eventual public submission remains a separate owner
authorization; this work stays local and its review copy stays in Notion.

## Loader safety trade-off

CRC16 is for accidental corruption, not security. Images have a validated
architecture/version/length/entry envelope and generic drive/low-release masks;
no UART/SPI/I2C-only opcode dispatcher is assumed. STOP and serious faults
invalidate the image and require reload. That is deliberately conservative:
recovery is slower, but it avoids accidentally resuming unknown execution state.
Normal completion may retain a valid image for another explicitly armed run.
No instruction semantics or program liveness is inferred from a matching CRC.

## Selected peer and throughput trade-off

The TI MSP430FR2433 is a reference SPI peer because its primary documents specify
four clock modes and guaranteed min/max slave timing; inaccessible ST sources
were not silently used. A10–11us inter-byte gap admits bounded peer firmware
service. The1MHz target describes within-byte SCLK, not1Mbit/s sustained payload
throughput including gaps. I2C95–100% of each100/400kHz ceiling avoids exceeding
the standard maximum under clock uncertainty; actual pad/rise/filter qualification
is still required. No exact400.000kHz silicon claim is made.
