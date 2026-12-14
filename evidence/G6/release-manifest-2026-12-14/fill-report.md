# Fill Report — G6.06 Release Manifest (`release-manifest-g6-2026-12-14` v1.0)

Created: 2026-12-14T12:25:24+00:00 by session `01a26d68-7fec-7253-89af-6d6fb471d2b8` documentation worker.
Scope: documentation-only. Nothing outside `evidence/G6/release-manifest-2026-12-14/`
was created or modified; nothing committed; all evidence read-only.

## 1. Verification tally (hash-checked)

| set | count | checked against | result |
|---|---|---|---|
| release-candidate RTL sources (`candidates/d07-v2/src`, 7 files) | 7 | recomputed sha256 vs `post_pins_d07v2` in `evidence/G6/g6-d07v2-run-20261213/install-receipt-20261213.json` | **7/7 MATCH** |
| installed image sources (`.../g6-d07v2-20261213/c128/src`) | 7 | same receipt | **7/7 MATCH** |
| physical run artifacts (`phys-d07v2-01`) | 15 | recomputed sha256+size vs `evidence/G6/g6-d07v2-run-20261213/run-artifacts.json` | **15/15 MATCH** (all pinned artifacts, incl. the largest: final/odb 73.9 MB, final/def 49.0 MB, 3x SDF ~26.7 MB, 44-* odb 62.3 MB) |
| flow files (`config.json`, `user_config.json`, `info.yaml`, `constraints/screening.sdc`, `tt/tech/.../tt_block_8x4_pgvdd.def`) | 5 | full sha256 vs G4.07 `freeze-manifest.json` + installed image copies | **5/5 MATCH** |
| `tt/` deck | 21 | full sha256 vs freeze-manifest `tt_deck_full_hash_inventory` | **21/21 MATCH** |
| collected report copies (`evidence/G6/g6-d07v2-run-20261213/reports/`: metrics.json/csv, magic-drc.log, netgen-lvs.log, manufacturability.rpt, error.log) | 6 | sha256 vs run-dir originals | **6/6 identical** |

**Total hash-verified: 61 artifact hashes, zero mismatches.**

## 2. Values filled — source and status per manifest section

