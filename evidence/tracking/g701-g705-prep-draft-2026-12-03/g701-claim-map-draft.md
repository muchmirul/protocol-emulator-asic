# G7.01 draft — documentation and claim map (2026-12-03)

**Draft for G7.01 ("Complete architecture and user documentation", card
<https://app.notion.com/p/3f8c71b601838143acf5d42467d493f8>, P0, gate-critical, Status
Backlog, dependency G6.07).** Card body: "Update existing working documents rather than
inventing a new specification after implementation. Include what the chip implements and
what external hardware/software supplies." Acceptance: "Documented instructions match
the release; all claimed modes/rates identify evidence and assumptions; architecture
rationale and limitations included." Output: "Release README, architecture/operation
reference, tool/example guide and verification write-up." Paper-only preparation; **not**
a G7.01 closure, no gate/status change.

## 1. Existing working documents (the update targets, per the card body)

| document | frozen/pinned identity | role in the release |
|---|---|---|
| `README.md` (repo root) | current; warns `src/` is the G0 counter scaffold — do not run/package the root scaffold | to be replaced/updated for the release (release README is a G7.01 output) |
| `docs/interfaces.md` | sha256 `fce995ad…` (G1.03 host/pin/external-component contract, owner-approved 2026-10-16 provisional baseline; wire revision 1; STAT run_ticks [100:80]) | source of the pinout + external hardware/software boundary (nibble ui/uo/uio contract) |
| `docs/operation-config-contract-v1.0-draft.md` | sha256 `501a9b6e…` — **promoted to v1.0 at the G4.07 freeze** (content unchanged) | the operation/configuration reference core |
| `examples/g2-connected-model/candidate-c/ASSEMBLER.md` + `assemble.py` | `e5caf894…` / `2a4aa29d…` (pinned operation/assembler format reference at the freeze) | tool/example guide core |
| `docs/verification-plan.md` | current (REQ-026 review requirements at :288-301; REQ-005/007/D08 at :120-142) | source structure for the verification write-up |
| Per-WP reports | G4.01-G4.06, G5.01-G5.04 evidence dirs (reports + manifest.sha256 per WP) | evidence base for the claim map (section 2) |

## 2. Claim map (claim -> evidence -> carrying document -> gap)

| # | release claim (candidate) | evidence of record | carrying document today | gap |
|---|---|---|---|---|
| C1 | UART TX/RX 16-byte protocol execution | G4.01 (10/10 PASS, B16 stack; behavior carries to B17 per G4.05 C2), G4.05 per-row closure (recon-uart-*.json) | G4.01 report | user-facing protocol description in the operation reference |
| C2 | SPI mode 0-3, 16 B and all-256 B | G4.02 (8/8 PASS), G4.05 (recon-spi-*.json) | G4.02 report | user-facing modes/rates table with assumptions |
| C3 | I2C 100/400 kHz write+read, NACK, repeated start, stretch, stretch-timeout, recovery | G4.03 (10/10 PASS), G4.05 (recon-i2c-*.json) | G4.03 report | user-facing modes/rates table with assumptions |
| C4 | Loader/STOP switching safety (interrupted loads, invalid requests, busy runs) | G4.04 B17 (6/6, 620 frames, 25 terminals), G5.04 (12/12 full matrix; REV-2 5/5; data-gap + order-count checkers) | G4.04 work-report-b17.md, G5.04 records | summary in the verification write-up |
| C5 | Budget closure: per-row zero-delta, 3188/3188 response budgets, 15/15 exact | G4.05 (b17-reverification.json, recon-*.json EXACT) | G4.05 report + reconciliation | one-page summary with the exact recon files |
| C6 | Physical screening: 72/72 steps, 0 flow errors, DRC/LVS/antenna clean, 0 setup/hold violations at 3 corners, 69.2233% util, 11h45 walltime | G4.06 checkpoint-report.md + run-artifacts.json (phys-01) + retained report copies | G4.06 checkpoint report | **scope-limited wording**: screening, not release sign-off; no pad/board; REQ-020 labeling (Synthesized) |
| C7 | PPA baseline 69.2233% @ 20 MHz (frozen) | freeze-decision-20261119.md (D1/D2/D3 dispositions) | freeze decision | limitations section (D1 +3.112 ns, D2 18 max-slew flags, D3 objective retired) |
| C8 | 256 B / 16-row image, 20 MHz nominal, wire revision 1, STAT run_ticks [100:80] | interfaces.md + operation-config-contract v1.0 + freeze-manifest existing_constants | interface/contract docs | carry into the release README/reference |
| C9 | Post-fabrication reprogrammability (challenge invariant) | architecture (loader/record engine) + C1-C5 evidence | interfaces.md + operation reference | **held-out demonstration incomplete — see C10; the invariant claim must be stated with the G5.05 disclosure attached, not as a demonstrated result** |
| C10 | Held-out protocol execution | **NONE — G5.05 qualified-negative** (DS18B20 + JTAG attempts retained; no qualified held-out image; stop at `6e7b7a1`; SAN52 single-RUN fit NEGATIVE, modeled RX advisor-qualified) | G5.05 records (reselection-2026-12-02/) | **disclosure, not a claim**: the release must disclose the negative held-out record (G5.07 acceptance: "unknown/conditional results disclosed") |
| C11 | G3 provenance chain | **G3 owner acceptance + CD-1/CD-2 sign-off not evidenced locally** (g3-owner-receipt-review-2026-11-21) | tracking report | owner-only disclosure or supplied records (crosswalk section 2) |

## 3. Documents to produce/update in the actual G7.01 (checklist)

1. **Release README** (new): what the chip is, the nibble pin contract (ui/uo/uio +
   ena/clk/rst_n), what the host supplies (program images, peer behavior), what
   external hardware is needed (the board/peer per the TT context), exact release
   commit + tag, license, AI-use disclosure pointer.
2. **Architecture/operation reference** (update `interfaces.md` +
   `operation-config-contract` v1.0 into a user-facing reference): record format,
   operations, PHASE/SCALAR semantics, serial engine, budgets, STAT fields — matching
   the release (acceptance: instructions match the release).
3. **Tool/example guide** (update from ASSEMBLER.md + assemble.py + the 15 baseline
   golden programs): how to assemble a program image, how to load it, per-protocol
   examples (UART/SPI/I2C), expected terminals.
4. **Verification write-up** (new): C1-C5 evidence summary with exact file links and
   the scope of each (simulated vs physical), C6 screening scope, C10 disclosure,
   C11 provenance disclosure; the review method per REQ-026 (actual recorded
   reviewer/disposition; self-review labeled if independent reviewer unavailable; AI
   must not impersonate a human or certifier).
5. **Limitations section** (new, consolidated): TX16 deferral (image-specific 16-row
   structural blocker, not an impossibility proof); C10 held-out negative; C11 G3
   sign-off gap; C6 screening scope; pad/board uncharacterized; D1/D2 characteristics.
6. **Public/private split**: the public release carries the docs above + tools +
   examples + passing physical artifacts; it must NOT carry private commit refs,
   internal gate status, Notion links, local paths, email contents, credentials or
   unrelated project notes (G7 entry rule). The sanitized public progress branch
   (`qwen/progress-review`) is a separate channel and is not the submission.

## 4. Non-claims

- Draft map for preparation; G7.01 remains Backlog; no document above was published;
  no gate change, execution, board, or submission. Claims C1-C11 are candidates for the
  release text, each bound to the cited evidence; none is a new result.
