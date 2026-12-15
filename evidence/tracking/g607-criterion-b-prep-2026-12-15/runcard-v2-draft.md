# CORRECTED CASE-3-FIRST gate-level GLS run card — DRAFT v2 (2026-12-15)

> **Successor revision (2026-12-15, ROUND 2):** round-2 successor of
> ba1db30b, corrected per D-20261215-advisor-rereview-criterion-b-round2
> (recorded at commit d43d9b81; same decision record,
> evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md)
> plus the T2-T6 source-check addendum. The round-1 successor (ba1db30b)
> corrected the d01c/d0a1b69b draft per
> D-20261215-advisor-rereview-criterion-b; the original is preserved in git
> history at d0a1b69b. This revision is DOCUMENTS ONLY: no simulation, no
> implementation, no execution approval.

**STATUS: DRAFT FOR HUMAN REVIEW. THIS IS NOT AN AUTHORIZATION.** No run may be
launched from this card without a separate, prospective, explicit one-shot
authorization recorded before any launch.

Prepared (without execution) per:
- D-20261215-advisor-4item-disposition item 2 (criterion (b): preparation only;
  bring the corrected CASE-3-first run card + proposed T2-T6 checks to human
  review ALONGSIDE the no-new-run alternative) —
  evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md.
- D-20261215-case3-verdict-adjudication Q2 ruling: preparation without
  execution of a corrected hash-pinned run card/harness with the D07-v2 oracle,
  justification of the overflow proxy, and a launcher that refuses to run stale
  output on compile failure and stops on any mismatch including a suspected
  harness defect — same decision-record.
- D-20261215-advisor-rereview-criterion-b (advisor factual review of the
  d0a1b69b drafts: REQUEST DOCUMENT CORRECTIONS) + its T2-T6 source-check
  addendum — this successor revision applies both; same decision-record.

Supersedes for any future authorization: the 2026-12-14 card
evidence/tracking/g607-case3-gls-runcard-2026-12-14/runcard.md (pre-results pin
at commit 3af93ae0, sha256 768ba147...; post-run pin at 5552384c, sha256
2ba2df10a91a6d711fcd85d51b3ec932447084ec27617745f25624ad642be116). The prior
card, verdicts, addendum and logs are preserved unchanged:
evidence/tracking/g607-case3-gls-runcard-2026-12-14/.

## 0. What this card fixes (deviation record of the prior attempt)

