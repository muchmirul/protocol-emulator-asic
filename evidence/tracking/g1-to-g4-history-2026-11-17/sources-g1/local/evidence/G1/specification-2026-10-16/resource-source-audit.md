# G1.04 source and physical-resource audit

Audit date: 2026-10-16. Prepared for parent integration into the G1 specifications.
Read-only inspection and document arithmetic only. This is not a new implementation,
physical-flow run, requirement verification or independent human sign-off.

## 1. Task acceptance and decision boundary

Read `/tmp/g1-context/G1.04.json` first: G1.04 asks for declared memory exploration
limits and timing targets, no invented achieved clock/pad numbers, and a resolution
path for every blocker. Also read D02 rev 0.1, D07 rev 0.1, D09 rev 0.1 and D05
rev 0.1 (the latter is stored as `D04.json`), the approved G1.01 scope snapshot,
G0.06/G0.07 final records, and the exact archived physical reports.

The central requirement remains new digital protocols on unchanged fabricated
silicon. The decisions below bound resources; they do not choose a CPU/PIO/hybrid,
ISA, memory primitive, or dedicate fixed UART/SPI/I2C hardware. A candidate must
show all baseline programs and the later held-out case can fit its finite image,
state, timing and pin limits. Supporting three named examples is not sufficient
proof of generality or arbitrary-protocol support.

Decision classes are deliberately separate:

- **External obligation:** current 6x4 CMOS5L/official flow, eventual open source,
  post-fabrication new-protocol capability, public January 18, 2027 deadline.
- **Selected project exploration target:** 20 MHz ±100 ppm supplied clock;
  128–256-byte image capacity; TX16/RX16; finite transfer contracts and watchdogs.
- **Engineering objective:** initial mapped standard-cell area at most 40% of
  available placement area, with physical calibration before architecture selection.
- **Evidence:** G0 counter artifacts only; no candidate area/timing result exists
  in this audit. No executable RTL/config/test constant was changed.

## 2. Fresh official-source audit

Fresh HTTP GET returned 200 for
<https://blog.janestreet.com/protocol-emulator-asic-competition/> on 2026-10-16
at approximately 03:14 UTC. Published date remains September 10, 2026.
The downloaded HTML is byte-identical to the archived G0 announcement:
`389adfe7e65538c947f03d11915eafb5816ee1138fba6091af7c840d2d5caeab` SHA-256.
The page does not provide a numbered revision. HTTP Last-Modified is recorded but
is not treated as a substantive rule-change date.

Exact source headings and decisions:

| Public section | Observed text/basis | Decision and reason |
| --- | --- | --- |
| **The challenge** | New protocols after fabrication, within timing/I/O constraints; UART/SPI/I2C first | Preserve programmability invariant; these protocols do not impose the project's selected rates. |
| **The rules — Process** | IHP 130 nm CMOS5L; CMOS5L Verilog template; `info.yaml` 6x4 | Bind current work to official CMOS5L and pinned 6x4 flow. |
| **The rules — Area** | Current maximum 6x4; 8x4 only a possibility and future page/email update | No 8x4 dependency or claimed authorization. No need to wait for 8x4 to complete 6x4 G1 scope. |
| **The rules — Deadline** | January 18, 2027 | Date confirmed; no cutoff time/time zone in public text. January 11 is internal, not official. |
| **How much fits?** | Approximate 200×150 µm/tile, about 0.7 mm², about 1K cells/tile; run synthesis then place/route | These are rough explanatory estimates, not exact usable area or guaranteed 24K-cell capacity. Use pinned geometry and actual flow metrics instead. |
| **How much fits?** | SRAM can be more area-efficient; links to a prior Tiny Tapeout SRAM example | SRAM is an optional supported exploration route, not a required or prequalified memory choice. |
| **Sign-up** | Final submission form will be added closer to deadline | Form and precise cutoff remain explicit release follow-up, not silently completed. |

