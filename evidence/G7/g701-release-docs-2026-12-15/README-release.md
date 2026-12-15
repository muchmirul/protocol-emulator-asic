# tt_um_g3_c128_256 — release README

> **Status: DRAFT for review (G7.01 documentation package).** Not published;
> no gate/status change; not a submission. Companion documents in this
> package: [ARCHITECTURE-OPERATION.md](ARCHITECTURE-OPERATION.md)
> (architecture/operation reference), [TOOLS-EXAMPLES.md](TOOLS-EXAMPLES.md)
> (tool/example guide), [VERIFICATION.md](VERIFICATION.md) (verification
> write-up), [LIMITATIONS.md](LIMITATIONS.md) (consolidated limitations).
> Every factual claim below carries a repo-relative evidence path; anything
> unverified is marked VERIFICATION-PENDING; organizer/board figures that are
> estimates are labeled ESTIMATE.

## 1. What this is

`tt_um_g3_c128_256` is an open-source, general-purpose **protocol emulator
ASIC** built for the Jane Street Protocol Emulator ASIC Challenge (run
through Tiny Tapeout; shuttle `ttihp27a`, March 2027, process IHP 130 nm
CMOS5L). The chip is not a fixed-function UART/SPI/I2C block: it executes
**program images** — 16-byte row descriptors loaded over a framed host
interface — on a small programmable engine (image store, scalar decode,
serial payload engine, pin policy, timers, phase machine). Protocols are
software on this silicon: the same fabricated die runs different protocols
depending on the loaded image and pin-policy configuration. This is the
competition's primary judging dimension (post-fabrication flexibility);
see section 8 for the competition context and the reprogrammability summary.

Block-level architecture, the record format and full operation reference:
[ARCHITECTURE-OPERATION.md](ARCHITECTURE-OPERATION.md).

## 2. Protocols demonstrated (simulated evidence)

All protocol results below are **simulation results** (RTL, Icarus Verilog,
50 ns tick = 20 MHz nominal clock) carried to the final D07-v2 revision by
the release manifest; nothing has been measured on silicon (none exists yet).
Per-protocol reports and per-scenario verdicts:

| protocol | what is proven | verdict | evidence |
|---|---|---|---|
| UART TX/RX | 8N1, MSB-first, 115200-baud-equivalent timing at the 20 MHz tick, 16-byte transfers both directions, all 256 byte values, framing errors, reset interruption | 10/10 scenarios PASS | `evidence/G4/g401-uart-2026-11-16/report.md` |
| SPI master, modes 0–3 | 1 MHz, 8-bit full duplex, CS/SCK/MOSI/MISO on uio0..3, 16-byte and all-256-byte transfers, all 256 byte values | 8/8 scenarios PASS (4 modes x 16B/256B) | `evidence/G4/g402-spi-2026-11-16/report.md` |
| I2C master 100/400 kHz | write + read, ACK/NACK branches, repeated start, bounded clock stretching, stretch-timeout policy, recovery; SDA/SCL open-drain | 10/10 scenarios PASS | `evidence/G4/g403-i2c-2026-11-17/report.md` |
| loader/STOP switching safety | interrupted loads, invalid requests, busy-run rejection | 6/6 (B17) + 12/12 (sensitivity matrix) | `evidence/G4/g404-switching-2026-11-17/`, `evidence/G5/g504-sensitivity-2026-11-21/` |
| budget closure | per-row timing budgets, 3188/3188 response budgets, 15/15 golden programs exact | EXACT | `evidence/G4/g405-budgets-2026-11-17/` |

These are protocol *programs and configurations* running on the C128 engine,
not hard-wired protocol blocks. A held-out (unseen-protocol) demonstration
was attempted and came back **negative**; the release discloses this rather
than claiming it (see `LIMITATIONS.md` L2 and
`evidence/G5/g505-held-out-2026-11-25/`).

