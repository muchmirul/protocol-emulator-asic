# D07-v2 GA3 — deterministic offline pre-STOP suite plan (2026-12-08)

**STATUS: RECORDS-ONLY PLAN (PAPER ONLY — not constructed, not run)** delivered per
the advisor's GA3 review of `bb528bc4`: "the next review should be a single
deterministic offline pre-STOP plan with the exact inputs/outputs, dependencies
and stop behavior, not another native run." The prior note
(`adjudication-correction-and-c8-source-review-2026-12-08.md`, SHA `2a746f46…`)
is **preserved as written**; this note supersedes its §5 suite (replaced by §3–§4
here) and extends its §3/§4 T5 conditions (C-6/C-7 added; §6). No new grant or
worktree change came from the review; **nothing is approved**: checker
implementation, offline qualification execution, native GA3, and candidate mode
each require a separate grant. Pins verified unchanged at this handoff (tip
`bb528bc4` tracked-clean):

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
| prior note | `2a746f46fc1c72516487893d994a52a8e7741ad92e261dc05975ff82061e1e09` |
| plan (ec33dd0b) | `cf9b331d1aeb760ea78f90cdb86c97c67b44c6a176d423e62e52b7b21c76960d` |
| B17 frozen | `57c21a7` |

## 1. What the review changed (advisor GA3 review of bb528bc4, controlling)

- **C8 accepted as source-relationship:** the conditional 25 ns separation between
  the RUNNING rise and the RUNSTART log is supported by the pinned sources; the r2
  lower bound is the following posedge; this is **not candidate calibration**;
  **candidate T5 remains NOT ADJUDICATED**.
- **T5 refinement (new conditions C-6/C-7, §6):** grid-aligned uo[6]/ALERT alone
  does **not** establish stable `up` and does **not** distinguish a new expiry
  fault from sticky/link-block changes; a future T5 decision needs
  **independently bound start and terminal evidence**; **WAITEND can also exit at
  its bound**.
- **Suite defects found in the prior note's §5 (all corrected here):** (i) S3
  demanded a suite stop in the middle, making S4–S6 unreachable; (ii) S2 and S3
  were alternatives, not fixed inputs; (iii) S6 had no specified stage or bounded
  fault mechanism.
- **Design rules now in force:** separate each case's expected REJECT/no-behavior
  verdict from suite-level STOP on unexpected result / guard drift / tool error
  (any deliberately tested tool error must be terminal or a separate planned
  check); distinguish each tool's rc from the adjudicated outcome (r1 rc0 does not
  make S4 pass; **pinned r2 returns rc1 on false predicates, not only on tool
  errors**); **W3 is a T\* grid check, not log-only**; **W1 qualifies each drop by
  both known peer_oe[0]=1 and peer_val[0]=0** (r2's exact `driven` filter,
  r2:243–245); in S2 downstream checks **cannot borrow T\*/a from nonunique or
  uncovered counts**; the earlier first-outcome reconciliation (commit `5205d06f`)
  is the authority for the `30aca16f` limit: **the final eight results were not a
  clean first pass**.
- **Not approved (reaffirmed):** checker implementation; offline qualification
  execution; native GA3; candidate mode. Candidate framed STOP remains a distinct
  verdict; V1–V5 are observations.

## 2. Suite architecture (corrected)

### 2.1 Per-case expected disposition vs suite-level STOP

Each case carries a **fully specified expected disposition**: guard result; r1 rc
+ class; r2 rc + expected predicate rows (or NOT RUN); the adjudicated outcome per
predicate (PASS / FAIL / NOT ADJUDICATED with dependency note); the run-record
class. Observed == expected ⇒ the case is **OK** and the check proceeds to the
next case. An expected per-case REJECT (S3) or an expected FAIL verdict (S4) is an
**expected outcome, recorded, not a stop condition**.

**Suite-level STOP conditions (exactly these):**
1. **Guard drift:** the pre-case guard (recompute SHA-256 of every input + tool +
   revision check against the case manifest) reports a mismatch.
2. **Unexpected result:** any observed tool rc, reason line, predicate row, or
   adjudicated input differs from the case's expected disposition.
