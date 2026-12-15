# G7 sanitized public-candidate package — assembly report (DRAFT, 2026-12-15)

**Status: DRAFT — local preparation only. NOT committed by the assembly worker.
Publication remains GATED** (human release review PENDING, reviewer UNASSIGNED;
owner vehicle/timing decision outstanding). No git init, no remote, no
visibility change, no push, no publish, no hosted action, no submission was
performed. The development repository stays private; no dev-repo file was
modified (this report is the only repo-side artifact written; it is untracked).

Note: the dev-repo tip advanced during assembly (`998d2208` -> `26ab0194`,
an unrelated tracking addendum observed in `git log`); no copied source file
was affected — every copy was verified against its hash-of-record, not
against HEAD.

Authorization: standing decision D-20261215-owner-delegation-to-advisor
(commit `4cb1a8ff`) — sanitized-package proceed, local preparation only.
Method inputs: Packet A allowlist, Packet B license rows, Packet D (draft),
Packet E privacy scan, recipe-release.md, external-artifacts.md, and the
clean-checkout sidecar v1.4, all at `evidence/G7/g702-g703-final-2026-12-15/`
and `evidence/G6/g606-release-manifest-2026-12-14/` (commit `998d2208`+).

## 1. Target

- Candidate directory: `~/js-challenge-public-candidate-20261215/` (created
  as a sibling of the repo checkout, OUTSIDE the development repository;
  repo-relative structure preserved for every copied file).
- Contents: 278 files, ~58.5 MB total (273 copied payload files + 5
  package-local records: `NOTICE`, `PACKAGE-NOTES.md`, `SCRUB-MAPPING.md`,
  `INVENTORY.csv`, `MANIFEST.sha256`).
- Not a git repository; a local staging artifact only.

## 2. Per-row copy + hash verification (Packet A §2.1)

Method: every copied file's sha256 was verified against its hash-of-record
BEFORE counting; the verified value is the row hash, the clean-checkout
sidecar v1.4 (`a6188cc5…`, 320 paths), the G4.07 freeze manifest
(`evidence/G4/g407-freeze-20261118/freeze-manifest.json`), or the Set E
`MANIFEST.sha256` as cited by the row. **0 mismatches.** 273 files copied:
237 verbatim-verified, 32 verified-then-scrubbed (public variants; §4),
4 with no sha256-of-record in the cited source (documented, §6).