Source files: `/tmp/g1-resource-sources/official-announcement-2026-10-16.html`,
`.txt`, and `official-announcement-metadata.json`. The freshly fetched linked SRAM
example is saved as `ttihp0p2-sram-example.html` and `.txt`. That example is
<https://www.tinytapeout.com/chips/ttihp0p2/tt_um_urish_sram_test>, headings
**How it works**, **How to test**, **User feedback**; it describes a 1024×8 SRAM
controller on an earlier shuttle. It is not current project qualification.

No private email/mailbox was accessed. Existing private-FAQ-derived pin/electrical
statements remain carried-forward with the provenance limits already in G1.01.

## 3. What G0.06/G0.07 actually establish

Authoritative terminal record:
`evidence/G0/completion-2026-10-15/counter-physical/build-result.json`, not the
historical launch status in `run-inputs.json` or interim language in
`allocation-freeze.json` / `precheck-result.json`. The terminal README explicitly
resolves those historical status fields.

- Physical input commit: `6f22d96445b39cd1219c078c23bcadcef41b12ae`.
- Counter fixture only: eight state flip-flops. No program RAM, loader, protocol
  core or future memory capacity qualified.
- Hardening: 80 stages, exit 0, 1631.413 s; final routing DRC 0, Magic DRC 0,
  LVS 0. Final GDS/LEF byte-identical to prechecked artifacts.
- Official pinned precheck: 9/9 tests, no failure/error/skip, exit 0,
  723.102 s; split-runtime official Python checks plus exact Nix-pinned CLIs in
  Docker, not native CI `nix-shell`.
- Highest captured container kernel memory peak 2,025,123,840 bytes. Five-second
  sampling retained the kernel peak-to-date; final unsampled seconds may differ.
  This is not wrapper RSS and not future protocol-flow peak-memory qualification.
- Three nominal RC timing corners: fast 1.32 V −40°C, typical 1.20 V 25°C,
  slow 1.08 V 125°C. Overall setup/hold violations 0 under the generic 20 ns SDC.
  Overall worst setup slack 14.558859 ns; hold 0.221757 ns.
- The archived `timing-interpretation.md` explains the displayed clock-report bug
  and register-to-register setup `Infinity`/N/A summary-selection artifact.
  It does **not** supply a finite register-to-register setup slack or Fmax.
- Fixture metadata/testbench ran 100 kHz; generic physical 20 ns constraint was
  retained upstream. Neither qualifies 20 MHz protocol logic or pad speed.

Pinned inputs:

| Item | Pinned value |
| --- | --- |
| Official template | `b86a2a781484bcab7ba522dc5de540086695a430` |
| Tiny Tapeout support tools/precheck source | `d66cf179e7bc4d296362ab7e2e3b344dc3c4f665` |
| IHP PDK | `2bbec755dc67ca3db0261c3d6163e15735d66710` |
| LibreLane | `3.1.0.dev3` |
| Container | `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` |
| Precheck tools | KLayout 0.30.4; Magic 8.3.568 |
| Allocation/layer limit | 6x4; Metal4 routing maximum |
| Existing placement-density setting | `PL_TARGET_DENSITY_PCT=60`; unchanged |

Read-only SHA-256 recomputation matched the G0 completion manifest for six key
artifacts: terminal result, final metrics, GDS, LEF, final netlist and final SDC.
Record: `/tmp/g1-resource-sources/g0-artifact-hash-audit.json`.

The current working `info.yaml` and `chipsim.design.json` name a P2 core with
`pe_core.v`, `pe_boot.v`, `pe_pmem.v`; the current generated `src/user_config.json`
still lists only `project.v`. They are not the G0 input snapshot and were not run
or changed. This is a later configuration-coherence review item, not evidence
that the new hardware passed G0 or a reason to overwrite user work.

## 4. Exact geometry, actual use, and headroom objective

Primary evidence: final `metrics.json`, `reports/resolved.json`, and pinned
`tt/tech/ihp-sg13cmos5l/def/tt_block_6x4_pgvdd.def` at the support-tools revision.

