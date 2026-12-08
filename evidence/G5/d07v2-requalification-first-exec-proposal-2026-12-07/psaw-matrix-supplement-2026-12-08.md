# D07-v2 GA3 — PSAW matrix supplement (2026-12-08)

**STATUS: RECORDS-ONLY ACCEPTANCE ADDENDUM (PAPER ONLY — nothing implemented, nothing
invoked, nothing constructed, no fixture on disk, no per-case run directory created).**
Delivered per the advisor's GA3 decision on `7e388a2` (delegated approval on behalf of
the owner): *"Freeze one controlling per-case worksheet/matrix supplement, not another
experiment."* This supplement (1) freezes the per-case worksheet rows with exact input
identities and proposed invocations/cwd (or NOT RUN), the first-outcome record fields,
and **three separate frozen fields** — case MATCH, behavior result (including absent or
NOT ADJUDICATED), and stop decision — with W2 as a T* observation only; (2) specifies,
per case, the concrete read-only evidence and the expected disposition for the three
provenance classes — acquisition/derivative lineage, uninterrupted dump coverage
including the full counted tail, and actual strictly-earlier VCD predecessors with
unknown/conflicting-state handling — and, where the evidence is unavailable, names the
missing artifact or fact, records the affected assertion as NOT ADJUDICATED, and flags
the case/matrix as **not execution-ready** rather than lowering the bar or silently
changing expected outcomes; (3) references the exact corrected T4 0x10 recipe and the
six-case order, including observed-vs-expected stop boundaries and first-outcome
retention with no edits/retries after any unexpected result.

**Supersessions (narrow, explicit; all other bytes of the cited documents preserved as
written):** (i) handoff record §5, S1 acceptance column — the phrase "W1–W7 … PASS" is
superseded **for W2 only**: W2 is a T* observation only (r2:249 is a record line, always
true, never adjudicated PASS/FAIL — distinctness rule 2, handoff §6); W1 and W3–W7,
BD1/BD2, T2, P1–P3 remain PASS-on-the-merits, conditioned on the §2 bindings below.
The same W2-inclusive "W1–W7/P6 PASS" phrasing in the correction note §3 is superseded
for W2 only. (ii) The handoff §4.1–4.2 present-event inventory plus end marker, and the
§4.4 paired hashes, are **supporting** read-only evidence, not by themselves proof of
uninterrupted capture or of co-acquisition (advisor decision on `7e388a2`); §2.2 here
adds the concrete additional read-only evidence (the bench dump-enable source fact and
the named missing artifacts) and the per-case expected dispositions. Nothing else is
reworded: the suite plan (`2791b90c`, blob `f5ff8789…`), the correction note
(`412cdf03`, blob `75943472…`), the handoff record (`1974b291`, blob `7ed858ca…`,
preserved byte-for-byte), the erratum (`fd7d374`), the PSAW worksheet template
(handoff §3), and the distinctness rules (handoff §6) all stand as written.

**Start state (verified before writing; quiet sole writer):** HEAD
`7e388a270a51ae13cd2cf4ac2080b49d2b608869`, tracked-clean; all pins re-verified
unchanged (§8). No revision/pin/writer/authority drift observed.

## 1. Per-case worksheet rows (controlling)

Common to all cases: base inputs are the three pinned capture files at
`evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/measurement/ga3-gate22k-out-of-bound/` — `trace.vcd` `246e9e90f6a41500b18d62915ff44549a00f002fb2f8adba21f57324469b8c59`;
`native.log` `1ba2ea618099a6141be41fb62c3873717e775a593bf8ab3961c7b3d8e01afae3`;
`scenario.json` `d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63a`
(5,248 bytes). Tools: r1 = `evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/preflight_capture_r1.py` (`ef80360100a7d859ce05acea587fb243c51774d49d87928f1345c13f207e298a`);
r2 = `evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/check_gapA_d07v2_r2.py` (`79c14f983d7b3dcdde963e5562d64f0e46c04051fe6d022d9cff18dd6d8d0776`).
Interpreter: `/usr/bin/python3` (Python 3.12.3, as recorded in the control-replay pins).
Per-case output location (NAMED, NOT CREATED; created only under an execution grant):
`evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/`. Proposed cwd for all invocations: the repository root
`/home/dev/protocol-emulator-asic-qwen` (paths below relative to it). Derived inputs
(T2/T3/T4/T6) are PAPER ONLY here — constructed only under an execution grant, each
with its SHA recorded in the case's guard manifest (base SHA + recipe + constructed
SHA + tool SHAs; plan §2.3).

First-outcome record fields per case (the very first outcome is final — plan §2.5;
no edits/retries after any unexpected result):
- r1 (where run): first stdout (verbatim, retained `runs/<case>/r1-stdout.txt` +
  SHA), first stderr (verbatim, `runs/<case>/r1-stderr.txt` + SHA), rc
  (`runs/<case>/r1-rc.txt`), verdict JSON (`runs/<case>/r1-verdict.json` + SHA) **or
  explicit "absent"**.
