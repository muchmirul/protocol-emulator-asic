# D07-v2 GA3 — correction to the deterministic offline pre-STOP suite plan (2026-12-08)

**STATUS: RECORDS-ONLY CORRECTION (PAPER ONLY — nothing constructed, nothing run)**
delivered per the advisor's GA3 review of `2791b90c` ("paper suite verified;
execution not approved"). The suite plan (`deterministic-offline-presstop-suite-plan-2026-12-08.md`,
SHA `f5ff8789…`) is **preserved as written**; this note supersedes the specific
items listed in §10. Pins re-verified unchanged at this handoff (tip `2791b90c`
tracked-clean):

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
| suite plan (2791b90c) | `f5ff87891bf84ece0f76a092cf4e3e70757bebc8fb819ebb83c97930f289c6f9` |
| B17 frozen | `57c21a7` |

## 1. Review receipt (controlling)

Verified by the advisor: local `2791b90c6cb3c1f45a7736d7169001664a5102c9` after
`bb528bc4`; plan SHA `f5ff8789…`; all 11 listed file pins; byte-identical prior
note; Progression entry. The plan separates expected case outcomes from suite
stops, records stage-specific rc and verdicts, and does not reuse uncovered
anchors in S2. **It is a paper deliverable, not qualification evidence.**
Checker implementation, offline qualification execution, native GA3 and
candidate mode are **not approved**. Findings addressed here: (a) the T4
bit-preservation claim is **wrong** — §2; (b) B1 needs an **exact deterministic
wrong-digest value**, not an unspecified last-hex flip — §4; (c) **name the
method and retained evidence for Class C adjudication** — neither pinned tool
emits the contract's coverage, dependency or P6 verdicts; until specified, raw
rc/rows cannot serve as the adjudicator — §5; (d) **unexpected stops must block
all later checks; expected B/C faults may terminate only their designated
checks** — §6; (e) C-6 and the WAITEND fields are **useful guards, not proof**
that the observed ALERT edge is the new core fault at the terminal posedge or
that up stayed high — bind start and terminal evidence separately or leave T5
NOT ADJUDICATED — §7; (f) the bounded transcript row 58 in-memory JSON decode of
the 5,048-byte T6 prefix is an exploratory check, not the pinned r1 invocation,
a generated fixture on disk, or a suite result — preserve that distinction — §8;
(g) current routing cited an older tip in PROJECT_CONTEXT/PROGRESS — §9. No new
grant, no worktree change, no fixture generation, no tests, no push. B17 frozen;
C3 owner-reserved; combined-transfer conditional and unused.

## 2. T4 correction (source-derived, exact; replaces plan §3 T4)

**Wrapper uo encoding** (pinned `g303_nibble_host.sv`, verified):
`:662 uo_out[3:0] = rvalid ? cur_nib : 4'b0000;` · `:663 uo_out[4] = hready;` ·
`:664 uo_out[5] = rvalid;` · `:665 uo_out[6] = up ? running : 1'b0;` ·
`:666 uo_out[7] = up ? (fault || sticky || link_blocked) : 1'b0;`
So bit4 = hready, bit5 = rvalid, bit6 = running (behind up), bit7 = alert
(behind up).

**Base raw values** (verified against the file; 1-based line numbers):
- **U_prev** = uo at 56,225,000, **ln2562 = `b1010000` = 0x50**: bit6 = 1
  (running), bit4 = 1 (hready); rvalid = 0, alert = 0, nib = 0.
- **U_term** = uo at X′ = 1,183,075,000, **ln2669 = `b10010000` = 0x90**:
  bit7 = 1 (alert), bit4 = 1 (hready); running = 0, rvalid = 0.
- **alert** (`-`): exactly two events — 0 @ t = 0 (ln67), 1 @ X′ (ln2666); no
  alert events after X′.
- **uo after X′**: host-bus status-push activity from 1,183,475,000 (ln2698
  0xAF, ln2702 0xA0, …) — every event has bit7 = 1 (alert high) and bit6 = 0
  (running low), consistent with the alert having risen at X′ in the base.

**The plan's recipe was wrong** (advisor finding, confirmed): step 2 proposed
replacing ln2669 with `b0100000` = 0x20 = bit5 only. Relative to U_prev (0x50)
that value **clears hready (bit4) and sets rvalid (bit5)** — it does not preserve
U_prev's other bits. Clearing only bit6 yields **0x10 (`b10000`)**.

**Corrected T4** (three exact line edits; line numbers refer to the base file):
1. **Delete ln2666** (`1-`, the alert 0→1 at X′).
2. **Replace ln2669** (`b10010000 '`) with **`b10000 '`** (= 0x10 = U_prev with
   only bit6 cleared: running = 0; hready = 1; rvalid = 0; alert = 0 — every
   other bit preserved from U_prev). Cross-check: the base terminal (0x90) with
   only bit7 cleared is also 0x10.
