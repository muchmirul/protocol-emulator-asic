# Independent read-only G0.01 / G0.02 / G0.06 readiness audit

Date: 2026-10-15. Repository: `/home/dev/protocol-emulator-asic`.
Scope: local file review only. No source/doc edits, shell jobs, network access, publication or push performed by this auditor. This file is the only audit output. Current counter physical work belongs to the parent and is not assessed as complete here.

## Assessment

- **G0.01 acceptance supported.** Official rule sources/review dates, selected Ubuntu machine, real RAM/storage, Docker access, exact tool/PDK/template choices and user-confirmed **20 hands-on hours/week** are recorded. Existing baseline is a valid dated snapshot, not a current RTL/physical manifest. No new capacity confirmation is necessary under supplied acceptance.
- **G0.02 scaffold acceptance supported after a small current-state record.** Official paths and the unique chosen top are consistently resolved. Template Apache-2.0 is retained; provenance and dependency ownership/license boundaries are started. No acceptance requirement supplied makes final release identity or full CI/transitive license freeze a G0 blocker. Physical results must separately match current counter RTL before using them for physical G0 acceptance.
- **G0.06 recommendation: freeze 6x4; keep 8x4 conditional.** Current official source snapshot still requires 6x4. The pinned support tools contain both 6x4 and 8x4 tables/DEFs, but availability of an 8x4 template is not organizer authorization. No 8x4 build or approval exists. No baseline allocation/tool/constraint change is recommended.
- **No G0 gate decision made.** Parent-supplied D07 allows explicitly labelled self-review; AI help is not independent certification. Wait for the current counter physical evidence and its dispositions. Do not invent a human-only approval blocker if D07 permits self-review.

## Exact current inputs and paths

Local Git HEAD read from refs: `6f22d96445b39cd1219c078c23bcadcef41b12ae` (not a claim that the changing worktree is clean).

| Input | Selected identity |
| --- | --- |
| Official template | TinyTapeout/ttihp-verilog-template `cmos5l`, `b86a2a781484bcab7ba522dc5de540086695a430` |
| GDS action | TinyTapeout/tt-gds-action `ihp-cmos5l`, `3412659307918422f3f0727917cf9b499aaca588`; external `/home/dev/opt/asic-tools/tt-gds-action` ref matches |
| Support tools | TinyTapeout/tt-support-tools `ihp-sg13cmos5l`, `d66cf179e7bc4d296362ab7e2e3b344dc3c4f665`; `tt/` ref matches |
| PDK | IHP-Open-PDK `2bbec755dc67ca3db0261c3d6163e15735d66710`; `/home/dev/opt/asic-tools/pdk`; HEAD and CMOS5L SOURCES match |
| PDK selection | `ihp-sg13cmos5l`; installer includes sibling `ihp-sg13g2` for shared symlink targets without changing selected process |
| LibreLane | `3.1.0.dev3` |
| Main flow container | `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` |
| Local Python | project `.venv`, Python 3.11.16; `requirements-dev.lock` unchanged from baseline |
| Project | `js-challenge`; `/home/dev/protocol-emulator-asic`; branch `main` |
| Top/source | `tt_um_muchmirul_js_challenge`; `src/project.v`; info.yaml and test/tb.v agree |
| Source list | info.yaml source_files `project.v`; test/Makefile PROJECT_SOURCES `project.v` |
| Selected layout | 6x4; generated `DIE_AREA = 0 0 1289.28 710.64` um; official `tt/tech/ihp-sg13cmos5l/def/tt_block_6x4_pgvdd.def` exists |
| Routing/power pins | `RT_MAX_LAYER = Metal4`; `VPWR`/`VGND` |
| Flow clock | `src/config.json`: CLOCK_PORT `clk`, CLOCK_PERIOD **20 ns**; RUN_CTS=1 |
| Fixture clock | info.yaml `clock_hz = 100000`; 10 us simulation period, **not** same as 20 ns physical constraint and not a measured frequency |

“Unique” top is the chosen username-prefixed top, consistently resolved in local config/test/RTL. No global namespace/organizer registry uniqueness check was performed or is claimed.

The workflow pins the GDS/precheck action and support-tools commit, while generic actions/checkout@v6 and transitive dependencies remain mutable. That is documented release hardening, not a failure to resolve the selected G0 local toolchain.

### Resources and engineering capacity

Original baseline captures Ubuntu 24.04.4 LTS, Linux 7.0.0-38-generic x86_64; i5-10300H 4 cores/8 threads; about 15 GiB RAM and 4 GiB swap. Latest captured `evidence/G0/completion-2026-10-15/environment.txt` reports about **10 GiB available RAM**, **166 GiB free storage** on the 288 GiB filesystem, versus initial 174 GiB free. These are observed, shared-host values, not guaranteed flow memory headroom. Current parent measurement should provide actual container memory data.

20 hours/week was explicitly confirmed 2026-10-13. Existing 204-hour plan, ~257 available hours from Oct13 to Jan11, ~53-hour nominal margin is clearly labelled arithmetic, not a levelled schedule. No estimate/calendar changes are needed just for this audit. Historical adder runtime does not forecast a protocol design's runtime/resource needs.

### Licensing/provenance

Project LICENSE remains Apache-2.0; its SHA matches scaffold manifest. Local support-tools, GDS action and PDK roots also retain upstream Apache-2.0 LICENSE files. The provenance document correctly separates external dependencies/PDK from project licensing and does not publish or relicense them. Component-specific terms still require later release audit; no blanket claim about every bundled EDA tool is warranted. `2024 Your Name` is an upstream source placeholder, explicitly explained. Confirming personal release identity is later work, not a G0 acceptance requirement supplied here.