| manifest value | source | status |
|---|---|---|
| manifest_id / version / created / created_by | task instruction + system clock (UTC) | filled |
| parent_sha `32b41f79c3b0c873e6ef127c4cb4f0837e93a787` | `git rev-parse main` at assembly time | hash/commit-checked; coordinator must re-check before committing |
| launch repo tip `f7d0413a4b673276d5421fbd4785b9e08bf18f80` | `evidence/G6/g6-d07v2-launch-20261213/launch-receipt-20261213.json` | cited (receipt read; not re-hashed) |
| release identity reconciliation (§0) | owner decision `D-20261213-owner-decisions-gap2-g607` in `docs/work-log.md`; crosswalk §3; G6.01 delta `evidence/tracking/g601-d07v2-constraint-delta-2026-12-12/delta.md` | cited (work-log/delta read) |
| RTL 7-file table (§2.2) | recomputed hashes (set 1 above) | **hash-checked** |
| B17 identity `57c21a7…` / `baseline-hw-v0.1` | crosswalk §1; freeze-decision | cited (frozen record; not re-verified here — 140/140 verified at freeze 2026-11-20) |
| image digest / LibreLane 3.1.0.dev3 / PDK / tile / die / corners (§3) | run card §2; launch receipt; freeze-manifest | cited + launch receipt read |
| clock 49.9950005 ns ± 0.5 ns (§3) | run `resolved.json` `CLOCK_PERIOD`/`CLOCK_UNCERTAINTY_CONSTRAINT` (read live) | **value-checked from run data** |
| flow-file hashes (§3) | set 3/4 above | **hash-checked** |
| Yosys 0.66 (sha1 86f2ddeb…), Magic 8.3 rev 674, Netgen 1.5.320, iverilog 12.0 (§3) | run step logs (`06-yosys-synthesis/yosys-synthesis.log`, `62-magic-drc/magic-drc.log`, `66-netgen-lvs/netgen-lvs.log`) + install receipt | **checked from actual logs** |
| run completion 72/72, error.log 0 bytes (§5) | `collection-receipt-20261213.json`; `run-artifacts.json` `run_completed: true` | cited + artifact hash-checked |
| 15-artifact signoff table (§5) | run-artifacts.json + recomputed | **hash-checked** |
| DRC 0 errors / LVS "Circuits match uniquely" / manufacturability all Passed (§5.1) | read verbatim from `magic-drc.log` tail, `netgen-lvs.log` tail, `manufacturability.rpt`; cross-checked `metrics.json` checker counts | **read from actual reports** |
| antenna ORD-0039 warning, disconnected pins 0, illegal overlap 0, PG violations 0 (§5.1, §9.15) | run step `state_in/out.json` + `metrics.json` | **read from actual run data** |
| STA slack table (§5.2) | `55-openroad-stapostpnr/summary.rpt` (read verbatim) + `metrics.json` `timing__setup__ws=4.3313…` | **read from actual report** (4.331 ns slow setup confirmed; not taken from work-log summary) |
| performance rows: area/util 68.716%/wirelength/power/IR drop (§6) | `final/metrics.json` (hash-checked) | **hash-checked source** |
| Step 0 33/34 + s7 disclosure (§6, §9.1) | work-log entries `G6-20261214-step0-s7-mechanism-refined` (commit `06e4f670a4233efe4f024586fbd75de57b2c0bfd`) and `step0-s7-disposition` (commit `d99899faaf96d724a79f0c6c7f05b9c197242f22`) — commits verified via `git show -s` | cited (entries read; commits verified to exist) |
| GLS results + evidence class + X-finding + bring-up note (§6, §9.2–9.5) | `runs/gls-d07v2-20261214/attempt1/report.md` + `verdicts.json`; `evidence/tracking/g605-gls-disposition-2026-12-14/decision-record.md` | cited (all read in full) |
| chipsim track (§6, §9.6) | work-log entries (bootstrap; sim PASS job `7f0a4d5a-d1de-46d2-82ea-5611868f554f`; release FAIL job `e4d40d31-e592-4a0c-a0f9-ce516548ad1a` DPL-0036; record-and-stop) + decision record §D-20261214-chipsim-physical-stop | cited (entries read; job IDs from work-log, not re-queried against chipsim CLI) |
| STOP macro-boundary overrun 28/42, worst 36.19862 ns (§9.7) | run card §4.6 + work-log `G6-20261213-g603-g604-evaluation` §6 | cited |
| carried disclosures 8–14 (§9) | crosswalk §2/§3.5 + draft §9 | cited (frozen records) |
| review disposition PENDING-G6.07 + self-review limitation (§8) | REQ-026 + task instruction | filled as required |

## 3. Could NOT verify (disclosed)

1. **OpenROAD and KLayout exact versions** — no version banner found at the heads of the
   step logs searched (`39-openroad-globalrouting`, `55-openroad-stapostpnr/sta.log`,
   `58-klayout-streamout`). Bound to the pinned LibreLane image digest instead (§3, §9.16).
2. **Chipsim job states** (7f0a4d5a / e4d40d31) — taken from the work-log records; not
   re-queried against the chipsim CLI in this run (optional-track evidence; official
   evidence unaffected).
3. **`final/gds`, `final/lef`, `final/sdc`, `final/vh` and other unpinned `final/` outputs**
   — present and listed by path+size, but NOT hash-pinned by `run-artifacts.json`; no
   independent hash source exists for them (G4.07 pending-inventory scope note).
4. **B17 freeze 140/140 hash set** — not re-verified here (frozen record; verified at
   freeze 2026-11-20 per crosswalk).
5. **PDK revision string** — pending by design (deck hash-pinned; 21/21 verified).

## 4. Items requiring owner / coordinator input

1. ~~**JSON manifest + `.sha256` sidecar** (draft assumption §12.4) vs the markdown-only
   deliverable set specified for this task — coordinator decision.~~ **RESOLVED (finalize
   worker, 2026-12-14):** JSON manifest of record + `.sha256` sidecar generated under
   `evidence/G6/g606-release-manifest-2026-12-14/` per the coordinator's finalize task
   (sidecar = 166 files, repo-relative, `sha256sum -c` all-OK — see §6 below).
