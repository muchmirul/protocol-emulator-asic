# G7.02 Packet E — privacy / sensitive-data scan (RE-RUN on final tree state, 2026-12-15)

**Scope: DRAFT ONLY — drafts-for-review.** The 2026-12-03 draft packet's
findings (section 6) are a snapshot of the release-candidate directories at
that date; this packet RE-RUNS the scan on the final tree state (HEAD
`c9d4799f`, working tree at scan time; tracked-file scans via git grep).
Method: per-class regex scan of the G7 doc set + board plan + manifest files
(the task scope), plus tree-wide git grep for emails/keys/Notion links as
zero-hit confirmation. The G7 docs were drafted public-safe — this packet
verifies that rather than assuming it.

## 1. Scan specification (refreshed from the draft E.1)

Pattern classes scanned (case-insensitive where noted):

1. Notion URLs (`notion.so`, `app.notion.com`)
2. session/agent identifiers (UUID shapes, `agentmsg_*`, "session <hex>")
3. email addresses
4. absolute local paths (`/home/<user>/`)
5. chipsim internal refs (cache paths, `chipsim.design/lock/feedback` files)
6. `muchmirul` handle occurrences
7. key/token shapes (`ghp_*`, `xox[baprs]-*`, `AKIA*`, PRIVATE KEY blocks)
8. private repository names (`protocol-emulator-asic-qwen/-g3-physical/
   -experiment-qwen/-submission-progress`)
9. bare `chipsim` mentions (manual review of context)

## 2. Results — G7 doc set + board plan + manifest files (scanned 2026-12-15)

### 2.1 CLEAN — zero hits on all 9 classes

| file | result |
|---|---|
| `evidence/G7/g701-release-docs-2026-12-15/README-release.md` | CLEAN |
| `evidence/G7/g701-release-docs-2026-12-15/ARCHITECTURE-OPERATION.md` | CLEAN |
| `evidence/G7/g701-release-docs-2026-12-15/VERIFICATION.md` | CLEAN |
| `evidence/G7/g701-release-docs-2026-12-15/LIMITATIONS.md` | CLEAN |
| `evidence/G7/g701-release-docs-2026-12-15/TOOLS-EXAMPLES.md` | CLEAN |
| `evidence/G7/g701-release-docs-2026-12-15/MANIFEST.sha256` | CLEAN |
| `evidence/G7/g704-board-plan-2026-12-15/BOARD-BRINGUP-PLAN.md` | CLEAN (only two PUBLIC organizer URLs: `https://blog.janestreet.com/protocol-emulator-asic-competition/` and `https://tinytapeout.com/competitions/jane-street-tt-protocol-emulator/`) |
| `evidence/G7/g704-board-plan-2026-12-15/MANIFEST.sha256` | CLEAN |
| `evidence/G6/g606-release-manifest-2026-12-14/release-manifest-v1.4-clean-checkout.sha256` | CLEAN |
| `evidence/G6/g606-release-manifest-2026-12-14/clean-checkout-validation-v1.4-output.txt` | CLEAN |
| `evidence/G6/g606-release-manifest-2026-12-14/sidecar-check-output.txt` | CLEAN |
| `evidence/tracking/u9-infoyaml-adoption-2026-12-14/info.yaml` | CLEAN |

Notes: the word "session" appears in the G7 docs only in its design-contract
sense (enable/selection session; reset-admitted session) and in VERIFICATION.md's
deliberate AI-use description ("AI technical reviewer session"); no agent or
session identifiers. No URLs at all in the five G7 docs. Zero `chipsim`
mentions in all scanned files.

### 2.2 HITS — internal tracking artifacts; public variants need the §3 scrub

| file | hits (class: count) | details |
|---|---|---|
| `evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json` | Notion URL: 1; UUIDs: 3; `agentmsg_*`: 1; absolute local paths: 27 unique; private-repo name (`…-g3-physical`): 26; "session <hex>": 3 | Notion hit = the task-card URL in the `task` field; UUIDs = worker/delegated-session and job ids in `created_by` and run provenance; paths = physical-tree flow/deck/run locations |
| `evidence/G6/g606-release-manifest-2026-12-14/external-artifacts.md` | absolute local paths: 2; private-repo name: 2 | canonical-GDS retrieval path + GLS run-dir pointers |
| `evidence/tracking/u9-infoyaml-adoption-2026-12-14/provenance.md` | UUIDs: 2; `agentmsg_*`: 1; absolute local path: 1; private-repo name: 1 | approval-request id + delegated session id + historical-pin source path |

