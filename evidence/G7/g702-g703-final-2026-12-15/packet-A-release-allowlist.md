# G7.02 Packet A — release allowlist (FINAL-STATE UPDATE, 2026-12-15)

**Scope: DRAFT ONLY — drafts-for-review.** This is an update to the 2026-12-03
draft packet (`evidence/tracking/g702-g703-g704-prep-draft-2026-12-03/
g702-draft.md`, section 2 "Packet A"). The draft's structure and default-deny
method carry; every stale fact has been refreshed to the 2026-12-15 final
state. No review is performed here, no file is published, no repository
visibility changes, no gate/status changes. **Publication of every row below
is gated on the pending human release review (G6.07; REQ-026/REQ-027), which
has NOT happened yet.** This packet is a local working draft; the
"publication scrub flags" section marks what must be scrubbed before any part
of it could ever be public.

Design of record: `tt_um_g3_c128_256` (D07-v2 candidate) — open-source
general-purpose protocol emulator ASIC for the Jane Street Protocol Emulator
ASIC Challenge via Tiny Tapeout; shuttle ttihp27a (March 2027); IHP 130 nm
CMOS5L; 8x4 tiles. Die boundary `0 0 1724.16 710.64 um` matches the official
`tile_sizes.yaml` 8x4 entry exactly (verified against the tt tech deck copy
at `evidence/G6/g606-precheck-d07v2-2026-12-14/attempt2/tt/tech/
ihp-sg13cmos5l/tile_sizes.yaml`).

## 0. Publication vehicle (advisor recommendation — owner decides later)

Per owner-delegated advisor disposition D-20261215-advisor-4item-disposition
(recorded at commit `c9d4799f`), the RECOMMENDED vehicle is a **separate
public release repository with clean history** — NOT making the development
repository public, and NOT a branch that carries the private development
ancestors. UPDATE (later 2026-12-15): this recommendation became a STANDING
DECISION under the owner delegation of human decisions to the advisor
session (D-20261215-owner-delegation-to-advisor, recorded `4cb1a8ff`):
proceed with the sanitized clean-history release package; use a SEPARATE
release repository if/when publication is authorized; keep the development
repository private; skip the optional interest signup. The delegation is
attributed to the OWNER-DELEGATED AI ADVISOR, not to a human reviewer, and
its LIMITS are explicit: NO push, publication, or submission now — the
handoff of decision authority is NOT a go for those acts; public release and
final submission each require an explicit go. No remote is created, no
visibility is changed, nothing is pushed, published, or submitted by this
packet.

Sanitized-package preparation (queued by the same disposition) happens in a
**SEPARATE local directory**, assembled per the allowlist below, carrying:
(a) a file/hash inventory, (b) license/notice files, (c) the privacy checks
of Packet E, and (d) the public-candidate GDS **verified against the reviewed
pin** `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36`
(40,411,592 bytes). The development repository stays the artifact authority
for the inputs; the public package is derived from it, not the other way
round.

## 1. Identity inputs (fixed; refreshed 2026-12-15)

| item | value of record | source |
|---|---|---|
| release lineage (local repo, branch main) | `f70f42e` (G6.06 release commit, manifest v1.2) -> `927c47a6` (manifest v1.3 fix package) -> `bd018eb0` (manifest v1.4 re-review corrections) -> `e0bcd62c` / `40769b83` / `56ebc896` / `b322b3a1` / `8d9d5a7a` / `d227cd0e` (G7 checkpoints); current tip `c9d4799f` | `git log`; manifest `release_commit.fix_commit_note` |
| manifest of record | `evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json` v1.4 (sha256 `18904c0e1ab0a62e031ccaa6ef485f0abed40f0a2a9f26d7e34966cb6baa5958`) | manifest `manifest_version` |
| clean-checkout sidecar | `evidence/G6/g606-release-manifest-2026-12-14/release-manifest-v1.4-clean-checkout.sha256` (320 paths; sha256 `a6188cc5f158da1544a75347d01dd343008914a00f811564c7ee380e9cc8bdf7`) | sidecar header + validation output |
| frozen baseline | `baseline-hw-v0.1`, B17, local commit `57c21a7cb1eef068f5973191520fc33b270c0293` (unchanged) | manifest `baseline_identity` |
| final GDS (canonical) | sha256 `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36`, 40,411,592 B — local physical tree, NOT in git; retrieval in `evidence/G6/g606-release-manifest-2026-12-14/external-artifacts.md` §1 | external-artifacts.md |
| mapped netlist | sha256 `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b` (matches run-artifacts.json pin) | `evidence/G6/g6-d07v2-run-20261213/run-artifacts.json`; GLS input-manifest |
| release commit SHA | NOT yet claimed — the public release commit does not exist; `<RELEASE_COMMIT>` stays a placeholder until the owner creates the public package | manifest `release_commit.sha256_of_commit` (placeholder) |

