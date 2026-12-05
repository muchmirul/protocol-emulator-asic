# G5.04 Gap A — clock-stretch check (REQ-011/016), first batch: legacy absolute-timeout characterization

Date (UTC): 2026-12-05
Authority: owner "solve it" (2026-12-04); in-flight record `0e380c6`. Envelope: 20 s wall /
512 MiB per native invocation (`flock -n` + `timeout -k 5 20` + `ulimit -v 524288`), per
recorded scope (advisor scope decision 2026-12-05: no limit changes). No RTL/freeze change,
no gate change, no publication.

## Disposition (advisor review, 2026-12-05)

Per the G5 worker handoff, Gap A requires an **independent per-wait counter oracle: exact
22,000-edge expiry** (release-relative), with legal NACK recovery and combined/stretch
timing under qualified pad assumptions; "the retained absolute timeout is not a per-wait
bound." The advisor independently reviewed this first batch (2026-12-05) and ruled it
**legacy absolute-timeout control/characterization, not Gap A acceptance**:

- 6/6 RTL hashes independently matched to frozen B17; staged scenario inputs matched
  (only VCD destination changed); both generated benches and checker verdicts replay
  byte-for-byte on copies, without HDL.
- GA1 saved VCD cross-check: SCL controller OE[0] drops at 79,925 ns while the peer
  still holds SCL low; ALERT rises and RUNNING drops at 5,053,075 ns — exactly 99,463
  periods at 50 ns, consistent with WAITEND reason 0x11 at absolute RUN tick 100,000.
- GA2 is a control for the legacy image, not an in-bound control for 22,000.

The release-relative 22,000-edge per-wait expiry check **remains in flight under
`0e380c6`** (no duplicate job, no new grant). First outcomes below are preserved
unchanged as local records.

## First batch (first attempt per scenario is the record; no retries)

| scenario | image | stretch | result |
|---|---|---|---|
| GA1 `ga1-stretch-timeout-200000` | retained 208 B/13-row h2 image (LIMITABS 100000) | 200000 (> absolute limit) | PASS — checker-asserted fault |
| GA2 `ga2-control-h2-stretch-legal-90000` | retained h2 image (byte-identical to git HEAD) | 90000 (legal) | PASS — normal completion |

GA1 WAITEND (recorded): `run wt=100002 running=0 done=0 fault=1 ticks=100000 tx=1 rx=0
reason=11` — byte-for-byte the G4.03 `s7-i2c-stretch-to` recorded WAITEND and the
G4.05 `recon-i2c-stretch-to` EXACT terminal (100000). Checker: 21 frames, 1 run,
0 bad CRC, 0 errors; post-STOP pins released (oe=0), alert latched (1).
GA2 WAITEND (recorded): `done=1 fault=0 ticks=91021 tx=2 rx=0 reason=01` — identical to
the retained h2-i2c-stretch-90000 recorded expectation.

Both sims fit the envelope with margin (7.73 s / 6.50 s wall; compile rc 0).

## Provenance

- RTL: 6 B17 files under `evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/`,
  6/6 SHA-256 match the G4.07 freeze manifest (`provenance.json`).
- Checker: canonical `tb/check_g501.py` (named independent checker), SHA-256 in
  `provenance.json`.
- Scenarios: `scenarios/ga1-stretch-timeout-200000.json` (SHA-256 in `provenance.json`);
  GA2 ran the retained G5.01 scenario byte-identical to git HEAD (verified).
- First-attempt outputs: `attempt-1/<scenario>/` (scenario.json, tb.sv, sim.vvp,
  compile.log/stderr, native.log/stderr, trace.vcd, verdict.json, run-record.txt).
- Batch: `batch-summary.json` (per-phase rc/wall).

## Explicit limits of this batch

- Characterizes the retained image's **absolute** LIMITABS 100000 timeout on frozen B17;
  it does not establish the 22,000-edge per-wait (release-relative) bound (Gap A
  acceptance).
- NACK recovery, combined/stretch timing under qualified pad assumptions, and
  assembly-specific electrical (SDA/SCL voltage-crossing) timing are out of scope here
  (G5.03 holds the electrical-timing evidence question).
- No G5.01 acceptance content; no G6/G7.06 content.

## Second batch — per-wait 22,000-edge expiry (completed 2026-12-05)

### Design (224 B / 14-row variant image)

The frozen B17 core has no op that sets a gate wait limit directly (op 0x17 is the
wait-busy-reason consistency row: `5'h17: dynamic_illegal = limit_valid &&
(arg[0] != wait_busy_reason)`), and a WAIT row (op 0x14) is dynamically illegal without
an active limit (`dynamic_illegal = !limit_valid || due_valid`). The per-wait bound is
therefore built from the core's own event-limit mechanism:

