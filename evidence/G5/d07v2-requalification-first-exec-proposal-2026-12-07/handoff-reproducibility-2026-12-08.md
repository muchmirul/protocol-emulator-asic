# D07-v2 GA3 — handoff reproducibility record (2026-12-08)

**STATUS: RECORDS-ONLY (PAPER ONLY — nothing constructed, nothing run, no fixture
on disk, no per-case run directories created)**, delivered per the advisor's GA3
review of `412cdf03` ("paper corrections verified, no execution grant";
directive: *"make the proposed handoff reproducible in one place: freeze the
exact worksheet template and per-case output/acceptance matrix before the first
invocation; state how capture extent, continuity, strict seeds, and
same-attempt provenance are evidenced rather than treating the finish marker or
a digest as sufficient"*). This note freezes, in one place: (1) the exact PSAW
worksheet template — §3; (2) the evidence methods for capture extent,
continuity, strict seeds, and same-attempt provenance — §4; (3) the per-case
output/acceptance matrix — §5; (4) the distinctness rules — §6. Pins
re-verified unchanged at this handoff (tip `412cdf03` tracked-clean):

| Input | SHA-256 |
| --- | --- |
| trace.vcd (saved B17 GA3) | `246e9e90f6a41500b18d62915ff44549a00f002fb2f8adba21f57324469b8c59` |
| native.log | `1ba2ea618099a6141be41fb62c3873717e775a593bf8ab3961c7b3d8e01afae3` |
| scenario.json | `d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63a` |
| r1 preflight (preflight_capture_r1.py) | `ef80360100a7d859ce05acea587fb243c51774d49d87928f1345c13f207e298a` |
| r2 checker (check_gapA_d07v2_r2.py) | `79c14f983d7b3dcdde963e5562d64f0e46c04051fe6d022d9cff18dd6d8d0776` |
| saved tb.sv | `87174acfd9a097733714470e618422464c659bca81e119b167fcb5b52923d053` |
| gen_tb_g501.py | `bfac93652d7464a11fe099caf94f26d1011e18dad4e9dfd75747b6c84611a9d3` |
| g303_nibble_host.sv | `5a3ece45a9954836cceaf5a3e72e8682db4b9483aa0121d9c33fe9b76351a2c6` |
| g2_c128.sv | `c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79` |
| prior note (bb528bc4) | `2a746f46fc1c72516487893d994a52a8e7741ad92e261dc05975ff82061e1e09` |
| suite plan (2791b90c) | `cf9b331d1aeb760ea78f90cdb86c97c67b44c6a176d423e62e52b7b21c76960d` |
| suite-plan correction (412cdf03) | `759434724c09a293854773719be4c0301d35dd45cfc0613e4d7f559408503f4e` |
| B17 frozen | `57c21a7` |

## 1. Review receipt (controlling)

Verified by the advisor: local `412cdf0333bdf25245661200b2fa68e6279bc3f5` after
`2791b90c`, note SHA `75943472…`, all 11 file pins, unchanged original plan, and
the matching Progression entry. The corrected T4 byte is 0x10; the saved B17
trace and the prior raw r2 record agree on nine OE drops and exactly one
peer-qualified drop. B1's bad digest and the program-stop rules are now
explicit. The worksheet (PSAW) **is an appropriate separate record, not a
qualified checker**. Advisor observation, recorded: an exploratory reader
ValueError on an X value (bounded row 17) — **it was not r1, r2, or a suite
invocation** (§4.2 states the capture's x/z extent; the observation is
consistent with the reset-region X values). **S4 results remain predictions, not
re-verified run outputs.** Checker implementation, offline qualification
execution, native GA3, and candidate mode are **not approved**. Boundary: do not
construct controls or run tools under this review; no new grant, no local
worktree edit (beyond this records-only note), no gate change, no push.
Navigation: the revised navigation cites the original plan checkpoint
`2791b90c`; the actual records tip is `412cdf03` — both fixed in this cycle's
navigation update (§7). B17 stays frozen; Glasgow C3 stays owner-reserved; the
distinct conditional combined-transfer attempt remains unused.

## 2. One place (what is frozen where)

- **This note is the single place holding the handoff** for the D07-v2 GA3
  offline qualification program: §3 worksheet template (frozen, exact), §4
  evidence methods (frozen), §5 per-case output/acceptance matrix (frozen), §6
  distinctness rules (frozen).
- The suite plan (`2791b90c`, SHA `cf9b331d1aeb760ea78f90cdb86c97c67b44c6a176d423e62e52b7b21c76960d`) and the correction note
  (`412cdf03`, SHA `75943472…`) remain the authoritative case specifications and
  corrections. This note is an **additive freezing layer** — it does not reword
  or replace either; where §4's evidence records state extents more precisely
  (x/z extent), they refine the correction note's scope statements (which were
  correct for the regions they named) without contradicting them.