| Quantity | Value | Interpretation |
| --- | --- | --- |
| Outer DIE_AREA | `(0,0)` to `(1289.28,710.64)` µm | 916,213.9392 µm² = 0.9162139392 mm² fixed macro outline; not usable logic area. |
| Core bbox | `(2.88,3.78)` to `(1286.4,706.86)` µm | 1283.52×703.08 µm; 902,417.2416 µm² exact arithmetic; metrics round to 902,417. |
| Placement rows | 186 `CoreSite` rows | Geometric row availability only, not a routed-capacity claim. |
| Counter synthesis area | 774.7488 µm² / 55 cells | Eight sequential cells; not scalable architecture evidence. |
| Final non-filler stdcell area | 1130.37 µm² | Includes actual placed logic, CTS and repair buffers for this fixture. |
| Final reported stdcell utilization | 0.0012526 fraction = 0.12526% | Counter-only; does not prove the remaining percentage can all be usefully filled. |
| Final filler area | About 901,287 µm² | `design__instance__area=902417` includes filler; do not confuse it with logic area. |

**Selected early screening objective:**

`A_available = A_core − area(union of macro footprints, macro halos and other placement blockages within core)`

`A_mapped_standard_cells_total <= 0.40 × A_available`

The total includes execution core, image implemented as standard cells, both
buffers, loader/CRC/staging, status, synchronization, reset/validity, timer and
watchdog/control overhead. Count all mapped standard-cell logic, not just the
core. Do not double-subtract overlapping blocked areas. With no macros/blockages,
the exact illustrative ceiling is **360,966.89664 µm²**, or 360,966.8 µm² using
the flow's rounded 902,417 µm² metric. If macros are used, subtract their actual
nonoverlapping reserved placement region first and list macro area separately.

Reason: reserve space for routing, CTS, repair and iteration before architecture
selection; avoid spending all apparent cells on the first core proposal. This is
an initial G2 comparison objective, not achieved capacity, a timing guarantee,
a mandatory competition limit, or an automatic disqualification rule. A candidate
that misses it needs measured placement/routing plus explicit trade-off review,
not silent rejection or silent weakening of the scope. Keep existing placement
configuration unchanged; the 60% placement-density setting is not this 40%
objective and is not measured utilization.

## 5. Agreed bounded exploration envelope

The following values were coordinated with the parent and protocol/host workers.
Final `/tmp/g1-context/FINAL-COORDINATION.txt` (2026-10-16 03:21 UTC) was read
after delivery and matches this report: combined I2C TOTAL16, aggregate50ms,
RUN2Mcycles/100ms,20MHz±100ppm. It overrides historical queued suggestions.
They are new G1 project choices, not statements extracted from an external
standard and not implemented or measured constants. All new specifications are
READY FOR OWNER REVIEW only; no new approval or Done status is claimed.