- row 6 (GPIO 8, SCL-release write) gains the **stamp bit** → `E <= Now` at row-6 fire;
- row 7 = **LIMITEVT 22000** (op 0x12) → `L = E + 22000` (per-wait bound, release-relative);
- row 8 = **WAIT cond=2** (observed SCL high) under that limit → fault reason 0x11 at
  `Now >= L` if the slave keeps stretching;
- row 1 = LIMITABS 100000 replaced by NOP (the retained absolute timeout is not a
  per-wait bound and is removed so the only timeout is the 22,000 bound);
- rows 9–13 = legacy rows 8–12 re-pointed (incl. END reason=1).

Image: 224 B, CRC-16/CCITT 0x805F,
SHA-256 `2779f0883cd7e4c2dc3d3e28bcd3cd88f60c9f5f1cf9da22c46d561eac62b402`
(`images/ga3-gate22k-v2-224B.bin`, round-trip verified from the capture scenario
frames). Scenarios: `ga3-gate22k-out-of-bound` (stretch 40000t > 22000),
`ga4-gate22k-in-bound` (stretch 20000t < 22000).

### Oracle (named independent checker)

`check_gapA.py` — pin-level predicates with **exact raw deltas** on the saved captures;
no fitted offsets, no native execution (reads `scenario.json` / `native.log` /
`trace.vcd` only; VCD timescale 1 ps, 50 ns grid, first posedge 25 ns). Pins the exact
image, the controller SCL OE release (the unique OE[0] 1→0 with the peer actively
driving low, at 83,075 ns = run-relative grid 536), sampled SCL, the peer hold/release,
and the terminal. Internal inferences (core stamp E, limit L) are reported separately
and labeled. Verdict: `oracle-verdict.json`.

### Results (all predicates PASS — `oracle-verdict.json`)

| run | T* (SCL OE release) | terminal |
|---|---|---|
| GA3 out-of-bound (stretch 40000t) | 83,075 ns (rel grid 536) | ALERT rises exactly once at **1,183,075 ns = T* + 22,000×50 ns** (raw delta 1,100,000 ns); pre-edge: sampled SCL low, peer holds low (peer_oe[0]=1, val=0); post-edge: peer released at the same timestamp (TB PEERABORT on DUT fault); WAITEND `running=0 done=0 fault=1 ticks=22537 tx=1 rx=0 reason=11`; WAITEND.ticks = ALERT tick + 1; 0 STRETCHEND, 1 PEERABORT |
| GA4 in-bound (stretch 20000t) | 83,075 ns (rel grid 536) | peer stretch release (unique OE[0] 1→0 after T*) at **1,082,125 ns** — raw delta 999,050 ns = **19,981 periods < 22,000**; registered SCL low at the release edge, high 50 ns later (1,082,175 ns); no ALERT rise; WAITEND `done=1 fault=0 ticks=21021 tx=2 rx=0 reason=01`; 1 STRETCHEND, 0 PEERABORT |

Labeled inference (not directly observed): core stamp E = ticks − 22,000 = 537 rel
(= T* grid + 1); L = E + 22,000 = 22,537 = WAITEND.ticks. The observed 22,000-period
expiry is measured from the SCL controller release (T*) to the ALERT/RUNNING fall.

### Records and status of the captures

- Batch-1 first attempts (`attempt-1/`) are the records for the legacy image and are
  unchanged.
- The v2 GA3/GA4 captures under `measurement/` are **later same-input reruns**
  (deterministic; the transcript shows multiple native rc0 runs before parser
  exceptions in a reused directory). They are **not first attempts**; they were
  independently verified by the advisor (image SHA/CRC, T*, ALERT, peer release,
  WAITEND). No duplicate native execution was performed for parser fixes.
- v1 negative design record: the first WCFG design (row 1 WCFG arg=44000 → intended
  22,000 `gate_wait_limit`, row 7 gated PHASE) faulted on its **first attempt** at
  `WAITEND ... ticks=556 ... reason=13` (dynamic_illegal): op 0x17 does not set
  `gate_wait_limit` (it is the wait-busy-reason consistency row), so the WAIT row's
  limit check failed. Design error, not a DUT defect. Superseded by the v2 design.
  Capture preserved at `measurement-v1-wcfg-superseded/`; v1 image bytes recovered
  byte-for-byte (`images/ga3-gate22k-v1-wcfg-208B.bin`, CRC 0x2681).
- `oracle_template.py` and `measurement/pinned-constants.json` (fitted K/T_POST
  throwaway) are **superseded by `check_gapA.py`** and are retained for provenance
  only; they are not the independent oracle (advisor decision 2026-12-05).

### Disclosures

- The original `.bin` artifacts written during the design session (`h2-legacy-208B.bin`,
  `ga3-gate22k-208B.bin` in this directory; `ga3-gate22k-v2-224B.bin` under
  `loader-stop-safety-2026-11-25/image/`) are **not retained as original on-disk
  artifacts**. The authoritative image bytes were recovered byte-for-byte from the
  committed capture `scenario.json` files (round-trip verified: length, CRC-16,
  SHA-256) and re-pinned under `images/` with digests in `capture-manifest.json`. The
  stray v2 copy under `loader-stop-safety-2026-11-25/image/` was verified
  byte-identical to the recovered bytes and removed.
