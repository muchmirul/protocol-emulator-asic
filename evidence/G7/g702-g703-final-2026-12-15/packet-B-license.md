# G7.02 Packet B — license determination (FINAL-STATE UPDATE, 2026-12-15)

**Scope: DRAFT ONLY — drafts-for-review.** Update to the 2026-12-03 draft
packet (`evidence/tracking/g702-g703-g704-prep-draft-2026-12-03/
g702-draft.md`, section 3 "Packet B"). Structure carries; facts refreshed to
2026-12-15. No license is cleared by this draft; every "verify" row is for
the reviewer (owner or authorized human reviewer) to clear at review time.
Publication gated on the pending human release review.

## 1. Project code determination (refreshed)

Single license **Apache-2.0** for all project-authored code, via the root
`LICENSE` file — stock Apache-2.0 text, sha256
`c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4`
(11,357 bytes), retained unchanged from the TinyTapeout `ttihp-verilog-
template` cmos5l origin (template commit
`b86a2a781484bcab7ba522dc5de540086695a430`), per `docs/scaffold-provenance.md`.
Reviewer check: LICENSE text is stock Apache-2.0; no per-file license header
conflicts; no proprietary code present. Disposition: ______

Note: `docs/scaffold-provenance.md` itself is an internal document (excluded
from the release by Packet A §2.2); the release `NOTICE` (Packet A row A1.9,
not yet produced) must carry the third-party rows below without the internal
paths.

## 2. Third-party provenance rows (refreshed; retain notices in NOTICE)

