# D07-v2 GA3 handoff record — append-only erratum (2026-12-08, records-only)

Event ID: `G5-20261208-d07v2-handoff-record-erratum`
Authority: advisor GA3 direction on `708cc7d` (delegated approval on behalf of the owner),
following the GA3 review of `1974b291` / `6fbda8f`. One separately named, append-only
erratum; **not** an in-place edit. Started at the quiet sole-writer handoff from
tracked-clean `708cc7dfdb2a9cdb47009714ababaa1c7fa7711c`; all existing artifact and
input pins verified unchanged at start.

## Scope

The handoff reproducibility record at commit `1974b291`, file
`evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/handoff-reproducibility-2026-12-08.md`,
blob SHA-256 `7ed858ca5132ce1487c721bcc1189d8f55050d79ef6b62e962b19bfff5e243e3`, is
**preserved byte-for-byte**. This erratum cites the original locations and supersedes
**exactly two claims** in it. Both plans, the prior corrections, and all dated history
remain byte-for-byte unchanged. No code, fixture, run card, or original handoff edit.

## Erratum 1 — reference correction (handoff lines 28 and 59)

**As written (superseded):**
- Line 28 (header pin table): `| suite plan (2791b90c) | cf9b331d1aeb760ea78f90cdb86c97c67b44c6a176d423e62e52b7b21c76960d |`
- Line 59 (§2): "The suite plan (`2791b90c`, SHA `cf9b331d1aeb760ea78f90cdb86c97c67b44c6a176d423e62e52b7b21c76960d`) and the correction …"

**Corrected claim:** the SHA-256 of the suite plan at commit `2791b90c`
(`evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/deterministic-offline-presstop-suite-plan-2026-12-08.md`)
is **`f5ff87891bf84ece0f76a092cf4e3e70757bebc8fb819ebb83c97930f289c6f9`**.
The digest `cf9b331d1aeb760ea78f90cdb86c97c67b44c6a176d423e62e52b7b21c76960d` belongs to
the **earlier** plan at commit `ec33dd0b`
(`evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/offline-qualification-plan-2026-12-08.md`).

**Character:** this is a **reference correction (mislabeled pin)** — the cited label
attached the wrong plan's digest to `2791b90c`. It is **not a change to input bytes**:
both plan files are unchanged at their respective commits.

**Verification (offline, `git show … | sha256sum`, re-run this cycle):**
- `git show 2791b90c:…/deterministic-offline-presstop-suite-plan-2026-12-08.md | sha256sum`
  → `f5ff87891bf84ece0f76a092cf4e3e70757bebc8fb819ebb83c97930f289c6f9`
- `git show ec33dd0b:…/offline-qualification-plan-2026-12-08.md | sha256sum`
  → `cf9b331d1aeb760ea78f90cdb86c97c67b44c6a176d423e62e52b7b21c76960d`
- `git show 1974b291:…/handoff-reproducibility-2026-12-08.md | sha256sum`
  → `7ed858ca5132ce1487c721bcc1189d8f55050d79ef6b62e962b19bfff5e243e3` (unchanged; the two mislabeled lines are at 28 and 59)

## Erratum 2 — §4.4(c) field correction (handoff line 223)

**As written (superseded):**
- Line 223 (§4.4(c)): "…equals the rs′ used in the grid computation; the WAITEND wt cross-checks the tick count derived from (a − entry)/P in the same file pair…"

**Corrected claim:** on the **saved B17 control**,
`(1,183,075,000 − 56,225,000) / 50,000 = 22,537`, which matches **`WAITEND.ticks = 22,537`**.
`WAITEND.wt = 22,539` is **only the bench wait-loop count**, used as the C-6 bound guard
(`wt < 80,000`); it is **not** the elapsed core counter. The same-attempt consistency
cross-check in §4.4(c) is therefore the **ticks** field: `WAITEND.ticks == (a − entry)/P`,
with `wt` reported only as the bound-guard value.

**Labeling (required):** this arithmetic is **saved-control arithmetic** (B17 control
record, log ln68: `WAITEND run_i2c_st wt=22539 running=0 done=0 fault=1 ticks=22537 tx=1 rx=0 reason=11`).
It is **not** same-attempt candidate calibration, **not** proof of ALERT cause, and
**not** T5 eligibility. Do not use the T5 arithmetic assertion itself to prove
eligibility. Candidate **T5 remains NOT ADJUDICATED**; the **framed STOP remains
separate**.

**Verification (offline, no tools run):**
- `(1,183,075,000 − 56,225,000)/50,000 = 22,537.0` (exact integer division: 1,126,850,000 / 50,000 = 22,537)
- B17 native log line 68: `WAITEND run_i2c_st wt=22539 running=0 done=0 fault=1 ticks=22537 tx=1 rx=0 reason=11`
  — `ticks` = 22,537 = (a − entry)/P; `wt` = 22,539 (bench wait-loop count)

## Not superseded

Everything else in the handoff record — §3 worksheet template, §4 evidence methods
(aside from the corrected field in §4.4(c)), §5 per-case matrix, §6 distinctness rules,
§7 navigation as written at that time — **stands as written** at `1974b291`. The
worksheet/matrix field-separation requirements from the advisor's review (case MATCH
separate from behavior PASS; W2 records T* only; separate fields for case match /
behavior result / raw tool outputs; r2 invocation + cwd + stderr + verdict JSON or
explicit absence plus raw rows/rc) are recorded in the work log and remain for a
**later** corrected record — **not** part of this erratum (no worksheet redesign under
this grant).

## Pins (all unchanged)

| artifact | commit | SHA-256 |
|---|---|---|
| handoff record (preserved byte-for-byte) | `1974b291` | `7ed858ca5132ce1487c721bcc1189d8f55050d79ef6b62e962b19bfff5e243e3` |
| suite plan (original plan checkpoint) | `2791b90c` | `f5ff87891bf84ece0f76a092cf4e3e70757bebc8fb819ebb83c97930f289c6f9` |
| earlier bounded-offline plan (the mislabeled digest's true owner) | `ec33dd0b` | `cf9b331d1aeb760ea78f90cdb86c97c67b44c6a176d423e62e52b7b21c76960d` |
| suite-plan correction | `412cdf03` | `759434724c09a293854773719be4c0301d35dd45cfc0613e4d7f559408503f4e` |
| B17 trace.vcd | GA3 capture | `246e9e90…` (unchanged) |
| B17 native.log | GA3 capture | `1ba2ea61…` (unchanged) |
| scenario.json (correct seed) | GA3 capture | `d91c33d8…` (unchanged) |

## Stop conditions honored

No revision, pin, writer, or authority drift observed at start or during this cycle;
no more than record correction was needed. This erratum does not include a worksheet
redesign or a review loop. PAPER ONLY.

## Boundary (unchanged)

No checker implementation, control construction, offline qualification, replay, native
GA3, candidate mode, simulation, or hardware. No gate movement, disclosure, push, or
release. B17 remains frozen (`57c21a7`); Glasgow C3 remains owner-reserved; the distinct
combined-transfer attempt remains conditional and unused. Local-only; no remotes.