3. **Unexpected Class B:** r1 rc1 (usage/internal error per its rc contract) or an
   uncaught crash (rc1 + traceback) on a case with no deliberately tested fault
   (i.e., S1–S4, and Check C).
4. **Fault-case deviation:** a deliberately tested fault case (Check B) behaves
   outside its bounded spec (e.g., rc3 instead of rc1).

On STOP: record the case id, observed vs expected (verbatim artifacts:
stdout/stderr/rc of every tool, verdict file or its absence), halt; **no later
case, no fixes, no second run under the same grant**. A deliberately tested fault
whose observed behavior matches the spec is the case's **expected stop**, recorded
as such; it terminates that check (not the program, since Checks B and C are
separate planned checks, §2.4).

### 2.2 Tool rc vs adjudicated outcome (recorded in separate columns)

- **r1 (pinned `ef803601…`):** rc 0 = ACCEPT; rc 3 = REJECT (malformed/incomplete
  evidence or required state unproven during RUN — fail-closed by design;
  malformed/unsupported inputs are Class A, not Class B); rc 1 = usage/internal
  error (the pinned r1's only rc1 path: unreadable scenario).
- **r2 (pinned `79c14f98…`):** rc 0 iff every predicate passes; **rc1 if any
  predicate is false — a false predicate is a VERDICT, not a tool error** (r2:409
  `sys.exit(0 if ok else 1)`). r2 also early-exits (rc1) when W1 or W4 does not
  yield exactly one event (r2:249, r2:262), without evaluating later predicates —
  the un-evaluated rows are recorded as NOT EVALUATED, distinct from false.
- The run record keeps, per case: r1 rc + class, r2 rc + predicate rows (or
  NOT RUN / NOT EVALUATED), and the adjudicated outcome. The three columns may
  disagree by design (S2: r1 rc0, r2 raw rc0, adjudicated NOT ADJUDICATED; S4:
  r1 rc0, r2 raw rc1, adjudicated FAIL) — the disagreement is the recorded
  evidence that raw tool output is not the adjudicated outcome.

### 2.3 Guard

Before every case the runner recomputes SHA-256 of the case inputs and both tools
and compares to the case manifest (base SHAs + transform recipe + constructed-input
SHAs). Guard PASS is part of every case's expected disposition; any mismatch is
STOP condition 1.

### 2.4 Program structure (ordered; each check a separate run record)

- **Check A — behavior (cases S1, S2, S3, S4 in order):** each case in a fresh
  per-case output location; the check completes when all four cases are OK.
  Expected: no STOP in Check A (all four expected dispositions are non-stop).
- **Check B — Class B self-test (single case B2; separate planned check;
  TERMINAL by design):** expected STOP (Class B, §4 Check B) — the stop is the
  expected outcome; nothing follows in Check B.
- **Check C — guard self-test (single case B1; separate planned check;
  TERMINAL by design):** expected STOP (guard drift, §4 Check C) — the stop is
  the expected outcome; nothing follows in Check C.
- Order: A → B → C. Each check: fresh output location, fresh run record, guard
  before its case(s), first-outcome final per case (§2.5).

### 2.5 First-outcome / no-retry (authority: the `5205d06f` reconciliation)

For any future separately approved execution of this program: per case, record the
exact invocation, the guard manifest and its recomputation, input/tool SHAs,
stdout/stderr/rc of each tool, and the verdict file (or its absence) — verbatim,
in the fresh per-case output location. **The first result is final**: never
replaced, relabeled, or superseded by a later batch; no retroactive approval of an
earlier outcome; **the `30aca16f` limit holds — the final eight results were not a
clean first pass, and the first visible rejection (19:34:51Z) was the first
outcome at which work should have stopped**. On STOP, no later case; any re-run
requires a new grant, a new output location, and a run record that references the
preserved first outcome.

## 3. Fixed inputs (exact, deterministic; PAPER ONLY — not constructed here)

Base: the three pinned capture files (header table). All transforms are exact
line/byte operations on the base; at any approved execution the construction runs
first, and each constructed input's SHA-256 is recorded against its recipe (the
guard manifest carries base SHA + recipe + constructed SHA + tool SHAs).

