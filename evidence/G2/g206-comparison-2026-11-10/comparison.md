# G2.06 — Measured architecture comparison (2026-11-10)

REQ-023: "Architecture selection shall compare at least three bounded candidates
using the same workload and total-cost definitions."

Candidates (bounded models from G2.01, mapped in G2.02/G2.03/G2.04, synthesized
in G2.05):

- **A32** — 32-bit row engine (8-byte rows x 16, scalar ops), 256B FF image store,
  shared serial payload + pin model. G2.02 evidence:
  /home/dev/protocol-emulator-asic/evidence/G2/g202-mapping-2026-11-09/.
- **B64** — 64-bit compound-row engine (ACT/DATA/WAIT/BRANCH/SET/TERM, 8-byte
  rows x 32), serial slice, 256B FF image store. G2.03 evidence:
  /home/dev/protocol-emulator-asic/evidence/G2/g203-mapping-2026-11-09/.
- **C128** — 128-bit descriptor engine (SCALAR/PHASE/BYTE rows, 8-byte rows x 32,
  PHASE pair machine), 256B FF image store, shared scalar decode + serial payload +
  pin model. G2.04 evidence:
  /home/dev/protocol-emulator-asic/evidence/G2/g204-candidate-c-2026-11-09/.

## 1. Common workload and total-cost definitions

Workload (identical for all three candidates):

- Six baseline protocol mappings at 20 MHz (50 ns internal clock), 16-byte
  transfers, one active protocol per image, 4 chip protocol pins (G1.02 pin
  contract): UART TX 115200 8N1, UART RX 115200 8N1, SPI mode 0 (CPOL=0, CPHA=0)
  1 MHz full-duplex, SPI mode 3 (CPOL=1, CPHA=1) 1 MHz full-duplex, I2C master
  100 kHz, I2C master 400 kHz.
- Extended behavior probes (G2.04 acceptance): I2C repeated START, I2C clock
  stretching, I2C conditional NACK/ACK (runtime input-dependent flow).
- Storage: 256-byte program/image budget, 16-byte TX and 16-byte RX buffers.

Total-cost definition (each cost axis is separately evidenced; no axis is
estimated without its evidence level labeled):

1. Mapped logic cost — stdcell instance count and area at 8x4 die
   (1724.16 x 710.64 um, 1,225,257 um^2), IHP 130nm (ihp-sg13cmos5l),
   49.995 ns screening clock, LibreLane 3.1.0.dev3 to OpenROAD.STAPrePNR
   (G2.05), plus full PnR where run (C128).
2. Timing closure — setup/hold WNS and violation counts at the screening clock,
   all three corners (nom_typ_1p20V_25C, nom_slow_1p08V_125C,
   nom_fast_1p32V_m40C); post-route where run.
3. Capability — the protocol mappings above, each with its evidence level
   (modeled / simulated / post-route / measured) per REQ-020.
4. Implementation risk — DRC, routing pressure (fanout/via/wirelength), power
   grid, antenna; SRAM/macro assumptions.
5. Power — flow-vector dynamic+leakage totals at the screening clock.

## 2. Capability comparison (verified baseline mappings)

Evidence levels: S = simulated (native iverilog + chipsim + independent checker);
M = modeled (analytic, not simulated). Speeds are internal 20 MHz clock results
on a behavioral wire model; pad/board dependence is a limitation (section 6).