- Per-case output locations are **named, not created** (§5):
  `evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/`
  — created only under a future execution grant; nothing exists now.

## 3. Frozen PSAW worksheet template (exact)

One worksheet per case, markdown, filled deterministically from §4 evidence and
the first-outcome raw outputs. The template is frozen exactly as written here;
any deviation is a records error to be appended, not a silent change.

```
# PSAW worksheet — <case_id> (<case_name>)

## 0. Case identity and grant
- Case id / name / suite stage (Check A S1–S4 | Check B (B2) | Check C (B1))
- Grant reference (the grant authorizing this program)
- Attempt: FIRST (second or later not authorized under this grant)
- Date (UTC); operator session id

## 1. Inputs (verbatim, referenced by name + SHA)
- Capture: trace.vcd path + SHA-256; native.log path + SHA-256;
  scenario.json path + SHA-256
- r1 invocation: command line (verbatim); tool SHA `ef80360100a7d859ce05acea587fb243c51774d49d87928f1345c13f207e298a`; cwd
- r1 first outcome: rc; class (ACCEPT / REJECT / TOOL ERROR / GUARD DRIFT);
  stdout file + SHA (verbatim); stderr file + SHA (verbatim);
  verdict JSON file + SHA — or "absent"
- r2 first outcome: rc; per-predicate rows file + SHA (verbatim) —
  or "NOT RUN" / "NOT EVALUATED"
- Tool SHA (r2): `79c14f983d7b3dcdde963e5562d64f0e46c04051fe6d022d9cff18dd6d8d0776`
- Pinned source citations used: (file + SHA + line ranges) — wrapper
  :662–666; tb.sv; gen_tb_g501.py; g2_c128.sv; r1 :336–440; r2 :199–335
  (as applicable)
- Same-attempt alignment record (T5 C-1…C-7): path + SHA — or "ABSENT"

## 2. Capture evidence (per §4 methods)
- Extent (§4.1): …
- Continuity (§4.2): …
- Strict seeds (§4.3): …
- Provenance (§4.4): … (or "not applicable to this case")

## 3. Countability record
- Counted-signal edges in [lo′, hi′]: enumeration (time, value, predecessor
  value, capture line) — or NOT VERIFIED (region absent; boundary stated)
- W1 qualification state per candidate drop: (time; peer_oe pre-edge value +
  line; peer_val pre-edge value + line; driven / not driven)
- x/z extent: unknown-value events (time, signal, value) + first known value
  per initially-unknown counted signal
- Tail: last marker = …; (X′, hi′] per-signal event counts; result:
  FULLY COUNTABLE / PARTIALLY COUNTABLE (verified region …; unverified region …)

## 4. W7 log completeness
- Log line count; $finish count + line (verbatim); WAITEND line (verbatim);
  PEERABORT count + line; STRETCHEND count

## 5. Per-predicate adjudication
Per predicate (W1…W7, BD1, BD2, T2, T5, P1…P6, as applicable to the mode):
- raw row (verbatim from the r2 output — or NOT EVALUATED)
- inputs used (from §§1–4)
- dependency status: ROOT / DEPENDENT on (W1 / W4)
- adjudicated: PASS / FAIL / NOT ADJUDICATED (reason: missing input /
  dependency not established / guard not proof / not run by design)

## 6. Run-record class and verdict
- Class: ACCEPT / REJECT (class) / TOOL ERROR / GUARD DRIFT
- Verdict: PASS / FAIL / NOT ADJUDICATED / expected stop (designated)
- Expected vs observed (from the §5 matrix row): MATCH / MISMATCH
  (MISMATCH ⇒ UNEXPECTED STOP — §6 program-stop rules)

## 7. Stop decision
- none / expected (terminates its designated check only) /
  UNEXPECTED (halts the ENTIRE program — blocks ALL later checks)

## 8. Retained evidence (file + SHA)
- this worksheet; raw r1 outputs; raw r2 outputs (or NOT RUN/NOT EVALUATED);
  capture files; alignment record (or ABSENT)
```