| Resource/limit | Selected exploration value | Reason / qualification required |
| --- | --- | --- |
| Allocation | 6x4 hard boundary | Current public rule; 8x4 unnecessary and unauthorized dependency. |
| Supplied clock | Nominal 20 MHz, ±100 ppm (19.998–20.002 MHz) | A conservative common comparison point; external source accuracy is an environment requirement, not a measured result or guaranteed maximum design clock. No PLL implied. |
| Image storage | Candidate capacity 128–256 bytes; transport maximum 256 | Forces finite loaded-program budget without selecting ISA width. Candidate capability reports actual capacity; one 256-byte image is not required to fit a 128-byte candidate. Same baseline workloads must fit each candidate's declared capacity. |
| Runtime buffers | 16-byte TX plus 16-byte RX | Preload before RUN, read afterward; avoids any unbounded host-service assumption during hard-real-time activity. No indefinite streaming claim. |
| Host request/reply staging | Up to 24 bytes request and 24 bytes response snapshot | Budget atomic CRC-validated framing and stable status readback. Can share inactive storage only with an explicit ownership/lifetime proof that preserves semantics. |
| Total payload/staging bits | 1664–2688 bits before additional state | 128–256 image +32 buffer +48 staging bytes =208–336 bytes. Not all architecture state, and not a measured area estimate. |
| Short delay/capture counters | 16-bit exploration allowance, max unsigned value 65535 | Covers baud/pulse intervals and 22,000-cycle stretch wait; instruction encoding/register organization remains open. |
| Independent RUN watchdog | 2,000,000 active clock cycles, nominal 100 ms; minimum 21-bit count capacity | Prevents an invalid/hung program from driving forever. Must remain effective if execution stalls or loops; do not implement solely as a cooperative firmware loop. |
| I2C per-stretch environment bound | ≤1 ms; controller SCL-high wait deadline 22,000 cycles, nominal 1.1 ms | Separates legal peer behavior from detection/rise/synchronization margin. 15 bits minimum count capacity; a 16-bit implementation allowance is sufficient. |
| I2C cumulative stretch | ≤50 ms over a transaction | Explicit environment restriction, not necessarily an added hardware timer. Individual ≤1 ms stretches do not imply all combinations are admitted. |
| I2C finite transaction | Combined write+read total ≤16 data bytes; each present phase ≥1; at most two address bytes | At most 162 byte/ACK SCL pulses, not an unlimited transfer. TX/RX buffer capacities can each be16 without requiring a32-byte combined workload. |
| I/O | 8 input+8 output for proposed synchronous host, 8 bidirectional protocol pins; clock/reset separate | Preserve all8uio for new protocols; exact pin/lifecycle semantics belong to host contract. No pad speed/electrical qualification inferred. |

Timer arithmetic at the selected clock tolerance:

- Nominal tick: 50 ns; actual 49.9950005–50.0050005 ns.
- 1 ms is 20,000 nominal ticks; 20,002 ticks at the fastest permitted clock.
- 16-bit value 65535 represents 3.27675 ms nominal,
  3.276422–3.277078 ms over the supplied-clock tolerance.
- 22,000-cycle stretch deadline: 1.099890–1.100110 ms.
- 2,000,000-cycle watchdog: 99.990001–100.010001 ms. Thus “100 ms” is nominal,
  not an exact wall-time upper bound. A later requirement for an absolute maximum
  must derive count from the slow-clock bound and reopen the timed contract.
- 21 bits suffice because 2,000,000 < 2^21. Earlier 22-bit/200 ms suggestions are
  superseded. A 16-bit raw timer cannot represent the RUN watchdog.
- A 65,536-cycle host-service/START-response deadline is implementable by 16-bit
  overflow detection or wider state; it cannot be represented as an ordinary
  unsigned16 value. Exact count/expiry priority must be specified and checked.
- 1 MHz SPI offers only 20 nominal core cycles/bit,10 per half-cycle, before
  accounting for input synchronization, memory, branch and output latency.
  115200baud offers approximately173.611 nominal cycles/bit. These are budgets,
  not proof that a candidate meets them.
- I2C minimum pulse durations must be rounded against **fastest** clock, and
  latest input-response deadlines checked against **slowest** clock. Include
  pad/board delays, synchronization, instruction fetch/branch costs and stalls.
  Exact event schedules and transfer completion arithmetic belong to G1.02.

No requirement that all counters be separate registers is imposed. Sharing,
prescaling or wide arithmetic is permissible if concurrency and deadlines remain
provable. Resource reports must include the cost instead of hiding it. All
programs, metadata, PC/branch validity, CRC, buffer indices, flags and reset-safe
output masks consume space beyond the listed payload bits.

## 6. Memory options: concrete available paths, no premature selection

Public permission does not establish integration. The installed PDK's `SOURCES`
file identifies `IHP-Open-PDK 2bbec755dc67ca3db0261c3d6163e15735d66710`.
Read-only directory inspection found Verilog, LEF, GDS, CDL and three Liberty
views for two potentially useful small macros:

