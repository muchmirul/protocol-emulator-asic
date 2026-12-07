# D07-v2 GA3 — adjudication correction and C8 source review (2026-12-08)

**STATUS: RECORDS-ONLY CORRECTION + C8 SOURCE REVIEW** delivered per the advisor's
GA3 review of `ec33dd0b` (delegated approval on behalf of the owner). The plan
(`offline-qualification-plan-2026-12-08.md`, SHA `cf9b331d1aeb760ea78f90cdb86c97c67b44c6a176d423e62e52b7b21c76960d`) is **preserved as written**; this note is separately named and supersedes the plan's C3–C5
equivalence claim and the plan/design-note T5 gate wording where they conflict.
No code/run-card change; no generated controls; no scripts/checkers/replays; no
tests or simulations; no native or candidate execution of any kind. All pins
verified unchanged at this handoff (tip `ec33dd0b` tracked-clean):

| Input | SHA-256 |
| --- | --- |
| trace.vcd (saved B17 GA3) | `246e9e90f6a41500b18d62915ff44549a00f002fb2f8adba21f57324469b8c59` |
| native.log | `1ba2ea618099a6141be41fb62c3873717e775a593bf8ab3961c7b3d8e01afae3` |
| scenario.json | `d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63a` |
| r2 checker | `79c14f983d7b3dcdde963e5562d64f0e46c04051fe6d022d9cff18dd6d8d0776` |
| plan | `cf9b331d1aeb760ea78f90cdb86c97c67b44c6a176d423e62e52b7b21c76960d` |
| saved tb.sv | `87174acfd9a097733714470e618422464c659bca81e119b167fcb5b52923d053` |
| gen_tb_g501.py | `bfac93652d7464a11fe099caf94f26d1011e18dad4e9dfd75747b6c84611a9d3` |
| g303_nibble_host.sv | `5a3ece45a9954836cceaf5a3e72e8682db4b9483aa0121d9c33fe9b76351a2c6` |
| g2_c128.sv | `c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79` |

## 1. Three distinct classes (corrects the plan's C3–C5 equivalence)

The plan's claim that "the preflight's fail-closed acceptance set is exactly the
trusted-capture condition" is **false**. Preflight r1 (SHA-verified behavior,
commit `30aca16f` suite) checks knownness over its VCD-derived RUNNING window
[E′, X′] and **records** the last VCD marker and log $finish separately; it does
**not** enforce: strict pre-lo′ state (P2′), paired/continuous capture through
hi′ (P3′), the omitted [E′, lo′) pre-window scan (P4′), or same-tick uniqueness
(P5′). **ACCEPT is necessary, not sufficient.** Three classes are now kept
distinct everywhere:

- **Class A — r1 rejection (fail-closed capture reject):** missing landmarks
  (RUNNING window, required log lines, $finish, dump declarations/timescale),
  malformed/unsupported header, unknown values inside [E′, X′]. Outcome:
  **PREFLIGHT REJECT (rc 3, class recorded)** — the capture does not reach
  adjudication; **no verdict of any kind**; the run stops under the
  first-outcome guard. Rejection is a property of the capture, not of any
  predicate.
- **Class B — tool error:** parser crash (rc 1), internal tool failure.
  Outcome: **TOOL ERROR** — a property of the tool revision, not of the capture
  and not a verdict; no NOT ADJUDICATED label, no FAIL; the run stops (no fix
  or second run under the same grant).
- **Class C — per-predicate verdict eligibility (after ACCEPT):** each
  predicate has its own eligibility, checked and **recorded per capture** from
  the capture itself — never inferred from ACCEPT:
  - W1 / W4: **full countability** (C2, §2 below) over the relevant span;
  - W7 / W3-log: **log completeness** (log reaches $finish; no truncation;
    required lines present);
  - W5 / W6: knownness at the specific sample points (strict pre-a, at a,
    interval (T\*, a));
  - T5: known a + recorded inputs + independent same-attempt alignment proof (§3/§4);
  - P6: a and X′ known.
  **Absence is classified as FAIL only with independently established complete
  coverage for that predicate** (that predicate's coverage record, not mere
  ACCEPT). Incomplete coverage for a predicate → that predicate
  **NOT ADJUDICATED** (never PASS), with the missing input recorded.