3. **Insert after ln2674** (`b11111111 &`, inside the `#1183125000` group) the
   two lines `1-` (alert 0→1 at X′+P = 1,183,125,000) and `b10010000 '` (uo at
   X′+P = 0x90 = U_prev-minus-bit6 with bit7 set — **exactly the base terminal
   value**).

**Resulting semantics (re-derived):** RUNNING (uo[6]) falls at X′ (unchanged —
the r1 F5 window [56,225,000, 1,183,075,000] is preserved: exactly one uo[6]
0→1 rise at 56,225,000 (0x10→0x50, ln2558→ln2562) and exactly one uo[6] 1→0 fall
at X′ (0x50→0x10); all later base uo events already have bit6 = 0); the alert
(uo[7]) rises at **X′+P = 1,183,125,000**; uo[7] stays consistent with the alert
signal over the whole trace (0 until X′+P, then 1; all post-X′ base uo events
from 1,183,475,000 retain bit7 = 1 and are unchanged). All values known; markers
monotone; no new marker; no x/z introduced; pin_oe, peer_oe, peer_val,
observed_pins_g, raw_pins, hnib, hvalid, log and scenario unchanged.

**S4 expected outputs re-verified under the corrected recipe (unchanged from
plan §4 S4):** r1 **ACCEPT rc0** (RUNNING window unchanged; F6
behavior_findings per r1:399–440: `alert_first_rise_ps = None` — the rise at
X′+P lies outside [entry, exit_] and the scan (r1:400–410) finds no rise in the
window; `peer_release_in_run_window = {time_ps: 1,183,075,000, alert_first_rise_ps:
None, relation: None}` — recorded, never rejected). r2 (control) **rc1 — a
verdict, not a tool error** — raw rows: W1 PASS (9 drops, 1 driven — §3); W2
record; W3 PASS (rel 536); **W4 FAIL** (`alert_rises=[1183125000]`, delta =
1,100,050,000 = **22,001·P** ≠ 22,000·P); **W5 FAIL** (peer_oe = 0 at
1,183,075,000 inside (T\*, a) with a = X′+P; strict pre-a peer_oe = 0);
**W6 FAIL** (no peer_oe event exactly at a = 1,183,125,000); W7 PASS; BD1/BD2
PASS; T2 PASS; **T5 FAIL** (alert_tick_rel = 22,537, waitend_ticks = 22,537;
22,537 ≠ 22,538); P1–P3 PASS (25/29). Adjudicated (full countability holds — all
9 drops, 9/9 qualification states, 1/1 alert rise, the inserted events, and the
tail all known): T\* and a established and unique (a = 1,183,125,000) →
**W4-delta FAIL — complete evidence, never relabeled NOT ADJUDICATED**;
**W5 FAIL**; **W6 FAIL** (pre-a peer_oe = 0 known; no 1→0 release at a);
**P6 FAIL** (a = X′+P > X′ — a known timing miss); W1/W3 PASS; W7 PASS;
**T5 NOT ADJUDICATED** (no same-attempt alignment proof — §7; missing input
recorded). Final: **FAIL — a verdict, recorded**; Check A proceeds. **Per the
advisor: do not construct/run from this recipe as written** — the corrected
recipe is paper only, like the prior one.

## 3. S1 countability record corrected (9/9, not 1/1)

Verified against the base capture: the pin_oe bit0 (SCL OE[0]) **1→0 drops in
[lo′, hi′] = [56,275,000, 4,186,600,000] number nine**: 62,425,000; 64,925,000;
67,425,000; 69,925,000; 72,425,000; 74,925,000; 77,425,000; 79,925,000; and
83,075,000 — each with a known strict predecessor value in the capture.
Qualification states (strict pre-edge, both known for every drop): for the eight
drops before 83,075,000, peer_oe bit0 = 0 (last event 0 @ t = 0, ln76) and
peer_val bit0 = 0 (0 @ t = 0, ln75) → **not driven**; for 83,075,000, peer_oe =
3 (`b11`) @ 82,125,000 (ln2654) → bit0 = 1, and peer_val bit0 = 0 @ t = 0 →
**driven**. The r2 W1 raw row is therefore
`oe_drops_in_window=[62425000, 64925000, 67425000, 69925000, 72425000, 74925000, 77425000, 79925000, 83075000] peer_driven=[83075000]`
→ len(driven) == 1 → **W1 PASS, T\* = 83,075,000**. Alert: 1/1 rise countable
(X′; predecessor 0 @ t = 0 known). Tail verified: final VCD marker =
4,186,600,000 = hi′ (ln2815); counted-signal events in (X′, hi′] = 0/0/0/0/1
(pin_oe/peer_oe/peer_val/alert/observed_pins_g — the one observed_pins_g 0xFF @
1,183,125,000, ln2674); no x/z. **S1 full-countability record: 9/9 drops
countable with 9/9 qualification states known + 1/1 alert rise + tail verified**
→ W1–W7/P6 PASS on the merits; **T5 NOT ADJUDICATED** (no same-attempt
alignment proof; r2 raw T5 row PASS = control observation, not candidate
calibration). The plan's "1/1 drop" line is superseded. (S2 lower bounds are
refined accordingly: verified region [lo′, 1,183,125,000] contains 9/9 drops and
1/1 alert rise; (1,183,125,000, hi′] absent.)