| # | component | origin / identity of record | license of record | disposition (reviewer) |
|---|---|---|---|---|
| B2.1 | tt tech deck (21 files; `tt_block_8x4_pgvdd.def` `64b52f21…` etc.) | TinyTapeout/tt-support-tools, branch `ihp-sg13cmos5l` (`.gitmodules`); 21-file hash inventory in the G4.07 freeze manifest; deck copies hash-pinned in the precheck input manifests | **VERIFY from upstream repo at review time — not asserted in this draft** | ______ |
| B2.2 | Repo template origin (README/test/docs skeleton) | TinyTapeout/ttihp-verilog-template cmos5l @ `b86a2a781484bcab7ba522dc5de540086695a430` (per `docs/scaffold-provenance.md`) | Apache-2.0 (template) | ______ |
| B2.3 | Upstream test attribution | root `test/test.py` SPDX header "© 2024 Tiny Tapeout / Apache-2.0" (G0 scaffold file; excluded from the release by Packet A §2.2 — row kept for completeness, becomes moot if no scaffold test ships) | Apache-2.0 | ______ |
| B2.4 | IHP PDK `ihp-sg13cmos5l` (sg13cmos5l) | IHP Open PDK; pinned revision `2bbec755dc67ca3db0261c3d6163e15735d66710` (per the PDK SOURCES pin recorded in `evidence/G6/gls-evidence-d07v2-2026-12-14/08-third-party-terms.md`); PDK lives OUTSIDE the repo; never shipped in the release | **Apache-2.0** — recorded evidence: PDK LICENSE file (11,357 bytes, sha256 `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4`) + per-file verilog headers "Copyright 2024 IHP PDK Authors" with Apache-2.0 boilerplate (`08-third-party-terms.md`). **CORRECTION vs 2026-12-03 draft**, which said "foundry license terms (not asserted); not redistributable" — the recorded terms are Apache-2.0. Reviewer verifies against the PDK LICENSE at review time. PDK revision string in the release manifest remains PENDING (deck hash-pinned instead) | ______ |
| B2.5 | PDK-derived cell models in the Set E GLS harness: `sg13cmos5l_stdcell_func.v` + disclosed diff (`evidence/G6/gls-evidence-d07v2-2026-12-14/04-harness/`) | mechanical derivative of the stock PDK verilog models (stock `sg13cmos5l_stdcell.v` `b0adbc84…`, `udp.v` `5491a3ed…`; stock files NOT copied — remain in local cache/run dir) | Apache-2.0 (same provenance as stock models; `08-third-party-terms.md`) | ______ |
| B2.6 | LibreLane flow image | `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` (3.1.0.dev3); image Id == pinned digest verified via `docker image inspect` 2026-12-14 (manifest `flow_identity.image_verification`) | **VERIFY from upstream at review time** | ______ |
| B2.7 | U9 submission `info.yaml` variant (NEW row) | Adopted quoted variant sha256 `9bf435727314260a1072255a44c894f3fa1e938d823aec9c18c2c801c049f521` (1,618 B; byte-copy of the attempt2 submission file; `evidence/tracking/u9-infoyaml-adoption-2026-12-14/`); historical pin `b836b13ee19c215d24ba6da8fc4e95096da4052d58a59a2b89a02c4b902869fc` retained untouched as the phys-d07v2-01 run-record pin. Change: quoting only (project.title line 2 + project.description line 5 double-quoted; inner text byte-identical) per decision D-20261214-u9-infoyaml-adoption. **Both variants preserved.** The submission packet must carry this provenance (Packet A row A1.10); the public variant of `provenance.md` needs the Packet E scrub (session ids/local path) | Project-authored metadata text -> Apache-2.0 (project). Not an endorsement of the historical B17 title/description text as public D07-v2 metadata (per provenance.md) | ______ |
| B2.8 | Precheck toolchain (evidence-only; NOT distributed) | `precheck.py` from the local tool cache (chipsim support tree; per-file hashes in the attempt input-manifests); KLayout 0.30.9 (CLI, inside the pinned LibreLane image); yowasp-yosys 0.63.0.0.post1107 (wasmtime 42.0.0); gdstk 0.9.52; klayout python module 0.30.13; Python 3.12.3 (attempt environment snapshots) | Tool references only — no tool code ships in the release; licenses **VERIFY at review time** if the reviewer wants them recorded in NOTICE | ______ |
| B2.9 | Flow-internal tools (evidence-only; NOT distributed) | Yosys 0.66 (git 86f2ddeb…, clang++ 21.1.8); Magic 8.3 revision 674; Netgen 1.5.320; Icarus Verilog 12.0 (GLS simulator, GPL-2.0-or-later per its `-V` output recorded in `08-third-party-terms.md`); OpenROAD/KLayout (version banners not present at step-log heads; identity = pinned image digest — disclosed limitation) | Tool references only — no tool code ships; only version strings are referenced; licenses **VERIFY at review time** | ______ |
| B2.10 | Any code carried in the A1.18 harnesses (per-WP tooling + Set E harness) | local, project-authored, EXCEPT the B2.5 PDK-derived cell-model files | Apache-2.0 (project) for project-authored blocks | reviewer confirms no third-party blocks beyond B2.5 |

## 3. Determination to record (draft, not cleared)

"The release is distributable under Apache-2.0 for all project-authored code;
third-party components (B2.1–B2.10) are listed with their terms in NOTICE;
the IHP PDK and its cell models are Apache-2.0 per the pinned LICENSE file
and are not shipped in the release (only the disclosed functional derivative
in the test harness, same terms); the flow/precheck tools are external
inputs referenced by version/digest only; the U9 info.yaml quoted variant is
project-authored metadata with retained historical pin and recorded
provenance; no license incompatibility is identified in the release tree
**pending the verify-items above being cleared by the reviewer**."

## 4. Reviewer checks (carried from the draft, refreshed)

1. LICENSE is stock Apache-2.0 (B2.2 origin recorded).
2. B2.1 (tt deck), B2.5/B2.6 (LibreLane), B2.8/B2.9 (tool references)
   verify-items cleared or waived with owner justification.
3. B2.4 PDK license claim verified against the PDK LICENSE file at review
   time (recorded evidence: `08-third-party-terms.md`).
4. B2.7 U9 provenance row: both variants preserved; submission packet carries
   the provenance; public variant scrubbed per Packet E.
5. NOTICE (Packet A row A1.9) produced and covers every third-party row.

## 5. Non-claims

Draft only: no license cleared, no upstream repo fetched for this update, no
NOTICE produced, no publication. The 2026-12-03 draft is preserved unchanged
as history; the B2.4 correction is documented here, not applied to the old
file. No gate/status change.