| row | files | result |
|---|---|---|
| A1.1–A1.6 G7 doc set (`evidence/G7/g701-release-docs-2026-12-15/`) | 6 | 6/6 OK vs row hashes; bundled MANIFEST 5/5 re-verified in packaged tree |
| A1.7 board plan + MANIFEST | 2 | 2/2 OK vs row hashes |
| A1.8 `LICENSE` | 1 | OK (`c71d239d…`, stock Apache-2.0, 11,357 B) |
| A1.9 `NOTICE` | 1 | PRODUCED at assembly (draft; see §5) |
| A1.10 U9 trio (`evidence/tracking/u9-infoyaml-adoption-2026-12-14/`) | 3 | info.yaml OK (`9bf43572…`); info.yaml.sha256 OK (sidecar); provenance.md verified (`acf0048c…`) then SCRUBBED per Packet E §3.3 |
| A1.11 Set A RTL (`candidates/d07-v2/src/`, 7 files) | 7 | 7/7 OK vs row hashes |
| A1.12 assembler (`examples/g2-connected-model/candidate-c/`) | 3 | 3/3 OK vs row hashes (`runtime/` NOT copied — not in the row; §6) |
| A1.13 golden programs (G4 sidecar subset) | 68 | 68/68 OK vs sidecar; the 45-file program/scenario/image core re-checked 45/45 against the G4.07 freeze manifest (image/program/scenario per case) |
| A1.14 canonical GDS | 1 | OK — see §3 |
| A1.15 mapped netlist + LEF | 0 (dedup) | carried once inside the A1.19 precheck copies: `evidence/G6/g606-precheck-d07v2-2026-12-14/attempt2/submission/tt_um_g3_c128_256.v` (netlist pin `164f1be2…`, 7,741,254 B verified) and `.lef` (`04d2fec3…`, 19,739 B verified); no duplicate copies made |
| A1.16 flow inputs (`flow/` in candidate) | 3 | config.json / user_config.json / screening.sdc OK vs manifest Set B hashes (source: local physical-tree workspace, external) |
| A1.17 tt tech deck (21 files, vendored at `tt/tech/ihp-sg13cmos5l/`) | 21 | 21/21 OK vs G4.07 freeze `tt_deck_full_hash_inventory`; sidecar attempt2 deck entries agree 21/21; `tt_block_8x4_pgvdd.def` = `64b52f21…` (G4.07-frozen value); `tile_sizes.yaml` 8x4 boundary `0 0 1724.16 710.64` |
| A1.18 Set E GLS evidence (`evidence/G6/gls-evidence-d07v2-2026-12-14/`) | 30 | 30/30 OK vs sidecar; bundled Set E MANIFEST 29/29 verified pre-scrub (15 files scrubbed post-copy — bundled MANIFEST intentionally mismatches those by design, §4); g404 subset (§6) |
| A1.19 precheck reports (`evidence/G6/g606-precheck-d07v2-2026-12-14/`) | 105 | 105/105 OK vs sidecar (attempt1 FAIL/U9 preserved + attempt2 PASS 10/10); 12 files scrubbed post-copy; untracked submission GDS byte-copies NOT copied (size policy, §2.2) |
| A1.20 release-manifest dir | 5 | release-manifest.json (`18904c0e…`) + external-artifacts.md (`bc189946…`) verified then SCRUBBED; sidecar / validation-v1.4 output (`2a6849f1…`) / sidecar-check output (`b6ad0aff…`) verbatim OK; `verification-log.json` NOT copied (not in the row; §6) |
| A1.21 AI-use disclosure | 0 | GAP — not included; see §6 |
| A1.22 dependency files | 3 | requirements-dev.in / requirements-dev.lock / test/requirements.txt copied; NO sha256-of-record exists in Packet C (version pins only) — Packet C key pins textually verified in the lock (9/9 present; 77 packages); `tt/requirements.txt` NOT copyable (tt/ submodule empty; §6) |

A1.13/A1.18 G4 sidecar subset (68) and the g404 subset are listed under
A1.13/A1.18 above; totals: 273 copied files, 0 mismatches.

## 3. GDS verification (A1.14)

- Source: canonical GDS in the local physical-tree workspace (external, not
  in git; retrieval per `evidence/G6/g606-release-manifest-2026-12-14/external-artifacts.md` §1).
- Candidate: `gds/tt_um_g3_c128_256.gds`.
- sha256 `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36` — MATCH (reviewed pin).
- size 40,411,592 B — MATCH.
- Verification output recorded in `INVENTORY.csv` (row `gds/tt_um_g3_c128_256.gds`, status verbatim hash-of-record verified).

## 4. Scrub mapping (Packet E §3 applied; dev-repo originals UNCHANGED)

- 32 files in the candidate carry sanitized public variants; every original
  was hash-verified before scrubbing. Full mapping (original path ->
  candidate path -> what was scrubbed -> original verified sha256 ->
  post-scrub sha256): candidate `SCRUB-MAPPING.md`.
- Packet E §3.1 `release-manifest.json`: Notion task-card URL removed;
  session/agentmsg/job UUIDs replaced by role descriptions; physical-tree
  absolute paths -> "physical-tree-workspace"; PDK cache path -> neutral
  description; all hashes/verdicts/dispositions kept; JSON re-validated.
- Packet E §3.2 `external-artifacts.md`: two absolute paths -> "local
  physical-tree workspace" descriptions; pins/sizes/steps kept.
- Packet E §3.3 `provenance.md` (U9): agentmsg id + delegated-session UUID
  removed; internal tracking pointer removed; historical-pin source path ->
  "the physical-run flow project (local)"; both sha256 pins and the
  submission-packet requirement kept.
- Packet E §3.5 precheck attempt dirs: local tool-directory/path references
  scrubbed in the public variants (run scripts, klayout shims, input
  manifests, notes, logs, DRC xml, precheck-report worker id); per-file
  hashes and reports kept.