## 4. B1 exact wrong digest (replaces "last-hex character flipped")

The actual scenario SHA-256, re-verified at this handoff (5,248 bytes):
`d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63a`. The Check C (B1) manifest carries the scenario SHA-256
**`d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63b`** — the actual value with its final hex character 'a' replaced by
'b' — a fully specified, deterministic wrong digest (no unspecified operation).
All other manifest fields carry the actual SHAs (base capture + both tools).
Expected: the pre-case guard fires on the mismatch **before any tool runs**
(STOP condition 1); run record: **GUARD DRIFT (expected stop — the guard
mechanism fires as specified)**; the check terminates (terminal by design);
nothing follows.

## 5. Class C adjudication: named method and retained evidence (new)

**The pinned tools do not emit the contract's coverage, dependency or P6
verdicts:** r1 emits ACCEPT/REJECT plus observations (rc 0/3/1); r2 emits raw
predicate rows plus rc (0 iff all true, 1 otherwise; early-exit rc1 with
un-evaluated rows). Neither emits a full-countability record, a T\*/a
dependency adjudication, or the P6 verdict as contract objects. **Until the
adjudication is specified, raw rc/rows cannot serve as the adjudicator.**

**Named method: the pre-STOP adjudication worksheet (PSAW)** — a records-only
deterministic derivation (no code; not a pinned tool; distinct from the
separately-unapproved "checker implementation" grant):
- **Inputs (per case):** (i) the first-outcome raw r1 output (rc, class,
  stdout/stderr verbatim, verdict JSON or its absence); (ii) the first-outcome
  raw r2 output (rc, per-predicate rows verbatim, or NOT RUN / NOT EVALUATED as
  applicable); (iii) the case capture (VCD/log/scenario) with SHAs, plus the
  pinned source citations used in the derivation (wrapper `:662–666`; tb.sv;
  gen_tb_g501.py; g2_c128.sv; r1 `:336–440`; r2 `:199–335` as applicable);
  (iv) the same-attempt alignment record for T5 (C-1…C-7), if any.