- r2 (where run): first stdout = raw predicate rows (verbatim,
  `runs/<case>/r2-stdout.txt` + SHA), rc (`runs/<case>/r2-rc.txt`), verdict JSON
  (`runs/<case>/r2-verdict.json` + SHA) — or **NOT RUN** / **NOT EVALUATED**.
- The three separate frozen fields per case (worksheet §6, filled from these rows):
  **(i) case MATCH** — observed first outcomes vs the expected first outcomes of this
  row: MATCH / MISMATCH (MISMATCH ⇒ UNEXPECTED STOP, §3); **(ii) behavior result** —
  the per-predicate adjudicated outcomes per the worksheet §5 (PASS / FAIL / NOT
  ADJUDICATED with reasons), **or "absent (no behavior verdict exists)"** where no
  behavior verdict can exist (S3, Check B, Check C); a raw tool row or rc is never the
  behavior result (distinctness rule 4); **(iii) stop decision** — none / expected
  (terminates its designated check only) / expected-terminal (Check C) / UNEXPECTED
  (halts the ENTIRE program — blocks ALL later checks, §3).

### S1 — baseline (Check A, case 1; input: base capture, no transform)
- **Input identities:** the three pinned base files, unchanged (§1 common). Guard:
  manifest = base SHAs + tool SHAs; expected PASS.
- **Proposed invocations (exact; under an execution grant only):**
  1. `python3 evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/preflight_capture_r1.py --trace evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/trace.vcd --log evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/native.log --scenario evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/scenario.json --out evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/r1-verdict.json`
  2. `python3 evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/check_gapA_d07v2_r2.py evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/ evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/r2-verdict.json --mode control`
- **Expected first outcomes (frozen; handoff §5 S1 row as corrected here):** r1
  **ACCEPT rc0** (run window [56,225,000, 1,183,075,000] from uo[6]; runstart_tick =
  1125; finish_ps = 4,186,600,000; vcd markers 0…4,186,600,000, count 1,007); r2 raw
  **rc0, 29/29** control rows (replay-verified at `afccc6a`).
- **Field (i) case MATCH:** MATCH expected.
- **Field (ii) behavior result:** **conditioned on the §2 bindings holding (not
  assumed from a raw 29/29 — a raw 29/29 is not its case or behavior result)**: W1
  PASS (T* = 83,075,000, 9/9 drops, 1 driven — §2.1(i)); **W2 = T* observation only**
  (the raw r2 W2 row records T* only — r2:249; never adjudicated PASS/FAIL); W3 PASS
  (rel 536); W4 PASS (1/1 alert rise at a = 1,183,075,000; delta = 1,100,000,000 =
  22,000·P exact); W5 PASS; W6 PASS (known 1→0 at a); W7 PASS (log complete: 0
  STRETCHEND, 1 PEERABORT); BD1/BD2 PASS (WAITEND present, fields (0,0,1,1,0,11)); T2
  PASS; P1–P3 PASS; **T5 NOT ADJUDICATED** (same-attempt alignment record ABSENT —
  named artifact, §2.2(a); the raw r2 T5-row PASS is a control observation of bench
  tick structure, never a candidate adjudication; the T5 arithmetic assertion must not
  be used to prove eligibility). If any §2 binding cannot be reproduced from the pinned
  files at execution: the affected assertion is recorded NOT ADJUDICATED and S1 is
  flagged not execution-ready (bar not lowered; expected outcome not silently changed).
- **Field (iii) stop decision:** none expected.

### S2 — accepted but incomplete tail (Check A, case 2; input: T2)
- **Input identities:** T2 = base `trace.vcd` **lines 1–2676** (through the last value
  event of the `#1183125000` marker group; ln2676 = `1,` hvalid), rest discarded;
  `native.log` and `scenario.json` = base, unchanged (plan §3 T2; deterministic
  transform record in the guard manifest).