## 2. Packet A — inclusion allowlist (default deny)

Rule: the public release package must contain exactly the rows in 2.1 (files
added later get an explicit row + disposition here). Any file not in 2.1 that
is not covered by the 2.2 exclusion list must get an explicit add/disposition
line before review can pass. **Every row is publication-gated on the pending
human release review** (which remains OPEN: reviewer UNASSIGNED; no review
was performed by the owner-delegation record `4cb1a8ff`). Hash-of-record values are copied from the cited
records; the reviewer re-verifies each with `sha256sum -c` at review time.

### 2.1 Inclusion allowlist

| # | item (release role) | source / path of record | identity (sha256 unless noted) | pub. gate | reviewer check |
|---|---|---|---|---|---|
| A1.1 | Release README (what the chip is; nibble ui/uo/uio + ena/clk/rst_n contract; host-supplied items; release identity; license; AI-disclosure pointer) | `evidence/G7/g701-release-docs-2026-12-15/README-release.md` (committed `d227cd0e`) | `84fa6697d63def1ca44ad49690c4fcce33d7fab4c753399748d66522782b8074` (17,777 B) | GATED — human release review pending | text matches release; Packet E scan clean (verified 2026-12-15) |
| A1.2 | Architecture/operation reference (wire protocol, payloads byte-verified vs frozen RTL; record format; scalar/condition sets; watchdog) | `evidence/G7/g701-release-docs-2026-12-15/ARCHITECTURE-OPERATION.md` | `ef3b9d34a42e05af7c3ddb7b1235127e3121be48a224af79ff6a4f73b47e62cc` (45,339 B) | GATED | payloads cross-checked vs Set A RTL at production; re-check at review |
| A1.3 | Verification write-up (layers, honest GLS section, REQ-026 review method; contains one [OWNER-FILL] AI-use marker) | `evidence/G7/g701-release-docs-2026-12-15/VERIFICATION.md` | `7201344c2045ddc266aba088058579f8186a1ca23d46213adab13ee1a7c8be19` (28,078 B) | GATED + [OWNER-FILL] must be resolved by owner before publication | 43/43 cited evidence paths existed at production; re-verify |
| A1.4 | Consolidated limitations | `evidence/G7/g701-release-docs-2026-12-15/LIMITATIONS.md` | `dc560dafe3caa040c09e6587a42dfa7e31a60f522df67d05c8d2be24072c6927` (12,560 B) | GATED | every disclosure present; no internal refs |
| A1.5 | Tool/example guide (assembler, 15 golden programs, per-protocol examples, load procedure) | `evidence/G7/g701-release-docs-2026-12-15/TOOLS-EXAMPLES.md` | `66f2d0578b626956d097e4cb0aad06e04836a4175acae2646bce5849ecbbdb66` (23,947 B) | GATED | commands match recipe-release.md |
| A1.6 | G7 doc-set combined manifest | `evidence/G7/g701-release-docs-2026-12-15/MANIFEST.sha256` | `488798df55d2efe6cece8d17c9c0583bace24621b7b4c1f01d0fcd4cb7b3e8c9` (423 B; 5/5 OK verified) | GATED | `sha256sum -c` in packaged tree |
| A1.7 | Board bring-up plan (paper-only; smallest-test-first; estimates labeled; 27 VERIFICATION-PENDING by design) | `evidence/G7/g704-board-plan-2026-12-15/BOARD-BRINGUP-PLAN.md` (committed `8d9d5a7a`) + its `MANIFEST.sha256` (`b012b7116a2c49fb9d731960f85111f56d538d31159583f9eb590881098a5518`) | `c78d5c2400c593d2002b60d1c989d3b4b5cc514b5a404fcf9ab1ba92eb987a3b` (42,778 B) | GATED | Packet E scan clean (verified 2026-12-15) |
| A1.8 | `LICENSE` (Apache-2.0 stock text; retained from the TinyTapeout template origin per `docs/scaffold-provenance.md`) | repo root `LICENSE` | `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4` (11,357 B) | GATED | stock Apache-2.0; no edits |
| A1.9 | `NOTICE` (third-party notices) | **DOES NOT EXIST YET — gap.** Must be produced from Packet B rows before packaging | — | GATED | every Packet B third-party row covered |
| A1.10 | `info.yaml` release = **adopted quoted variant** (U9 adoption) + provenance | `evidence/tracking/u9-infoyaml-adoption-2026-12-14/info.yaml` (`9bf435727314260a1072255a44c894f3fa1e938d823aec9c18c2c801c049f521`, 1,618 B) + `provenance.md` (`acf0048c645c1f6b75480355a960d030bb0d73154cd0f432307a636cb3adf601`, 1,787 B) | per decision D-20261214-u9-infoyaml-adoption: the submission packet MUST identify that its info.yaml is the quoted variant (this provenance) and that the physical-run record pins the unquoted historical variant `b836b13ee19c215d24ba6da8fc4e95096da4052d58a59a2b89a02c4b902869fc` | GATED | provenance public variant needs Packet E scrub (file carries session UUIDs, an agent-message id, one local path — see Packet E §3); historical pin retained untouched |
| A1.11 | Frozen RTL set — **Set A, D07-v2 frozen sources, 7 files** | `candidates/d07-v2/src/`: `tt_um_g3_c128_256.v` `d205a9e07bcdcb10cbcb5b8ca8a1858bf57e0c98105be934d1c06a2e6b26a751`; `g303_nibble_host.sv` `89adb9de0a4b06205a419a6d18447e4efdb6a177172aeb5e2734e851bc2335cf`; `g2_c128.sv` `c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79`; `g2_record_fetch.sv` `b06f115ea22895b3866c1ac9104e7158f7fcb5a288d924b05df04a94c5512cc7`; `g2_ac_scalar_decode.sv` `a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4`; `g2_ac_serial_payload.sv` `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84`; `g2_ac_pins.sv` `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4` | manifest `artifact_sets.A_rtl_sources` + clean-checkout sidecar; re-verified 2026-12-14 vs install-receipt post_pins_d07v2 (MATCH) | GATED | **CORRECTION vs 2026-12-03 draft A1.5:** the draft cited the B17 baseline freeze hashes for `g303_nibble_host.sv`/`g2_c128.sv`/`g2_record_fetch.sv` (`5d9b2903…`/`1ff81bd5…`/`197b805d…`, `evidence/G4/g407-freeze-20261118/freeze-manifest.json`). The release carries the D07-v2 sources (the set the physical run synthesized); the B17 set remains the behavioral-baseline reference, not the release RTL. |
| A1.12 | Assembler + format reference + self-test | `examples/g2-connected-model/candidate-c/`: `assemble.py` `2a4aa29d7991dff221676094aa6576c0438672f1b42213aa481fa21d7ff41c4e` (11,666 B); `ASSEMBLER.md` `e5caf894596d4a94ad001ec548869882d4bb27fc1b28a5b9dc2ecb00cca904f7` (8,718 B); `test_assemble.py` `bfefc3dd381ef55822fc545a950c784a810363c20d953d6513f12b9ab1cd3fa2` (15,365 B) | hashes match the freeze-pinned assembler; stdlib-only imports re-verified 2026-12-15 (argparse/hashlib/json/pathlib/sys; test uses unittest) | GATED | `python3 -m unittest test_assemble` passes; regenerated goldens match (recipe step 3) |
| A1.13 | 15 baseline golden programs (per-case `image.bin` + `program.json`: uart-tx, uart-rx, spi-m0…m3, i2c w100/w400/r100/r400/repeated-start/stretch-ok/stretch-timeout/ack/nack) + the 45-file program/scenario/image set | `evidence/G4/g40{1,2,3}-*/tools/goldens/<case>/`; full 45-file set per manifest `artifact_sets.G_programs` (`frozen_reference`: G4.07 freeze-manifest `sets.baseline_loaded_programs`; all 45 re-checked present in-repo 2026-12-14, 0 missing) | per-file hashes in the clean-checkout sidecar + freeze-manifest | GATED | `sha256sum -c` per case; shared-image cases compare against the shared group, not 15 unique binaries |
| A1.14 | Final GDS (canonical layout, ONE canonical file) | local physical tree (NOT in git); byte-copies exist as the two precheck `submission/*.gds` entries (deliberately untracked, size policy) | `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36`, 40,411,592 B | GATED | retrieval + verification steps: `evidence/G6/g606-release-manifest-2026-12-14/external-artifacts.md` §1; packaged copy must verify against this pin |
| A1.15 | Mapped netlist + LEF | local physical tree (NOT in git); netlist byte-copy = precheck `submission/<top>.v` | netlist `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b` (7,741,254 B; matches run-artifacts.json pin); LEF `04d2fec3f9f31d327e86f719fc3be4da0967670a51bf9fd915deef78ac2abd94` (19,739 B; assembly-time record, not pinned by run-artifacts.json) | GATED | hashes per `evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md` §2 |
| A1.16 | Flow inputs: `config.json`, `user_config.json`, `constraints/screening.sdc` | physical-tree flow project (external); hashes in manifest `artifact_sets.B_flow_project` | `config.json` `75cee057a2d21d685098463d1f8b252b6b48b940f9b719ab372d5228795ebd2d` (875 B) et al. | GATED | hashes match manifest Set B |
| A1.17 | tt tech deck (21 files; `tt_block_8x4_pgvdd.def` `64b52f21…` = G4.07-frozen value; `tile_sizes.yaml` 8x4 = official boundary `0 0 1724.16 710.64`) | submodule `tt` -> TinyTapeout/tt-support-tools branch `ihp-sg13cmos5l` (`.gitmodules`); **submodule directory is EMPTY/uninitialized in the current working tree** — must be initialized or vendored at packaging time | freeze-manifest `tt_deck_full_hash_inventory` (21 files); deck copies hash-pinned in the precheck input-manifests | GATED | 21 hashes match; license row Packet B2.1 (verify-not-asserted) |
| A1.18 | Test harnesses: Set E curated GLS evidence subset (30 files; MANIFEST 29/29) + per-WP RTL harnesses (spec -> generated TB -> iverilog -> checker -> verdict) | `evidence/G6/gls-evidence-d07v2-2026-12-14/`; `evidence/G4/g40{1..4}-*/`, `evidence/G5/g501-*/`, `evidence/G5/g504-sensitivity-2026-11-21/` | Set E MANIFEST.sha256 29/29; per-file hashes in the clean-checkout sidecar | GATED | WP matrix scripts carry an absolute local `cd` path — release copies must be made path-relative or the manual edit recorded (carried over from the 2026-12-03 draft gap list item 4) |
| A1.19 | Official Tiny-TT precheck reports: attempt1 FAIL (U9 finding, preserved) + attempt2 PASS 10/10 exit 0 + input manifests + run scripts + environment snapshots | `evidence/G6/g606-precheck-d07v2-2026-12-14/` (5 reports force-tracked in v1.3) | attempt2: binding KLayout DRC 332 rule categories, 0 violations; yowasp-yosys 0.63.0.0.post1107 syntax clean; KLayout 0.30.9 in pinned LibreLane image | GATED | attempt dirs reference a local tool-cache path — public variant needs Packet E scrub |
| A1.20 | Release manifest v1.4 + clean-checkout sidecar + validation outputs | `evidence/G6/g606-release-manifest-2026-12-14/`: `release-manifest.json` (`18904c0e…`, v1.4), `release-manifest-v1.4-clean-checkout.sha256` (`a6188cc5…`, 320 paths), `clean-checkout-validation-v1.4-output.txt` (`2a6849f1…`, 320/320 OK from bd018eb0), `external-artifacts.md` (`bc189946…`), `sidecar-check-output.txt` (`b6ad0aff…`, historical v1.2 273/273 receipt) | as listed | GATED | **`release-manifest.json` and `external-artifacts.md` carry internal refs (Notion card URL, session/agent ids, local paths) — public variants need the Packet E scrub; sidecar + validation outputs are scan-clean** |
| A1.21 | AI-use disclosure (final text) | Packet D of this packet (`packet-D-ai-use.md`) — DRAFT | — | GATED + owner approval required (VERIFICATION.md [OWNER-FILL] resolved with the owner's exact text) | owner-edited text replaces the draft |
| A1.22 | Dependency files: `requirements-dev.in`, `requirements-dev.lock`, `test/requirements.txt`, `tt/requirements.txt` | repo root + `test/` + `tt/` | pins per Packet C table | GATED | pins match Packet C |

### 2.2 Standing exclusion list (private; never in the release package)

Refreshed 2026-12-15 (the 2026-12-03 draft list carries; additions marked).

| item | why |
|---|---|
| `PROJECT_CONTEXT.md`, `AGENTS.md`, `PROGRESS.md`, `docs/work-log.md`, `docs/session-events.md`, `docs/project-progress.md`, `docs/change-record.md` and other internal process docs | internal tracking; Notion links; internal gate status; session/agent ids |
| `evidence/tracking/` (all internal tracking dirs) — **except** the U9 provenance trio (A1.10, public variant scrubbed) and the release-manifest files (A1.20, public variant scrubbed) | internal gate status, session ids, local paths; Notion-linked |
| `evidence/` G0–G6 dirs not carried by rows A1.13/A1.18/A1.19 (e.g. `evidence/G6/g6-d07v2-run-20261213/` raw run receipts, `evidence/G5/` sensitivity dirs beyond the harness rows) | private work product; internal gate status |
| `runs/` (gitignored local run dirs: `runs/gls-d07v2-20261214/attempt1/` 57 originals; `runs/gls-d07v2-case3-20261214/out/` ~93 MB compiled simulators) | bulky local-only data per `external-artifacts.md` §2; tracked subsets exist (Set E; CASE-3 logs) |
| SDF corners (3) + other local physical-tree artifacts beyond A1.14/A1.15 | bulky local-only; identities pinned in run-artifacts.json; retrieval pointers only |
| `evidence/G5/g504-sensitivity-2026-11-21/watchdog-*/attempt-1/build/` (untracked compiled simulators) | rebuildable build artifacts; untracked per repo build-artifact policy |
| `candidates/` other than the A1.11 D07-v2 `src/` rows (e.g. `candidates/d07-v1/`, other candidate trees) | not the release candidate |
| root G0 counter scaffold: `src/project.v`, `test/tb.v`, `test/test.py`, `test/counter_debug_tb.v`, `test/Makefile`, `scripts/check.sh`, `scripts/check.py`, root `info.yaml` (G0 counter, 100 kHz), root `README.md` scaffold-warning text | G0 smoke-test scaffold; the release carries A1.11 RTL + A1.10 info.yaml + A1.1 README instead; scaffold files must not mislead |
| `chipsim.design.json`, `chipsim_feedback.md`, `chipsim.lock.json`, `counter-debug.project.json`, `trace.vcd`, `.devcontainer/`, `.vscode/` | local tool config / dev environment |
| physical-tree (g3-physical) content beyond the A1.14/A1.15/A1.16 rows; `interrupted-run-*`, `runtime-diagnosis-*`, raw run logs | private run history; not part of the release identity |
| the isolated AI-CPU experiment repository (separate checkout; reference-only) | separate project; explicitly not candidate A |
| any Notion URLs/ids, session/agent ids, `agentmsg_*` ids, emails, credentials, tokens, private key material, `/home/...` absolute paths, private repository names | REQ-027 / G7 entry rule; Packet E scrub applies to every public variant |

## 3. Sanitized-package preparation (queued; NOT done by this packet)

Per advisor disposition D-20261215-advisor-4item-disposition (recorded
`c9d4799f`): when the packet worker lands, the sanitized package is assembled
in a SEPARATE local directory per this allowlist:

1. Copy exactly the A1.x rows into the package directory (no history; clean
   directory — no private ancestors).
2. Produce the missing `NOTICE` (A1.9) from the Packet B rows.
3. Produce scrubbed public variants of `release-manifest.json`,
   `external-artifacts.md`, the U9 `provenance.md`, and the precheck attempt
   dirs (A1.19/A1.20/A1.10) per the Packet E scrub list; keep the local
   tracked originals unchanged.
4. Copy the canonical GDS and verify `sha256sum` == `8bcce75f…dbc36` and
   size == 40,411,592 before including it.
5. Write a file/hash inventory (MANIFEST.sha256) for the package; run
   `sha256sum -c`; run the Packet E scan on the package; record results.
6. Stop. Creation of the public repository, visibility change, push,
   publication, submission, and any hosted action remain owner-gated
   placeholders (recipe-release.md §6).

## 4. Review workflow (ordered; reviewer executes)

1. Confirm the manifest-of-record state: v1.4 at `bd018eb0`; clean-checkout
   sidecar 320/320 from its own commit (`e0bcd62c` validation output) and
   re-verified at `d227cd0e` (work-log, commit `69949b8a`).
2. Diff the sanitized package against A1/A2 (default deny). Record every
   exception.
3. Complete Packet B rows (verify-items cleared or waived with owner
   justification).
4. Complete Packet C verify-items (upstream license confirmation).
5. Finalize Packet D with the owner; check the reviewer checks there.
6. Run the Packet E scan on the packaged tree; disposition every hit.
7. Confirm the LIMITATIONS disclosures (A1.4) carry the consolidated
   limitation list (GLS attempt1 T1 FAIL, SDF-annotated GLS impossible
   locally, CASE-3 adjudication, T2-T6 HOLD, PDK revision pending, pad/board
   estimates).
8. Sign below; store the signed packet with the release evidence (local repo
   + owner channel). Record reviewer identity or explicit self-review
   limitation (REQ-026).

## 5. Sign-off (to be completed by owner/authorized reviewer — NOT completed here)

| field | value |
|---|---|
| reviewer (name or "self-review — limitation: …") | ______ |
| release package commit reviewed | ______ (placeholder until the public package exists) |
| allowlist diff clean (Y/N + exceptions) | ______ |
| NOTICE produced and covers all third-party rows (Y/N) | ______ |
| license determination accepted (Y/N) | ______ |
| dependency table complete (Y/N) | ______ |
| AI disclosure finalized by owner (Y/N) | ______ |
| privacy scan clean (Y/N + hits) | ______ |
| GDS verified against reviewed pin 8bcce75f…dbc36 (Y/N) | ______ |
| date | ______ |
| disposition (clear / clear-with-conditions / reject) | ______ |

## 6. Publication scrub flags (for any future public use of this packet itself)

- Notion stage/card/requirement URLs and ids (the 2026-12-03 draft carried
  them; this update does not).
- Session/agent ids and `agentmsg_*` ids (this update names the advisor
  disposition by its decision id only).
- Local absolute paths (none in this update's bodies; the A1.14/A1.16 rows
  point at the physical tree by repo-relative evidence, not by path).
- Internal gate/REQ labels and statuses: this packet is a pre-release review
  artifact; it names the pending human release review and the owner-gated
  state deliberately, and must not be published as-is.
- The `muchmirul` GitHub handle appears only in the 2026-12-03 draft's
  historical findings and in root-scaffold files (excluded by A2); the
  release top-module name is `tt_um_g3_c128_256` and the scanned G7 doc set
  has zero hits (Packet E).

## 7. Assumptions

- The public release package is assembled from the local repository (artifact
  authority) into a separate clean-history directory (advisor recommendation;
  owner decides). The sanitized public progress channel of the 2026-12-03
  draft is superseded by this vehicle recommendation.
- Apache-2.0 (root LICENSE) is the intended release license; owner to confirm
  (Packet B).
- The tt deck stays hash-pinned (submodule initialized or vendored at
  packaging time); B2.1/B2.5 licenses remain verify-not-asserted.
- All hash values in this packet were read from the cited records on
  2026-12-15; the reviewer re-verifies at review time.

## 8. Non-claims

- This is a packet **draft**: no review was performed, no package was
  assembled, no file was scrubbed for this draft except the Packet E scan
  (Packet E file), no license was cleared, no approval was given, no
  repository visibility changed, nothing was published, no remote created.
- No gate/REQ/status change. G6.07 human release review remains PENDING;
  release NOT approved.
- The A1.11 correction (D07-v2 Set A hashes replace the draft's B17 hashes
  for three files) is documented here; the 2026-12-03 draft file itself is
  preserved unchanged as history.