| mapping | A32 (G2.02) | B64 (G2.03) | C128 (G2.04) |
|---|---|---|---|
| UART TX 115200, 16B | S PASS (156B image) | S PASS (144B; intra-byte 174t = 115,200 exact) | S PASS (256B image, ticks=29113) |
| UART RX 115200, 16B | S PASS (120B... see note) | IN PROGRESS — drifts between bytes, 12-14 of 16 received, not completed | S PASS (ticks=28083) |
| SPI0 1 MHz, 16B full-duplex | S PASS at 714,286 baud avg (28t/bit, -28.6% vs 1 MHz) | S PASS; 1 MHz within byte, ~882 kHz average (22.6t/bit) | S PASS; 1 MHz within CSn window (20t/bit), 312t/byte (172t inter-byte gap) |
| SPI3 1 MHz, 16B full-duplex | S PASS (same rate as SPI0) | S PASS; ~885 kHz average | S PASS; 331t/byte |
| I2C 100 kHz, 16B | S PASS (ticks=29325; SCL 200t within byte) | S PASS (SCL 200t within byte, ~93.3 kHz average) | S PASS (ticks=27971; SCL 200t within byte) |
| I2C 400 kHz, 16B | S PASS (ticks=7725; SCL 50t within byte) | S PASS (SCL 50t within byte, ~359 kHz average) | S PASS (ticks=8771; SCL 50t within byte) |
| I2C repeated START | not mapped (negative: no runtime branch on wire input in baseline) | not mapped | S PASS (15 rows, 100 kHz, 2 START + 1 STOP) |
| I2C clock stretching | not mapped | not mapped | S PASS (13 rows, 400 kHz, 500t stretch window) |
| I2C conditional NACK/ACK | not mapped | not mapped | S PASS (15 rows, both branches, reason 01/02) |
| baseline coverage | 6/6 | 5/6 (UART RX open) | 6/6 + 3 extended |