2. ~~**"Precheck status" interpretation** (§5.3): ...~~ **RESOLVED (finalize worker,
   2026-12-14):** the official Tiny-Tapeout precheck was run on the final GDS
   (attempt 1 FAIL = U9 info.yaml defect; attempt 2 PASS 10/10, 0 DRC violations).
   Manifest §5.3 rewritten accordingly (v1.1); the "equivalent" framing is removed.
   Remaining owner item: U9 — adopting the fixed `info.yaml` for submission is a
   flow-change decision (hash-pinned file).
3. **Unpinned `final/` outputs** — whether to extend `run-artifacts.json`/add sidecars
   (coordinator decision; would touch evidence outside this output dir, so not done here).
4. **Parent commit re-check** — `parent_sha` is main tip at assembly time
   (32b41f79c3b0c873e6ef127c4cb4f0837e93a787); re-verify `git rev-parse main` immediately before the coordinator commits.
5. **G6.07 reviewer identity** — human reviewer or explicit self-review limitation (REQ-026);
   owner/coordinator action.
6. **D07-v2 re-freeze** — separate owner action after G6.07 (§0); not done here.

## 5. Assumptions recorded

- "Precheck status" on the card is interpreted as the flow's release-gate check set
  (§5.3) — flagged above as an interpretation, not a verified artifact.
- The release commit does not exist yet; `parent_sha` is the assembly-time main tip.
- `created_by` names the agent session only; no owner identity claimed or implied.
- Work-log/commit references were verified to exist via `git show -s`; their contents were
  read, not independently re-executed.


## 6. Finalization addendum (G6.06 precheck+finalize worker, 2026-12-14 ~14:25 UTC)

- **Official precheck outcome:** attempt 1 FAIL/blocked (U9: frozen `info.yaml` `b836b13e...`
  is not strict YAML — precheck crashes in `yaml.safe_load`, no results); attempt 2
  **PASS — 10/10 checks, exit 0**, full SG13CMOS5L KLayout DRC 332 rule categories with
  **0 violations** (~83 min), yowasp-yosys 0.63 syntax check clean. Attempt 2 used the
  minimally-quoted info.yaml **copy**; the frozen original and the physical run tree were
  not modified. Evidence: `evidence/G6/g606-precheck-d07v2-2026-12-14/` (report
  `precheck-report.md` §5–§7; `attempt1/`, `attempt2/`).
- **Manifest revisions:** markdown `release-manifest.md` → v1.1 (§5.3 rewritten, U9 added
  to §11, revision history appended). JSON `release-manifest.json` reconciled: `precheck`
  section filled (attempt1 FAIL + attempt2 per-check results + verdict), U9 annotated with
  the attempt-2 confirmation, U10 → resolved-by-evidence (no failed check), sidecar fields
  updated.
- **Sidecar:** `evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json.sha256`
  — 166 files (`'<hex>  <file>'` lines, repo-relative paths), covering every existing file
  in the worker-state `sidecar_groups` (manifest_of_record_dir, markdown_dir,
  set_A_sources, g6_run_launch_evidence, set_F_constraint_delta, set_G_programs).
  `sha256sum -c` run in the repo root: **166/166 OK, rc=0, zero failures**. Full output:
  `sidecar-check-output.txt` (same dir; intentionally not listed in the sidecar).
  Ordering note: this fill-report.md is itself sidecar-listed, so the sidecar was
  regenerated and the check re-run after this edit; the captured output is authoritative
  for the final file set.
- **JSON reconciliation detail:** the JSON was initially written while attempt 2 was still
  running (`precheck.status = IN-PROGRESS`, U10 `in-progress-at-assembly`); both are now
  replaced with the final results. No other JSON fields changed.

### Remaining owner/coordinator input items (unchanged except as noted)

1. **U9 adoption decision** — whether to adopt the fixed `info.yaml` (quote the two text
   values; inner content byte-preserved; attempt-2 evidence shows the precheck then passes)
   for REQ-001 submission. Flow change to a hash-pinned file — owner-delegated approval
   point. NOT adopted by this worker.
2. **G6.07 reviewer identity** (REQ-026) — human reviewer or explicit self-review
   limitation; owner/coordinator action (unchanged).
3. Items 3–6 of §4 above (unpinned `final/` outputs, parent_sha re-check, D07-v2 re-freeze,
   Set E relocation) remain as recorded.
