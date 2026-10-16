# G1 — Owner review report

> **Owner approval — 2026-10-16:** G1 is approved as a **provisional baseline for G2**.
> See [g1-approval.md](g1-approval.md) for the questionnaire decisions and conditions.
> Resource targets are temporary; detailed timing/electrical/interface proposals
> remain assumptions to test. Material changes need owner review. Pending-approval
> wording in the earlier review text below is historical, not the current status.
> This approval is not hardware verification or public-release permission.

Revision1.1, 2026-10-16. Status: **awaiting your approval** for G1.02–G1.07.
G1.01 is already approved. This report concerns specifications, not a built chip.

| Step | Main result | Why this approach | Effect on completing the Jane Street challenge |
| --- | --- | --- | --- |
| G1.01 — Scope | 28 requirements classified; UART/SPI/I2C baseline retained; stretch deferred | Separate organizer obligations from project choices | Keeps effort focused on programmable hardware and required submission evidence |
| G1.02 — Timing | Precise operating-case tables, source references, allowed input behavior and timing limits | A bit rate alone cannot tell whether communication is correct | Gives each architecture a real timing target and each future test a pass/fail rule |
| G1.03 — Host and pins | A complete pin map, generic program loader and finite preload/run/read sequence | Programming and external support consume real pins and storage; avoid PC refill deadlines | Makes new programs usable on the same fabricated chip without extra hardware resources |
| G1.04 — Budgets | Bounded program/buffer/timer capacity, provisional clock and whole-system area objective | Fairly compare architectures and expose resource costs early | Reduces the risk of a promising simulation that cannot fit or route within 6x4 |
| G1.05 — Verification plan | All 26 Must requirements have planned checks, assumptions, failure conditions and evidence paths | Define what would fail before writing hardware; use independent pin monitors | Creates credible, reproducible evidence instead of unsupported claims of flexibility |
| G1.06 — Reset and faults | Explicit safe startup, image validity, stop, timeout, error and recovery behavior | Partial programs or failed transfers must not cause uncontrolled execution or pin activity | Allows safe repeated reprogramming and useful failure diagnosis on fixed silicon |
| G1.07 — Review | Cross-check the contracts and record remaining risks and evidence limitations | Catch mismatched timing, pin, memory and recovery assumptions before G2 | Provides a coherent requirements baseline for architecture selection |

## Correction included in this review

- **New-protocol evidence:** at least one previously unimplemented protocol
  distinct from UART/SPI/I2C must be selected after hardware freeze and pass
  independent data/pin-timing checks on unchanged hardware and the same generic
  loader. A baseline rate/mode/length variation is not enough. No held-out
  protocol is selected now; this is our evidence method, not an official test recipe.
- **Submission eligibility:** record team/entry identity and explicitly check
  one entry per team before submitting; link the receipt to that entry and commit.
- Current Notion records a later original-FAQ source review. Historical G1 evidence
  is preserved. This correction read that record, not the private email.

These changes correct acceptance coverage, not hardware. Numerical constants
and all workload/electrical limits remain unchanged. See `docs/g1-correction.md`.

## New project choices to approve

1. **Finite transfers:** 1–16 data bytes; UART transmit and receive are separate
   cases. For a combined I2C write/read, both phases together total at most 16.
   SPI remains full-duplex. These limits are not competition-mandated.
2. **No streaming requirement:** preload TX, execute, then read RX. The host need
   not refill buffers during protocol execution. TX and RX capacity are 16 bytes
   each; bounded host framing/snapshot storage is included in area accounting.
3. **Clock and storage exploration:** use 20 MHz ±100 ppm as a provisional G2
   comparison condition; explore 128–256 bytes of program storage. Neither is
   an achieved chip result or a selected ISA/memory technology.
4. **Bounded execution:** 2,000,000-clock run watchdog, nominal 100 ms. Host
   partial-frame/response service timeout is 65,536 clocks, nominal 3.277 ms.
5. **I2C environment:** at most 1 ms stretch per event and 50 ms total stretching
   per transaction. A 22,000-clock SCL wait timeout, nominal 1.1 ms, leaves
   detection margin. This deliberately does not promise unlimited stretching.
6. **Area headroom:** initially aim for total mapped standard cells below 40%
   of available placement area after macro/reservation subtraction. This is an
   exploration objective, not an official rule or proof of routability.