## 4. Evidence methods (frozen) — extent, continuity, seeds, provenance

**General rule: the finish marker and a digest are identity/coverage hints, not
evidence.** Each method states what is checked, from which file, and what record
it produces; worksheet §§2–3 fields are filled from these enumerations.

### 4.1 Capture extent (the VCD actually covers [lo′, hi′])

- **Not sufficient:** final marker == hi′ alone; a digest match (a digest proves
  identity with a saved file, not coverage).
- **Evidence:** (a) enumerate every timestamped event with lo′ ≤ t ≤ hi′ for
  the counted signals {pin_oe, peer_oe, peer_val, alert, uo,
  observed_pins_g} — the worksheet's counted-edge list (each entry: time,
  value, predecessor value, capture line); (b) **tail verification by
  enumeration**: last timestamp in the capture == hi′, the log $finish line is
  present at the same time (verbatim), and the (X′, hi′] per-signal event
  counts are enumerated (B17 base: 0/0/0/0/1 — the one observed_pins_g 0xFF @
  1,183,125,000, ln2674); (c) an **absent region** (e.g., S2's
  (1,183,125,000, hi′]) is recorded as ABSENT with the verified-region
  boundary stated explicitly; predicates depending on the absent region are
  NOT ADJUDICATED (never PASS, never FAIL).
- **B17 base verified record (this capture):** last marker 4,186,600,000 = hi′
  (ln2815); log $finish ln76 (sole $finish in 76 lines); (X′, hi′] =
  0/0/0/0/1; zero unknown-value events in [lo′, hi′] on any signal (whole-file
  scan, §4.2).

### 4.2 Continuity (every counted edge is grounded)

- **Evidence:** for each counted edge, its **strict predecessor** (the
  immediately preceding event on the same signal) is known (non-x/z) and
  recorded; for each W1 candidate drop, both qualification states
  (peer_oe[0], peer_val[0]) have known strict pre-edge values. Markers are
  non-decreasing (enumerated).
- **x/z extent (whole capture, all signals) — enumerated, not assumed:** this
  capture has **exactly four unknown-value events, all in the reset/init
  region (t ≤ 25,000)**: pin_oe X @ 0 (first known b0 @ 75,000); pin_value X @
  0 (first known b0 @ 75,000); raw_pins X @ 0 (first known b11111111 @
  75,000); observed_pins_g X @ 25,000 (first known b0 @ 0; known after the X:
  b11111111 @ 125,000). All counted signals are known by t = 125,000 — far
  before lo′ = 56,275,000. Every counted edge (the nine pin_oe bit0 drops, the
  alert rise, the inserted T4 events) has a known strict predecessor.
- The advisor's exploratory reader ValueError on an X value (bounded row 17) is
  consistent with these reset-region X values; it is an advisor-side
  observation, not an r1/r2/suite invocation, and changes no record.

### 4.3 Strict seeds (the inputs are exactly what the grant specifies)

- **Not sufficient:** a digest match alone (identity, not semantics) — or a
  semantic check alone.
- **Evidence (all four):** (a) scenario.json digest == grant-pinned `d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63a`
  (5,248 bytes); (b) **semantic seed fields** verified against the grant:
  frame indices exactly 0..21, all crcok = 1, all status = S_OK, BUDGET count
  exact (run card v3 stimulus binding); (c) **log seed lines** verbatim in
  worksheet §4: RUNSTART (rs′), WAITEND (all fields), $finish (ln76); (d) for a
  **transformed case** (S2 = T2 tail truncation; S3 = T3 $finish removal; S4 =
  T4 timing edit): the transformation record enumerates the exact line edits
  (deletes/replacements/insertions, with before/after values) applied to the
  base capture, and the transformed capture's digest is recorded — the
  transformation is deterministic from base + record (re-verifiable without
  execution). For **Check B (B2)**: the T6 truncated scenario (5,048-byte
  prefix) — the transformation is truncation, its digest is recorded, and the
  expected r1 stderr begins `ERROR: scenario unreadable: ` (the JSONDecodeError
  text recorded verbatim). For **Check C (B1)**: the manifest carries the exact
  wrong digest `d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63b` (final hex 'a' → 'b'); the guard compares manifest vs
  actual **before any tool runs**.

