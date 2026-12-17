# C128 benchmark plan: prove a new protocol and test the final gates

**2026-12-17 · Plan only · No run grant.** Target `tt_um_g3_c128_256`, D07-v2, 20 MHz (50 ns/tick). The two open questions are whether a new protocol works by loading data alone, and whether the mapped chip behaves safely at reset and under contention. Neither is answered by a clean layout. Use the companion ChipSim `bridge.md` for every simulation step, including setup checks, checkers and evidence retrieval. Missing route means BLOCKED, not a manual workaround.

[Jane Street’s judging FAQ](https://blog.janestreet.com/protocol-emulator-asic-competition/) puts flexibility first, with no fixed weights or clock target. It values demonstrated protocols, novelty, verification and a clear write-up. GLS is strongly recommended. Our internal criterion (b) is stricter; it is **unmet**. This plan does not change the release, human review or submission gates.

## Scorecard: what needs evidence

| Criterion | Recorded baseline (not a new run) | Next discriminating check |
|---|---|---|
| New, unforeseen protocol | **No execution proof.** PS/2 static replay only. | P1 and P2 below. Load images on unchanged hardware; show independent wire decode. |
| Gate-level simulation (GLS) | **T1 FAIL**; CASE-3 inconclusive; T2–T6 not run. Matching RTL control 6/6. | G1–G3 below. Keep each verdict separate. |
| Reprogrammability | G4 switching 6/6; G5 loader/STOP 12/12 on B17. | On D07-v2 switch UART → SPI → I²C → new image → UART. Include interrupted load, bad CRC, busy request, STOP, reload. No stale execution, unsafe enables or leftover bytes. |
| UART | G4 RTL 10/10, 8N1, 115200-equivalent, **MSB-first**. | TX/RX all bytes, adjacent frames, skew both signs, framing fault and recovery. Test conventional LSB-first separately against an independent peer; disclose any host bit reversal. |
| SPI | G4 RTL 8/8, modes 0–3, 1 MHz full-duplex controller. | Independent MOSI/MISO vectors; check edge, sample, select and byte count in each mode. Sweep only after reproducing baseline. |
| I²C | G4 RTL 10/10, 100/400 kHz. | Read/write, repeated START, ACK/NACK, stretch and timeout recovery. Check Low or release, never active High. |
| Clock frequency | 20 MHz nominal; three-corner static timing analysis (STA), zero violations; worst slow slack +4.3313 ns. | Reconcile tick and response timing with actual pin timestamps. Keep clock fixed; slack is not a measured maximum frequency. |
| Physical verification | `phys-d07v2-01` 72/72 steps, DRC 0, LVS unique, manufacturability passed. | Match approved 8×4 layout, netlist and reports by digest. No re-hardening. |
| Tiny Tapeout precheck | Official attempt 2 passed 10/10 with adopted quoted metadata. | Verify GDS + adopted metadata + receipt belong together. Never transfer the pass to modified inputs. |
| Physical silicon testing | Not fabricated; no hardware result. | After fabrication only: capture startup, safe enables and the same protocol traces on a board, compare to simulation. No electrical compliance claim from digital traces. |

Baseline sources: [G4–G6 claim map and exceptions](evidence/G7/g701-release-docs-2026-12-15/VERIFICATION.md), [external artifacts](evidence/G6/g606-release-manifest-2026-12-14/external-artifacts.md), [mapped inputs](evidence/G6/gls-evidence-d07v2-2026-12-14/06-netlist-sdf-identities.md). The G4 suites are not a final-netlist regression. Do not run the repository’s counter fixture instead of the reviewed design.

## Before any future execution

1. Confirm authorization for the exact scope, target, source, observer, attempt count, stop rules and tool probes. Current state: **HOLD / no new run**. An authorized review of a plan is not permission to implement or launch it. Preserve old verdicts, including failed harnesses.
2. Bind the exact project through ChipSim MCP. Pin D07-v2 RTL, mapped netlist, cell models and differences from stock, top, pad/pull model, reset schedule, assembler, programs, stimulus, checker, simulator and corner. Verify against approved records, not just self-reported hashes. No RTL, ISA, clock, image-budget or frozen baseline changes.
3. Before seeing DUT outputs, freeze the independent peer, expected edge windows, payloads, fault outcomes, seeds, budgets and coverage denominator. Require positive controls and deliberately corrupt a copy of a trace to prove the checker rejects it. Validate checks against the observed wire, not just a DUT status bit.
4. Keep two tracks independent. Static protocol design and review do not require GLS. RTL execution would need its own grant. New protocol GLS requires a separate gate review after the reset and acceptance questions below; it is not part of the existing CASE-3 draft.

## Protocol track

### P1 — turn the selected PS/2 study into a measured result

The [corrected study](evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/ps2-corrected-static-2026-12-09/report.md) passed **21/21 model assertions** on B17 semantics. The [G5.07 record](evidence/G5/g507-closure-2026-12-11/g507-closure-record-2026-12-11.md) records ratification of the static selection, not execution. This supersedes the older “not approved” selection wording in the release overview. Neither image has an execution pass.

- Start with the two distinct images, not a combined keyboard demo: A′ device→host `0xFA` (16 rows, 256 B); B′ host→device `0xFF` reset (14 rows, 224 B). Verify assembler output byte-for-byte, loader framing, readback and fit before interpreting any traffic. No out-of-band helpers may toggle DUT pins on its behalf.
- Device supplies clock both ways. Against a separately written device peer, check start, eight LSB-first bits, odd parity, stop/release and B′ clock-qualified ACK. Record CLK/DATA, both drive enables, resolved lines, sample times, host bytes, terminal reason and recovery. Exercise nominal and boundary clock periods from the pinned contract, not just the static schedule.
- Negative controls: wrong parity, missing clock, late edge and missing ACK. Predeclare which errors the image detects, which yield timeout and which only an external decoder catches. A missed error is not a demonstrated DUT rejection. `0xFF` cannot show bit order; add an asymmetric payload such as `0x96` as a separate extension or report it unsupported.
- Pass per direction only if every required frame, timing window, terminal and release check agrees with the oracle, with no contention or unknown at a required sample. Report model, exact RTL and GLS separately. A half-duplex single-frame result is not a complete keyboard stack.

### P2 — a genuinely unseen challenge

PS/2 is now familiar. To avoid selecting for known successes, have an independent reviewer choose and seal one additional protocol and its test vectors **after** hardware and tools are pinned. Check design history for prior targeting, publish the selection rationale and commit the test contract hash before program development. Keep test vectors blind until scoring. Do not quietly replace a protocol that fails.

A concrete **practice** candidate is NEC infrared transmit at the digital envelope pin: leader, address, inverse address, command, inverse command and trailing mark. Compare mark/space widths and bit order against an independently pinned reference; test complementary and asymmetric bytes and a malformed capture. This is not a blind selection or proof of a 38 kHz carrier, optics or receiver. Use a different sealed task for the blind claim.

For either task, first budget every record, phase duration, loop, fetch gap, branch, deadline and pin transition against [the architecture](evidence/G7/g701-release-docs-2026-12-15/ARCHITECTURE-OPERATION.md). Include the 19-tick inter-row cost and 16-row / 256 B per-image cap. At 20 MHz a 9 ms leader mark needs 180,000 ticks, beyond the 65,535-tick single phase. Show how to hold the level across rows and account for the gaps before claiming fit. If a required gap is unrepresentable, keep the failing schedule and smallest counterexample. This matters because 1-Wire previously failed its recovery budget. The published JTAG vector failed its oracle and the corrected schedule did not establish fit; WS2812 requires a pulse-resolution check. Low-speed USB and 10 Mbit Ethernet remain stretch ideas, not fallback wins.

**Exit:** only program data and documented loader commands change. On the same revision, load a known program, then the new image, then the known program again. Require independent decoding of every blind vector, allowed timing, negative controls and safe recovery. Report exact scope, image cost, host assistance and unsuccessful attempts. A compliant RTL result supports an RTL claim only; record a separate matched gate replay if authorized.

## Gate track

### G1 — isolate reset uncertainty, without masking it

At **1.55 µs** `RUNNING` and `ALERT` were X instead of 0. The [model record](evidence/G6/gls-evidence-d07v2-2026-12-14/05-model-limitations.md) identifies 129 unreset datapath bits. Four-state X propagation is not proof of physical failure **or** safe startup. The existing [T1 result and unrun list](evidence/G6/gls-evidence-d07v2-2026-12-14/02-not-run-cases.md) stand. T1 is excluded from the CASE-3 draft.

- First inspect retained events. Identify first divergence by tick and simulator event order, trace reset and output-enable dependencies, distinguish undriven pads from internal unknowns, and reconcile cell semantics and sampling edges with the RTL control.
- A **separately authorized** study would retain an unmodified four-state control. Compare the same reset/idle stimulus under varied legal power-up 0/1 assignments and reset phases, recording seeds and first differing cone. If available, use two copies with independent arbitrary initial state and identical legal inputs to check observable convergence across reset. State the bounded horizon and assumptions. Sampling seeds does not prove all states safe.
- Require known idle status and safe output enables at every specified sample and correct first transaction. A concrete unsafe initialization is a counterexample. Stop, preserve it and request a design decision. No force-to-zero pass, relaxed X mask, changed reset contract or silent model patch. A diagnostic cannot turn T1 green.

### G2 — exercise the missed STOP versus overflow collision

The first scored CASE-3 attempt failed the **harness LEN assertion before the collision**. Verdict **INCONCLUSIVE / not exercised**, grant consumed. Run6 is outside-grant corroboration only. Follow the [reviewed draft](evidence/tracking/g607-criterion-b-prep-2026-12-15/runcard-v2-draft.md) and [decision limits](evidence/tracking/g607-criterion-b-prep-2026-12-15/decision-support.md), not a replay of run6.

- Before seeking a new one-shot grant, independently verify the response oracle on pinned good and corrupted frames. D07-v2 counts STATUS: `LEN = 1 + result bytes`, total `LEN + 4` including CRC. DISCOVER LEN 24, 16-result-byte read LEN 17. Reject the old off-by-one interpretation. Review and pin sources and qualify the overflow proxy separately.
- If specifically authorized, CASE-3 comes first in that sequence. Require a pre-edge witness of STOP coincident with pending overflow: full RX, held push, running, no due event, draft proxy and prior ticks 623. Distinguish that alignment check from the later collision at `Now = 2,000,000`, reached by the draft’s directed counter injection, not natural elapsed time. Check STOPPED, HOST_STOP `0x03`, no fault or done, cleared image/arm, safe enables, intact RX and matching status. Record direct nets apart from inference. Tick alignment alone never proves equivalence.
- Missing witness, X, timeout, harness error or any mismatch: stop and retain the first failure. No retry or automatic progression. A proxy-based result awaits human adjudication. A new attempt requires a new decision.

### G3 — remaining gate tests and timing

Only after accepted CASE-3 evidence **and separate explicit enablement**, follow the [T2–T6 proposal](evidence/tracking/g607-criterion-b-prep-2026-12-15/t2-t6-checks-proposal.md) in its own binary: T2 CRC rejection and recovery; T3 load/arm/run and TX bytes; T4 STOP and ready; T5 deadline fault `0x11`; T6 reset, reload and rerun. Require every prescribed witness, not process exit alone. Unreached cases remain NOT RUN. Do not declare criterion (b) satisfied by this plan or a subset pass.

Functional zero-delay GLS uses Icarus 12 with the disclosed IHP functional model variant. The recorded local flow lacks qualified SDF back-annotation. Use three-corner STA as **separate** timing evidence. A future SDF route must verify a known delay on a fixture, instance binding, timescale, corner and arc coverage; reject ignored annotations. Never substitute zero-delay output for timed simulation.

## Regression, measurements and handoff

Keep the passing rows as controls, not a reason to spend another physical run. For authorized extensions, declare a bounded rate grid, seed list, transaction count, reset offsets and time limit before scoring. Exercise malformed images, stalls, interrupted transfers and fault recovery as well as normal traffic. Report failures and untested combinations by protocol, direction and evidence class.

| Measure | Derivation and limit |
|---|---|
| Speed and throughput | Highest tested rate with every required vector passing, plus first failing point. Useful decoded bits / elapsed seconds, with and without programming time. Not a theoretical maximum. |
| Latency and switching | RUN acceptance → first edge and terminal; STOP → first valid edge of next image including load. Report cycles and µs, median and worst. |
| Precision and reliability | Per-edge deviation from independent schedule, peak absolute jitter, failures / attempted transactions, aborts and seed list; separate injected negatives. |
| Footprint and cost | Rows, bytes, host transfers, executed ticks vs predicted per row. G4 cost reconciliation was 15/15 programs, not proof for new images. |
| Power and energy | Only with qualified activity, library, voltage, corner and window: report estimated average power and integrated energy per successful transfer. Otherwise N/A. |

For each case retain a manifest, approval scope, MCP plan/job/run IDs, SHA-256 inputs and outputs, seeds, decoded bytes, edge table, trace window, expected vs actual, first failure and checker version. Publish locally as a per-case table and reproducible report, not a weighted score. Mark PASS, FAIL, INCONCLUSIVE, BLOCKED or NOT RUN with reason. Require independent review of discrepancies before changing any claim. A demo should replay recorded traces alongside the layout, not animate invented traffic.