- Packet E §3.4: `evidence/G4/g404-switching-2026-11-17/PROGRESS.md`
  EXCLUDED (Notion link) — not copied; `evidence/G5/g502-formal-2026-11-19/
  review-2026-11-21/review-gate.md` — the whole g502 tree was not copied
  (§6 gap), so the exclusion is moot for this package.
- WP-matrix absolute-path note (A1.18 reviewer check): the copied g404 tb
  scripts and Set E harness scripts were path-scrubbed in the candidate
  copies (recorded in SCRUB-MAPPING.md), i.e. the "made path-relative"
  option was exercised; dev-repo originals unchanged.
- Bundled manifests covering scrubbed files (Set E MANIFEST 29 entries,
  `g404/manifest.sha256`, clean-checkout sidecar, precheck input manifests)
  intentionally mismatch the scrubbed candidate copies; original bytes were
  verified against those records at copy time (INVENTORY.csv).

## 5. License/notice (Packet B)

- `LICENSE`: stock Apache-2.0 text copied verbatim (`c71d239d…`).
- `NOTICE`: produced at assembly (Packet A row A1.9) covering Packet B rows
  B2.1–B2.10 with public-safe text only (no internal paths): tt deck
  (verify-at-review), template origin (Apache-2.0, template commit
  `b86a2a78…`), upstream test attribution (moot row), IHP PDK (Apache-2.0
  per recorded LICENSE pin, not shipped), PDK-derived cell models in the Set
  E harness (Apache-2.0, disclosed derivative), LibreLane image (digest
  only, verify-at-review), U9 info.yaml provenance, precheck/flow tools
  (evidence-only, not distributed), harness code ownership. VERIFY-AT-REVIEW
  items are marked; the NOTICE is a DRAFT pending reviewer clearance.

## 6. Discrepancies, gaps, and scope decisions (honest record)

1. **A1.21 AI-use disclosure NOT included.** Packet D is DRAFT for owner
   approval/edit; the packet is marked not-publishable-as-is (Packet A §6).
   VERIFICATION-PENDING: owner text required before publication;
   VERIFICATION.md carries one [OWNER-FILL] marker.
2. **`tt/requirements.txt` not copyable**: the `tt/` submodule directory is
   empty/uninitialized in the working tree (also a recorded recipe gap in
   Packet C). VERIFICATION-PENDING: initialize submodule or vendor the file
   at publication time.
3. **Per-WP harnesses `evidence/G5/g501-*/` and `evidence/G5/g504-sensitivity-2026-11-21/` NOT copied.**
   Reason: row A1.18 cites them as sources but its hash-of-record (clean-checkout
   sidecar) contains NO g501/g504 entries (allowlist internal inconsistency —
   recorded as a discrepancy); the g501 dirs (1,614 + 24 + 20 files) carry no
   manifest of record; g504 carries `manifest.sha256` but ~828 files including
   rebuildable compiled simulators/VCDs that the exclusion list removes;
   Packet A §2.2 excludes "G5 sensitivity dirs beyond the harness rows"
   without enumerating the harness rows. Default-deny applied: files without
   a hash-of-record were not added unilaterally. Reviewer disposition needed.
4. **g404 subset scope**: copied `tb/*.py` (5), `scenarios/*.json` (6),
   `report.md`, `report-v1.1-audit.md`, `work-report-b17.md`,
   `manifest.sha256` — all verified vs `g404/manifest.sha256` (the manifest
   file itself has no self-hash; NO-RECORD). EXCLUDED within g404:
   `PROGRESS.md` (Notion link, Packet E §3.4), `tracking/` (internal),
   `history/pre-audit/`, `out/` (compiled simulators + VCDs — build-artifact
   policy), `rtl/` (B17-era sources, not the release Set A), extra
   `tools/goldens/` intermediates (hex/lst/rows/logs/tb; the release golden
   set is carried via the G4 sidecar subset). The bundled `manifest.sha256`
   lists excluded files (dangling entries by design).
5. **`examples/g2-connected-model/candidate-c/runtime/` not copied** (not
   in row A1.12; contains a README + a model copy of `g2_c128.sv`).
6. **`verification-log.json` (manifest dir) not copied** (not in row A1.20).
7. **A1.22 dependency files have no sha256-of-record** (Packet C records
   version pins only): pins textually verified instead (9/9 key pins; 77
   lock packages). `g404/manifest.sha256` self-hash: none (see 4).