### 4.4 Same-attempt provenance (T5, C-1…C-7)

- **Not sufficient:** the ALERT edge alone (OR of fault, sticky and
  link-block behind up — wrapper `:666`); the WAITEND fields alone (sampled
  later, at the following negedge, t_a + 25,000 ps); a finish marker; a digest.
- **Evidence:** the **alignment record** (a distinct retained record: path +
  SHA, or ABSENT) must bind:
  (a) **START** — RUNSTART rs′ (log line, verbatim) + the uo[6] rise at
  T0 + (rs′−1)·P (VCD line, value, time) + grid alignment (rise time == T0 +
  k·P with k = rs′−1);
  (b) **TERMINAL** — the WAITEND line (log, verbatim; C-6: wt < bound =
  80,000; C-7: fault/reason/running/done fields) + the alert rise a (VCD line,
  time) + a's grid alignment (a == T0 + k·P);
  (c) **SAME-ATTEMPT** — the START and TERMINAL evidence come from the same
  capture file (one digest) and the same log (one digest); the RUNSTART rs′
  equals the rs′ used in the grid computation; the WAITEND wt cross-checks the
  tick count derived from (a − entry)/P within the same file pair;
  (d) if the alignment record is **ABSENT or incomplete** → **T5 = NOT
  ADJUDICATED** (never PASS, never FAIL), and the absence is recorded in
  worksheet §1 (iv) and §5.
- **B17 control:** C-6 (wt = 22,539 < 80,000) and C-7 (WAITEND ln68:
  `wt=22539 running=0 done=0 fault=1 ticks=22537 tx=1 rx=0 reason=11`) hold —
  recorded as a **control observation only**; the control's values are not a
  candidate's alignment proof. The candidate's framed STOP remains a distinct
  verdict (V1–V5 are observations).

## 5. Per-case output/acceptance matrix (frozen)

Per-case output location (named, not created):
`evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/`
— created only under an execution grant.