| Optional macro | Logical capacity | LEF footprint | Datasheet revision/source |
| --- | --- | --- | --- |
| `RM_IHPSG13_1P_64x16_c2` |128 bytes|236.8×64.36 µm =15,240.448 µm²|Installed `libs.ref/sg13cmos5l_sram/doc/...txt`, generated July30,2026; **Name/Size**, **Introduction**, **Macro Interface Signal List**; exact SHA in audit JSON.|
| `RM_IHPSG13_1P_256x8_c3_bm_bist` |256 bytes|236.8×74.1 µm =17,546.88 µm²|Same pinned tree, generated August27,2025; same named sections and **Operation Tables**.|

Both documents state one-cycle data access and mandatory `*_DLY` tied to1.
These are integration requirements if the macro is selected, not project ISA
requirements. Macro view presence alone does not validate byte-write policies,
read-during-write, power-up contents, BIST ties, reset behavior, LEF obstruction
compatibility, supply connections or physical timing. Macro footprints exclude
halos, wrapper logic and routing reservation. SRAM fast Liberty views here use
−55°C whereas the G0 standard-cell run used −40°C; a reviewed compatible corner
configuration is required, not a silent filename substitution.

Resolution path: keep a standard-cell storage implementation as a bounded
candidate; independently qualify an optional macro through an isolated harness
with exact views/power/control ties, read/write/latency tests, synthesis, all
required physical/prechecks and corner-specific timing before depending on it.
Compare full implementation cost including buffering and wrappers on common
workloads. If macro integration fails, choose a qualified standard-cell capacity
within128–256B or review architecture; do not promise unavailable SRAM or expand
to8x4. If no candidate fits the baseline at128B, revise instruction/storage design
or perform an explicit scope/architecture review rather than declaring completion.

Availability-only record: `/tmp/g1-resource-sources/sram-availability-only.json`.
No macro was simulated or hardened in this audit.

## 7. ChipSim and cheap document checks

Inspected installed CLI symlink `/home/dev/.local/bin/chipsim` ->
`/home/dev/chipsim/scripts/chipsim.mjs`; package version0.3.0, checkout HEAD
`4ff9c04e256f17fad19e149548b9da44ba25f910`. This identifies the observed source,
not a claim that all working files equal that commit. `chipsim --version` is not
supported (reported “Unknown option”); version comes from package metadata and
`chipsim agent help` JSON. CLI help was exercised, not a hardware job.

**Useful for G1 document work:** `chipsim agent prepare PDF --out NEW_DIR` can
preserve exact original bytes/hash and one-based PDF-page text; `search`/`page`
permit bounded retrieval. `agent check` can validate an explicitly authored
bounded model and quoted provenance. Matching source text proves a quotation,
not the correctness/completeness of its interpretation. G1 traceability/field
coverage/arithmetic checks are ordinary document checks; a ChipSim green status
must not stand in for organizer-rule acceptance.

**Limits:** installed exact-fingerprint automatic profiles cover74HC595,
PCA9555,TCA9534 and ESP32-C6 GPIO/PCNT, not UM10204 or this project. Generic table
support does not turn any arbitrary protocol manual into a validated complete
model. No current protocol model, source-contract-to-RTL equivalence or pad
physics checker is configured for this project. `chipsim.design.json` provides
only cocotb simulation and HDL debugging targets; no document-validation target
is declared. Its debug project still names the counter harness while the current
simulation manifest names uncommitted P2 sources. Do not launch it as if it were
a coherent frozen G1 implementation.

When future RTL is deliberately frozen and tested, ChipSim can retain native
cocotb artifacts and support the user's preferred combined RTL/source+waveform
review. The instrumented HDL harness and cocotb acceptance run remain distinct.
Official physical hardening/precheck remains a separate flow; G0's combined
counter debug does not validate protocol contracts or capacity.

Native tools observed available: `/usr/bin/pdfinfo` and `/usr/bin/pdftotext`,
both Poppler24.02.0; `/usr/bin/curl`; Node22.23.2 via installed CLI path;
project `.venv/bin/python`3.11.16. A cheap probe through that project interpreter
confirmed `yaml`, `markdown_it`, JSON and XML parsing availability. No dependency
was installed. Cheap G1 checks can parse JSON/YAML/Markdown tables, confirm unique
requirement IDs and nonempty evidence/owner fields, recalculate finite counters
and buffer bounds, compare source hashes, and validate local links. They must
report “document consistency”, not simulation or hardware verification.