- **Proposed invocations:** the two invocations of S1, with the T2 inputs.
- **Expected first outcomes:** r1 **ACCEPT rc0** (vcd_last_marker_ps = 1,183,125,000
  vs finish_ps = 4,186,600,000 — recorded, **not enforced by r1**; run window
  [56,225,000, 1,183,075,000] intact); r2 raw **rc0, 29/29** (the tail cut is invisible
  to r2's window arithmetic — recorded verbatim as the raw column).
- **Field (i) case MATCH:** MATCH expected.
- **Field (ii) behavior result:** P3′(a) fails (final marker 1,183,125,000 < hi′
  4,186,600,000) → tail **unverified** → W1/W4 **NOT ADJUDICATED** (lower bounds
  recorded: verified region [lo′, 1,183,125,000] contains 9/9 drops + 1/1 alert rise —
  §2.1(i); the unverified (1,183,125,000, hi′] may contain more); W3, W4-delta, W5,
  W6, P6, T5 **NOT ADJUDICATED as dependent** (missing anchor recorded: "W1/W4 not
  countable over the full span — tail unverified"); **W2 = T* observation only** (the
  raw r2 W2 row — T* = 83,075,000 — recorded verbatim as an observation; never
  adjudicated PASS/FAIL; the T* anchor is not established); W7 **PASS on its own
  merits** (log-only: 0 STRETCHEND, 1 PEERABORT); BD1/BD2, T2, P1–P3 **PASS**
  (log-only). Verdict: **NOT ADJUDICATED — not PASS** (recorded divergence: r1 rc0
  and r2 raw rc0 do not establish the tail).
- **Field (iii) stop decision:** none expected.

### S3 — missing landmark (Check A, case 3; input: T3)
- **Input identities:** T3 = base `native.log` with exactly **ln76** (the sole
  `$finish` line) deleted; `trace.vcd` and `scenario.json` = base, unchanged (plan §3
  T3; deterministic transform record in the guard manifest).
- **Proposed invocations:** r1 only (S1 invocation 1, with the T3 inputs). **r2: NOT
  RUN** (by design — the REJECT precedes r2; fail-closed contract; recorded as NOT
  RUN, not executed).
- **Expected first outcomes:** r1 **REJECT rc3, Class A (missing landmark)**; expected
  reason (exact): `log: $finish count 0 != 1 (missing/duplicate $finish landmark)`;
  the r1 REJECT verdict JSON is r1's own output — retained by name + SHA.
- **Field (i) case MATCH:** MATCH expected.
- **Field (ii) behavior result:** **absent (no behavior verdict exists)** — no
  predicate is evaluated (r2 NOT RUN by design); the r1 rejection JSON is **never** a
  behavior verdict, a suite result, or a predicate pass/fail (distinctness rule 1).
- **Field (iii) stop decision:** none expected (expected per-case outcome — Check A
  proceeds to S4; not a suite-level STOP).

### S4 — known wrong timing (Check A, case 4; input: T4, corrected recipe)
- **Input identities:** T4 = three exact line edits on the base `trace.vcd` per the
  **corrected recipe (correction note §2 — see §4 below)**: (1) delete ln2666 (`1-`,
  the alert 0→1 at X′); (2) replace ln2669 (`b10010000 '`) with **`b10000 '`** (= 0x10
  = U_prev with only bit6 cleared); (3) insert after ln2674 (`b11111111 &`) the two
  lines `1-` and `b10010000 '` (alert and uo at X′+P = 1,183,125,000 = exactly the
  base terminal value). `native.log` and `scenario.json` = base, unchanged.
  **U_prev premise (read-only re-verified at this addendum, §2.1(iii)):** the uo event
  strictly before X′ is ln2562 @ 56,225,000 = `b1010000` (0x50); no uo events in
  (56,225,000, X′); the uo event at X′ is ln2669 = `b10010000` (0x90).
- **Proposed invocations:** the two invocations of S1, with the T4 inputs.
- **Expected first outcomes:** r1 **ACCEPT rc0** (RUNNING window unchanged: uo[6]
  rise 56,225,000, fall 1,183,075,000; F6 behavior_findings: alert_first_rise_ps =
  None, peer_release = 1,183,075,000, relation = None — recorded, never rejected);
  r2 raw **rc1 — a verdict (false predicates), not a tool error** — raw rows: W1 PASS
  (9 drops, 1 driven, T* = 83,075,000); W2 record (T* only); W3 PASS (rel 536); **W4
  FAIL** (alert_rises = [1,183,125,000]; delta = 1,100,050,000 = 22,001·P ≠
  22,000·P); **W5 FAIL** (peer_oe = 0 at 1,183,075,000 inside (T*, a); strict pre-a
  peer_oe = 0); **W6 FAIL** (no peer_oe event exactly at a = 1,183,125,000); W7 PASS;
  BD1/BD2 PASS; T2 PASS; **T5 FAIL** (22,537 ≠ 22,538); P1–P3 PASS (25/29 true, 4
  false).
- **Field (i) case MATCH:** MATCH expected.
- **Field (ii) behavior result:** full countability **holds** (9/9 drops + 9/9
  qualification states + 1/1 alert rise + the inserted/deleted/replaced events known +
  tail — §2.1) → T* and a established and unique (a = X′+P = 1,183,125,000) →
  **W4-delta FAIL** (complete evidence, **never relabeled NOT ADJUDICATED**); **W5
  FAIL**; **W6 FAIL**; **P6 FAIL** (a = X′+P > X′ — a known timing miss); W1/W3 **PASS**;
  W7 **PASS** (0 STRETCHEND, 1 PEERABORT); **T5 NOT ADJUDICATED** (alignment record
  ABSENT — named, §2.2(a); the raw r2 T5-row FAIL is a control assertion, not a
  candidate adjudication — not FAIL: alignment unproven; not PASS). Verdict: **FAIL —
  a verdict, recorded**.
- **Field (iii) stop decision:** none expected (expected per-case outcome — Check A
  proceeds).

### Check B — Class B self-test (single case B2, T6; r1 only; TERMINAL by design)
- **Input identities:** T6 = `scenario.json` truncated to its first **5,048** bytes
  (5,248 − 200) → deterministically invalid JSON (the in-memory decode check,
  correction §8: `JSONDecodeError`, unterminated string near char 4993 — a bounded
  exploratory check, not a pinned-r1 invocation); `trace.vcd` and `native.log` =
  base, unchanged (plan §3 T6; deterministic transform record in the guard manifest).
- **Proposed invocations:** r1 only (S1 invocation 1, with the T6 scenario). **r2: NOT
  RUN** (by design).
- **Expected first outcomes:** guard **PASS** (manifest matches the constructed input,
  incl. the T6 scenario SHA); r1 **rc1 (usage/internal error per the r1 rc contract —
  the pinned r1's only rc1 path: unreadable scenario)**; first stderr begins
  `ERROR: scenario unreadable: ` (the JSONDecodeError text recorded verbatim); **no
  verdict JSON written** (explicit absence).
- **Field (i) case MATCH:** MATCH expected (the expected fault fires as specified;
  verbatim observed-vs-expected in worksheet §6).
- **Field (ii) behavior result:** **absent (TOOL ERROR — Class B, r1 usage/internal
  error; not a capture verdict, not NOT ADJUDICATED, not FAIL)** — no predicate
  adjudication (the tool error precedes evaluation).
- **Field (iii) stop decision:** **expected stop — terminates the designated Check B
  only** (deliberately tested fault, terminal by design, matching its bounded spec);
  the program proceeds to Check C (a separate planned check).

### Check C — guard self-test (single case B1, wrong digest; NO TOOL; TERMINAL by design)
- **Input identities:** base (all three pinned files, unchanged) + a manifest carrying
  the scenario SHA-256 = **`d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63b`**
  (correction §4 — the exact wrong digest: the actual value with its final hex
  character 'a' replaced by 'b'); all other manifest fields carry the actual SHAs
  (base capture + both tools). This is the only deliberate deviation; it affects no
  other case.
- **Proposed invocations:** **none** — the guard (recompute SHA-256 of every input +
  tool against the case manifest; plan §2.3) fires **before any tool runs** (STOP
  condition 1). **No tool output exists for this case** (explicit).
- **Expected first outcomes:** the guard record (manifest vs actual digest, verbatim).
- **Field (i) case MATCH:** MATCH expected (the guard mechanism fires as specified).
- **Field (ii) behavior result:** **absent (no tool ran; no predicate adjudication)**.
- **Field (iii) stop decision:** **expected stop — terminal: nothing follows** (the
  program's terminal point).

## 2. Per-case evidence bindings (controlling)

### 2.1 Read-only re-verification performed at this addendum (2026-12-08; no tool
invocation, no modification; against the pinned base, SHAs in §8)
- (i) **S1 drops:** exactly nine pin_oe bit0 1→0 drops in [lo′, hi′] =
  [56,275,000, 4,186,600,000]: 62,425,000 (ln2572); 64,925,000 (ln2582); 67,425,000
  (ln2592); 69,925,000 (ln2602); 72,425,000 (ln2612); 74,925,000 (ln2624); 77,425,000
  (ln2636); 79,925,000 (ln2648); 83,075,000 (ln2662) — each with a known strict
  predecessor (b11→b10 or b1→b0). T* = 83,075,000 (the peer-qualified drop).
- (ii) **Alert:** exactly two events — 0 @ t = 0 (ln67); 1 @ X′ = 1,183,075,000
  (ln2666); no alert events after X′.
- (iii) **T4 U_prev (strict predecessor):** uo @ 56,225,000 = ln2562 = `b1010000`
  (0x50) is the uo event strictly before X′; there are **no uo events in
  (56,225,000, X′)**; the uo event at X′ = ln2669 = `b10010000` (0x90). The corrected
  recipe's premise (0x10 = U_prev with only bit6 cleared) holds against the pinned
  base.
- (iv) **Tail:** final VCD marker = 4,186,600,000 = hi′; total 1,007 markers;
  (X′, hi′] per-signal counts = 0/0/0/0/1 (pin_oe/peer_oe/peer_val/alert/
  observed_pins_g — the one observed_pins_g `b11111111` @ 1,183,125,000, ln2674).
- (v) **x/z extent:** exactly four unknown-value events, all in the reset/init region
  (t ≤ 25,000): pin_oe `bx` @ t = 0 (ln77; first known b0 @ 75,000, ln85);
  pin_value `bx` @ t = 0 (ln78; first known b0 @ 75,000, ln86); raw_pins `bx` @
  t = 0 (ln79; first known b11111111 @ 75,000, ln84); observed_pins_g `bx` @
  t = 25,000 (ln82; initial known b0 @ t = 0, ln74; first known after the X:
  b11111111 @ 125,000, ln88). All counted signals are known by t = 125,000 — far
  before lo′ = 56,275,000. Zero unknown-value events in [lo′, hi′] on any signal.
- (vi) **Log (verbatim, pinned native.log):** RUNSTART ln63 `RUNSTART tick=1125`;
  WAITEND ln68 `WAITEND run_i2c_st wt=22539 running=0 done=0 fault=1 ticks=22537
  tx=1 rx=0 reason=11`; $finish ln76 `…/ga3-gate22k-out-of-bound/tb.sv:658: $finish
  called at 4186600000 (1ps)` (the sole $finish in 76 lines); PEERABORT ln67;
  STRETCHEND count 0. (The WAITEND fields are bench debug — the saved-control
  arithmetic (a−entry)/P = 22,537 = WAITEND.ticks, with wt = 22,539 the bench
  wait-loop count (C-6 bound guard only), stands as corrected by the erratum
  `fd7d374`.)
- (vii) **Bench source (pinned tb.sv, `87174acf…`):** tb.sv:111 (inside the main
  `initial begin` at :110) contains the **single** dump enable:
  `$dumpfile("evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/measurement/ga3-gate22k-out-of-bound/trace.vcd"); $dumpvars(1, tb.raw_pins, tb.pin_value, tb.pin_oe, tb.peer_oe, tb.peer_val, tb.observed_pins_g, tb.uo, tb.hready, tb.rvalid, tb.rnib, tb.hnib, tb.hvalid, tb.alert, tb.pin_od_mode, tb.rst_n, tb.ena);`
  — the `$dumpfile` path is the **exact absolute capture path**; the 16 dumped
  signals include all six counted signals (pin_oe, peer_oe, peer_val, alert, uo,
  observed_pins_g); **there is no `$dumpoff` or `$dumpon` anywhere in the file**;
  `$finish` is at tb.sv:658 (the same initial block); the WAITEND `$display` source
  is at tb.sv:603; the `wt < 80000` bound (C-6) is at tb.sv:600.
- (viii) **B17 run directory (`evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/measurement/ga3-gate22k-out-of-bound/`):** retains `tb.sv` (`87174acf…`),
  `scenario.json` (`d91c33d8…`), `sim.vvp` (`a8f3445e…` — the derived compiled
  image; not in the prior header table), `trace.vcd` (`246e9e90…`), `native.log`
  (`1ba2ea61…`); **`compile.log`, `compile.stderr`, `native.stderr` are all empty
  (0 bytes)** — no tool-invocation record (command line, tool versions, timestamps)
  is retained for the B17 GA3 run.

### 2.2 (a) Acquisition / derivative lineage — concrete read-only evidence, expected
disposition, and named gaps
- **Base capture (used by S1, S2, S3, S4, Check B):** the base is the **frozen saved
  B17 control (`57c21a7`)** — standing authority, not re-adjudicated in this program.
  Supporting read-only evidence (enumerated): the bench dump-enable source and raw
  dump directives (tb.sv:111 — §2.1(vii)); the 76-line `native.log` (RUNSTART ln63,
  WAITEND ln68, $finish ln76 — §2.1(vi)); the `scenario.json` seed fields (frame
  indices exactly 0..21, all crcok = 1, all status = S_OK, BUDGET count exact —
  handoff §4.3(b)); the pinned core/wrapper sources (`g303_nibble_host.sv`
  `5a3ece45…` :662–666; `g2_c128.sv` `c36a5bef…`; `gen_tb_g501.py` `bfac9365…`); the
  derived compiled image `sim.vvp` (`a8f3445e…` — §2.1(viii)). **Per the advisor
  (decision on `7e388a2`): the dump-enable source and raw dump directives are useful
  supporting evidence, not alone acquisition proof; the handoff §4.4 paired hashes
  do not prove co-acquisition.** **Named missing artifact:** the native-invocation
  record of the B17 GA3 run — the exact iverilog/vvp command lines, tool versions,
  and timestamps co-occurring with the retained artifacts — **ABSENT** (the run
  directory's compile/log stderr files are empty — §2.1(viii)).
  **Expected disposition:** the base's standing as frozen saved control is unchanged;
  **every assertion that requires candidate co-acquisition proof (the candidate T5
  C-1…C-7 alignment family) is NOT ADJUDICATED** — for every case of this program;
  the absence is recorded in worksheet §1(iv) and §5 of each case (named artifact:
  "same-attempt alignment record (C-1…C-7), path + SHA — ABSENT").
- **Derived inputs (S2 = T2; S3 = T3; S4 = T4; Check B = T6):** the derivative
  lineage is proven by the recorded deterministic transform (recipe + base SHA +
  constructed SHA in the guard manifest; re-verifiable without execution — handoff
  §4.3(d)); the base control's standing carries over to the retained base content.

### 2.2 (b) Uninterrupted dump coverage, including the full counted tail — concrete
read-only evidence, expected disposition, and named gaps
- **Concrete read-only evidence (base):** (i) the handoff §4.1–4.2 verified
  enumerations — final marker = hi′ (ln2815); the log $finish at the same time
  (verbatim, ln76); (X′, hi′] per-signal counts 0/0/0/0/1; the x/z extent (four
  unknown events, all t ≤ 25,000); markers non-decreasing; every counted edge
  grounded with a known strict predecessor — **re-verified read-only at this
  addendum (§2.1(i)–(v))**; (ii) the **source fact** — a single dump enable at
  tb.sv:111 with the exact absolute capture path, the full counted-signal dump list,
  **no `$dumpoff`/`$dumpon` anywhere in the pinned bench**, and `$finish` at
  tb.sv:658 in the same initial block (§2.1(vii)): per the pinned source, the dump is
  enabled once at t = 0 and never disabled before `$finish`.
- **Per the advisor (decision on `7e388a2`): the §4.1–4.2 present-event inventory and
  the end marker do not by themselves prove uninterrupted capture.** Evidence
  (i)+(ii) together are the concrete read-only evidence on record; **named residual
  gap:** the tool-level dump-integrity guarantee of the iverilog/vvp VCD writer —
  absent as a retained artifact.
- **Expected disposition per case:**
  - **S1:** full counted tail **covered — recorded as verified** (handoff §4.1) and
    re-verified (§2.1(i)–(v), (vii)). At any approved execution, the worksheet must
    re-enumerate (i) from the pinned files (read-only); if any required enumeration
    cannot be reproduced (observed ≠ recorded) → the affected countability assertion
    is **NOT ADJUDICATED** and S1 is flagged **not execution-ready** — full
    countability is **not assumed from a raw 29/29**, the bar is not lowered, and the
    expected outcome is not silently changed.
  - **S2:** the retained prefix [0, 1,183,125,000] inherits the base continuity record
    (verified region contains 9/9 drops + 1/1 alert rise — §2.1(i)); the region
    (1,183,125,000, hi′] is **ABSENT by construction** (named: the T2 truncation,
    plan §3) → the dependent assertions are **NOT ADJUDICATED** — this is the
    expected outcome (S2 is designed to test it), not a defect.
  - **S3:** the VCD = base (unchanged — the base record applies); the log loses the
    $finish landmark by construction (named: the T3 deletion) → the log-completeness
    assertion is expected to fail at r1 (the expected REJECT, §1 S3).
  - **S4:** base coverage + the inserted/deleted/replaced events, all known and
    recorded (corrected recipe §4) → full countability **holds** (the expected
    outcome, §1 S4).
  - **Check B:** the VCD/log = base; coverage is not the tested property (r1 fails on
    the scenario before dump consumption) — recorded, not adjudicated.
  - **Check C:** no tool runs; not applicable.

### 2.2 (c) Actual strictly-earlier VCD predecessors, with unknown/conflicting-state
handling — concrete read-only evidence and the handling rules
- **Concrete read-only evidence (base; re-verified at this addendum, §2.1):** every
  counted edge has a known strict predecessor (the nine drops, §2.1(i); the alert
  rise with predecessor 0 @ t = 0 known, §2.1(ii); the T4 U_prev = 0x50 @ ln2562,
  §2.1(iii)); the W1 qualification states (strict pre-edge peer_oe[0] and
  peer_val[0]) are known for every drop (handoff §4.2; correction §3); the x/z extent
  is fully enumerated (four events, all t ≤ 25,000; all counted signals known by
  t = 125,000 « lo′ — §2.1(v)).
- **Handling rules (controlling, applied per case at execution):**
  1. **Unknown state:** if a required predecessor or qualification state is X/Z at
     the relevant time → the affected assertion is **NOT ADJUDICATED** (no assumed
     resolution of an unknown value); the case is flagged not execution-ready for the
     affected assertion. (On the pinned base the enumerated x/z extent means this
     does not fire in [lo′, hi′]; the rule is still applied per case.)
  2. **Conflicting state:** if a required predecessor **conflicts** with the recorded
     expected value (e.g., the T4 U_prev read from the case VCD ≠ 0x50, or a
     qualification state ≠ its recorded value) → the conflict is recorded verbatim,
     the affected assertion is **NOT ADJUDICATED**, the expected outcome is **not
     silently changed**, and the case is flagged not execution-ready; under an
     approved execution, observed ≠ expected ⇒ STOP condition 2 (unexpected result,
     §3) — the first outcome is preserved, with no edits or retries.

## 3. Six-case order, stop boundaries, and first-outcome retention (controlling)

- **Exact case order (per the pinned plan §2.4 and the advisor's decision on
  `7e388a2`):** **S1 → S2 → S3 → S4 (Check A) → Check B (B2, T6; r1 only) → Check C
  (B1, wrong digest; no tool).** The program has **exactly these six cases**; there
  is no additional case (the identifiers C-1…C-7 are T5 conditions, not cases; "C1"
  does not name a seventh case).
- **Observed-vs-expected stop boundaries (controlling; correction §6 as clarified by
  the decision):**
  - **Expected stops (designated):** Check B — TOOL ERROR (Class B, r1 rc1) is the
    expected outcome and **terminates the designated Check B only**; the program
    proceeds to Check C. Check C — GUARD DRIFT (expected; no tool invoked) is the
    expected outcome and is the **program's terminal point; nothing follows**.
  - **Expected per-case outcomes (not stops):** S3 REJECT (r1 rc3) and the S4 FAIL
    verdict are recorded expected outcomes — they stop neither the check nor the
    program.
  - **Unexpected stops (halt the ENTIRE program — block ALL later checks, including
    any Check B/C not yet run):** guard drift (STOP condition 1); unexpected result —
    any observed tool rc, reason line, predicate row, or adjudicated input differing
    from the case's expected disposition (condition 2); unexpected Class B on a case
    with no deliberately tested fault (condition 3); fault-case deviation — a Check B
    behavior outside its bounded spec, e.g., rc3 instead of rc1 (condition 4).
- **First-outcome retention (authority: the `5205d06f` reconciliation; plan §2.5):**
  the first result per case is **final** — never replaced, relabeled, or superseded
  by a later batch; no retroactive approval of an earlier outcome; **no edits or
  retries after any unexpected result**; any re-run requires a new grant, a new
  output location, and a run record that references the preserved first outcome.
  (The `30aca16f` limit holds: the final eight results were not a clean first pass,
  and the first visible rejection was the first outcome at which work should have
  stopped.)
- **T5 and the framed STOP:** the candidate T5 remains **NOT ADJUDICATED** in every
  case of this program (the same-attempt alignment record is ABSENT — §2.2(a)); the
  candidate's framed STOP remains a **distinct verdict** (V1–V5 are observations; the
  alignment record is not a STOP verdict — distinctness rule 6).

## 4. T4 0x10 recipe (exact reference)

The corrected recipe is **correction note §2** — `suite-plan-correction-2026-12-08.md`,
commit `412cdf03`, blob `759434724c09a293854773719be4c0301d35dd45cfc0613e4d7f559408503f4e`
— which supersedes plan §3 T4: step 2 replaces ln2669 with **`b10000 '`** (= 0x10 =
**U_prev with only bit6 cleared**: running = 0; hready = 1; rvalid = 0; alert = 0 —
every other bit preserved from U_prev; cross-check: the base terminal 0x90 with only
bit7 cleared is also 0x10). The wrapper uo encoding (bit4 = hready, bit5 = rvalid,
bit6 = running behind up, bit7 = alert behind up) is per pinned
`g303_nibble_host.sv` `5a3ece45…` :662–666. The U_prev strict-predecessor premise is
re-verified read-only at this addendum (§2.1(iii)). **Paper only: do not construct or
run from this recipe as written** (correction §2, per the advisor) — the recipe
applies only at an approved execution, where the constructed input's SHA is recorded
in the guard manifest.

## 5. Unchanged pinned r1/r2 + independent PSAW — distinct from any future new software

- This program, if approved, uses **only the unchanged pinned r1
  (`ef803601…`)** and **pinned r2 (`79c14f98…`)** — byte-identical, guard-checked per
  case — plus the **independent PSAW worksheet** (handoff §3 template) as a separate
  record. **No new software is part of this program**: no checker implementation, no
  wrapper or modification of r1/r2, no generated controls, no fixture construction
  beyond the recorded deterministic transforms (T2/T3/T4/T6) under an execution
  grant.
- **No implementation authority is implied by this supplement** (advisor decision on
  `7e388a2`: the combined implementation and qualification is not approved; any code
  or qualification requires a later, separate prospective decision).
- A raw tool row (e.g., a raw 29/29) is **never** the case or behavior result
  (distinctness rule 4; §1 field (ii)).

## 6. Execution-readiness flags (documented blockers, not an executable spec)

Per case, as of this supplement (paper):
- **S1:** not execution-ready until (i) an execution grant exists; (ii) the §2
  enumerations reproduce from the pinned files at execution (verified here;
  re-verified then); (iii) the named missing artifacts (§2.2(a), §2.2(b) residual)
  are either resolved or the affected assertions recorded NOT ADJUDICATED (the
  candidate T5 family is already NOT ADJUDICATED — every case). The S1 expected
  outcome (PASS on the merits, T5-NA) is **unchanged — the bar is not lowered**.
- **S2:** the expected outcome (NOT ADJUDICATED — not PASS) is as designed; the
  missing fact (the absent tail region) is by construction (named, T2).
- **S3:** the expected REJECT; no behavior verdict (absent by design — r2 NOT RUN).
- **S4:** the expected FAIL verdict is as designed; the T4 premise verified
  (§2.1(iii)); T5 NOT ADJUDICATED (named missing artifact).
- **Check B:** the expected TOOL ERROR (Class B) stop is as designed (bounded spec).
- **Check C:** the expected GUARD DRIFT terminal stop is as designed; no tool.

The unresolved evidence — (1) the B17 native-invocation record (ABSENT, §2.1(viii));
(2) the same-attempt alignment record for a candidate attempt (ABSENT, §2.2(a));
(3) the tool-level dump-integrity guarantee (§2.2(b) residual) — is an **acceptable
documented blocker** (advisor decision on `7e388a2`), not an executable spec: this
supplement names each, records the affected assertions NOT ADJUDICATED, and flags the
affected cases not execution-ready. It does **not** claim execution readiness and
does **not** authorize any run.

## 7. Boundary and stop conditions (this addendum)

- **Boundary:** records-only; PAPER ONLY. No checker implementation, no generated
  controls, no parser/checker invocations, no offline qualification, no simulation,
  no native/candidate runs, no hardware, no gate movement, no push. No code, fixture,
  run-card, RTL, baseline, or tool change. B17 frozen at `57c21a7`. D07-v2 not
  installed. Glasgow C3 owner-reserved. The distinct conditional combined-transfer
  attempt remains unused. `goal.complete()` not called.
- **Stop conditions (this addendum):** stop on any revision/pin/writer/authority
  drift, or if records-only work is insufficient for the directed scope — in either
  case: no further action, report once.
- **Standing:** this addendum freezes the controlling per-case worksheet/matrix
  supplement (§1–§6); it does not reword or replace the suite plan, the correction
  note, the handoff record (preserved byte-for-byte, blob `7ed858ca…`), or the
  erratum (`fd7d374`) — all stand as written, subject only to the two narrow
  supersessions stated in the header.

## 8. Pins (re-verified unchanged at this addendum; start HEAD `7e388a2`)

| Input | SHA-256 |
| --- | --- |
| trace.vcd (saved B17 GA3) @ `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/measurement/ga3-gate22k-out-of-bound/trace.vcd` | `246e9e90f6a41500b18d62915ff44549a00f002fb2f8adba21f57324469b8c59` |
| native.log @ `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/measurement/ga3-gate22k-out-of-bound/native.log` | `1ba2ea618099a6141be41fb62c3873717e775a593bf8ab3961c7b3d8e01afae3` |
| scenario.json @ `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/measurement/ga3-gate22k-out-of-bound/scenario.json` | `d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63a` |
| sim.vvp (derived compiled image, `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/measurement/ga3-gate22k-out-of-bound/` — not in the prior header table) | `a8f3445e1d49a105c9230552704b57f81e55c992baca5e26d3b82617577c13a4` |
| saved tb.sv @ `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/measurement/ga3-gate22k-out-of-bound/tb.sv` | `87174acfd9a097733714470e618422464c659bca81e119b167fcb5b52923d053` |
| gen_tb_g501.py | `bfac93652d7464a11fe099caf94f26d1011e18dad4e9dfd75747b6c84611a9d3` |
| g303_nibble_host.sv | `5a3ece45a9954836cceaf5a3e72e8682db4b9483aa0121d9c33fe9b76351a2c6` |
| g2_c128.sv | `c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79` |
| r1 preflight (`preflight_capture_r1.py`) | `ef80360100a7d859ce05acea587fb243c51774d49d87928f1345c13f207e298a` |
| r2 checker (`check_gapA_d07v2_r2.py`) | `79c14f983d7b3dcdde963e5562d64f0e46c04051fe6d022d9cff18dd6d8d0776` |
| suite plan (2791b90c) | `f5ff87891bf84ece0f76a092cf4e3e70757bebc8fb819ebb83c97930f289c6f9` |
| bounded-offline plan (ec33dd0b) | `cf9b331d1aeb760ea78f90cdb86c97c67b44c6a176d423e62e52b7b21c76960d` |
| suite-plan correction (412cdf03) | `759434724c09a293854773719be4c0301d35dd45cfc0613e4d7f559408503f4e` |
| handoff record (1974b291 — preserved byte-for-byte) | `7ed858ca5132ce1487c721bcc1189d8f55050d79ef6b62e962b19bfff5e243e3` |
| erratum commit | `fd7d3749152695e727a3a27b09a40e03fd0c52e4` |
| B17 frozen | `57c21a7` |