- **T2 (case S2 — accepted but incomplete tail):** keep VCD **lines 1–2676** of the
  base (through the last value event of the `#1183125000` marker group, line 2676
  = `1,` hvalid); discard the rest. Log and scenario: unchanged.
  Properties: final VCD marker = 1,183,125,000 **< hi′ = 4,186,600,000** ($finish,
  r2:230); the counted-signal region [E′, X′] = [56,225,000, 1,183,075,000] is
  fully known; the tail (X′, 1,183,125,000] contains the one known
  observed_pins_g 0xFF event and is then cut; (1,183,125,000, hi′] is absent
  (unverifiable).
- **T3 (case S3 — missing landmark):** delete exactly **log line 76** from the
  base log — the single `$finish` line:
  `…/ga3-gate22k-out-of-bound/tb.sv:658: $finish called at 4186600000 (1ps)`.
  VCD and scenario: unchanged. Properties: $finish count = 0; every other
  landmark intact and in order.
- **T4 (case S4 — known wrong timing):** three exact line edits on the base VCD
  (line numbers refer to the base file; the uo value preceding X′ is
  `b01010000` @ 56,225,000, line 2562 — bit6 = 1 RUNNING, bit7 = 0):
  1. **Delete line 2666** (`1-`, the alert 0→1 at X′ = 1,183,075,000).
  2. **Replace line 2669** (`b10010000 '`, the uo event at X′) with
     `b0100000 '` (U_prev with only bit6 cleared; bit7 stays 0 — RUNNING off, no
     alert).
  3. **Insert after line 2674** (`b11111111 &`, inside the `#1183125000` marker
     group) the two lines `1-` (alert 0→1 at X′+P = 1,183,125,000) and
     `b10010000 '` (uo at X′+P = U_prev with bit6 = 0 and bit7 = 1 — the original
     terminal value).
  Properties: uo[6] falls at X′ (RUNNING exit unchanged); the alert (and uo[7])
  rise at X′+P; alert and uo[7] remain consistent; all values known; markers
  monotone; no new marker; no x/z introduced; log and scenario unchanged.
- **T6 (Check B — bounded fault mechanism, stage = r1 preflight):**
  `scenario.json` truncated to its first **5048** bytes (5248 − 200; the base is
  5248 bytes) → deterministically invalid JSON (verified: `JSONDecodeError`,
  unterminated string near char 4993; the exact exception text is recorded
  verbatim at execution). VCD and log: base, unchanged.
- **B1 manifest (Check C — guard self-test):** inputs = base (all three pinned);
  the manifest's scenario SHA-256 = the actual SHA with its **last hex character
  flipped** (the exact 64-char constant is recorded in the manifest at
  construction). This is the only deliberate deviation; it affects no other case.

## 4. Per-case specifications (exact expected outputs)