7. **Rate interpretation and peer:** UART local baud error ±0.5%, peer ±1.5%
   with bounded jitter; SPI uses a TI MSP430FR2433 slave timing contract and
   10–11 µs inter-byte gaps; I2C no-stretch rates target 95–100 kHz and 380–400 kHz
   so clock tolerance never exceeds the selected standard maximum. These
   additional operating limits are proposals, not measured performance.
8. **Diagnostics and recovery:** I2C NACK reports a terminal reason, not a byte
   index. An aborted SPI transfer requires peer reinitialization. Protocol
   deadlines start at RUN entry, not buffer preparation. Fast-I2C scheduling
   across input-latency corners remains a specific G2 feasibility test.
9. **Generic loader and safety:** synchronous 4-bit ready/valid host, CRC16
   frames and image commit, generic pin-drive/open-drain masks and an independent
   STOP input. No protocol-specific hardware dispatcher or ISA is chosen.

Exact wire timing, electrical assumptions, framing, state and error tables are
in the detailed documents. Rates still need pad/board characterization before
unconditional external-speed claims. The original G1 source-review limitation is
preserved; the later Notion FAQ review is described above. Architecture fit,
implemented clock, protocol correctness and physical closure need future evidence.

## Files to review

- docs/requirements.md — scope and package index
- docs/workloads.md — protocol timing/environment cases
- docs/interfaces.md — host, pins and external components
- docs/resource-budgets.md — memory/clock/area and risk limits
- docs/verification-plan.md — requirement-by-requirement checks
- docs/reset-recovery.md — safe states, faults and recovery
- docs/g1-decisions.md — detailed reasons and alternatives
- docs/g1-review.md — technical review and evidence
- docs/g1-correction.md — corrected acceptance, source addendum and change impact

## Approval question

Do you approve the G1.02–G1.06 specifications and the G1.07 review as the baseline
for G2, or would you like changes to any step or selected limit?

Approval means the specification is accepted. It does not mean the hardware is
implemented, tested, physically qualified or silicon-validated. No new owner
approval is inferred until you answer. Work remains local-only; nothing pushed.

## Tools used, and what each was for

| Step | Tools actually used | Purpose / limitation |
| --- | --- | --- |
| G1.01 | Notion MCP; Python document checks in project .venv; Git; separate read-only AI audit | Read/classify28requirements, check required fields, save review snapshot. No hardware test |
| G1.02 | Notion MCP; curl; Poppler pdftotext; Python arithmetic/source hashes; separate AI technical review | Obtain primary vendor PDFs, inspect exact tables/revisions, check timing/pull-up/finite-run arithmetic. Failed alternative downloads retained. No protocol simulation |
| G1.03 | Notion MCP; Markdown specification; Python consistency/pin/storage checks; AI cross-review | Define exact host interface, allocated pins, framing and finite buffer service. No host driver or loader RTL run |
| G1.04 | Read-only G0 official reports/configurations; public HTTP source fetch; installed ChipSim help/metadata/config inspection; Python arithmetic/hashes | Establish exact geometry and evidence scope; bound storage/timers/area; check available optional SRAM views. No new synthesis/route; availability is not macro qualification |
| G1.05 | Notion MCP requirement query; JSON/Markdown matrix; project Python validator; AI review | Map26Must plus2otherrequirements to independent checks, failures and evidence. No formal proof or RTL regression |
| G1.06 | Markdown state/error tables; Python cross-document checks; AI review | Check image validity, safe pin states, timeout and recovery consistency. No simulated safety proof |
| G1.07 | Project Python validator; source/file SHA-256 manifests; git diff --check; separate read-only AI review; Notion MCP; Git | Review exact document revision and recorded limitations; preserve local evidence. Publication/commit receipts are recorded separately. User approval still required |

**ChipSim:** installed capabilities and current project targets were inspected.
No new ChipSim simulation/debugger/formal/physical job was used as G1 acceptance.
Its later combined RTL/source+waveform view remains useful after hardware is
implemented and frozen; it cannot authenticate organizer rules or prove analog
pad behavior. Existing user-edited RTL/test/config was not run or changed.

**Other tools:** VS Code was used earlier to open the G1.01 files at the user's
request, not to verify hardware. Notion MCP supplies project control records;
Git supplies local artifact history. AI assistance is disclosed and is not
independent human certification.