## Contradictions and smallest fixes

1. **`docs/build-baseline.md` reads as both snapshot and current state.** Its “RTL is still ... adder,” “no public project remote,” “desktop session has older supplementary groups,” final “next physical session” and “local precheck ... not installed” paragraphs are historical 2026-10-13 facts. Current README/provenance says counter and deleted remote; latest inventory already contains docker supplementary group; successful pinned local precheck route exists. Smallest fix: explicitly label this immutable baseline snapshot and add a short dated current-state addendum linking latest counter/physical evidence. Preserve original NOT RUN table as original G0.01 results, not silently rewrite history.
2. **`docs/scaffold-provenance.md` calls the G0.02 scaffold manifest “current source hashes.”** `scaffold-2026-10-14/scaffold-manifest.json` is a dated renamed-adder snapshot. Its RTL, tb, tests, info.yaml and docs hashes necessarily no longer match current counter. Smallest fix: call it a historical G0.02 snapshot and point to a new current counter completion manifest or G0.03 summary. Preserve original snapshot; do not refresh historical hashes in place.
3. **Create one current completion manifest** after parent physical checks settle, linking the unchanged pins plus exact current source hashes/commit or dirty-state hash set, config and evidence paths. G0.03 summary already records current RTL/test/info hashes; avoid duplicating many independently maintained manifests.
4. **Historical adder summary contradiction:** `evidence/G0/renamed-physical-2026-10-14/build-summary.json` says precheck PASS/9 tests but warnings string still ends “Separate precheck pending.” Smallest fix, if historical artifacts are to stay immutable: add a current disposition note clarifying retry passed; otherwise correct only stale “pending” phrase and record docs-only correction. Do not call those adder results current counter results.
5. **After, not before, successful counter physical verification**, update current README, docs/info.md, current G0 task result(s) and current summary to point to matching counter GDS/precheck/GLS evidence and clearly preserve scope. Existing statements that the counter has not been hardened are accurate while parent job remains in flight. No need to edit every frozen historical G0.03 execution artifact; add a dated superseding record.
6. **Do not conflate clocks.** Preserve existing CLOCK_PERIOD 20 ns unless deliberately changing/revalidating flow. State that 100 kHz is fixture stimulus metadata, 20 ns is the actual physical constraint; neither alone is characterized silicon performance. A future change to either must be explicit and tested.
7. **Local-only safeguard:** `.git/config` still contains stale origin `https://github.com/muchmirul/protocolsim.git` and main upstream origin/main despite deleted hosted repo. Provenance correctly says this is historical, not authorization. No push/recreation allowed. Optional local config cleanup should be documented, but no remote mutation was done by auditor.

No false current-counter physical success was found. Historical renamed-adder reports are explicitly combinational and correctly exclude sequential timing/reset/protocol claims. `docs/change-record.md` 2026-10-14 “renamed build must rerun” is valid as a dated entry; a later current-state completion note is enough rather than rewriting dated history.

## Evidence boundaries and freeze recommendations

- Preserve baseline tool/PDK/template commits, 6x4, Metal4, source list/top and existing physical clock constraints for current G0 completion.
- Pin new completion record to actual current counter artifacts, not `toolchain-manifest.json` (original top adder) or `scaffold-manifest.json` (renamed adder).
- Current counter source SHA-256: `3be1b6e0dbebd27bb550249f50e9344d2b538f16de46737bb0d5f3861467a22e`; info.yaml `2aa40e10a0922d300434338097ebf5a8fa8efda48a65becde2d9721cdb832f69`; config `4b192dffa877dcefa4ab969af9dedf105375921aa179c677524fa88ac94bb510`.
- Original adder GDS was top `tt_um_example`, hash `f8aa0fcad69b1f4d0fe76ea38fdb4b9245cd9c313b08cae9e91809cd5d3ac33b`. Renamed **adder** GDS has current top name but hash `38997defc508f0fca43e994f9edbe02c232864df1b49a9bbef931c8610b3a7be`. Neither is current counter evidence, despite matching second top name.
- 8x4 official table/DEF exists (`1724.16 x 710.64` um), but remains conditional on actual organizer authorization, selected template/config compatibility, and its own build/precheck/timing evidence. Do not synthesize/build 8x4 now or represent it as approved capacity.
- Fresh parent-captured official announcement in completion-2026-10-15 confirms 6x4, 8x4 only possible expansion, Jan18 2027 deadline. Final submission form/cutoff/timezone still deferred to organizer; do not make those a local G0 setup blocker.
- D07 stage-review record should include gate/baseline commit/date; reviewer/attendees; entry criteria; artifacts; design/software/DV/physical status; defects/risk acceptance; decision (pass/fail/conditional/reopened); actions/owner/due dates. Explicitly identify self-review and AI assistance. Parent supplied these criteria from Notion; no local D07 file was found.

## Suggested task-result wording

**G0.01:** PASS — local development baseline and 20 h/week capacity evidenced; official sources refreshed today. No architecture/protocol/physical signoff implied.

**G0.02:** PASS for scaffold acceptance after current-state manifest/provenance addendum — chosen top/source paths resolve, official CMOS5L inputs pinned, template license retained and attribution started. Final publication identity/transitive dependency audit deferred to release. Physical verification reported separately for matching current counter.

**G0.06:** PASS for baseline allocation decision — 6x4 retained. 8x4 explicitly conditional and not used; no official allocation approval or independent 8x4 physical evidence claimed.

These are evidence-based audit recommendations, not a D07 G0 approval or independent certification. No constants were changed by this auditor. Assumptions: supplied acceptance text is authoritative for these tasks; parent performs Notion updates, source edits and current counter physical evidence assessment.
