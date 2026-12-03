# G7.02 draft — allowlist / license / dependency / AI / privacy review packet (2026-12-03)

**Scope: DRAFT ONLY.** Paper-only preparation packet. No execution, no board
access, no review performed, no final approval. G7.02 remains Backlog; G7 stays
Planned. This document is a local working draft in the local repository; the
"publication scrub flags" section marks what would need scrubbing before any
part of it could ever be public.

**Task card (live-fetched 2026-12-03):** G7.02 — "Review licensing, provenance,
privacy and AI use"
(https://app.notion.com/p/3f8c71b6-0183-81a0-bd0a-f35ecf9bec95), P0 Baseline,
gate-critical YES, Status Backlog, dependency G7.01, requirements REQ-005
(3f8c71b6018381aead6dfce88f341a1b) and REQ-027 (3f8c71b601838145b3b4d2ff9d7ff998).
Acceptance: "Dependencies and IP terms recorded; AI assistance accurately
described; no credentials/private email content or unrelated private files in
the intended public release." Output: "Reviewed license/notices, source
provenance and AI-use disclosure." Card body: "This is a future release review,
not authorization to publish now. Ask the project owner to review the actual
public artifact set before changing repository visibility."

The packet below is what an owner/authorized reviewer would work through to
clear the release. Every row is checkable: a reviewer verifies each item,
writes the disposition, and signs the block in section 8. Nothing in this
draft is a completed check.

## 1. How to use this packet

- Run only after G7.01 (docs/claim map) and after the G6.06 single-commit
  release manifest exists (identity rules:
  `evidence/tracking/release-input-crosswalk-2026-12-03/crosswalk.md` section 3:
  one release commit, every artifact by path + full sha256).
- Inputs: the release tree at the G6.06 commit (local repo is the artifact
  authority); the frozen B17 baseline `baseline-hw-v0.1` @
  `57c21a7cb1eef068f5973191520fc33b270c0293` (tag verified 2026-12-03);
  `evidence/G4/g407-freeze-20261118/freeze-manifest.json` (hash inventory of
  record).
- The public sanitized progress branch (`qwen/progress-review` in the separate
  public repo `muchmirul/protocol-emulator-asic-submission-progress`) is a
  different channel and is NOT the submission; it is out of scope for this
  packet except as a scrubbing example.
- Reviewer = the project owner or an explicitly authorized reviewer
  (REQ-026: reviewer identity or explicit self-review limitation must be
  recorded; AI must not impersonate a human or certifier).

## 2. Packet A — release allowlist (what may be public)

Rule: **default deny.** The release tree at the G6.06 commit must contain
exactly the rows in A.1 (plus files G6.06 adds that are recorded here with
dispositions). Any file not in A.1 that is not in A.2 must get an explicit
add/disposition line before review can pass. A.2 is the standing exclusion
list.

### A.1 Inclusion allowlist

| # | item (release role) | source in local repo (current) | identity / hash of record | reviewer check |
|---|---|---|---|---|
| A1.1 | Release README (what the chip is, nibble ui/uo/uio contract, what host + board supply, exact release commit + tag, license, AI-disclosure pointer) | new (G7.01 output; replaces root `README.md` G0-scaffold warning text) | G6.06 manifest row | text matches release; no A.2 content |
| A1.2 | `LICENSE` (Apache-2.0) | root `LICENSE` (retained unchanged from TinyTapeout template per `docs/scaffold-provenance.md`) | sha256 recorded by G6.06 | standard Apache-2.0 text; no edits |
| A1.3 | `NOTICE` (third-party notices: tt deck, template origin, upstream test attribution) | new (this packet's output) | G6.06 manifest row | every A.4 row covered |
| A1.4 | `info.yaml` **release** (top `tt_um_g3_c128_256`, clock 20 MHz, tiles 8x4, source_files = the 7 frozen RTL files, pinout per `docs/interfaces.md` §2) | update of root `info.yaml` — **root copy today is the G0 counter scaffold** (top `tt_um_muchmirul_js_challenge`, `src/project.v`, 100 kHz) | G6.06 manifest row | fields match frozen B17 + interfaces.md |
| A1.5 | Frozen RTL set, 7 files: `tt_um_g3_c128_256.v` (`d205a9e0…`), `g303_nibble_host.sv` B17 (`5d9b29037c153e718d553506e7579ceac16d752f86402f229dcf5d8472181e10`), `g2_c128.sv` (`1ff81bd5…`), `g2_record_fetch.sv` (`197b805d…`), `g2_ac_scalar_decode.sv` (`a7c3c951…`), `g2_ac_serial_payload.sv` (`647f631c…`), `g2_ac_pins.sv` (`00c2aee1…`) | scattered: `evidence/G4/g40{1,2,3,4}-*/rtl/`, flow project in `/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/src/` | freeze-manifest `sets.rtl_and_reviewed_semantics` (full 64-char hashes) | sha256 -c against manifest |
| A1.6 | Assembler + format reference + its test: `assemble.py` (`2a4aa29d…`), `ASSEMBLER.md` (`e5caf894…`), `test_assemble.py` | `examples/g2-connected-model/candidate-c/` | pinned operation/assembler format reference at G4.07 freeze | hashes match; stdlib-only imports (argparse/hashlib/json/pathlib/sys — verified 2026-12-03) |
| A1.7 | 15 baseline programs: per-case `image.bin` + `program.json` (uart-tx, uart-rx, spi-m0…m3, i2c w100/w400/r100/r400/repeated-start/stretch-ok/stretch-timeout/ack/nack) | `evidence/G4/g40{1,2,3}-*/tools/goldens/<case>/` | freeze-manifest `sets.baseline_loaded_programs` (full image + program.json sha256 per case, e.g. uart-tx image `a86b709c74422c3c041453b736fc5d8f12a6f9ed6f2f6030c5ed8d78ad5041a5`) | sha256 -c per case |
| A1.8 | Host/RTL test harnesses (per-WP `tb/`, `programs/`, `scenarios/`, `run_matrix.sh`, checkers) for the claimed cases | `evidence/G4/g40{1..4}-*/`, `evidence/G5/g501-*/`, `evidence/G5/g504-sensitivity-2026-11-21/` | G6.06 manifest rows (hash each file) | present, runnable from clean checkout (G7.03 recipe) |
| A1.9 | Contract docs: `docs/interfaces.md` (`fce995ad…`, wire revision 1), `docs/operation-config-contract-v1.0-draft.md` (`501a9b6e…`, promoted v1.0 at freeze, content unchanged) | `docs/` | G4.07 freeze record | hashes match; G7.01 user-facing reference built from them |
| A1.10 | Verification write-up + consolidated limitations section (incl. crosswalk §3.5 disclosure list: G5.05 held-out qualified-negative, TX16 deferral, G3 sign-off not evidenced locally, pending inventory items, PDK revision pending, B17 screening scope limits) | new (G7.01 outputs) | G6.06 manifest rows | every claim bound to cited evidence; disclosures present |
| A1.11 | AI-use disclosure | new (Packet D of this packet) | G6.06 manifest row | matches Packet D final text |
| A1.12 | Bring-up procedure (pinout, external parts, reset/load, measurement plan) | new (G7.04 output, draft at `evidence/tracking/g702-g703-g704-prep-draft-2026-12-03/g704-draft.md`) | G6.06 manifest row | matches G7.04 draft + card acceptance |
| A1.13 | Flow inputs: `config.json` (`75cee057…`), `user_config.json` (`e59b3e2a…`), flow `info.yaml` (`b836b13e…`), `constraints/screening.sdc` (`78ac1cd6…`) | `/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/` | freeze-manifest `sets.flow_synth_params_constraints` | hashes match |
| A1.14 | tt deck (21-file hash inventory, `tt/tech/ihp-sg13cmos5l/def/tt_block_8x4_pgvdd.def` `64b52f21…` et al.) — submodule pin or vendored | `tt/` submodule → TinyTapeout/tt-support-tools branch `ihp-sg13cmos5l` (`.gitmodules`; **submodule uninitialized in current working tree**) | freeze-manifest `tt_deck_full_hash_inventory` | all 21 hashes match; pin recorded |
| A1.15 | Physical artifacts of run `phys-01`: `final/` GDS/LEF/DEF + `metrics.json` (`a7510840…`), `metrics.csv` (`28192c1d…`), `manufacturability.rpt` (`038bd8e2…`), `netgen-lvs.log` (`cdb09254…`), `magic-drc.log` (`83c370e4…`), final `.def` (`28731cea…`), `.odb` (`a1d39e3f…`), `.nl.v` (`72c3b2c5…`), `error.log` (`e3b0c442…`, empty) | run dir in g3-physical repo `.../c128/runs/phys-01/`; retained report copies in `evidence/G4/g406-hardening-2026-11-18/reports/` | freeze-manifest `sets.mapped_physical_hardware` + `run-artifacts.json` (binding identifiers: run dir + run-artifacts.json) | hashes match; per-file `final/` GDS/LEF/DEF hashes (pending inventory item) closed by G6.06 |
| A1.16 | Dependency files: `requirements-dev.in`, `requirements-dev.lock`, `test/requirements.txt`, `tt/requirements.txt` | root + `test/` + `tt/` | G6.06 manifest rows | pins match Packet C table |
| A1.17 | Pinout + external-parts list document (from `docs/interfaces.md` §2/§7) | new (G7.04 output) | G6.06 manifest row | matches A1.12 |
| A1.18 | Minimal repo hygiene files (`.gitignore`, top-level layout) | root | G6.06 manifest rows | no A.2 content; no enabled CI workflows (current repo has GitHub Actions disabled — keep it that way unless owner authorizes otherwise) |

### A.2 Standing exclusion list (private; never in the release)

| item | why |
|---|---|
| `PROJECT_CONTEXT.md`, `AGENTS.md`, `PROGRESS.md` (as-is), `docs/work-log.md`, `docs/session-events.md`, `docs/project-progress.md` | internal process/Notion-linked tracking; Notion URLs; internal gate status |
| `evidence/` (all WP dirs, tracking dirs, G0–G5 evidence) | private work product; internal gate status; local paths |
| `candidates/` (d07-v1, d07-v2) | uninstalled candidates; D07-v2 is candidate-only, not part of the frozen release (crosswalk §2) |
| `chipsim.design.json`, `chipsim_feedback.md`, `chipsim.lock.json`, `counter-debug.project.json`, `trace.vcd`, `.devcontainer/`, `.vscode/` | local tool config / dev environment; not release content |
| root `src/project.v`, `test/tb.v`, `test/test.py`, `test/counter_debug_tb.v`, `test/Makefile`, `scripts/check.sh`, `scripts/check.py` **as the G0 counter fixture** | G0 smoke-test scaffold; the release `src/`/`test/` carry A1.5/A1.8 instead (root scaffold docs must not mislead; README today already warns) |
| g3-physical repo content beyond A1.3/A1.13/A1.14/A1.15 rows; `interrupted-run-*`, `runtime-diagnosis-*`, raw `runs/` logs | private run history; not part of the one-commit release identity |
| the isolated AI-CPU experiment repo (`/home/dev/protocol-emulator-asic-experiment-qwen`) | separate project, explicitly not candidate A (AGENTS.md) |
| any private email content, credentials, tokens, Notion links, `/home/dev/...` paths | REQ-027 / G7 entry rule |

## 3. Packet B — license determination

B.1 **Project code:** single license **Apache-2.0** (root `LICENSE`, retained
unchanged from the TinyTapeout `ttihp-verilog-template` cmos5l origin, commit
`b86a2a781484bcab7ba522dc5de540086695a430`, per `docs/scaffold-provenance.md`).
Reviewer check: LICENSE text is stock Apache-2.0; no per-file license headers
conflict; no proprietary code present. Disposition: ______

B.2 **Third-party provenance (record each; retain notices in A1.3):**

| # | component | origin | license of record | disposition (reviewer) |
|---|---|---|---|---|
| B2.1 | tt deck (21 files, A1.14) | TinyTapeout/tt-support-tools, branch `ihp-sg13cmos5l` | **verify from upstream repo at review time** (not asserted in this draft) | ______ |
| B2.2 | Repo template origin (README/test/docs skeleton) | TinyTapeout/ttihp-verilog-template cmos5l @ `b86a2a7…` | Apache-2.0 (template) | ______ |
| B2.3 | Upstream testbench attribution | `test/test.py` SPDX: © 2024 Tiny Tapeout, Apache-2.0 | Apache-2.0 | ______ |
| B2.4 | IHP PDK `ihp-sg13cmos5l` | IHP; **not redistributable; never shipped** (flow uses `--manual-pdk`; PDK lives outside the repo, `PDK_ROOT`/`ASIC_PDK_ROOT`) | foundry license terms (not asserted here) | note: PDK revision string PENDING — deck hash-pinned (freeze-manifest) |
| B2.5 | LibreLane flow | `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` (3.1.0.dev3) | **verify from upstream at review time** | ______ |
| B2.6 | Any code carried in A1.8 harnesses (per-WP tooling) | local, project-authored | Apache-2.0 (project) | reviewer confirms no third-party blocks |

B.3 **Determination to record (draft, not cleared):** "The release is
distributable under Apache-2.0 for all project-authored code; third-party
components (B2.1–B2.6) are listed with their terms in NOTICE; the IHP PDK is a
non-redistributable external input never included in the release; no license
incompatibility is identified in the release tree **pending the verify-items
above being cleared by the reviewer**."

## 4. Packet C — dependencies and licenses

C.1 **User-facing runtime dependencies (what a judge needs to run the release):**

| dependency | version | license | ships in release? |
|---|---|---|---|
| assembler (`assemble.py`) | pinned hash `2a4aa29d…` | Apache-2.0 (project); Python stdlib only (argparse, hashlib, json, pathlib, sys — verified 2026-12-03) | yes (A1.6) |
| Python interpreter | 3.x (record reviewer's; devcontainer base is ubuntu-24.04 → CPython 3.12; **record exact version at execution**) | PSF | no |
| Icarus Verilog | record version at execution (system package in devcontainer) | GPL-3.0 (tool, not shipped) | no |
| cocotb | 2.0.1 (requirements-dev.lock) | BSD-3-Clause | no (test dep) |
| pytest | 8.4.2 (requirements-dev.lock) | MIT | no (test dep) |

C.2 **Physical-build dependencies (to re-invoke the flow; G7.03 recipe step 6):**

| dependency | pin | license / terms | note |
|---|---|---|---|
| LibreLane | 3.1.0.dev3 + image sha256 `d109140b…` (see B2.5) | verify | Docker required |
| IHP PDK ihp-sg13cmos5l | manual install (`scripts/install-pdk.sh`), `PDK_ROOT` default `$HOME/opt/asic-tools/pdk` | foundry terms, **not redistributable** | a party without PDK access cannot complete a full physical re-run (record as limitation per G7.03 card) |
| tt deck | 21-file hash inventory (A1.14) | see B2.1 | hash-pinned; revision string PENDING |
| Docker | record version at execution | Apache-2.0 (tool) | `--dockerized --docker-no-tty` |

C.3 **Dev-environment pins (informational; `requirements-dev.lock`, 78 pinned
packages; none ship with the release — the release ships the requirements
files, not wheels).** Reviewer: confirm license column for every row marked
"verify" against PyPI/upstream at review time; confirm no GPL/AGPL package is
bundled into shipped artifacts (none should be; dev-only).

`anyio==4.15.1 (MIT) · cairocffi==1.7.1 (MIT) · cairosvg==2.8.2 (LGPL-3.0) ·
certifi==2025.8.3 (MPL-2.0) · cffi==1.17.1 (MIT) · cfgv==3.4.0 (Apache-2.0) ·
charset-normalizer==3.4.2 (MIT) · chevron==0.14.0 (BSD-2) · ciel==2.6.1 (BSD-3) ·
click==8.2.1 (BSD-3) · cloup==3.1.0 (BSD-3) · cocotb==2.0.1 (BSD-3) ·
configupdater==3.2 (BSD-3) · contourpy==1.3.3 (MIT) · cssselect2==0.8.0 (MIT) ·
cycler==0.12.1 (MIT) · defusedxml==0.7.1 (PSF) · deprecated==1.3.1 (MIT) ·
distlib==0.4.0 (verify) · filelock==3.18.0 (BSD-2) · find-libpython==0.5.1 (MIT) ·
fonttools==4.60.1 (MIT) · gdstk==0.9.60 (verify) · gitdb==4.0.12 (BSD-3) ·
gitpython==3.1.45 (GPL-3.0+PSF exception; dev-only) · h11==0.16.0 (MIT) ·
httpcore==1.0.9 (BSD-3) · httpx==0.28.1 (BSD-3) · identify==2.6.12 (MIT) ·
idna==3.10 (BSD-3) · importlib-resources==6.5.2 (PSF) · iniconfig==2.1.0 (MIT) ·
kiwisolver==1.4.9 (BSD-3) · klayout==0.29.12 (verify) · librelane==3.1.0.dev3
(verify) · lln-libparse==0.56.0 (verify) · lxml==6.1.3 (BSD+exception) ·
markdown-it-py==4.2.0 (MIT) · matplotlib==3.10.6 (PSF-based) · mdurl==0.1.2 (MIT) ·
mistune==3.1.3 (BSD-2) · mremote==1.27.0 (MIT) · nodeenv==1.9.1 (BSD-3) ·
numpy==1.26.4 (BSD-3) · packaging==25.0 (BSD-2/Apache-2.0) · pcpp==1.30 (verify) ·
pillow==11.3.0 (MIT-CM) · platformdirs==4.3.8 (Apache-2.0) · pluggy==1.6.0 (MIT) ·
pre-commit==4.2.0 (MIT) · psutil==7.2.2 (BSD-3) · pycparser==2.22 (BSD-3) ·
pygments==2.19.2 (BSD-2) · pyparsing==3.2.5 (MIT) · pyserial==3.5 (BSD-3) ·
pytest==8.4.2 (MIT) · python-dateutil==2.9.0.post0 (BSD-3/Apache-2.0) ·
python-frontmatter==1.1.0 (MIT) · pyyaml==6.0.2 (MIT) · rapidfuzz==3.14.6 (MIT) ·
requests==2.32.4 (Apache-2.0) · rich==15.0.0 (MIT) · semver==3.1.0 (MIT) ·
six==1.17.0 (MIT) · smmap==5.0.2 (MIT) · tinycss2==1.4.0 (MIT) ·
typing-extensions==4.16.0 (PSF) · urllib3==2.5.0 (MIT+exception) ·
virtualenv==20.33.1 (MIT) · wasmtime==35.0.0 (Apache-2.0+exception) ·
webencodings==0.5.1 (BSD-3) · wheel==0.48.0 (MIT) · wrapt==2.5.0 (BSD-3) ·
yamlcore==0.0.4 (verify) · yowasp-runtime==1.78 (verify) ·
yowasp-yosys==0.55.0.0.post944 (verify) · zstandard==0.25.0 (BSD-3)`

## 5. Packet D — AI-use disclosure (draft text for the release)

Draft release text (owner finalizes fields marked [OWNER]):

> **AI use.** This design was developed with AI coding agents in an
> owner-directed workflow. AI/agent contributions include candidate RTL and
> testbenches produced during the G2 candidate evaluation (candidate C128 core,
> selected by the owner in the G2 decision register), the assembler and
> supporting tools, and project documentation. All AI-generated contributions
> were reviewed by a human before adoption; owner review/acceptance is recorded
> in the project decision records (G1 provisional-baseline approval 2026-10-16;
> G2 C128 selection; G4.07 freeze decision 2026-11-19; G5.02 scoped owner
> acceptance). AI assistance is labeled as such throughout and is not
> presented as independent review or certification; self-review is marked as
> self-review where used. An earlier AI-generated CPU experiment in a separate
> repository is not part of this project and is not included in this release.
> [OWNER: name the exact AI tool(s)/model(s) and versions used, and the date
> ranges.] [OWNER: confirm the statement about GDS: the physical artifacts
> were produced by the pinned LibreLane flow (3.1.0.dev3, image
> `d109140b…`) run on the frozen inputs — no AI-generated layout.]

Reviewer checks: (1) the [OWNER] fields are filled; (2) every named AI
contribution maps to a human review record; (3) no AI impersonates a reviewer
(REQ-026); (4) generated contributions have human-reviewed tests (REQ-027).

## 6. Packet E — privacy / sensitive-data review

E.1 **Scan specification (run on the release tree at review time, not on this
draft):**

- Scope: every file in the release tree at the G6.06 commit.
- Patterns: email addresses; key/token shapes (`ghp_*`, `xox[baprs]-*`,
  `AKIA*`, `-----BEGIN ... PRIVATE KEY-----`, bearer tokens); Notion URLs
  (`notion.so/…`, `app.notion.com/…`); private repository names
  (`protocol-emulator-asic-qwen`, `protocol-emulator-asic-g3-physical`,
  `protocol-emulator-asic-submission-progress`, `protocol-emulator-asic`);
  local absolute paths (`/home/dev/…`); internal gate labels (G0–G7 statuses);
  personal handles/names; organizer private email references.
- Method: `grep -rnE` per pattern class + manual review of every hit; record
  each hit, disposition (scrub/justify), and reviewer initials in the
  work-log/Notion (owner channel).

E.2 **Known findings from the 2026-12-03 draft scan** (release-candidate
directories only; `evidence/`, `tt/`, `runs/` excluded as non-release or
submodule; snapshot, not the review scan):

| class | files hit (2026-12-03) | disposition needed |
|---|---|---|
| Notion URLs | `AGENTS.md`, `PROGRESS.md`, `PROJECT_CONTEXT.md`, `docs/change-record.md`, `docs/g2-evaluation-plan.md`, `docs/g2-state-representation-draft.md`, `docs/project-progress.md`, `docs/work-log.md`, `examples/g2-connected-model/README.md`, `examples/g2-evaluation-harness/ac-defect-regressions/common-profile-before-implementation.json`, `examples/g2-evaluation-harness/validated-g201/shared-profile.json` | excluded by A.2 where applicable; scrub from any A.1 document |
| GitHub handle `muchmirul` | `README.md`, `docs/g0-completion-report.md`, `docs/g003-smoke-test.md`, `docs/g004-local-check.md`, `docs/g2-acceptance-runbook-v0.1-draft.md`, `docs/scaffold-provenance.md`, `info.yaml` (top module), `scripts/check.py`, `src/project.v`, `test/*.v` | owner decides: handle is public GitHub identity; keep in A1.4 top-module name (required to start `tt_um_` + be unique) or rename at release identity confirmation |
| email addresses / API keys / private key material | **none found** in the scanned tree (2026-12-03) | re-run at review time |
| private email content | the live D08 page body references an organizer FAQ via a `mail.google.com` private-mailbox URL; G7 entry rule: "do not expose private email contents" | never copy that URL into public docs; cite the organizer FAQ by public URL only |

E.3 **Acceptance mapping (REQ-027 / card):** "no credentials/private email
content or unrelated private files in the intended public release" → E.1 scan
clean + A.2 exclusions enforced + D08 "Reproduction checklist" privacy rows.
Disposition: ______

## 7. Review workflow (ordered; reviewer executes)

1. Confirm the G6.06 single-commit manifest exists and the release commit is
   identified (crosswalk §3.1).
2. Diff the release tree against A.1/A.2 (default-deny). Record every
   exception.
3. Complete Packet B rows (verify-items cleared or waived with owner
   justification).
4. Complete Packet C verify-items (PyPI/upstream license confirmation).
5. Finalize Packet D with the owner; check the four reviewer checks.
6. Run Packet E scan on the release tree; disposition every hit.
7. Confirm the disclosure list (crosswalk §3.5) appears verbatim or in
   equivalent in the release limitations section (A1.10).
8. Sign below; store the signed packet with the release evidence (local repo
   + owner Notion page). Record reviewer identity or explicit self-review
   limitation (REQ-026).

## 8. Sign-off (to be completed by owner/authorized reviewer — NOT completed by this draft)

| field | value |
|---|---|
| reviewer (name or "self-review — <name>, limitation: …") | ______ |
| release commit reviewed | ______ |
| allowlist diff clean (Y/N + exceptions) | ______ |
| license determination accepted (Y/N) | ______ |
| dependency table complete (Y/N) | ______ |
| AI disclosure finalized (Y/N) | ______ |
| privacy scan clean (Y/N + hits) | ______ |
| date | ______ |
| disposition (clear / clear-with-conditions / reject) | ______ |

## 9. Publication scrub flags (for any future public use of this packet itself)

- Notion stage/card/requirement URLs and IDs (sections 1, header).
- Local absolute paths (`/home/dev/…`, g3-physical repo path).
- Private commit refs (`57c21a7…`, `51cd2ad…`, `7c7e199`, `06c1de4`,
  `b86a2a7…`, and WP hashes) unless they become part of the public release.
- Internal gate/REQ labels and statuses (G0–G7 Backlog/Planned, D07-v2
  candidate-only status, G5.05 qualified-negative as internal state).
- Owner handle and repo-visibility history; Glasgow C3 references;
  agent/harness workflow details.

## 10. Assumptions

- The release is the local repository at one G6.06-pinned commit (local repo
  is artifact authority); the sanitized public progress branch is not the
  submission.
- Apache-2.0 (root LICENSE) is the intended release license; owner to confirm.
- The tt deck stays hash-pinned (submodule or vendored) per G6.06 choice;
  B2.1/B2.5 licenses are intentionally left to verify, not asserted.
- "No emails/keys found" reflects the 2026-12-03 scan of release-candidate
  directories only; the authoritative scan is E.1 at review time.
- Packet C.3 licenses are best-effort from package metadata knowledge at
  draft time; rows marked "verify" are not cleared.

## 11. Non-claims

- This is a packet **draft**: no review was performed, no file in the release
  tree was scanned for this draft except the 2026-12-03 candidate-tree snapshot
  in E.2, no license was cleared, no approval was given, no repository
  visibility changed, nothing was published, and G7.02 remains Backlog (G7
  stays Planned). No gate/REQ/status change. No board access, no execution.