- **Rules (verbatim application of the contract):** the class architecture
  (A/B/C); full countability (every bit0 edge of the target signal in [lo′,
  hi′] + W1's qualification states at each candidate drop + tail verified); W7
  log completeness; per-predicate knownness (W5/W6); the T\*/a dependency table
  (W1/W4 roots → dependents; **no borrowing** from nonunique/uncovered counts);
  the T5 conditions C-1…C-7; per-predicate adjudicated outcome.
- **Output:** per-predicate **PASS / FAIL / NOT ADJUDICATED** (with dependency
  notes) plus the run-record class (ACCEPT / REJECT(class) / TOOL ERROR / GUARD
  DRIFT + verdict).
- **Retained evidence:** the filled worksheet (one per case) stored in the
  per-case output location, referencing the raw outputs verbatim by file name +
  SHA; the worksheet is a records artifact (markdown), and its derivations are
  fully determined by the rules plus the inputs (deterministic).
- **Raw rc/rows are inputs to the worksheet, not the adjudicator:** e.g., S2 —
  r1 rc0 + r2 raw rc0 → worksheet: P3′(a) fails (final marker
  1,183,125,000 < hi′ 4,186,600,000) → W1/W4 NOT ADJUDICATED (lower bounds: 9
  drops + 1 rise in the verified region [lo′, 1,183,125,000]; the unverified
  (1,183,125,000, hi′] may contain further drops/rises) → T\*/a NOT established
  → W2/W3/W4-delta/W5/W6/P6/T5 NOT ADJUDICATED as dependent; W7 PASS on its own
  merits. S4 — r2 raw rc1 (4 false rows) → worksheet: countability holds →
  T\*/a established → W4-delta/W5/W6/P6 FAIL (complete evidence, never
  relabeled); T5 NOT ADJUDICATED (no alignment record).

## 6. Stop semantics (clarifies plan §2.1/§2.4)

- An **unexpected stop** (any of: guard drift; unexpected result; unexpected
  Class B on a case with no deliberately tested fault; fault-case deviation)
  **halts the ENTIRE program — it blocks ALL later checks**, including Checks B
  and C not yet run. The stop record carries observed-vs-expected verbatim
  (stdout/stderr/rc of every tool, verdict file or its absence); no later case,
  no fixes, no second run under the same grant.
- An **expected B/C fault** (Check B's Class B tool error; Check C's guard
  drift) **terminates only its designated check**: Check B's expected stop does
  not block Check C (a separate planned check); Check C's expected stop is the
  program's terminal point.
- An **expected per-case** REJECT (S3) or FAIL verdict (S4) inside Check A is a
  recorded expected outcome — it stops neither the check nor the program.

## 7. T5 status (C-6/C-7 are guards, not proof)

C-6 (wt < bound) and the WAITEND fields (C-7) are **eligibility guards on the
recorded WAITEND line, not proof** that the observed ALERT edge is the new core
fault at the terminal posedge or that up stayed high: the WAITEND line is
**sampled later** (the following negedge, t_a + 25,000 ps), and ALERT is the
**OR of fault, sticky and link-block behind up** (wrapper `:666`) — the ALERT
edge alone does not identify the new core fault and does not establish stable
up. The **start evidence** (RUNSTART rs′; the uo[6] rise at T0 + (rs′−1)·P with
grid-aligned transitions) and the **terminal evidence** (the WAITEND line with
C-6/C-7 fields; the alert rise a) must be **bound separately** to the
attempt's own timing grid, and the same-attempt alignment proof must then bind
the two to the same attempt. Until that is proven on one attempt: **T5 NOT
ADJUDICATED** (never PASS, never FAIL); when proven, T5 is decided by the
assertion (eligible + mismatch = FAIL). **B17 control:** C-6 holds (wt =
22,539 < bound = 80,000) and C-7 holds (WAITEND line 68: `wt=22539 running=0
done=0 fault=1 ticks=22537 tx=1 rx=0 reason=11` — fault = 1, reason = 0x11 ∈
{0x11, 0x12}, running = 0, done = 0) — **recorded on the control, control
observation only, not candidate calibration**. The candidate's framed STOP
remains a distinct verdict; V1–V5 remain observations.

## 8. T6 distinction (preserved, not elided)

The 5,048-byte T6 prefix (scenario.json[:5048]) was JSON-decoded **in memory**
as a bounded exploratory check (transcript row 58: `JSONDecodeError`,
unterminated string near char 4993). **That is not the pinned r1 invocation,
not a generated fixture on disk, and not a suite result.** The plan's phrasing
("nothing was evaluated") is replaced by this precise statement. The T6
transformation itself remains paper only (not constructed); at any approved
execution the stage is the r1 preflight, the bounded mechanism is the
truncation, and the expected outcome is r1 rc1 (usage/internal error) → TOOL
ERROR (Class B) → expected stop (terminal by design).

## 9. Routing correction

`PROJECT_CONTEXT.md` ("Current authoritative state" line) and `PROGRESS.md`
(D07-v2 status line) cited tip `acbee2e1` — stale. Both are corrected to
`2791b90c` by this cycle's navigation update (dated history preserved; current
routing only). **The newer paper artifact and the tracker entry are not
permission**: no new grant came from the review; nothing is approved.

## 10. Boundary and supersession

- **Boundary:** records-only; PAPER ONLY (no transform constructed, nothing
  run, no generated controls, no fixture on disk); do not construct/run from
  the T4 recipe (prior or corrected) as written (advisor); no
  code/run-card/fixture/RTL/baseline/tool change; no scripts/checkers/replays;
  no tests or simulations; no hardware; no B17/fixture/candidate edit; no gate
  movement; no push, disclosure or release. Pins re-verified (header table).
  B17 frozen at `57c21a7`. C3 owner-reserved. Combined-transfer conditional and
  unused. Checker implementation, offline qualification execution, native GA3,
  candidate mode **NOT approved** (separate grants). `goal.complete()` not
  called.
- **Supersession:** this note supersedes (a) plan §3 T4 recipe — replaced by §2
  (corrected step 2 value `b10000` = 0x10, source-derived); (b) plan §3 B1 —
  replaced by §4 (exact digest `d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63b`); (c) plan §2.1/§2.4 stop wording —
  clarified by §6 (unexpected stop blocks ALL later checks; expected B/C stops
  terminate only their designated checks); (d) plan §4 S1 countability line —
  replaced by §3 (9/9 drops, 9/9 qualification states, 1/1 alert rise, tail
  verified); (e) plan §3 T6 "verified" phrasing — replaced by §8 (in-memory
  exploratory decode; not r1, not a fixture, not a suite result); (f) the stale
  tip citations — fixed by §9. Standing: the rest of the plan (architecture,
  S2/S3 expectations, S4 expectations re-verified in §2, Check B, dependency
  table, T5 conditions, first-outcome rule per 5205d06f); the prior note
  (byte-identical at `bb528bc4`); design note §10 as corrected; plan C1–C9 as
  corrected.