- **T\*/a dependencies preserved:** when an anchor (T\* or a) is absent or
  nonunique, the dependent predicates (W3, W4-delta, W5, W6, P6, T5 per the
  design-note §10.3 table) are NOT ADJUDICATED **as dependent**, recorded with
  the missing/nonunique anchor — distinct from direct eligibility failure.

## 2. W1 and W7 corrections (corrects the plan's C2 application)

- **W1 — peer-qualified OE drops.** W1 counts pin_oe bit0 1→0 drops **qualified
  by the peer state** per r2's rule (r2:240–247: drop counted with the
  preceding parsed peer_oe state). Full countability (C2) therefore applies to:
  (i) every candidate pin_oe drop edge (known strict predecessor, no x/z in
  (pred.t, t]), and (ii) the **peer qualification state at each candidate drop**
  (known, not x/z). The uniqueness verdict ("exactly one peer-qualified drop")
  is established only under **full countability over all candidate drops and
  their qualification states**; any uncountable candidate drop or unknown
  qualification → the count over countable drops is a **lower bound** → W1
  **NOT ADJUDICATED** ("k of n candidate drops countable; q of m qualification
  states known"), never PASS, never a bare FAIL. The advisor's case: one
  countable peer-qualified drop at T\* plus one other candidate drop with an
  unknown predecessor or unknown qualification → NOT ADJUDICATED.
- **W7 — complete-log count, not a VCD-edge count.** W7 (0 STRETCHEND /
  1 PEERABORT) counts **log lines** in the RUN span. Its eligibility is **log
  completeness** (log reaches $finish — the log-side analogue of P3′(a) — with
  no truncation and the required line format parseable), **not** VCD-edge
  countability. VCD C2 does not apply to W7. W7 dispositions: log complete →
  PASS/FAIL on the line counts; log incomplete (truncated, $finish absent) →
  **NOT ADJUDICATED** (the lines may exist past the truncation — absence is
  not established), never a bare FAIL; log complete with 0 or ≥2 of a required
  line → **FAIL**.
- B17 control: full countability (W1/W4) and log completeness (W7) both hold on
  the pinned control capture (recorded at design-note §10.7 and the `afccc6a`
  replay) — control W1/W4/W7 counts are established, not lower bounds.

## 3. T5 correction (corrects the plan's C6 gate wording)

- **Arithmetic is the assertion, not the eligibility gate.** The contract T5
  relation (a − T0) % P == 0 AND (a − T0)//P − rs′ == we′.ticks − 1 is the
  statement being tested.
- **Eligibility** (all recorded, per capture): (a) a is known and countable
  (C1/§2); (b) rs′ (RUNSTART line) and we′.ticks (WAITEND line) are recorded
  and known; (c) an **independent same-attempt timing-alignment proof** is on
  record for THIS attempt (§4 defines what it is).
- **If eligible:** arithmetic holds → **T5 PASS**; arithmetic **mismatches →
  T5 FAIL** — complete evidence of cross-stream misalignment under proven
  alignment and known inputs; **never relabeled NOT ADJUDICATED**.
- **If ineligible** (a unknown/nonunique; inputs missing; alignment unproven) →
  **T5 NOT ADJUDICATED** (never PASS, never FAIL), with the missing input
  recorded.

## 4. C8 source review (source-only; exact references)

**Cited (pinned; SHAs in the header table):**

- Saved TB `tb.sv`:
  - `:2` — timescale directive: 1ns/1ps (time unit 1 ns → $time in ns; precision 1 ps).
  - `:4` — `reg clk=0; always #25 clk=~clk;` → clk starts 0; toggles every
    25,000 ps; **posedges at t = 25,000 + k·50,000 (k = 0,1,2,…) — T0 = 25,000,
    P = 50,000; negedges at t = m·50,000 (m = 1,2,3,…)**.
  - `:54–57` — RUNSTART always block: on the **first negedge with
    running == 1**, prints `tick = $time/50` (negedge times are m·50,000 ps =
    m·50 ns, so $time/50 = m, an integer); `rflag` is re-cleared at every
    negedge with running == 0 (self-maintaining).
- Generator `gen_tb_g501.py` (the saved tb.sv is generated from it):
  - `:436` — timescale 1ns/1ps; `:438` — clock (identical to tb.sv:4).
  - `:488–491` — RUNSTART block (line-identical to tb.sv:54–57).
  - `:78–88` — `wait_block`: procedural wait loop `t=0; wt=0;
    while(!(<cond>) && wt<bound) begin @(negedge clk); wt=wt+1;
    if(running) t=t+1; end` followed by the WAITEND $display → WAITEND is
    printed on the first negedge where the wait condition holds (or at the
    bound); **`ticks=` is the DUT's `run_ticks` register sampled at that
    negedge** (not a bench count).
- Wrapper `g303_nibble_host.sv`:
  - `:84–87` — `release_pipe` (3-stage pipeline of `selected_reset_seen`,
    async-cleared by `!release_n`);
  - `:88` — `wire up = release_n && release_pipe[2];`
  - `:665` — `assign uo_out[6] = up ? running : 1'b0;` — **combinational**:
    uo[6] (the VCD `uo` bit 6, "RUNNING") equals the core's `running` register
    **gated by `up`**; it can change at any time `up` or `running` changes.
  - `:666` — `assign uo_out[7] = up ? (fault || sticky || link_blocked) :
    1'b0;` — **combinational** alert (VCD `alert` = uo[7], tb.sv:9).
- Core `g2_c128.sv`:
  - `:32` — `wire [21:0] Now = {1'b0,run_ticks} + 22'd1;`
  - `:92` — `start_accept = start && !running && !host_illegal &&
    !start_bounds && !start_policy_bad && !stop && !clear_execution;`
  - `:368` — `always @(posedge clk)` (the FSM).
  - `:376` — `if(running) run_ticks <= Now[20:0];` — executes at **every
    posedge with running == 1, before the branch chain** (i.e., also at the
    terminal posedge, since running is still 1 until the branch schedules the
    fall).
  - `:386–387` — `else if(start_accept) begin running <= 1; … run_ticks <= 0;
    pc <= {entry_row,4'b0}; …` — **running is set on a posedge** (k_r), with
    run_ticks := 0 at that same posedge.
  - `:394–397` — `else if(end_intent) begin running <= 0; done <= 1; …
    if(stamp) E <= Now[20:0]; …` (one terminal branch; the GA3 gate/limit
    expiry path is a separate branch with the same structure: running falls on
    a single posedge, after the `:376` increment).

**Derivation (bench structure, under the stated conditions):**

1. `running` rises 0→1 at posedge k_r (t_r = 25,000 + k_r·50,000), via
   `start_accept` (core :386–387). `uo_out[6]` rises at exactly t_r **iff
   `up` is high at t_r** (wrapper :665, combinational).
2. The first negedge with running == 1 is the negedge immediately after t_r
   (running cannot change between them — no posedge in between), at
   t_r + 25,000 = (k_r + 1)·50,000 ps = (k_r + 1)·50 ns. There `$time/50 =
   k_r + 1` → **RUNSTART tick rs′ = k_r + 1**, i.e. **k_r = rs′ − 1** and
   **t_r = T0 + (rs′ − 1)·P = rs′·50,000 − 25,000 ps**.
3. Hence, under stable `up`, the uo[6] rise is **25 ns before the RUNSTART log
   event** (rise-to-log separation = P/2 = 25,000 ps):
   - **E′ (uo[6] rise) = rs′·50,000 − 25,000 ps** (a posedge, index rs′ − 1);
   - **RUNSTART log event = rs′·50,000 ps** (a negedge);
   - **checker lower bound lo′ = T0 + rs′·P = rs′·50,000 + 25,000 ps** (the
     **next posedge**, index rs′) — a **different timestamp** from both. The
     relation E′ = T0 + (rs′−1)·P is NOT a 50 ns separation from the actual log
     event.
4. `run_ticks` = j at the j-th posedge after t_r (core :376/:32). At the
   terminal posedge t_a (running falls 1→0), `:376` still executes (running was
   1) → run_ticks := we′.ticks, where **we′.ticks = the number of posedges from
   t_r (exclusive) to t_a (inclusive)**, and the WAITEND line samples that
   register at the following negedge (gen :78–88).
5. The alert (uo[7], wrapper :666, combinational) rises at the terminal posedge
   t_a under stable `up`. Therefore **a = t_a = t_r + we′.ticks·P =
   T0 + (rs′ + we′.ticks − 1)·P** — the contract T5 relation. **The terminal
   sample (uo[6]/uo[7] at t_a) and `run_ticks` are the same event**: the
   terminal posedge both sets run_ticks = we′.ticks and (via the core state the
   alert combines) drives the alert; WAITEND then reports ticks = we′.ticks.
6. **B17 control consistency (recorded, pinned capture):** rs′ = 1125 → E′ =
   56,225,000 ps (observed uo[6] rise — matches); log event = 56,250,000 ps
   (RUNSTART tick = 1125 — matches); lo′ = 56,275,000 ps (r2's bound, distinct
   — matches); we′.ticks = 22,537 → a = 25,000 + (1125 + 22,537 − 1)·50,000 =
   1,183,075,000 ps (observed alert rise / uo[6] fall = X′ — matches); WAITEND
   ticks = 22,537 (matches). All under stable `up` (uo[6] and alert
   transitions in [E′, a] all on the posedge grid — recorded at design-note
   §10.7).

**Conditions for the relation (stated, per attempt):**

- **C-1 (stable up):** `up = release_n && release_pipe[2]` high at t_r and at
  t_a (and no up edge inside (t_r, t_a) that would move uo[6]/alert off the
  posedge grid or mask the alert). If up is low or edges inside, uo[6] does
  not rise at t_r (or the alert is masked) and the relation does not hold —
  the capture must **show** grid-aligned uo[6]/alert transitions (a recorded
  same-attempt property).
- **C-2 (pinned bench structure):** the TB is generated from `gen_tb_g501.py`
  (`:436/438` clock+timescale, `:488–491` RUNSTART, `:78–88` WAITEND); the
  saved `tb.sv` is exactly this for the B17 GA3 capture (line-identical).
- **C-3 (core structure):** `g2_c128.sv` `:32/:92/:368/:376/:386–387/:394–397`
  as cited — running set on a posedge; run_ticks increments at every running
  posedge before the branch chain; single terminal posedge with running
  falling 1→0.
- **C-4 (rflag fresh):** self-maintained by the bench (rflag cleared at every
  negedge with running == 0) — no reset needed.
- **C-5 (single uninterrupted RUN):** no stop/reject/framed_stop/
  clear_execution between t_r and t_a (the GA3 scenario is a single RUN to the
  per-wait expiry).

**Conclusion (per the advisor's direction):** the source-only derivation plus
the B17 control establish the bench-structure relation **under C-1…C-5**.
**The alignment anchor remains UNPROVEN for the candidate**: the same-attempt
evidence required for a candidate's T5 alignment is (i) the candidate's own
RUNSTART rs′′, (ii) its uo[6] rise on the posedge grid at T0 + (rs′′−1)·P with
grid-aligned uo[6]/alert transitions through [E′′, a′′] (evidence for C-1 in
that attempt), (iii) its WAITEND ticks, and (iv) its alert rise a′′ — all from
that attempt's own log + VCD, recorded. **Source-only reasoning and the B17
control are NOT candidate calibration** (reaffirmed). **Candidate T5 remains
NOT ADJUDICATED** until that same-attempt evidence is proven; when proven, T5
is decided by the §3 assertion (mismatch = FAIL).

## 5. Fixed proposed offline suite (PAPER ONLY — not constructed, not run)

One fixed suite, ordered. Each case is run at most once, in order, in a fresh
output location, on hash-pinned inputs (the eight input classes of the
verified r1 suite where applicable, plus the named transforms below).
**First-outcome/no-retry (for any future separately approved execution of
this suite):** per-case invocation, input/tool SHAs, stdout/stderr/rc, and the
recorded verdict (or absent verdict) are captured verbatim; the first result is
final; on guard drift, tool error (Class B), or any unexpected result the run
STOPS — no fixes, no second run under the same grant.

| # | Case (input, named) | Expected r1 (Class A) | Expected per-predicate (Class C) | Expected final |
| --- | --- | --- | --- | --- |
| S1 | Saved B17 positive (pinned capture as-is) | ACCEPT (verified at `30aca16f`) | full countability recorded; W1 PASS (one peer-qualified drop at T\*); W3 PASS; W4 PASS (one rise; delta 22,000·P); W5 PASS; W6 PASS (known 1→0 at a); W7 PASS (log complete); P6 PASS (a = X′); **T5 NOT ADJUDICATED** (no same-attempt alignment proof on record; contract arithmetic holds — recorded as control observation, not candidate alignment) | pre-STOP PASS contributions on the merits; T5 unadjudicated (closes nothing); rc 0 |
| S2 | Accepted but incomplete tail (transform: x/z injected in (X′, hi′] for `alert`, or VCD truncated before hi′, with [E′, X′] intact) | **ACCEPT** (r1's [E′, X′] knownness intact; last-marker/$finish recorded, not enforced) | P3′ unverified → **W1/W4 NOT ADJUDICATED** (tail not verifiable; lower bounds recorded); W5/W6 on their own sample-point knownness; W3/W7 on log completeness (own merits) | **pre-STOP NOT ADJUDICATED — not PASS**; ACCEPT alone never implies tail coverage; rc 0 |
| S3 | Missing landmark (transform: RUNNING window absent, or $finish line removed) | **REJECT rc3 (class: missing landmark)** — Class A | none (no predicate is evaluated) | **no verdict**; run stops under the first-outcome guard |
| S4 | Known wrong timing (transform: alert rise known at a with delta = 22,001·P, tail fully known, all anchors countable) | ACCEPT | W4-delta = 22,001·P ≠ 22,000·P → **FAIL** (complete evidence); P6 → **FAIL** (a > X′); others on the merits | **FAIL — never relabeled NOT ADJUDICATED**; rc 0 (verdict recorded) |
| S5 | Unproven alignment (a known and on-grid, contract arithmetic holds, all other pre-STOP predicates PASS on the merits, no same-attempt alignment proof) | ACCEPT | **T5 NOT ADJUDICATED** (missing input: alignment proof — recorded); W1–W7, P6 PASS on the merits | pre-STOP PASS contributions; T5 unadjudicated; **no T5 PASS claimed**; rc 0 |
| S6 | Tool error (input that triggers a parser error in the pinned checker/preflight) | **TOOL ERROR (rc 1)** — Class B, not a capture verdict | none | stop; **no fix or second run under the same grant**; the Class B record is preserved as-is |

## 6. Reaffirmations and boundary

- **STOP separation:** candidate framed STOP conformity remains a **distinct
  verdict**; V1–V5 are **observations** only and do not pass it; P2 (state =
  STOPPED) remains structural in both modes.
- **Not approved (reaffirmed):** checker implementation; offline qualification
  execution (the §5 suite is paper only); native GA3; candidate mode. Each
  requires its own separate grant.
- **Boundary of this note:** records-only; no code/run-card/fixture/RTL/
  baseline/tool change; no generated controls; no scripts/checkers/replays; no
  tests or simulations; no hardware; no B17/fixture/candidate edit; no gate
  movement; no push, disclosure or release. Pins unchanged (header table).
  B17 frozen at `57c21a7`. C3 owner-reserved. The distinct combined-transfer
  attempt remains conditional and unused. `goal.complete()` not called.
- **Supersession:** this note supersedes the plan's C3–C5 equivalence claim
  (plan §3), the plan's C6 gate wording (plan §4, replaced by §3 here), and
  the design-note §10.1 C2 application to W7 (W7 is a log-count predicate).
  The design-note §10.1/§10.3/§10.5/§10.6/§10.7 and the plan's C1–C2 core and
  §5 (C9) stand as corrected here.