8. **Set B `info.yaml`** (historical unquoted variant `b836b13e…`) is NOT
   copied as a flow input: row A1.16 lists only config.json/user_config.json/
   screening.sdc, and the release info.yaml is the adopted quoted variant
   (A1.10); the historical pin remains documented in provenance/NOTICE.
9. **Dangling pointers kept per Packet E instruction** (scrub scope = paths/
   ids only): `external-artifacts.md` public variant points at
   `evidence/tracking/g607-case3-gls-runcard-2026-12-14/…` (excluded dir);
   reviewer may want neutral rewording at review time.
10. **Retained scan hits (dispositioned, see §7)**: bare tool-name mentions
    and public tool-copyright email attributions.

## 7. Final privacy re-scan (Packet E 9 classes, whole candidate dir)

- Scope: all 278 files (binary-safe byte scan). The 9 Packet E pattern
  classes: 1 tracker URLs, 2 session/agent ids (UUID/agent-message/session-
  hex), 3 emails, 4 absolute home-directory paths, 5 tooling-internal refs
  (cache paths/config files), 6 the personal handle class, 7 key/token
  shapes, 8 private repo names, 9 bare tool-name mentions (manual review).
  (Literal pattern strings are defined in the privacy-scan packet, not
  repeated here.)
- Result: **classes 1, 2, 4, 5, 6, 7, 8: ZERO hits directory-wide.**
- Class 9: 71 bare tool-name mentions in 16 files (precheck attempt dirs,
  Set E docs, release-manifest.json incl. one decision-record identifier,
  precheck-report.md). Disposition: RETAINED — the name carries no path,
  credential, or repository identity; AI-tool usage is describable under the
  competition rules; evidence-integrity argues against editing logs.
- Class 3: 6 hits in 2 files — public open-source tool-copyright attribution
  lines inside version output (Yosys banner; Icarus Verilog `-V`).
  Disposition: RETAINED (public attributions, not private mail content).
- All retained hits are enumerated with dispositions in candidate
  `SCRUB-MAPPING.md`; the reviewer may override either disposition.
- Public organizer URLs (janestreet blog, tinytapeout competition page)
  appear only in the board plan and are allowed.

## 8. Inventory + manifest

- `INVENTORY.csv`: 276 rows (path, size, sha256, source repo path or
  neutral external descriptor, scrub status, allowlist row). Excludes itself
  and `MANIFEST.sha256`.
- `MANIFEST.sha256`: 277 entries (entire candidate dir, dir-relative,
  excluding itself). `sha256sum -c MANIFEST.sha256` in the candidate dir:
  **277/277 OK** (exit 0). Manifest sha256 (for this report): `79ae2d2fd06aacb0302d83ee6456e9c926e209a97892dbd0d912908408c12476`.

## 9. Limitations and gates (unchanged)

- Publication NOT authorized. Human release review PENDING (G6.07;
  REQ-026/REQ-027); reviewer UNASSIGNED. Owner vehicle/timing decision
  outstanding. This candidate is a LOCAL staging artifact, not a repository
  (git init only if/when the owner/advisor authorizes publication).
- The dev repository stays private; no dev-repo file was modified or
  committed by this assembly (this report is untracked, draft only).
- Frozen evidence, `runs/`, gates, statuses, and decisions were not touched.
- Estimates carried (not verified here): pad round-trip ~10 ns and ~66 MHz
  ceiling are organizer estimates — no CMOS5L silicon back yet.


---

## Correction (2026-12-15, appended — original text above preserved unchanged)

The class-9 count above ("71 bare tool-name mentions in 16 files") is
SUPERSEDED: the owner-delegated AI advisor's read-only case-insensitive byte
search of the current candidate tree found **71 ChipSim occurrences across 17
payload files, none in the five package-local records**. Per advisor
disposition D-20261215-advisor-assembly-dispositions, 17 is recorded for this
snapshot; the earlier work-log attribution of the difference to the
package-local records is likewise superseded. The six email occurrences sit on
copyright lines: one in precheck.log, five in toolchain-versions.txt. No
payload edit was needed or made; the candidate snapshot is preserved as-is
(top-level MANIFEST sha256 79ae2d2f...12476 unchanged).