## 8. Prioritized unknowns and closure paths

| Priority / item | Can G1 proceed? | Concrete closure and ownership boundary |
| --- | --- | --- |
| Baseline rates/pins/tolerance/transfer/timeout semantics | Only after exact G1.02/G1.03/G1.06 contracts agree | Parent/project owner reviews common constants and state transitions before G1 sign-off. No remaining implicit timing or host-service assumption. |
| Actual candidate fit and max clock | Yes, as bounded G2 experiment, not achieved capacity | Architecture owner maps at least3 candidates on identical finite workloads; measures image size and worst-case cycles, then synth/route20MHz-equivalent constraints with corners and explicit I/O assumptions before G2 selection. If none work, optimize or review target; do not inherit counter slack. |
| Actual128–256B image sufficiency | Yes, explicit candidate test | Assemble baseline programs with exact ISA/config and report byte sizes plus state/timing. Fix a physical capacity at architecture freeze; later protocols must fit that same capacity. |
| SRAM integration | Yes only if optional/nonblocking | Memory owner validates available exact macro or qualified flop alternative before architectural dependence (G2.05). No empty “SRAM TBD” capacity promise. |
| Unknown pad/board electrical delays/rise/slew/load | Conditional digital targets only | I/O owner obtains official characterization or performs permitted hardware measurement at defined loading; include PCB/pull-up/level translation in G1.03. Before unconditional external-speed claim, demonstrate pin-level timing/electrical limits; otherwise label external-speed claim conditional or narrow it. Internal STA cannot waive invalid protocol behavior. |
| 8x4 | Not a blocker while hard-bound6x4 | Owner rechecks public authorization and complete official build only before proposing an upgrade. No present dependency. |
| Exact cutoff/time zone/final form | Not G1 architecture blocker | Project owner checks official page/update before release plan freeze and again before G7.05; retain internalJan11 target. No private email access assumed. |
| Independent human review | Explicit limitation | Owner seeks a named consenting reviewer at architecture/physical/release gates; AI/self-review stays labeled and does not invent approval. |
| Current P2 RTL/config divergence | Not evidence for this document-only task | Owner preserves work and later freezes a coherent manifest/source/config/test set, reviews generated-config lists, then reruns affected checks. No user changes overwritten. |

A permissible external constraint is a clear, finite condition that bounds the
claim (clock±100ppm; load/pull-up contract;≤50ms cumulative stretching). It is not
permission to waive official DRC/LVS/precheck, omit the host contract, call an
unimplemented design verified, or depend on unknown area/clock capacity. G1 can
complete an honest bounded specification while G2/G5/G6 implementation evidence
remains not run; it cannot approve unconditional electrical-speed claims using
counter evidence.

## 9. Audit result and assumptions changed

G1.04's documentation output is now specified for integration: concrete memory,
clock, buffer/timer limits, exact physical geometry, an objective headroom rule,
and owned resolution paths. The parent must review consistency and disposition;
this child does not set Notion task status or approve the gate.

Newly selected **document assumptions**:20MHz±100ppm;128–256Bimage;TX16/RX16;
up to24+24Bhost staging;16-bit short-timer allowance;2M-cycle independent RUN
watchdog (21bitsminimum);22k-cycle SCL wait;≤50ms cumulative stretch environment;
40% mapped-standard-cell objective. Final combinedI2Cdata≤16 is from coordinated
G1.02, not derived from buffer sum. Superseded explorations20MHz±0.1%,200msRUN,
22-bitminimum and50%area are **not** final values.

No tracked file, executable RTL/config/test, Notion item or git state was modified.
Only `/tmp` report/source-audit files were written. No uncommitted hardware,
expensive physical flow, protocol test or formal proof was run. Hardware
verification state is unchanged.