Gate-level status, disclosed plainly: functional zero-delay gate-level
simulation was run on the final netlist (`evidence/G6/gls-evidence-d07v2-
2026-12-14/`); RTL control 6/6 PASS; one reset-contract scenario exposed
129 datapath flip-flop bits that are deliberately not reset (documented
don't-care-until-written position). SDF-annotated gate-level simulation was
not possible in this environment (no SDF-capable simulator available;
disclosed). Timing closure is carried by 3-corner sign-off STA instead
(section 5). Official competition guidance states gate-level simulation is
*strongly recommended* — a recommendation, not a pass requirement.

## 3. Pin contract (summary)

The chip uses the standard Tiny Tapeout user-project port set. Full pin map,
handshake rules, frame format, CRC parameters and the complete command set
are in [ARCHITECTURE-OPERATION.md](ARCHITECTURE-OPERATION.md) sections 4–6,
merged from the working contract `docs/interfaces.md` (host/pin/
external-component contract, owner-approved 2026-10-16).

- **`ui_in[7:0]`** — host request nibble path: bits 0–3 request nibble data,
  bit 4 `H_VALID`, bit 5 `R_READY`, bit 6 synchronous `STOP`, bit 7 reserved
  (drive 0).
- **`uo_out[7:0]`** — device response path: bits 0–3 response nibble data,
  bit 4 `H_READY`, bit 5 `R_VALID`, bit 6 `RUNNING`, bit 7 `ALERT`.
- **`uio_in[7:0]` / `uio_out[7:0]` / `uio_oe[7:0]`** — the eight
  bidirectional protocol pins P0..P7 (active-high output enable). Baseline
  assignments are program content, not hardware: P0 = UART TX / SPI SCLK /
  I2C SCL, P1 = UART RX / SPI MOSI / I2C SDA, P2 = SPI MISO, P3 = SPI CS_n;
  P4..P7 are free for future programs.
- **`ena`** — platform selection (when low, outputs release and the session
  is invalid; a deselected design loses state and needs a program reload).
- **`clk`** — continuous system clock supplied by the host adapter. Design
  nominal 20 MHz (DISCOVER reports `nominal_clock_hz = 20,000,000`).
- **`rst_n`** — active-low external reset; asserted before initial use or
  reselection to reach a known state.

The host interface is a nibble-serial, source-synchronous request/response
protocol: one nibble per clock, low nibble of each byte first, little-endian
multibyte fields, one request outstanding at a time, framed bytes with
CRC-16/CCITT (init 0xFFFF, poly 0x1021, MSB-first; check vector
`"123456789"` -> `0x29B1`). There is no host payload transfer during program
execution (RUN): the host preloads an image and TX buffer, arms, starts, then
polls status; STOP is always serviceable.

## 4. What the host supplies; what the external hardware supplies

**Host (a local synchronous adapter, e.g. an MCU/FPGA board — not a PC
directly):** the system clock; program image bytes (up to 256 B), TX payload
(up to 16 B) and RX capacity; per-run pin-policy masks (`drive_allow`,
`open_drain`, `initial_oe`, `initial_value`); START; status polling; STOP.
Peer behavior on the protocol pins (the UART sender/receiver, SPI slave, I2C
target) is entirely external — the chip is the master/driver side in the
baseline workloads, and peers must meet the documented timing/load contracts.

**External hardware required around the chip:**

- power and decoupling, common ground;
- a source-synchronous clock/host adapter meeting the documented host timing
  budget (input setup 10 ns / hold 5 ns, device outputs valid within 15 ns,
  clock half-period >= 20 ns — selected constraints qualified at the design
  boundary, see `docs/interfaces.md` section 3);
- reset control (`rst_n`);
- external weak pull-ups as fixture-appropriate: I2C SDA/SCL require pull-ups
  to a pad-compatible supply; UART TX and SPI CS_n need safe passive pull-ups;
- logic-level compatibility: the chip's pads are **not** voltage-tolerant to
  arbitrary supplies. On the Tiny Tapeout demo board context, board I/O is
  3.3 V and level shifting is expected to live on the Pmod/adapter side.

**Demo-board context (organizer/competition figures, not measured on this
design's silicon):** the Tiny Tapeout board environment provides 24 digital
pins (8 in / 8 out / 8 bidirectional) plus dedicated clock and reset; there
are **no analog pads**. The RP2350 demo board clock at 60 MHz is supported
(organizer statement; one board measured 50% duty, +92 ppm crystal error,
few-ns output-path jitter — organizer/board data points). Pad/mux round trip
is approximately 10 ns and the output ceiling approximately 66 MHz — both
**ESTIMATES from the organizers; no CMOS5L silicon has been measured yet.**
This design's internal nominal clock is 20 MHz with sign-off slack of
4.3313 ns on a 50 ns period at the worst slow corner (section 5), i.e. wide
margin against those estimates; board integration and bring-up planning is a
separate deliverable of this documentation package.

## 5. Release identity and physical evidence

| item | value / pointer |
|---|---|
| design (top module) | `tt_um_g3_c128_256` |
| process / tile count | IHP 130 nm CMOS5L (`ihp-sg13cmos5l`), 8x4 tiles |
| die boundary | `0 0 1724.16 710.64` um — matches the official Tiny Tapeout `tile_sizes.yaml` 8x4 entry exactly (organizer table; rechecked against the live competition page 2026-12-15) |
| core area | 1,208,170 um^2 (`design__core__area` in `evidence/G6/g6-d07v2-run-20261213/reports/metrics.csv`) |
| utilization | 68.716% (`design__instance__utilization`, same file) |
| mapped netlist sha256 | `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b` (pinned in `evidence/G6/g6-d07v2-run-20261213/run-artifacts.json`) |
| final GDS sha256 | `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36`, 40,411,592 bytes |
| GDS retrieval | the canonical GDS lives in the local physical tree, not git; retrieval + verification instructions: `evidence/G6/g606-release-manifest-2026-12-14/external-artifacts.md` section 1 |
| physical run | `phys-d07v2-01` (LibreLane), evidence: `evidence/G6/g6-d07v2-run-20261213/` |
| release manifest of record | `evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json` (v1.4); clean-checkout sidecar 320/320 validated from its own commit |
| flow toolchain | LibreLane 3.1.0.dev3 pinned image `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` |

Physical sign-off results (run `phys-d07v2-01`, evidence dir above):

- flow completion **72/72 steps, 0 flow errors** (`error.log` empty;
  `collection-receipt-20261213.json`, `run-artifacts.json`);
- STA clean on **3 corners** (fast 1.32 V/-40 C, typical 1.20 V/25 C, slow
  1.08 V/125 C; worst setup slack **4.3313 ns** at slow on the 50 ns nominal
  period, worst hold slack 0.1057 ns at fast — `reports/metrics.csv`
  `timing__setup__ws` / `timing__hold__ws`), 0 violations;
- **KLayout DRC 0 errors**; Magic DRC clean (`reports/magic-drc.log`);
- **LVS unique match** (`reports/netgen-lvs.log`);
- **manufacturability Passed**; antenna clean
  (`reports/manufacturability.rpt` and flow reports).

Official Tiny Tapeout **precheck** on the final GDS
(`evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md`):

- attempt 1 **FAIL** — a submission-flow finding, not a layout defect: the
  project `info.yaml` (frozen pin `b836b13e...`) was not strict YAML (unquoted
  `": "` sequences crashed the precheck tool's YAML load). Logged and
  preserved.
- attempt 2 **PASS — 10/10 checks, exit 0**, using a minimally-quoted COPY of
  `info.yaml` (`9bf43572...`; binding KLayout SG13CMOS5L DRC: 332 rule
  categories, 0 violations; Verilog syntax clean under yowasp-yosys 0.63).
- The quoted variant was adopted as the versioned local submission-flow input
  with full provenance: `evidence/tracking/u9-infoyaml-adoption-2026-12-14/`
  (incl. `provenance.md`); the historical pin is retained and the submission
  packet must carry this provenance.

Release lineage (local repository commits): `f70f42e` (G6.06 release commit,
manifest v1.2) -> `927c47a6` (v1.3 fix package) -> `bd018eb0` (v1.4
re-review corrections). The manifest of record is v1.4
(`evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json`); its
clean-checkout sidecar was validated 320/320 from its own commit.

**Release status disclosure (honest scope):** the G6.07 technical re-review
was ACCEPTED for handoff to human review; the human release review is
PENDING and the release is **NOT approved** yet. This README describes the
release candidate as it stands; it is not a claim of owner release approval.

## 6. Toolchain and tooling

- **Physical flow:** LibreLane 3.1.0.dev3 in the pinned image above (digest
  in `evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json`,
  `flow_identity`). The design is macro-free (no SRAM/analog macros).
- **Assembler:** `examples/g2-connected-model/candidate-c/assemble.py` —
  runtime is Python stdlib only; format reference
  `examples/g2-connected-model/candidate-c/ASSEMBLER.md`. Program source is
  JSON; output is a row image (`image.hex`/`.rows.hex`/`.lst`/`.meta.json`).
  Capacity choices are exactly 128 or 256 bytes (this build is 256 B, 16
  rows max).
- **Golden programs:** 15 baseline golden programs frozen at the G4.07
  freeze (`evidence/G4/g407-freeze-20261118/freeze-manifest.json`); the
  release manifest's program set re-checks all 45 referenced program/
  scenario/image files present (`artifact_sets.G_programs`).
- **Quick start:** see [TOOLS-EXAMPLES.md](TOOLS-EXAMPLES.md) in this package
  (assembler usage, load procedure per protocol, expected terminals) and
  `examples/g2-connected-model/candidate-c/ASSEMBLER.md`.

## 7. License

The intended license for this release is **Apache-2.0** (the repository
already carries an Apache-2.0 `LICENSE` file from the Tiny Tapeout template,
retained unchanged per `docs/scaffold-provenance.md`). **The final license
determination is PENDING**: it is a deliverable of the G7.02 review packet
(Packet B — Apache-2.0 determination with third-party provenance table for
the tech deck and flow tools). Until that determination is signed off, treat
Apache-2.0 as intended, not as finally determined.

## 8. AI-use disclosure and competition context

**AI-use disclosure:** the competition allows AI tools but requires entrants
to describe how they were used in the write-up. AI assistance was used
throughout this project (design, verification, documentation). The
release write-up carries the description of AI usage; see
[VERIFICATION.md](VERIFICATION.md) (review-method and AI-use sections) and
the G7.02 packet's AI-use disclosure draft. This documentation itself was
produced with AI assistance and is labeled DRAFT for human review.

**Competition context (from the official public pages, rechecked live
2026-12-15 — blog.janestreet.com and the Tiny Tapeout competition page):**

- Deadline: **January 18, 2027, 11:59 pm AoE**.
- Shuttle: **ttihp27a**, March 2027, ~4 designs; winners announced early
  February 2027.
- Allocation: max 8x4 tiles; this design's die boundary matches the official
  8x4 entry exactly (section 5).
- Submission: link to a **public** open-source repository with RTL, tests,
  passing GDS + precheck from the Tiny Tapeout flow; architecture + ISA
  documentation; assembler/toolchain with example programs; verification
  write-up; video optional. Private development until submission is allowed.
- Judging: no fixed weighting; **flexibility (reprogrammability for
  protocols the design was not built for) is primary**; the write-up is
  weighted heavily, including readability.

**Reprogrammability in one paragraph (the primary claim):** the fabricated
silicon contains no hard-wired protocol engines. A protocol is (a) a program
image of row descriptors — scalar operations (GPIO, shift/collect, timers,
compare/branch, wait, end) plus phase pairs that drive/sample pins at
tick-level offsets — plus (b) a per-run pin-policy envelope (which pins may
be driven, open-drain or push-pull, initial state). Adding or changing a
protocol means writing a new program with the assembler and loading it over
the host interface; the silicon does not change. The decode stages, serial
payload engine and phase machine are the fixed substrate; the six baseline
protocols and their extensions are all program content on identical
silicon. The honest limit: a held-out protocol demonstration came back
negative and is disclosed (LIMITATIONS.md L2) — the mechanism claim is
supported by the architecture and the six-program evidence, not by a
demonstrated unknown-protocol run.

## 9. Document map and evidence pointers

| document | role |
|---|---|
| `ARCHITECTURE-OPERATION.md` (this package) | architecture/operation reference: pin contract, frame format, command set, record format, operations, PHASE/SCALAR semantics, serial engine, budgets, STAT fields |
| `TOOLS-EXAMPLES.md` (this package) | tool/example guide: assembler, load procedure, per-protocol examples |
| `VERIFICATION.md` (this package) | verification write-up: claims C1–C11 with evidence, review method, AI-use description |
| `LIMITATIONS.md` (this package) | consolidated limitations (TX16 deferral, held-out negative, screening scope, pads/board uncharacterized, GLS disclosures) |
| `docs/interfaces.md` | working host/pin/external-component contract (source of sections 3–4 of this README and of the operation reference) |
| `docs/operation-config-contract-v1.0-draft.md` | operation/configuration contract, promoted to v1.0 at the G4.07 freeze |
| `docs/architecture-spec-v1.0-draft.md` | architecture specification the operation reference merges |
| `evidence/G4/` | per-protocol reports (G4.01–G4.03), switching safety, budgets, hardening, freeze |
| `evidence/G6/g6-d07v2-run-20261213/` | physical run phys-d07v2-01 evidence (reports, metrics, artifacts) |
| `evidence/G6/g606-precheck-d07v2-2026-12-14/` | official precheck attempts 1–2 |
| `evidence/G6/g606-release-manifest-2026-12-14/` | release manifest of record + external-artifact retrieval instructions |
| `evidence/G6/gls-evidence-d07v2-2026-12-14/` | gate-level simulation evidence subset + disclosures |
| `evidence/tracking/u9-infoyaml-adoption-2026-12-14/` | info.yaml quoted-variant adoption provenance |
| `evidence/tracking/g607-case3-gls-runcard-2026-12-14/` | CASE-3 GLS diagnostic run card + verdict records |

*End of draft README-release.md.*