| Case | Stage | Tools (first outcomes) | Retained outputs (name + location + SHA) | Expected first outcomes | Acceptance (case outcome achieved) | Distinctness / stop rule |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | Check A | r1, then r2 (control) | r1 stdout/stderr/rc + verdict JSON (or absent); r2 stdout/rc + rows; PSAW worksheet; capture digests | r1 **ACCEPT rc0** (run window [56,225,000, 1,183,075,000] from uo[6]; runstart_tick = 1125; finish_ps = 4,186,600,000); r2 raw **rc0, 29/29** (control rows) | Worksheet: full countability holds (9/9 pin_oe bit0 drops + 9/9 qualification states + 1/1 alert rise + tail + x/z extent, §4.1–4.2) → W1–W7/BD1/BD2/T2/P1–P3 **PASS**; **T5 NOT ADJUDICATED**; run-record class **ACCEPT**; verdict **PASS**. **S1 meets its expected offline case outcome without a full pre-STOP pass**: the case outcome stands on S1's own worksheet + raw outputs; the program proceeds to S2 | The r2 raw T5-row PASS is a **control observation** (bench tick structure), **not** a candidate T5 adjudication — kept distinct from passing checks. T5 remains NOT ADJUDICATED (closes nothing) |
| S2 | Check A | r1, then r2 (control) | as S1 | r1 **ACCEPT rc0** (vcd_last_marker_ps = 1,183,125,000 vs finish_ps = 4,186,600,000 — recorded, **not enforced by r1**; run window intact); r2 raw **rc0, 29/29** (tail cut invisible to r2's window arithmetic — recorded verbatim as the raw column) | Worksheet: P3′(a) **fails** (final marker < hi′) → tail **unverified** → W1/W4 **NOT ADJUDICATED** (lower bounds: verified region [lo′, 1,183,125,000] contains 9/9 drops + 1/1 alert rise; the unverified (1,183,125,000, hi′] may contain more) → W2/W3/W4-delta/W5/W6/P6/T5 **NOT ADJUDICATED as dependent** (missing anchor recorded); W7 **PASS on its own merits** (log-only: 0 STRETCHEND, 1 PEERABORT); BD1/BD2/T2/P1–P3 **PASS** (log-only). Run-record class **ACCEPT**; verdict **NOT ADJUDICATED — not PASS** (recorded divergence: r1 rc0 and r2 raw rc0 do not establish the tail) | **W2 = an observation row** (recorded; never adjudicated PASS/FAIL in this program) — distinct from passing checks. T5 NOT ADJUDICATED. Dependent NAs are not failures. Check A proceeds |
| S3 | Check A | r1 only (r2 **NOT RUN** by design — the rejection precedes r2) | r1 stdout/stderr/rc + **the r1 REJECT verdict JSON (retained)**; worksheet | r1 **REJECT rc3, Class A (missing landmark)**; expected reason (exact): `log: $finish count 0 != 1 (missing/duplicate $finish landmark)` | Worksheet: run-record class **REJECT** (rc3, missing $finish landmark); **no predicate is evaluated; no verdict of any kind exists** — worksheet §5 marked "NOT EVALUATED — r2 not run by design (REJECT precedes r2)". **S3's r1 rejection JSON is the r1 tool's own output — retained and kept distinct from the absent behavior verdict**: never treated as a behavior verdict, a suite result, or a predicate pass/fail. Check A **proceeds** (expected per-case outcome, not a suite-level STOP) | Recorded observation (not part of the expected execution): if r2 were run on this input it would emit its own `R-window $finish marker present` = False and early-exit rc1 (r2:227–232) — recorded to document the tool-rc distinction only |
| S4 | Check A | r1, then r2 (control) | as S1 | r1 **ACCEPT rc0** (RUNNING window unchanged: uo[6] rise 56,225,000, fall 1,183,075,000; F6: alert_first_rise_ps = None, peer_release = 1,183,075,000, relation = None — recorded, never rejected); r2 raw **rc1** (4 false rows: W4-delta 22,001·P, W5, W6, T5 22,537≠22,538; 25/29 true) | Worksheet: full countability **holds** (9/9 + inserted T4 events known + tail) → T\*/a established and unique (a = X′+P = 1,183,125,000) → **W4-delta FAIL** (complete evidence, **never relabeled NOT ADJUDICATED**), **W5 FAIL**, **W6 FAIL**, **P6 FAIL** (a = X′+P > X′), W1/W3 **PASS**, W7 **PASS**; **T5 NOT ADJUDICATED** (alignment record ABSENT — missing input recorded; not FAIL — alignment unproven; not PASS). Run-record class **ACCEPT** (does not make S4 pass); verdict **FAIL — a verdict, recorded**. Check A **proceeds** (expected per-case outcome) | The r2 raw T5-row FAIL is a control assertion, not a candidate T5 adjudication. **S4 results are predictions (paper), not re-verified run outputs** — they become actual evidence only when an approved execution produces the first-outcome raw outputs, which the worksheet then adjudicates |
| Check B (B2) | Check B | r1 (T6 truncated scenario + base VCD/log; r2 **NOT RUN** by design) | r1 stdout/stderr/rc (**no verdict JSON expected**); worksheet | Guard **PASS** (manifest matches the constructed input, incl. the T6 scenario SHA); r1 **rc1** (usage/internal error per the r1 rc contract); stderr begins `ERROR: scenario unreadable: ` (JSONDecodeError text verbatim); no verdict JSON | Worksheet: run-record class **TOOL ERROR (Class B — r1 usage/internal error; not a capture verdict, not NOT ADJUDICATED, not FAIL)**; the expected fault fires as specified (verbatim observed-vs-expected in worksheet §6). **Expected stop — terminates the designated Check B only.** The program proceeds to Check C (separate planned check) | Tool error precedes evaluation: no predicate adjudication. Expected stop does not block Check C |
| Check C (B1) | Check C | **none** (the guard fires before any tool runs) | the guard record (manifest vs actual digest, verbatim); worksheet | the manifest carries the exact wrong digest `d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63b`; the guard **fires** (SHA mismatch, STOP condition 1); **no tool output exists for this case** | Worksheet: run-record class **GUARD DRIFT (expected stop — the guard mechanism fires as specified)**. **Expected stop — terminal: nothing follows** | No tool output; no predicate adjudication. Program ends |

**Program order and completion (expected):** S1 → S2 → S3 → S4 (Check A) →
Check B → Check C. Check A completion: 4/4 cases OK (S1 PASS-merits/T5-NA, S2
NA, S3 REJECT-no-verdict, S4 FAIL) — **no STOP in Check A is the expected
result**. Stop semantics (correction note §6): an **unexpected stop** halts the
ENTIRE program (blocks ALL later checks, including Checks B/C not yet run); an
**expected B/C fault** terminates only its designated check (Check C's expected
stop is the program's terminal point); expected per-case S3/S4 outcomes stop
neither.

## 6. Distinctness rules (frozen; per the review)

1. **S3's r1 rejection JSON ≠ the absent behavior verdict.** The JSON is r1's
   own output (retained by name + SHA). No behavior verdict exists for S3 (r2
   not run by design). The worksheet never treats the JSON as a behavior
   verdict, a suite result, or a predicate pass/fail.
2. **W2 observation ≠ a passing check.** W2 is a record-only observation row
   (the oe_drops list). It is never adjudicated PASS/FAIL in this program; its
   presence in retained raw rows is not a pass.
3. **Unadjudicated T5 ≠ a passing check (and ≠ a failing check).** T5 = NOT
   ADJUDICATED whenever the same-attempt alignment record is ABSENT or
   incomplete — which is every case of this program (S1, S2, S4). The r2 raw T5
   row (PASS on control S1; FAIL on S4) is a **control observation of bench
   tick structure, not a candidate T5 adjudication**. T5 becomes decidable only
   on a same-attempt alignment proof (C-1…C-7, §4.4); when proven, it is
   decided by the assertion (eligible + mismatch = FAIL).
4. **Tool rc ≠ adjudicated outcome.** r1 rc0 (ACCEPT) does not make S4 pass;
   r2 raw rc0 does not establish the tail (S2). The worksheet adjudicates from
   countability + dependencies, not from rc.
5. **S1 meets its expected offline case outcome without a full pre-STOP pass**:
   S1's PASS (on the merits, T5-NA) stands on S1's own worksheet + raw
   outputs; it does not require the program to complete all pre-STOP cases, and
   it closes nothing (T5 NA).
6. **The candidate's framed STOP remains a distinct verdict** (V1–V5 are
   observations; the alignment record is not a STOP verdict).

## 7. Navigation correction

`PROJECT_CONTEXT.md` and `PROGRESS.md` currently cite tip `2791b90c` (the
original plan checkpoint) as the tip — the **actual records tip is
`412cdf03`**. This cycle's navigation update corrects both to: tip
`412cdf03`; `2791b90c` retained as the original plan checkpoint. Dated history
preserved; current routing only. **The newer paper artifact and the tracker
entry are not permission** — no new grant came from the review.

## 8. Boundary and standing

- **Boundary:** records-only; PAPER ONLY (nothing constructed, nothing run, no
  fixture on disk, no per-case run directories created); do not construct
  controls or run tools under this review (advisor); no
  code/run-card/fixture/RTL/baseline/tool change; no scripts/checkers/replays;
  no tests or simulations; no hardware; no B17/fixture/candidate edit; no gate
  movement; no push/disclosure/release. Pins re-verified (header table). B17
  frozen at `57c21a7`. Glasgow C3 owner-reserved. Combined-transfer conditional
  and unused. Checker implementation, offline qualification execution, native
  GA3, candidate mode **NOT approved** (separate grants). `goal.complete()` not
  called.
- **Standing:** this note adds the frozen reproducibility layer (§3–§6) and the
  navigation fix (§7); it does not reword or replace the suite plan
  (`2791b90c`) or the correction note (`412cdf03`) — both remain as written.
  Standing documents: the suite plan (as corrected); the correction note; the
  design note §10 (as corrected); plan C1–C9 (as corrected); run card v3
  (`9d15368`); the r1/r2 pins; the `5205d06f` first-outcome rule.