- Five named `trace.vcd` files are force-added as tracked evidence (named, digested in
  `capture-manifest.json`; not a blanket `*.vcd` force-add). `.gitignore` unchanged;
  local-only, no push.
- `99782c7` contained the legacy GA1/GA2 `native.log` files but no `trace.vcd`; the two
  legacy traces are now committed as the named captures above (digests in
  `capture-manifest.json`).

## Current state and open items (2026-12-05)

- Per-wait 22,000-edge expiry: **verified exact** on frozen B17 (out-of-bound: expiry
  at T* + 22,000 periods, fault 0x11; in-bound: release at 19,981 periods, normal
  terminal, no spurious expiry).
- **Still open under Gap A:** legal **NACK recovery** (no NACK stimulus in these
  images; the peer always ACKs), **combined/stretch timing** beyond one stretch point,
  and the electrical/pad-timing question (SDA/SCL voltage-crossing evidence — G5.03
  holds that question). G5.04 acceptance and G5 acceptance therefore remain open.
- No RTL, freeze, budget/capacity, waiver, gate, or publication change. No push.

## Corrections (2026-12-05, advisor material review — appended, dated history preserved)

**C1 — v1 causal claim superseded (root cause unproven).** This report's v1 bullet
claimed: "op 0x17 does not set `gate_wait_limit` (it is the wait-busy-reason consistency
row), so the WAIT row's limit check failed." **Superseded.** In frozen B17
`g2_c128.sv:259` `5'h17: dynamic_illegal = limit_valid && (arg[0] != wait_busy_reason);`
is the consistency check, but `g2_c128.sv:411` `5'h17: begin gate_wait_limit <= arg[19:1];
wait_busy_reason <= arg[0]; end` **explicitly assigns `gate_wait_limit` and
`wait_busy_reason` on op 0x17 fire**. The v1 image's row 7 is PHASE, not WAIT. The v1
first-attempt fault `WAITEND … ticks=556 … reason=0x13` is therefore kept **as an
observation with root cause unproven**; the attribution above is withdrawn. The v2
release-timing result (22,000-edge expiry verified exact) is unaffected.

**C2 — rerun count corrected.** The disclosure "No duplicate native execution was
performed for parser fixes" applied to the **final saved-checker closeout only** and was
read more broadly than it covers. Corrected account of the design session's native
activity (reused paths, before closeout): **at least two v1 GA3 and at least four v2 GA3
native rc0 executions**, several triggered by analyzer failures before the saved captures
were pinned; only the **later GA3 bytes** are verifiable as the evidence of record, and
the **GA4 rerun count is unestablished**. The committed `measurement/` GA3/GA4 captures
remain the qualified evidence (advisor independently verified), and no further native
execution was performed for this correction.

**C3 — manifest revision receipt.** `capture-manifest.json` is preserved unchanged
(pins `report.md` as it existed at `99782c7` and lists the `__pycache__/*.pyc` removed in
`6676196`). The current-state inventory with all 60 recomputed digests and the 2 expected
deltas is `capture-manifest-current-inventory-2026-12-05.json` (58/60 current matches;
advisor replay of the committed checker byte-identical, 24/24).

**Routing pointer (2026-12-05):** current state for this workstream — per-wait 22,000-
edge expiry verified exact (this report), corrections C1–C3 above; NACK recovery,
combined/stretch timing, and electrical/pad timing still open under Gap A; see
`PROJECT_CONTEXT.md` 2026-12-05 checkpoint (tip `9683574`) and the dated smoke handoff
pointer in `docs/g5-worker-handoff.md`.

**C4 — retained v1 GA3 capture lineage qualified (2026-12-05, advisor disposition).**
The **retained v1 GA3 capture bytes must not be called first-attempt**. The first fault
value is as reported (`WAITEND … ticks=556 … reason=0x13`), but because at least two v1
GA3 native rc0 executions ran in **reused paths** before the captures were pinned (C2),
the retained v1 GA3 capture's lineage is **later/unverified**: it is preserved as the
superseded negative record in `measurement-v1-wcfg-superseded/`, not as a first-attempt
artifact. The v2 GA3/GA4 captures under `measurement/` remain the qualified evidence of
record. No files deleted; no re-execution.

**Routing pointer update (2026-12-05):** the pointer above referenced tip `9683574`;
current routing is the 2026-12-05 checkpoint in `PROJECT_CONTEXT.md` (post Gap B
disposition; corrections C1–C4 here). Gap B: executed, CASE 3 physical-STOP-priority
FAIL on B17, **disposition recorded as not approved — Gap B open without waiver,
baseline decision routed to the owner** (see
`evidence/G5/g504-sensitivity-2026-11-21/watchdog-collision-b17-2026-12-05/report.md`).