Adjudicated facts (D-20261215-case3-verdict-adjudication, decision-record):
1. The FIRST SCORED run of the prior diagnostic aborted on a harness LEN
   assertion at t=1376000 (tb_case3_gls.sv:115; "expected len=23 st=00 got
   80 18 00", rc=1) BEFORE the CASE-3 collision. Under the pinned card's stop
   rule that spent the single-attempt grant. Authorized-attempt verdict:
   CASE-3 INCONCLUSIVE / not exercised.
2. Root cause of the abort: the harness used the PRE-FIX response-LEN oracle
   (LEN excludes STATUS). The current D07-v2 RTL implements the owner-adopted
   G5.03 Option B revision (LEN includes STATUS; owner-approved 2026-12-09,
   commit b2f15f0). The observed bytes "80 18 00" are opcode|0x80, LEN=0x18
   (24 = 23 payload + 1 STATUS), status 0x00 — correct under the adopted
   convention. The frozen 2026-11-22 reference bench fails the current RTL
   identically (RTL reproduction: rtl-bench-rerun.log, prior run dir).
3. A second harness-side defect class was observed later: `$deposit` on an FF
   Q net does not update the FF's internal state (artifact: ticks=2000016).
   Section 6 of this card preregisters the corrected fast-forward mechanism.
4. The prior run also corrected two harness defects MID-RUN and continued.
   Section 9 hardens the stop rule so that cannot happen again: ANY post-launch
   mismatch or abort — including a suspected harness defect — ENDS the attempt.

Section 4 states the corrected D07-v2 LEN oracle. Sections 5-8 restate the
unchanged preregistered stimulus/proxy content. Section 9 hardens stop rules.
Section 10 specifies launcher requirements (specification only; implementation
deferred to post-approval). Section 13 is the mandatory conditions statement.

## 1. Exact netlist (pin verification required BEFORE any launch)

- Artifact: frozen D07-v2 mapped netlist `final/nl/tt_um_g3_c128_256.nl.v`
  from the physical signoff run `phys-d07v2-01` (local physical tree; retrieval
  and verification instructions:
  evidence/G6/g606-release-manifest-2026-12-14/external-artifacts.md).
- Required sha256 pin:
  `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b`
  (size 7,741,254 B; pin source: evidence/G6/g6-d07v2-run-20261213/run-artifacts.json,
  sha256 a9f673d385fa80fc50861c92fe2a75d076b43b80f1a9923998930531ced418ad).
- Independent re-verification 2026-12-15, MATCH:
  evidence/G6/gls-evidence-d07v2-2026-12-14/06-netlist-sdf-hashes-20261215.txt.
- Usage: read-only reference, compiled directly from the physical tree; NOT
  copied, NOT modified.
- Evidence class: functional zero-delay GLS. SDF is NOT annotated: the local
  toolchain (Icarus Verilog v12) has no SDF-capable simulation path; this is
  disclosed, not worked around (evidence/G6/gls-evidence-d07v2-2026-12-14/
  05-model-limitations.md). The three corner SDFs exist for STA only
  (same 06-netlist-sdf-hashes file).

## 2. Installed image (candidates/d07-v2/src, 7 files) vs post_pins_d07v2

Receipt: evidence/G6/g6-d07v2-run-20261213/install-receipt-20261213.json
(sha256 e1a40e9167b7db2dbf5e7cb93fd2d58017f3e191899029914cc5338303f1afcf).
Verified 7/7 MATCH on 2026-12-14 (prior run card section 2) and the same pins
re-verified in the RTL-control manifest on 2026-12-15
(evidence/G6/gls-evidence-d07v2-2026-12-14/03-rtl-control/):

| file | sha256 (post_pins_d07v2 = measured) |
|---|---|
| tt_um_g3_c128_256.v | d205a9e07bcdcb10cbcb5b8ca8a1858bf57e0c98105be934d1c06a2e6b26a751 |
| g303_nibble_host.sv | 89adb9de0a4b06205a419a6d18447e4efdb6a177172aeb5e2734e851bc2335cf |
| g2_c128.sv | c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79 |
| g2_record_fetch.sv | b06f115ea22895b3866c1ac9104e7158f7fcb5a288d924b05df04a94c5512cc7 |
| g2_ac_scalar_decode.sv | a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4 |
| g2_ac_serial_payload.sv | 647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84 |
| g2_ac_pins.sv | 00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4 |

The candidate sources are OFFLINE reference only (frame decode, oracle
derivation, pin-map verification); the DUT under test is the mapped netlist
only — no RTL in the simulation.

## 3. Cell model variant + tool identities

Cell models (byte-identical copies of the attempt1 harness set; hashes measured
2026-12-14, prior run card section 3). DISCLOSED inventory correction: Set E
04-harness/ tracks ONLY the functional variant + its diff (plus the harness
sources tb/xmon/runner); the stock PDK model and the UDP model are NOT tracked
copies there — they are local-only in the attempt1 run dir
(runs/gls-d07v2-20261214/attempt1/harness/, identified by path + sha256 in
evidence/G6/gls-evidence-d07v2-2026-12-14/07-local-only-pointers.md):

| file | sha256 | role |
|---|---|---|
| sg13cmos5l_stdcell_func.v | c19d0c01993f96cfcf0237880a56ef13e05337db84b39cc45c6c9196217a882f | functional variant used in compile (disclosed derivative: delayed_* wires direct-connected) |
| sg13cmos5l_stdcell_func.diff | cff7b818d8517ee2e63488e0183471254c399ffd3f9ca2fabd1c5d4fb128bf11 | diff stock -> func variant (581 lines: 16 declaration removals + renames) |
| sg13cmos5l_stdcell.v | b0adbc84c8f78feb01c3d8d9d55e9818ee6502347d336f3a1f846e6a5d64e0a2 | stock PDK variant (reference only) |
| sg13cmos5l_udp.v | 5491a3edf7468792b5222e7abe057e0583a407c01b2086d4fd44a55b6cf88055 | UDP primitives |

Only sequential cell used by the netlist: sg13cmos5l_dfrbpq_1 (5,613 instances).
The FF cell-model unit test (tb_cell.sv) must be RE-EXECUTED as bring-up step B1
and its log saved (the FF unit-test PASS record and the missing-original-log
discrepancy: evidence/G6/gls-evidence-d07v2-2026-12-14/04-harness/).

Tools: Icarus Verilog 12.0 (stable) — `iverilog -V` and `vvp -V` output must be
captured fresh at launch; the wrapper and real-binary sha256 values recorded in
the prior run card section 3 must be re-measured and recorded (they are cited
there by prefix; full values in that card). Known non-fatal compile warnings
("sorry: ifnone with an edge-sensitive path is not supported"; "Timing checks
are not supported...") are expected and disclosed, same as attempt1.

## 4. D07-v2 response-LEN oracle (CORRECTED — the fix for the prior abort)

Adopted convention (owner-approved G5.03 Option B, 2026-12-09, commit b2f15f0;
restated in the release docs: evidence/G7/g701-release-docs-2026-12-15/
ARCHITECTURE-OPERATION.md, wire-framing section):

- Response wire frame: OPCODE|0x80, LEN, then LEN bytes = STATUS + result
  bytes, then 2 CRC bytes. Total wire bytes = LEN + 4.
- LEN = result_bytes + 1 — the STATUS byte IS counted in LEN.
- Examples: DISCOVER reply LEN = 24 (0x18) = STATUS + 23 result bytes;
  a 16-result-byte STATUS read returns LEN = 17.
- CHECKER WARNING (+1 byte): checkers written against the pre-fix convention
  (LEN excluding STATUS) mis-frame by one byte. The frozen g401-era TB read
  LEN + 5 bytes; against this design that is one byte past the host's response
  and deadlocks ("recv: no rvalid"). Every frame expectation in the new harness
  MUST be sourced from the APPROVED CONTRACT DOCS, independent of the DUT:
  docs/interfaces.md (G1.03 — wire framing and error codes; its STATUS
  byte-slot payload layout at :141-145 CONFLICTS with the G3.03 bit-packed
  result layout — see the packing disclosure below), docs/reset-recovery.md
  (G1.06 — STOP/recovery/priority rules), and docs/workloads.md
  (2,000,000-tick watchdog; "timeout wins a same-cycle conflict"). NOT from
  frozen 2026-11-22 bench constants, and NOT sourced from the DUT itself: the
  pinned current host RTL (g303_nibble_host.sv, sha256 89adb9de... above) and
  the release-docs framing statement above are OFFLINE CROSS-CHECKS only,
  re-verified BEFORE launch.
- STATUS FIELD PACKING — DISCLOSED SPEC CONFLICT (added per
  D-20261215-advisor-rereview-criterion-b-round2; every cited source line
  verified before writing): three layers must be kept separate —
  (a) WIRE FRAMING: LEN counts STATUS; total wire bytes = LEN + 4 (G5.03
  Option B above). LEN = 17 for a 16-result-byte STATUS read is NOT the
  disputed part and is unaffected by (c).
  (b) SEMANTIC EXPECTATIONS: state-level facts independent of any encoding —
  after STOP the design is STOPPED with image-valid=0 and arm cleared, all
  OEs released, terminal reason HOST_STOP (docs/reset-recovery.md:37, :54,
  :113).
  (c) FIELD DECODING: where each STATUS field sits in the result bytes. The
  cited sources CONFLICT: docs/interfaces.md (G1.03):141-145 describes the
  STATUS payload in BYTE slots ([0] OK; [1] state; [2] flags;
  [3] execution_reason; ...), while the G3.03 results §5
  (docs/g303-results-v1.0-draft.md:121-134) specifies the result region as
  BIT-PACKED from bit 0 of a 184-bit concat — e.g. reason at [19:12], not a
  byte-aligned field. No documented acceptance/precedence between the two
  layouts has been found. The proposed harness tests the IMPLEMENTED PACKED
  layout (authority: G3.03 results §5, confirmed there two independent
  ways); a check against the packed format is therefore NOT proof of G1.03
  byte-layout compliance. The conflict goes to the human reviewer for
  disposition; it is NEVER silently resolved by reading the DUT.
- Concrete correction vs the prior card: the aborted assertion expected
  LEN = 23 for the frame at t=1376000; the corrected oracle expects
  LEN = 24 (0x18) with status 0x00 — matching the observed
  "80 18 00" and the current RTL. The unmodified frozen bench fails the
  current RTL identically, so this is an oracle staleness fix, not a DUT change.
- The acceptance-tb convention already encodes the corrected convention: the
  same acceptance tb passed 6/6 at D07-v2 RTL on 2026-12-15
  (evidence/G6/gls-evidence-d07v2-2026-12-14/03-rtl-control/). DISCLOSED:
  the 6/6 RTL control is useful BASELINE evidence; it is NOT proof that a
  later gate-level failure cannot be a bench/model problem — any such failure
  must be root-caused, not auto-attributed to the gates.

## 5. Preregistered 129-bit power-up zero-fill (UNCHANGED from the prior card)

Determination: power-up modeling is necessary. Attempt1 established (cone
analysis + T1 FAIL evidence) that 129 core datapath FF bits are X at t=0 even
during reset: record_data 104 bits, core.arg 20 bits, core.alt_row 4 bits,
data_unit.running 1 bit. RTL masks them via if(X)-fallthrough; the gate-level
mux cones propagate them to uo_out[7:6]/uio_oe (attempt1 T1 FAIL root cause).

- Enumeration source (authoritative): cone_ff_leaves.json, sha256
  85f4ff321a4db6cb42e7a9ec643a94b3c92ced75f74022c254cbf03799a57f77
  (pointer: evidence/G6/gls-evidence-d07v2-2026-12-14/07-local-only-pointers.md
  and prior run card section 10).
- Enumerated set: record_data[0..89, 110..115, 120..127] (104) + core.arg[19:0]
  (20) + core.alt_row[3:0] (4) + data_unit.running (1) = 129 bits. Naming note
  (verified against the netlist): the FFs of record_data[109:90] are named
  core.arg[19:0] and record_data[119:116] are named core.alt_row[3:0]; the 129
  deposited bits therefore cover all 128 record_data bits plus data_unit.running.
- Values: 0 on every enumerated bit. Mechanism: non-binding initial deposit at
  time zero ONLY (one assignment per bit). Rationale: silicon powers up random
  0/1; 0-fill is the documented convention; this tests initial state only.
- Forbidden: persistent forces; constraining control/outcome/sampled outputs;
  treating X as a match; skipping a required check. Control state comes solely
  from the real rst_n interface (reset sequence per section 7).
- The exact deposit block is carried over verbatim from the prior run card
  section 4.1 (129 $deposit statements); no bit added, removed or changed.

## 6. Directed near-deadline stimulus (EXPLICITLY DIRECTED) + corrected fast-forward mechanism

Statement: the stimulus is DIRECTED. It is NOT 2,000,000 naturally elapsed
cycles. Justification (unchanged): the watchdog deadline requires 2M running
cycles = 100 ms sim time; at the measured vvp throughput (~7.8 us sim/s,
attempt1 report) that is ~3.6 h wall — beyond budget (estimate, from the
attempt1 measurement). The fast-forward is a DIRECTED COUNTER INJECTION: it
replaces the counter value at one directed point and is NOT equivalent to
naturally executing the omitted cycles; the omitted cycles did not execute
and must not be described as if they had. The injection does NOT constrain
STOP, fault/reason arbitration, OE, STATUS, RX, or any sampled output: at
the deadline edge the mapped design itself resolves the STOP-vs-pending-
reject collision.

Sequence (CASE=3 scenario ported from the RTL-level D07-v2 CASE-3 bench,
watchdog_tb.sv sha256
e677c2114b7da5e2a952780707965fbcee21fac7d38128bbf6ba3d9b5d610380):
1. Time zero: the section-5 deposit block (129 bits).
2. Reset through the REAL interface: clk 50 ns period (20 MHz); ena=1;
   rst_n=0 held 8 negedges; rst_n=1; 5 negedges.
3. Program load via the host nibble protocol (hnib=ui_in[3:0], hvalid=ui_in[4],
   rready=ui_in[5], STOP=ui_in[6]): frames 0..19 replayed verbatim from the RTL
   bench (each replay verifies the frame's own CRC before sending and checks
   the response op/LEN/status + frame CRC under the section-4 corrected LEN
   oracle). Then OP_ARM 0x20 LEN 18 (tx_count=16, rx_capacity=1, 16 TX bytes)
   and START via frame 21 (0x21, LEN 2).
4. Natural execution: wait (bounded, negedge-sampled) for the genuine RX-
   overflow condition via the section-8 proxy. At that NATURAL proxy-fire
   negedge, BEFORE any forcing — the pre-injection checks that make the
   later prefix-integrity claim a genuine before/after witness (prior bench
   tb_case3_gls.sv:321-327, sha256 9e466c82...; run6 log line 5 "overflow
   observed: prior ticks=623 ... rx_mem0=00 consumed=2"): verify and log
   prior run_ticks === 623 (X1 cross-check), rx_count === 1, rx_capacity
   === 1, rx_mem[0] === expected_byte(0) (=== 0x00 for this pinned frame),
   TX consumed === 2. WITHOUT these pre-injection values a correct post-edge
   byte/count is NOT a before/after witness. Only then apply the ONE-TIME
   directed fast-forward of run_ticks to 21'd1999999 (Now becomes 2,000,000
   combinationally).
5. CORRECTED MECHANISM (fixes the $deposit/FF-state artifact): the prior card
   used $deposit on the run_ticks Q nets; the later diagnostic showed $deposit
   on an FF Q net does not update the FF's internal state (observed artifact:
   ticks=2000016). DISCLOSED limit of the corrected mechanism: forcing the FF
   Q nets likewise does NOT by itself establish a pre-edge write to the FF's
   hidden state — it overrides the Q nets and relies on the design's own
   next-state logic to capture the correct value on the collision edge. The
   card preregisters a directed FORCE of the 21 run_ticks bit values (1999999
   = 21'b111101000010001111111, bit-for-bit identical to the prior card
   section 5 per-bit listing: bits [6:0]=1, [10]=1, [15]=1, [20:17]=1, all
   others 0) held ACROSS the collision edge, then RELEASE. Mechanism-probe
   requirement (bounded and SEPARATE from the scored scenario — its own short
   sim budget, its own output directory; it contains NO collision stimulus and
   NO scored CASE-3 checks, and it is NOT a rehearsal or retry of CASE-3): the
   probe must demonstrate four observables: (a) the forced values reach the
   counter's next-state logic (visible at the next-state/D side, not just the
   Q nets), (b) the design captures its own computed next value on the edge,
   (c) release occurs after that capture, and (d) after release the design-
   driven value is the known 2,000,000, read back from inside the design (the
   design's own increment, not the forced value). A probe failure STOPS the
   authorized sequence: it is recorded (log + reason) and the work returns for
   disposition; there is NO fix/re-pin/relaunch under the same grant
   (section 9.2).
6. STOP=1 driven on ui_in[6] 2 ns into the same window (pin drive; the core
   sees stop combinationally); pre-edge witness log; the NEXT posedge is the
   DEADLINE EDGE (collision edge: STOP + Now=2,000,000 + genuine overflow
   pending); STOP released at the following negedge.
7. Post-edge checks, then STATUS frame (0x01) and READ_RX (0x22, LEN 2) via
   the host protocol (corrected LEN oracle), then held-terminal checks.
   $finish.

No other internal writes exist besides (a) the time-zero 129-bit deposit and
(b) the single run_ticks force/release. One seed. No retry, no seed search.

### 6.1 CASE-3 oracle — DEFINED expectations (added per D-20261215-advisor-rereview-criterion-b)

The post-edge checks are not the oracle; the full defined expectation set is:

- EXPECTATION SOURCE: the approved contract docs, independent of the DUT —
  docs/interfaces.md (G1.03 wire framing + error codes; the STATUS field-
  decoding conflict with the G3.03 §5 bit-packed layout is disclosed in
  section 4 — the field checks below use the IMPLEMENTED PACKED layout and
  are NOT proof of G1.03 byte-layout compliance),
  docs/reset-recovery.md (G1.06 STOP/recovery/priority — §3 "Priority at a
  rising edge" (:58-83) is cited explicitly: physical STOP (priority 2)
  outranks watchdog expiration (priority 3) and program completion
  (priority 5); if watchdog expiry and normal completion coincide, timeout
  wins (:78), but timeout does NOT outrank physical STOP; STOP reason 0x03
  per the G1.06 STOPPED rules as recorded in docs/g303-results-v1.0-draft.md
  case e10), docs/workloads.md (2,000,000-tick watchdog; timeout wins a
  same-cycle conflict). The pinned host RTL and the RTL reference log
  (case3.log 5dd3bbd7...) are CROSS-CHECKS only.
- PRE-INJECTION WITNESSES at the natural proxy-fire negedge, before any
  forcing (section 6 step 4; prior bench tb_case3_gls.sv:321-327): prior
  run_ticks === 623; rx_count === 1; rx_capacity === 1; rx_mem[0] ===
  expected_byte(0) (=== 0x00 for this pinned frame); TX consumed === 2.
  Required so the post-edge prefix/count checks are a before/after witness.
- PRE-EDGE WITNESSES, sampled after the force settles and BEFORE the collision
  posedge (run6-bench timing: force, then +2 ns STOP=1, witnesses logged in
  that window), each labeled by evidence class: STOP pin ui_in[6] === 1
  (OBSERVED, direct pin drive/sample); run_ticks Q nets === 1999999
  (OBSERVED, direct named-net) with Now === 2,000,000 (DERIVED = Q ticks +
  1, combinational — not a direct observation); overflow-live proxy === 1
  (INFERRED, section 8); rx_count === 1; rx_capacity === 1; held record
  kind === 0, op === 5'h08; data_unit.running === 1; reason === 0x00 (no
  fault escape); RUNNING pin uo_out[6] === 1 (OBSERVED, direct pin).