Adjudicated outcomes apply the contract as corrected (design note §10 + prior
note §1–§4): full countability (every edge of the target signal in its count span
plus W1's qualification states countable, tail verified) for W1/W4 uniqueness;
log completeness for W7; per-predicate knownness for W5/W6; the T\*/a dependency
table; T5 per §6.

### Check A

**S1 — baseline (input: base capture, no transform)**
- Guard: PASS. r1: **ACCEPT rc0** (recorded: run window [56,225,000, 1,183,075,000]
  from uo[6]; runstart_tick = 1125; finish_ps = 4,186,600,000; vcd markers
  0…4,186,600,000). r2 (control): **rc0, 29/29** (replay-verified at `afccc6a`).
- Adjudicated: full countability **holds and is recorded** (1/1 pin_oe bit0 drop
  countable at T\* = 83,075,000 with both qualification states known — peer_oe
  `b11` @ 82,125,000, peer_val `b0` @ 0; 1/1 alert rise countable at a =
  1,183,075,000; tail verified: final marker = hi′, counted-signal tail
  0/0/0/0/1, no x/z — design note §10.7).
  W1 **PASS** (T\* = 83,075,000, one peer-qualified drop); W2 record; W3 **PASS**
  (T\* on-grid, rel 536); W4 **PASS** (one rise; delta = 1,100,000,000 =
  22,000·P exact); W5 **PASS**; W6 **PASS** (known 1→0 at a); W7 **PASS** (log
  complete; 0 STRETCHEND, 1 PEERABORT); P6 **PASS** (a = X′); BD1/BD2 **PASS**
  (WAITEND present; fields (0,0,1,1,0,11)); T2 **PASS**; P1–P3 **PASS**.
  **T5 NOT ADJUDICATED** — no same-attempt alignment proof on record (§6, C-7
  status); r2's raw T5 row is PASS — **recorded divergence**: a control
  observation of bench tick structure, NOT candidate alignment.
- Final: pre-STOP PASS contributions on the merits; T5 unadjudicated (closes
  nothing). Run record: ACCEPT + PASS (T5 NA). Check A proceeds.

**S2 — accepted but incomplete tail (input: T2)**
- Guard: PASS. r1: **ACCEPT rc0** (recorded observations: vcd_last_marker_ps =
  1,183,125,000 vs finish_ps = 4,186,600,000 — recorded, **not enforced by r1**;
  run window [56,225,000, 1,183,075,000] intact; [E′, X′] known). r2 (control):
  **rc0, 29/29 raw** (the tail cut is invisible to r2's window arithmetic —
  recorded verbatim as the raw column).
- Adjudicated: P3′(a) **fails** (final marker 1,183,125,000 < hi′ 4,186,600,000)
  → tail **unverified** → full countability **does not hold** → W1 **NOT
  ADJUDICATED** (lower bound recorded: 1 countable drop in the verified region;
  the unverified (1,183,125,000, hi′] may contain further drops); W4 **NOT
  ADJUDICATED** (lower bound: 1 countable rise). **T\*/a are NOT established
  (nonunique/uncovered counts — downstream checks must not borrow them):** W2,
  W3, W4-delta, W5, W6, P6, T5 all **NOT ADJUDICATED as dependent** (recorded with
  the missing anchor: "W1/W4 not countable over the full span — tail unverified").
  W7 **PASS on its own merits** (log complete: 0 STRETCHEND, 1 PEERABORT —
  independent of the VCD tail). BD1/BD2, T2, P1–P3 **PASS** (log-only).
- Final: **pre-STOP NOT ADJUDICATED — not PASS**. Run record: ACCEPT (r1 rc0) +
  r2 raw rc0 + adjudicated NA — **recorded divergence** (r1 rc0 and r2 raw rc0 do
  not establish the tail). Check A proceeds.

**S3 — missing landmark (input: T3)**
- Guard: PASS. r1: **REJECT rc3, Class A (missing landmark)** — expected reason
  (exact): `log: $finish count 0 != 1 (missing/duplicate $finish landmark)`.
  r2: **NOT RUN** (contract: preflight REJECT → the run stops before Phase 0;
  recorded as NOT RUN, not executed). No predicate is evaluated. **No verdict of
  any kind.**
- Final: **PREFLIGHT REJECT (class: missing $finish landmark)**; run record:
  REJECT (class) + r2 NOT RUN + no verdict. Check A **proceeds** to S4 (expected
  per-case outcome — not a suite-level STOP).
- Recorded observation (not part of the expected execution): if r2 were run on
  this input it would emit its own `R-window $finish marker present` = False and
  early-exit rc1 (r2:227–232) — recorded here only to document the tool-rc
  distinction.

**S4 — known wrong timing (input: T4)**
- Guard: PASS. r1: **ACCEPT rc0** (RUNNING window unchanged: uo[6] rise
  56,225,000, fall 1,183,075,000; [entry, exit] known; F6 behavior_findings:
  alert_first_rise_ps = **None** (the rise moved past the RUN exit),
  peer_release = 1,183,075,000, relation = None — **recorded, never rejected**).
  r2 (control): **rc1** — raw predicate rows: W1 **PASS** (T\* = 83,075,000;
  qualification states known); W2 PASS; W3 PASS; **W4 FAIL** (alert_rises =
  [1,183,125,000]; delta = 1,100,050,000 = **22,001·P** ≠ 22,000·P); **W5 FAIL**
  (peer_oe = 0 at 1,183,075,000 inside (T\*, a); strict pre-a peer_oe = 0);
  **W6 FAIL** (no peer_oe event exactly at a); W7 PASS; BD1/BD2 PASS; T2 PASS;
  **T5 FAIL** (waitend_ticks 22,537 ≠ 22,538 = alert_tick_rel + 1); P1–P3 PASS
  (25/29 true, 4 false). **The rc1 here is a verdict (false predicates), not a
  tool error.**
- Adjudicated: full countability **holds** (tail known; the inserted events are
  known; [E′, hi′] fully countable) → T\* and a established and unique →
  **W4-delta FAIL — complete evidence, never relabeled NOT ADJUDICATED**;
  **W5 FAIL** (complete evidence: continuity broken — peer release at X′, not at
  a); **W6 FAIL** (complete evidence: pre-a peer_oe = 0 known; no 1→0 release at
  a); **P6 FAIL** (a = X′ + P > X′ — a known timing miss); W1/W3 **PASS**; W7
  **PASS** (log complete, 0/1); **T5 NOT ADJUDICATED** (a known + rs′/we′.ticks
  recorded, but **no same-attempt alignment proof** — the missing input is
  recorded; not FAIL — alignment unproven; not PASS).
- Final: **FAIL — a verdict, recorded** (W4-delta, W5, W6, P6 on complete
  evidence; T5 NA). Run record: ACCEPT (r1 rc0 — **does not make S4 pass**) + r2
  raw rc1 (false predicates = verdict) + adjudicated FAIL. Check A **proceeds**
  (expected per-case outcome).

Check A completion: 4/4 cases OK (S1 PASS-merits/T5-NA, S2 NA, S3 REJECT-no-verdict,
S4 FAIL) — **no STOP in Check A is the expected result**.

### Check B (terminal by design)

**B2 — Class B (input: T6 scenario + base VCD/log)**
- Guard: PASS (manifest matches the constructed input, incl. the T6 scenario SHA).
- r1: **rc1 (usage/internal error per the r1 rc contract)** — expected: stderr
  begins `ERROR: scenario unreadable: ` (the JSONDecodeError text is recorded
  verbatim); **no verdict JSON written**; r2: **NOT RUN**.
- Run record: **TOOL ERROR (Class B — r1 usage/internal error; not a capture
  verdict, not NOT ADJUDICATED, not FAIL)**. **The check STOPS — this is the
  expected stop** (deliberately tested fault, terminal by design, matching its
  bounded spec). The program proceeds to Check C (separate planned check).

### Check C (terminal by design)

**B1 — guard self-test (input: base; manifest with the scenario SHA last-hex
character flipped, §3)**
- The guard **fires before any tool runs** (SHA mismatch, STOP condition 1).
  No tool output exists for this case. Run record: **GUARD DRIFT (expected stop —
  the guard mechanism fires as specified)**. **The check STOPS — the expected
  stop.** Nothing follows.

## 5. Dependencies (explicit; per-predicate inputs and NA propagation)

| Predicate | Inputs (eligibility) | Depends on |
| --- | --- | --- |
| W1 | pin_oe bit0 drop edges in [lo′, hi′] (known strict predecessors, no x/z) + peer qualification states at each candidate drop (peer_oe[0] = 1 known ∧ peer_val[0] = 0 known, strict pre-edge) + tail verified | — |
| W2 | T\* | W1 |
| W3 | **T\* known and countable — a T\* grid check, not log-only** ((T\* − T0) % P == 0) | W1 |
| W4 | alert rise edges in [lo′, hi′] + tail verified | — |
| W4-delta | T\*, a | W1 ∧ W4 |
| W5 | T\*, a + knownness at the sample points (at-or-before T\*, open interval, strict pre-a) | W1 ∧ W4 |
| W6 | a + peer_oe at a (known 1→0: pre-a = 1 known ∧ event-at-a bit0 = 0 known) | W4 |
| W7 | **log completeness only** (log reaches $finish, no truncation, format parseable) | — |
| P6 | a and X′ | W4 |
| T5 | a + rs′ + we′.ticks + same-attempt alignment proof (C-1…C-7, §6) | W4 |
| BD1/BD2, T2, P1–P3 | log / status frames | — |

NA propagation: W1 or W4 NA ⇒ their dependents NA **as dependent** (recorded with
the missing/nonunique anchor, distinct from direct eligibility failure). S2:
W1, W4 (root, tail unverified) ⇒ W2, W3, W4-delta, W5, W6, P6, T5 dependent-NA;
W7 independent (PASS on its own merits). S4: only T5 NA (alignment missing); all
other W-predicates adjudicated on complete evidence.

## 6. T5 status (updated per the review; candidate T5 remains NOT ADJUDICATED)

Same-attempt conditions (all must hold, recorded per attempt) — C-1…C-5 as in the
prior note §4 (stable `up`; pinned bench structure; core structure; rflag
self-maintained; single uninterrupted RUN), now extended:

- **C-6 (WAITEND condition exit, new):** the recorded `wt` **< bound** (the
  scenario `wait_terminal` bound = **80,000**; B17: wt = **22,539 < 80,000** —
  recorded on the control). The wait loop (`gen_tb_g501.py:78–88`) exits early
  only when the condition holds; **wt == bound means the loop may have exited at
  the bound with the condition unsatisfied** — `ticks` is then not the terminal
  sample ⇒ T5 ineligible (NOT ADJUDICATED, missing input recorded).
- **C-7 (terminal cause is a new expiry fault, new):** grid-aligned uo[6]/ALERT
  transitions alone do **not** establish stable `up` and do **not** distinguish a
  new expiry fault from sticky/link-block changes (the alert is
  `fault || sticky || link_blocked`, wrapper `:666` — sticky/link-block can raise
  it with core fault = 0). The terminal cause must be established from the
  WAITEND line's own fields: **fault = 1 ∧ reason ∈ {0x11, 0x12} ∧ running = 0 ∧
  done = 0** — per the pinned core `:359–361` (`limit_valid && Now >= L` or
  `gate_expired` sets 8'h11/8'h12) and `:380–382` (fault branch: running <= 0,
  done <= 0, fault <= 1, reason <= reject_reason). B17 control: WAITEND
  `wt=22539 running=0 done=0 fault=1 ticks=22537 tx=1 rx=0 reason=11` — C-6 and
  C-7 **hold and are recorded on the control capture** (control observation, not
  candidate calibration).
- **Status (unchanged in force):** the alignment anchor **remains UNPROVEN for the
  candidate** — the required same-attempt evidence is the candidate's own
  RUNSTART rs′′, its uo[6] rise at T0 + (rs′′−1)·P with grid-aligned transitions
  through [E′′, a′′], its WAITEND line with wt < bound and fault/reason/running/
  done per C-7, its we′′.ticks, and its alert rise a′′ — all from that attempt's
  own log + VCD, recorded. **Source-only reasoning and the B17 control are NOT
  candidate calibration.** **Candidate T5 remains NOT ADJUDICATED** under the
  current record (never PASS, never FAIL); when C-1…C-7 are proven on one
  attempt, T5 is decided by the assertion (eligible + mismatch = **FAIL**;
  eligible + hold = PASS).

## 7. Reaffirmations and boundary

- **STOP separation:** candidate framed STOP conformity remains a **distinct
  verdict**; V1–V5 are **observations** only and do not pass it; P2 (state =
  STOPPED) remains structural in both modes.
- **Not approved (reaffirmed):** checker implementation; offline qualification
  execution (this plan is **paper only — no transform is constructed, nothing is
  run, no generated controls**); native GA3; candidate mode. Each requires its
  own separate grant.
- **Boundary of this note:** records-only; no code/run-card/fixture/RTL/
  baseline/tool change; no generated controls; no scripts/checkers/replays; no
  tests or simulations; no hardware; no B17/fixture/candidate edit; no gate
  movement; no push, disclosure or release. Pins unchanged (header table). B17
  frozen at `57c21a7`. C3 owner-reserved. The distinct combined-transfer attempt
  remains conditional and unused. `goal.complete()` not called.
- **Supersession:** this note supersedes the prior note's §5 suite (S1–S6 table
  and its S2/S4 expected values) — replaced by §3–§4 here — and extends the prior
  note's §3/§4 T5 conditions with C-6/C-7 (§6). The prior note's §1 Class C line
  "W7 / W3-log: log completeness" is corrected: **W3 is a T\* grid check, not
  log-only** (§5); the prior note's §2 W1 qualification is refined to
  peer_oe[0] = 1 known **and** peer_val[0] = 0 known (§4/§5). Standing: prior
  note §1 class architecture, §2 W7, §3 T5 assertion, §4 C8 derivation, §6
  boundary; design note §10 as corrected; plan C1–C9 as corrected.