### 2.3 Tree-wide zero-hit confirmations

- Email addresses: **none found** in any tracked file outside `evidence/`
  (`git grep`), and none in any scanned file above. The draft's 2026-12-03
  finding (none in release-candidate directories) still holds.
- Key/token shapes (`ghp_*`, `xox[baprs]-*`, `AKIA*`, PRIVATE KEY blocks):
  **none found** in any tracked file.
- Notion links tree-wide: 79 tracked files carry them (internal process
  docs — excluded from release by Packet A §2.2). Two of them sit inside
  release-adjacent evidence scopes: `evidence/G4/g404-switching-2026-11-17/
  PROGRESS.md` and `evidence/G5/g502-formal-2026-11-19/review-2026-11-21/
  review-gate.md` — exclude these two files from the packaged harness dirs
  (or scrub), disposition recorded at packaging time.
- `muchmirul` handle: **zero hits in the scanned set.** Occurrences remain
  only in root G0-scaffold files (`info.yaml` top-module name, `src/
  project.v`, `test/*.v`, `scripts/check.py`, some G0 docs) and in the
  2026-12-03 draft history — all excluded from the release by Packet A §2.2.
  The release top-module name is `tt_um_g3_c128_256` (no handle). Owner may
  still decide the handle question at release-identity confirmation (carried
  from the draft).
- Private email content: none copied into any public doc (the draft's
  mail.google.com warning carries; organizers' FAQ is cited by public URL
  only — verified: the two URLs in the board plan are the public blog +
  competition page).

## 3. Scrub list for the public variants (actions at packaging time)

1. `release-manifest.json` (public variant): remove the `task` card URL;
   replace session/agent/job UUIDs with role descriptions ("producing worker
   session", "independent validation run"); replace physical-tree absolute
   paths with repo-relative retrieval pointers per external-artifacts.md;
   replace the private physical-repo name with "the local physical-tree
   workspace". Keep all hashes, verdicts and dispositions (they are the
   value of the manifest).
2. `external-artifacts.md` (public variant): replace the two absolute paths
   with neutral descriptions ("local physical-tree workspace; retrieval
   authorized by owner") — keep pins, sizes and verification steps.
3. `provenance.md` (public variant, U9): replace the approval-request
   `agentmsg_*` id and delegated-session UUID with "owner-delegated technical
   review (decision D-20261214-u9-infoyaml-adoption)"; replace the historical
   pin's source path with "the physical-run flow project (local)". Keep both
   sha256 pins, the two-line diff description and the submission-packet
   requirement.
4. Packaged harness dirs: exclude `evidence/G4/g404-switching-2026-11-17/
   PROGRESS.md` and `evidence/G5/g502-formal-2026-11-19/review-2026-11-21/
   review-gate.md` (Notion links), or scrub per the same rule.
5. Precheck attempt dirs (Packet A row A1.19): environment/input snapshots
   reference a local tool-cache path — scrub paths in the public variant;
   keep per-file hashes and reports.
6. Local tracked originals are NEVER modified by scrubbing — the scrub
   produces separate public-variant copies in the sanitized package
   directory (Packet A §3).

## 4. Acceptance mapping (REQ-027 / card)

"No credentials/private email content or unrelated private files in the
intended public release" → §2.1 clean (G7 docs + board plan) + §2.3 zero-hit
confirmations + §3 scrub list for the internal-artifact variants + Packet A
§2.2 exclusions enforced at packaging time. Disposition: ______ (reviewer,
at review time).

## 5. Non-claims

- This scan covers the listed pattern classes on the listed files; it is not
  a full semantic audit. The authoritative scan remains the review-time scan
  on the assembled package (draft E.1 rule carries).
- The 4 untracked working-tree entries at scan time (2 watchdog build dirs
  under `evidence/G5/…/watchdog-*/attempt-1/build/`; 2 byte-copy GDS files
  under the precheck attempt dirs) are not in any commit and are not in the
  clean-checkout scope; they are handled by Packet A §2.2 exclusions.
- The 2026-12-03 draft findings table is preserved as history in the draft
  file; this packet supersedes it for the final tree state without editing
  the old file. No gate/status change.