- TERMINAL EXPECTATIONS, sampled at the collision-posedge + 2 ns per the
  run6 bench timing, pinned unambiguously (prior bench
  tb_case3_gls.sv:357-381): the RELEASE occurs AT posedge + 1 ns
  (:357-358: @(posedge clk); #1; then the release statements), and the
  checks run one further +1 ns AFTER the release (:379-381) — i.e. at
  posedge + 2 ns; the sample is NOT "+1 ns, after the release". Expected:
  host state === STOPPED (4'h7); fault === 0; done === 0; reason === 0x03;
  uio_oe === 0x00; run_ticks === 2,000,000; rx_count === 1; TX consumed
  === 2; RUNNING pin === 0.
- STATUS FRAME (0x01): the fields ACTUALLY CHECKED — not "every STATUS
  field"; only the fields below are specified for this case — are asserted
  as KNOWN-VALUE checks against the IMPLEMENTED PACKED layout (G3.03 §5 bit
  positions; section-4 packing disclosure), with the STOPPED-state
  semantics of reset-recovery.md:37,54,113 supplying the expected values:
  state [3:0] === 4'h7; image_valid [4] === 0; armed [5] === 0; sticky [6]
  === 0; partial [7] === 1; reason [19:12] === 0x03 (HOST_STOP); rx_count
  [79:75] === 1; run_ticks [100:80] === 2,000,000 — plus the frame CRC
  computed per G1.03 over the received bytes. A check against the packed
  format is NOT proof of G1.03 byte-layout compliance (section 4).
  DISCLOSED: in run6 the STATUS `valid` bit was PRINTED (valid=0) but NOT
  asserted; the proposed harness asserts the valid bit as a known-value
  check too, with its expected value pinned from the contract docs in the
  pre-launch addendum (never print-only).
- PREFIX ASSERTION: READ_RX (0x22, LEN 2) returns the intact RX prefix byte
  equal to the known expected byte; rx_count === 1 and consumed === 2
  unchanged after the read.
- HELD-TERMINAL ASSERTION: after the prefix read, the terminal values remain
  held (state/reason/ticks/oe unchanged).
- Every check above is a !== known-value check; any X on a checked/sampled
  net fails the case (section 9).

## 7. D07-v2 pin framing (unchanged from the prior card)

- ui_in = {1'b0, STOP=ui_in[6], rready=ui_in[5], hvalid=ui_in[4], hnib=ui_in[3:0]}
  (G1.03 host pin map; identical in the RTL CASE-3 bench and the acceptance tb).
- uo_out: [3:0]=nib, [4]=H_READY, [5]=R_VALID, [6]=RUNNING, [7]=ALERT.
- uio_out/uio_oe: P0..P7 bidirectional protocol pins; uio_in = observed pads.
- CASE-3 pad framing (watchdog-bench convention, DISCLOSED): uio_in =
  {5'b0, (uio_out[1] & uio_oe[1]), 2'b0} — combinational P1 loopback, other
  pins read 0. This differs from the acceptance tb's registered pull-up pad
  model (uio_in <= pad; pad = oe ? out : 1). CASE-3 expectations (overflow at
  ~tick 623, rx=1, consumed=2) were recorded on the watchdog bench, so that
  framing is used here; T2-T6 use the acceptance-tb conventions (separate
  binary — see t2-t6-checks-proposal.md in this directory).
- Clock 50 ns (20 MHz); stimulus driven on negedge; status sampled on negedge.

## 8. Observation points, unmappable items, and the overflow-proxy justification

Mappable (named, escaped-hierarchical) observation nets used (read-only
probes): run_ticks[20:0], fault, done, reason[7:0], data_unit.running (its
identification as the core running register is confirmed functionally during
the run — it must track uo_out[6] and host state ST_RUN through START/STOP;
if it fails to track, running observations are INCONCLUSIVE),
data_unit.rx_count/rx_capacity/rx_mem[0], fetch_unit.record_valid/record_data
(held record kind/op), due_valid, D[20:0], consumed_tx, host state, sticky,
and pins uo_out/uio_out/uio_oe.

UNMAPPABLE (combinational signals absorbed into unnamed gates in the flattened
netlist; NO named nets exist): data_unit raw_rx_full, core rx_push action
output, reject_reason / independent_reason, data_unit raw_reason and the
reason chain. The RTL bench's pre-edge displays `overflow=1 reject_reason=10`
and its overflow-time checks `C.rx_push===1, C.reject_reason===8'h17` therefore
CANNOT be witnessed by direct net probe.

Overflow-witness proxy (disclosed reconstruction; used ONLY to time the
fast-forward + STOP and to log the pre-edge overflow-live witness):

    overflow_live = running && record_valid && (rx_count >= rx_capacity)
                    && (held record kind==0 && op==5'h08) && !due_valid

Justification (fidelity basis, from the offline decode of the CASE-3 program
image replayed in section 6): the program contains NO timer ops (0x0f/0x10/
0x11/0x12 — so due_valid stays 0) and NO kind-2 records (the only rx_push
source is the kind-0 op-0x08 record, revisited by the loop); hence for THIS
program raw_rx_full == overflow_live cycle-exactly. This is an argument about
this program image, not a general equivalence proof. CORRECTION
(D-20261215-advisor-rereview-criterion-b): the run6 bench's proxy
(runs/gls-d07v2-case3-20261214/harness/tb_case3_gls.sv line 55) includes
`!due_valid`; the prior draft of this card omitted it. The proposed harness
includes `!due_valid` in the proxy AND asserts due_valid === 0 as a separate
known-value check (due_valid is a mappable named net, listed above). The
overflow witness remains INFERRED (proxy) — never a direct observation.

Cross-checks (mandatory, logged):
- X1: the proxy fire tick must equal the RTL reference prior ticks = 623
  (reference log: case3.log, sha256
  5dd3bbd77dee3207705da61ee3dc857f91a0aecf1bea9d08068b9f82951f732f; note the
  task text once said "tick 624" — the reference log records 623). A mismatch
  is logged as a fidelity failure of the proxy and handled by the section-9
  stop rule.
- X2: $finish sim time is COMPARED with the RTL reference (99,426,000 ps);
  a mismatch is logged as ALIGNMENT INFORMATION ONLY. Per
  D-20261215-advisor-rereview-criterion-b-round2, X2 is defined as an
  informational alignment check: it is NOT a stop trigger and NOT a PASS
  criterion — an X2 mismatch does not end the attempt. TIMING CHANGE
  DISCLOSED: under the earlier draft's "stop on ANY mismatch" wording
  (section 9.1) an X2 mismatch could be read as a required stop; this
  revision resolves that ambiguity to informational-only, per the advisor's
  round-2 recommendation. The section-9 stop rule applies to CASE-3 checks
  and witnesses (including the X1 proxy-fidelity cross-check above), not to
  X2.
- DISCLOSED: tick-623 agreement and finish-time alignment are corroborating
  ALIGNMENT evidence, NOT equivalence between the proxy and raw_rx_full.

QUALIFYING-EVIDENCE REQUIREMENT (added per D-20261215-advisor-rereview-
criterion-b): the pre-launch card addendum must state, BEFORE launch, what
evidence would qualify as a CASE-3 outcome under this card, including the
standard by which the overflow proxy is adjudicated. A proxy-based CASE-3
result pending adjudication does NOT automatically unlock T2-T6.

VERDICT MARKING REQUIREMENT: the verdict must mark, element by element, which
collision witnesses are DIRECT named-net observations (STOP pin, run_ticks/
Now, rx full state, held push record, running) and which are PROXY/
reconstruction (overflow-live; the internal reason flags are unmappable).
Per the disposition, the human reviewer decides whether proxy evidence
satisfies criterion (b); the adjudication of the prior run recorded that
623-tick and finish-time matches corroborate ALIGNMENT, not proxy
equivalence. An unmappable REQUIRED observation or unreached condition =>
INCONCLUSIVE, not PASS.

## 9. STOP RULES (hardened per D-20261215-case3-verdict-adjudication Q2)

1. STOP on the FIRST mismatch, ANY relevant X on a checked/sampled net, any
   timeout, or ANY abort — INCLUDING a suspected harness defect. There is no
   self-certified "harness defect" exemption mid-run: the prior run corrected
   two harness defects mid-run and continued; under this rule the first
   abort would have ended the attempt (and did, under the adjudication of the
   prior run: the grant was spent by the first scored-run abort). Scope note
   (D-20261215-advisor-rereview-criterion-b-round2): "mismatch" here means a
   CASE-3 check/witness mismatch (including the X1 proxy-fidelity
   cross-check); the section-8 X2 finish-time comparison is informational
   only and does NOT trigger a stop.
2. ANY compile, probe, or pre-launch verification failure (including bring-up
   probes B1/B2 and the section-6 mechanism probe) STOPS that authorized
   sequence: it is recorded (log, diff, reason) and the work returns for
   disposition. There is NO fix/re-pin/relaunch under the same grant: a
   corrected harness or re-pinned card requires a NEW prospective
   authorization. Before ANY vvp launch — including probes — the reviewer
   must have accepted the exact source files, the launcher and tool hashes,
   and the scoring rules.
3. Post-launch, ANY abort ends the attempt: the grant is spent; logs and
   waveforms are preserved; return for disposition. The verdict for an
   aborted attempt is recorded ONLY by the item-5 rule (the sole verdict
   rule) — not by any blanket "abort => INCONCLUSIVE" reading: a pre-witness
   abort records the ACTIVE case INCONCLUSIVE/not exercised; later unstarted
   cases record NOT RUN; a witnessed FAIL at a reached check stays FAIL;
   earlier per-case outcomes are unchanged.
4. NO retry. NO seed search. Exactly one scored run per authorization.
5. Per-case verdicts recorded as PASS / FAIL / INCONCLUSIVE / NOT RUN. This
   item is the SOLE verdict rule (it replaces the round-1 reconciliation and
   any blanket abort-to-INCONCLUSIVE reading; per
   D-20261215-advisor-rereview-criterion-b-round2):
   - stop on the FIRST event (first check mismatch, prohibited X, timeout,
     or abort — section 9.1);
   - a run that REACHES a check and produces a wrong known output or a
     prohibited X => FAIL for that case, EVEN IF the checker then calls
     $fatal — a $fatal abort never upgrades a witnessed FAIL;
   - a harness abort BEFORE the case's checks are reached (pre-witness
     abort), or a missing required witness => INCONCLUSIVE / not exercised
     for the ACTIVE case;
   - later unstarted cases => NOT RUN;
   - earlier per-case outcomes are preserved and never overwritten by later
     cases or by a later abort;
   - if NO scored invocation ever ran (compile, bring-up probe, mechanism
     probe, or pre-launch verification blocked the launch) => NOT RUN: no
     case is recorded as exercised or as INCONCLUSIVE-by-abort.
   X never matches (all checks use !== against known expected values); no
   check is ever skipped or suppressed to let the run continue.
6. If CASE-3 FAILs, is INCONCLUSIVE, or times out: T2-T6 = NOT RUN.
7. The CASE-3 grant covers exactly ONE CASE-3 invocation. The T2-T6
   acceptance binary is a SEPARATE invocation: it is held until explicitly
   enabled by its own future authorization; no CASE-3 result launches it
   automatically (and a proxy-based CASE-3 result pending adjudication does
   not unlock it — section 8).

## 10. Launcher REQUIREMENTS (specification only — implementation deferred to post-approval)

The launcher for an authorized run MUST:
1. Verify every hash pin in sections 1-3 and 12 BEFORE launch; any mismatch =>
   STOP, record, report; no launch.
2. Compile FRESH at every launch. On compile failure: STOP and refuse to run —
   never execute a previously compiled binary ("stale output"). The prior
   diagnostic included a stale-binary rerun after a compile failure; under
   this requirement that cannot happen.
3. Verify the fresh compile artifact: file exists, newer than every compile
   input, and its sha256 is recorded in the run log together with the source
   hashes and the exact command line.
4. Execute exactly ONE scored run (plus the non-scored bring-up probes B1/B2
   and the section-6 mechanism probe). No seed search, no retry loop, no
   relaunch after any abort.
5. Write to a NEW output directory only. attempt1, the prior CASE-3 run dir,
   and all frozen evidence are read-only; take a pre-launch sha256 snapshot of
   the preserved directories and re-verify it after the run.
6. Log every launch attempt (including aborted ones) with timestamp, argv,
   binary hash, and outcome — the run ledger must make "first scored run"
   unambiguous.

## 11. Finite budgets

- CASE-3 sim-time cap: 2 ms (directed scenario expected ~0.3-0.5 ms sim;
  the RTL reference reached terminal at 99.4 us bench timeline, $finish
  99,426,000 ps). Global sim watchdog in the CASE-3 tb ($fatal at 1.9 ms).
  SCOPE: these caps apply to the CASE-3 scored run ONLY. They do NOT apply
  to T2-T6: the limit-expiry case (T5) can legitimately run up to 400,000
  cycles = 20 ms sim PER WAIT PHASE — the RUNNING-rise wait and the
  RUNNING-fall wait are each bounded separately at 400,000 cycles
  (t2-t6-checks-proposal.md T5; tb_gls.sv:198-210 called with 400000) — so
  20 ms is a per-phase worst case, NOT an overall T5 cap; the acceptance
  tb's 30 ms global watchdog is the SUITE cap, not a per-case cap.
- Wall-clock cap: 45 min per case; 3 h total (estimates from the attempt1
  measured throughput ~7.8 us sim/s).
- T2-T6 (only if reached, separate binary): acceptance-tb global watchdog
  30 ms sim (SUITE cap); the limit-expiry case waits up to 400,000 cycles
  (20 ms sim) in EACH wait phase (RUNNING rise and fall bounded separately —
  not one overall T5 cap).
  Estimated gate-level wall clock for a full acceptance-tb pass: tens of
  minutes to ~1 h (ESTIMATE, extrapolated from the attempt1 throughput and
  the 13.1 ms RTL-control sim time — not measured at gate level).

## 12. Case order + hash verification table

Case order: CASE-3 FIRST. Predeclared remaining cases (T2-T6,
t2-t6-checks-proposal.md) run ONLY after a qualifying CASE-3 PASS under the
future authorization. The CASE-3 run and the T2-T6 acceptance binary are
SEPARATE invocations with separate binaries: the CASE-3 authorization covers
only the single CASE-3 invocation; the acceptance binary stays held until
explicitly enabled by its own authorization (section 9.7), and a proxy-based
CASE-3 result pending adjudication does not unlock it (section 8). T1 is EXCLUDED: the attempt1 T1 FAIL verdict
(2026-12-14) is preserved and separate; T1 is not rerun here.

Verify BEFORE launch; any mismatch => STOP, no launch:

| item | pin (sha256) | pin source |
|---|---|---|
| netlist final/nl/tt_um_g3_c128_256.nl.v | 164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b | run-artifacts.json (a9f673d3...); re-verified 2026-12-15 in Set E 06-netlist-sdf-hashes-20261215.txt |
| install receipt (7/7 files) | e1a40e9167b7db2dbf5e7cb93fd2d58017f3e191899029914cc5338303f1afcf | evidence/G6/g6-d07v2-run-20261213/install-receipt-20261213.json |
| sg13cmos5l_stdcell_func.v | c19d0c01993f96cfcf0237880a56ef13e05337db84b39cc45c6c9196217a882f | prior run card sec.3; tracked copy in Set E 04-harness/ |
| sg13cmos5l_stdcell_func.diff | cff7b818d8517ee2e63488e0183471254c399ffd3f9ca2fabd1c5d4fb128bf11 | prior run card sec.3; tracked copy in Set E 04-harness/ |
| sg13cmos5l_stdcell.v (stock ref) | b0adbc84c8f78feb01c3d8d9d55e9818ee6502347d336f3a1f846e6a5d64e0a2 | attempt1 input manifest |
| sg13cmos5l_udp.v | 5491a3edf7468792b5222e7abe057e0583a407c01b2086d4fd44a55b6cf88055 | attempt1 input manifest |
| cone_ff_leaves.json | 85f4ff321a4db6cb42e7a9ec643a94b3c92ced75f74022c254cbf03799a57f77 | attempt1 (enumeration verified 104+20+4+1=129) |
| watchdog_tb.sv (CASE-3 stimulus source) | e677c2114b7da5e2a952780707965fbcee21fac7d38128bbf6ba3d9b5d610380 | prior run card sec.10 |
| case3.log (RTL reference) | 5dd3bbd77dee3207705da61ee3dc857f91a0aecf1bea9d08068b9f82951f732f | prior run card sec.10 |
| acceptance tb source (pristine) | a8ffa3ccb8508c376aba0318eeeef8a99b4659dd997e263f2ae2bb94ac6e935a | attempt1 input manifest; pointer Set E 07-local-only-pointers.md |
| xmon_gls.sv | af1fa1d4f6041b4774de72f5211c994b427eaefd007a584e1c90b5ee9393bec6 | attempt1 harness |
| iverilog / vvp | 12.0 (stable); wrapper+real-binary hashes re-measured at launch | prior run card sec.3 (prefixes recorded there) |

New artifacts to be pinned at implementation time (deferred to post-approval,
then pinned BEFORE launch per section 9.2): the new CASE-3 gate-level tb, the
fast-forward mechanism probe tb, and the launcher script.

## 13. Conditions statement (mandatory; applies to ANY verdict of an authorized run under this card)

1. Even a clean CASE-3 result states its conditions and CANNOT erase the T1
   FAIL (attempt1, 2026-12-14: RUNNING/ALERT pins X instead of 0 during
   reset/idle; X-escape auto-abort at t=1.55 us —
   evidence/G6/gls-evidence-d07v2-2026-12-14/01-verdicts/). A clean result
   does not prove reset safety, timing, silicon behavior, or full GLS closure.
2. This run class is functional zero-delay GLS with the disclosed cell-model
   variant: no SDF annotation, no timing, no pad/electrical behavior, no
   silicon claim. Timing is covered separately by 3-corner STA (0 violations,
   worst slow 4.3313 ns — evidence/G6/g6-d07v2-run-20261213/), which answers a
   different question than functional GLS.
3. An unmappable required observation or an unreached condition => INCONCLUSIVE,
   not PASS. The overflow witness is a proxy (section 8); the verdict marks
   proxy vs direct elements, and a human reviewer decides whether the proxy
   evidence satisfies criterion (b).
4. This card is a DRAFT for human review. It is not an authorization, not a
   waiver, and it does not change criterion (b), any gate status, or any
   decision. A fresh one-shot run requires a separate prospective authorization
   recorded before launch (D-20261215-advisor-4item-disposition item 2;
   D-20261215-case3-verdict-adjudication).
5. On record and unchanged by anything in this card: T1 FAIL stands; the
   authorized-attempt CASE-3 verdict is INCONCLUSIVE/not exercised; the prior
   run6 result is outside-grant corroborating evidence only; T2-T6 are
   NOT RUN/HOLD; G6.07 stays REQUEST CHANGES; release is not approved.

## 14. Provenance of this draft

- Prepared 2026-12-15 as documentation-only preparation (no execution) for
  human review, per D-20261215-advisor-4item-disposition item 2.
- All facts above trace to: the prior run card and verdicts (evidence/tracking/
  g607-case3-gls-runcard-2026-12-14/), the decision record (evidence/tracking/
  g607-review-dispositions-2026-12-14/decision-record.md), the Set E evidence
  subset (evidence/G6/gls-evidence-d07v2-2026-12-14/), the physical run records
  (evidence/G6/g6-d07v2-run-20261213/), the release manifest
  (evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json, v1.4),
  and the work log (docs/work-log.md). No fact in this card is estimated
  except where explicitly labeled ESTIMATE.
- Companion drafts in this directory: t2-t6-checks-proposal.md (the proposed
  T2-T6 acceptance checks) and decision-support.md (the no-new-run alternative,
  presented alongside this card per the disposition).
