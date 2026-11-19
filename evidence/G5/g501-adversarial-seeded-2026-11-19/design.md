# G5.01 design — adversarial and seeded regressions (B17 complete baseline)

- **Date:** 2026-11-19
- **WP:** G5.01 "Run adversarial and seeded regressions" (Track: Verification, P0 Baseline, gate-critical, estimate 6 h, dependency G4.07)
- **Dependency note:** G4.07 freeze is PENDING owner review (D07 record + freeze manifest ready as DRAFT). This suite runs against the **current B17 baseline** (host `5d9b29037c153e718d553506e7579ceac16d752f86402f229dcf5d8472181e10` + frozen C128 core set, as hardened in G4.06). If the owner's freeze changes any baseline artifact, all seeds are re-run before results are accepted (seeds + runner retained → cheap).
- **Reference:** D05 — Verification Plan and Evidence Model (run-record template, independence, fault injection, closure rule). Canonical scope: legal extremes + recovery behavior, not universal protocol compliance.

## What already exists (reused, not re-proven)

- G4.01 UART: framing error (g6) + reset interruption (g7, G3.05 S7 pattern) scenarios.
- G4.02 SPI modes 0–3; G4.03 I2C ACK/NACK/repeated-start/stretch/timeout (+ instrumented FIRE timelines).
- G4.04 switching: s4-invalid-requests, s5-interrupted-loads, s6-busy-run; s3 full-baseline 15 programs (33 pins, 1 reset).
- B17 host: 21-bit run_ticks in OP_STATUS (`((resb[12]&0x1F)<<16)|(resb[11]<<8)|resb[10]`); READ_RX CRC path fixed.
- C128 storage: 16 rows / 256-byte cap; 19 cycles/row fetch; host sequence begin_load → image_we → tx_we → seal → arm → start.
- Per-row cost model (G4.05): normal=19t, BYTE-TX=23t, BYTE-lit=21t, PHASE=19+16×dur, WAIT_N=19+N — used as the independent expected-terminal oracle for seeded runs.

## G5.01 scope (approved acceptance, verbatim anchors)

"Approved scope covers reset during activity, input phases, host delays, buffer boundaries and malformed requests; failures produce retained seeds and waveforms." → five directed families H1–H5 + seeded random S1 + fault-injection negative controls S2. Every result identifies hardware/program revisions (D05).

## Directed stress families (H1–H5)

| ID | Family | Cases (min set) | Expected behavior (independent oracle) |
|---|---|---|---|
| H1 | reset during activity | mid-TX; mid-RX; mid-load (after image_we, before seal); mid-run (RUNSTART→WAITEND window); per protocol UART/SPI/I2C | shared reset releases pins, host → EMPTY/IDLE; full reload + re-run completes with a second RUNSTART (G3.05 S7 pattern); no latched X/fault survives reset |
| H2 | input phases / legal extremes | phase-word dur at legal min/max (PHASE=19+16×dur); all-256 byte values per protocol; SPI CS boundary at multi-byte; I2C stretch at max legal duration | per-row cost model matches measured run_ticks exactly (G4.05 closure property); no framing/phase fault inside legal range |
| H3 | host delays | inter-frame delay sweep (fast→slow host); host pause mid protocol transaction (peer must wait, no data loss); RUN-entry delay sweep (sdel 299/300/… known 1-tick peer-grid artifact — expected terminal shifts +1 per G4.05 finding, model accounts for it) | completion with zero CRC faults; measured ticks = model(+ known grid artifact where applicable) |
| H4 | buffer boundaries | image length 0 / 1 / 255 / 256 / 257 bytes; 16 rows exactly; 17th-row attempt (invalid); seal with zero writes; arm without seal; tx_we after seal; commit at row 15→16 boundary | legal cases complete per model; illegal cases produce the defined fault (0x11-class) with clean reset recovery, not X propagation or hang |
| H5 | malformed requests | unassigned opcode; CRC fault (each of 8 bit positions + full invert); unknown op; payload length short/long vs op contract; version mismatch; request after STOP; second RUN while busy | each produces the defined fault + retained state; recovery via reset + reload completes; s4-invalid-requests patterns extended, not replaced |

## Seeded random (S1)

- Generator: Python, `random.Random(seed)`, **seed recorded per run** (retained in `seeds.json` + run-record).
- Stream (per run, ~N_legal ops): random legal op mix (RUN/LOAD/STATUS/WAIT with valid args), random image bytes (random length 1..256), random legal peer delays, occasional legal mid-stream reset; ~100 runs target, all must complete with zero unexpected CRC faults.
- Oracle: independently computed expected terminal run_ticks via the per-row cost model (+ grid artifact term where H3 applies); DUT OP_STATUS decode must match. Mismatch → **defect trace**: seed + full VCD + log retained, run flagged fail (no silent skip).
- Illegal-seed variant (S1b): inject one random malformed element per stream (bad CRC / bad op / over-length) at a random point; expected = defined fault at that point + clean recovery. This is the "check expected failures" half of D05.

## Fault injection / negative controls (S2)

D05: "the relevant test must fail." ≥3 mutations, each verified to be caught:
- F1: peer sample phase shifted +1 tick mid-stream (framing/phase fault must trigger; clean stream must NOT).
- F2: loader-valid gating disabled in a DUT copy (load/commit must fault; valid load must NOT be accepted).
- F3: one branch target in host control altered in a DUT copy (a specific H-family test must catch it).
Each mutation runs against the suite; a mutation that goes undetected is a coverage hole → recorded as a defect in the monitor, not waved through.

## Evidence model (per D05 run-record template)

Per-run record: run ID/date; requirements/test IDs (H*/S*); model revision (N/A — model-first phase: claim = **model contract** via RTL simulation) / RTL revision = B17 host hash + C128 core hashes (from freeze-manifest.json) / program hash / config; tool versions (iverilog version, runner git-agnostic script hashes) / seed / command; environment + timing assumptions (tick-based, 1 tick = 1 core cycle at 20.002 MHz model); result pass|fail; coverage + excluded cases; artifacts (VCD + log paths); reviewer = AGENT SELF-REVIEW (qwen session) — disclosed per D05 closure rule.

## Deliverables (this directory)

- `design.md` (this file)
- `tb/` — stress harness (copy/adapt of the g404 33-pin harness + seeded random generator + fault-injection variants)
- `scenarios/` — H1–H5 scenario JSONs
- `seeds.json` — S1/S1b seeds (retained)
- `out/` — per-run logs + VCDs + run-records
- `report.md` — results vs oracle, defect traces (if any), coverage holes, closure statement
- `manifest.sha256`
- Status: IN PROGRESS (worker building harness); **no acceptance claimed**.