Note: A32 image sizes per mapping from its cycle-budget (UART TX 156B, UART RX
120B, SPI 184B, I2C 240B); B64: 144/120/176/152B; C128: all 16-row programs fit
the 256B image (assembler row cap 16). Every single mapping fits one image for
every candidate; a combined multi-protocol image exceeds 256B for all three
(one protocol per image is the storage answer for A32 and B64 per their
cycle-budgets; C128's 16-row cap has the same practical effect).

## 3. Cost comparison (G2.05 synthesis, 8x4, 49.995 ns screening clock)

| metric | A32 | B64 | C128 |
|---|---|---|---|
| pre-route instances | 14,289 | 13,730 | 17,781 |
| pre-route logic area (um^2) | 259,742 (21.2% die) | 265,027 (21.6%) | 286,154 (23.4%) |
| post-route instances | not run | not run | 26,958 (+8,719 repair buffers, +406 clock-tree) |
| post-route logic area | not run | not run | 418,112 um^2 (34.6% core utilization) |
| unmapped / latches / lint errors | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| setup WNS typ/slow/fast (ns) | 0.000 / 0.000 / 0.000 | 0.000 / -3.024 / 0.000 | 0.000 / 0.000 / 0.000 |
| setup violations typ/slow/fast | 0 / 0 / 0 | 0 / 11 / 0 | 0 / 0 / 0 |
| hold WNS typ (ns) | -0.406 | -0.392 | -0.437 |
| power total (mW, flow vectors) | 2.926 | 3.507 | 3.302 |
| max fanout violations (typ) | 227 | 242 | 476 |
| full PnR | not run | not run | run: 0 DRC errors (14->2->0), post-route setup WNS +15.58/+26.43/+32.66, hold WNS +0.990/+0.399/+0.097, 0 setup/hold/cap/slew violations all corners, 0 PDN violations (86 mV worst IR drop), 0 antenna violations, wirelength 870,083 um |

Pre-route hold violations are present on all three candidates (WNS -0.32 to
-0.46 ns, ~2.6-2.9k per corner); C128's full PnR shows the flow's hold repair
resolves them (post-route hold clean on all corners). This matches the
record-fetch-20261030 observation and is not a differentiator.

Worst-case response (16-byte transfer, slowest baseline protocol = I2C 100 kHz,
simulated ticks at 50 ns): A32 29,325 ticks (1.466 ms), B64 not measured in the
retained evidence (within-byte rate 100 kHz verified; byte-boundary overhead
321 ticks/byte), C128 27,971 ticks (1.399 ms). All six baseline rates are
bit-exact on the SCK/SCL/baud clock within bytes for B64 and C128; A32's SPI is
28.6% below the 1 MHz contract.

## 4. Memory / I/O assumptions (identical across candidates)

- Program memory: 256-byte FF array (no SRAM). Latency: 1-cycle read inside the
  fetch FSM (C128 measured row fetch = 19 ticks including FSM overhead at 20
  MHz; A32/B64 fetch pipelines per their cycle-budgets).
- Data memory: 16-byte TX + 16-byte RX FF buffers.
- I/O: 4 protocol pins (push-pull or open-drain per mapping, external pull-ups
  for I2C), 8-bit host byte buses + strobes + status (integration adapter,
  G2.05). All three adapters verified native with run_ticks identical to the
  direct testbench runs (A32 3522, B64 28037, C128 8771).
- Clock: single 20 MHz clock; no gated/derived clocks, no macros.

## 5. Selection and rejected alternatives

**Selected (provisional): C128.**

Justification (each clause tied to evidence above):

1. Only candidate with 6/6 baseline mappings AND the G2.04 extended behavior
   probes (repeated START, clock stretching, conditional NACK/ACK) — the only
   runtime input-dependent flow demonstrated by any candidate (section 2).
2. Only candidate with a completed full PnR at 8x4: zero OpenROAD DRC, clean
   post-route setup/hold/cap/slew on all three corners at the 49.995 ns
   screening clock (section 3) — implementation risk is evidenced, not assumed.
3. Cost premium is bounded: +10.0% pre-route area vs A32 (286,154 vs 259,742
   um^2), +8.0% vs B64 (erratum 2026-11-10: computed value for 286,154 vs 265,027 um^2); post-route 34.6% core utilization is inside the
   provisional 40% area objective (G1 approval decision 3).
4. Worst-case protocol latency (I2C 100 kHz, 16B) is the lowest measured of the
   three (27,971 ticks vs 29,325 for A32).

**Rejected (provisional, subject to G2.07 review): A32 and B64.**

- A32: SPI average rate 714,286 baud is 28.6% below the 1 MHz SPI contract
  (G2.02 negative evidence: 4-rows/bit minimum x 7 ticks = 28 ticks/bit); no
  extended I2C behavior; no full PnR run. Lowest cost (259,742 um^2, 2.926 mW)
  but fails the SPI speed clause of the common workload.
- B64: UART RX 115200 not completed (bit sampling correct within a byte,
  inter-byte drift, 12-14 of 16 bytes received — G2.03 open issue); 11 setup
  violations at nom_slow (WNS -3.024 ns) on the screening clock; no full PnR
  run. Strongest fallback: 1 MHz SPI within bytes (best raw SPI), lowest
  instance count (13,730).
- Pad-dependent assumptions: none of the rejections or the selection depends on
  pad/board data; all speed claims are internal-clock simulation results
  (section 6).

## 6. Speed-claim qualifications (REQ-020)

- All protocol speeds in this comparison are **simulated** results at the
  internal 20 MHz clock on a behavioral wire model (native iverilog + chipsim
  agreement + independent checkers). They are internal implementation results,
  not post-route and not measured silicon.
- **Post-route** evidence (C128) covers internal timing closure at the screening
  clock, not on-pad protocol speeds.
- **Modeled** (analytic, not simulated) items are labeled as such in the cited
  cycle-budget documents (e.g., B64 SPI modes 1-2 structure analysis).
- Unavailable data, stated limitation: CMOS5L pad drive/AC characteristics,
  external pull-up values (I2C 4.7 k assumed in testbenches), and board/peer
  capacitance. On-pad protocol speed claims require silicon or pad-level
  simulation and are explicitly not made here.
- No **measured** (silicon) values exist at this stage; none are claimed.

## 7. Evidence pointers

- G2.05: /home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/
  report-synthesis.md, synthesis-comparison-staprePNR.csv, per-candidate
  runs/synth-01/final/metrics.csv, c128/runs/physical-01 (47-checker-trdrc,
  55-openroad-stapostpnr/summary.rpt), artifact-hashes-synthesis.json,
  input-manifest.json.
- G2.02/G2.03/G2.04: evidence/G2/g202-mapping-2026-11-09/, g203-mapping-2026-11-09/,
  g204-candidate-c-2026-11-09/ (cycle-budget.md in each; per-protocol evidence
  directories with native + chipsim + checker artifacts).
- Clock/memory selection: clock-memory-selection.md (this directory).
- Draft ADR: /home/dev/protocol-emulator-asic/docs/adr/ADR-001.md.

## 8. Erratum (2026-11-10)

The cost-premium figure in the selection justification originally read "+2.0%
vs B64"; the computed value for the measured pre-route areas (286,154 vs
265,027 um^2) is **+8.0%** and is corrected in place. No conclusion changes:
the premium remains bounded, C128's post-route core utilization (34.6%) stays
inside the provisional 40% objective, and C128 remains the selected candidate
(power 3.302 mW vs B64 3.507 mW). Discovered during ADR-001 required-record
verification (G2.07 follow-up).
