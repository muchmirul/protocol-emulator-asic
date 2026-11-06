# Independent A/C runtime composition source review

2026-11-04. **Two confirmed material source defects; no native execution performed.**
This is a read-only static composition review of experimental A32/C128 under G2.01 option2. It is not execution coverage, formal proof, physical qualification, human certification or task acceptance. The initial A smoke pass and pending C run are parent-supplied context, not results recomputed here.

## 1. Authority, method and identities

Read the complete binding `review-brief.md`, supplied owner-theses/task snapshots, exact A/C format, A/C executable audits, all-three acceptance audit, integration wiring, current owner decision/integration review, fixture interface/profile and all four superseding clarification files. Current owner decisions supersede historical pending prose. In particular: old-complete-held static errors reject before D; dynamic guards remain eligible-edge; C ORIGIN0 faults first strictly after a missed enabled deadline even while gatefalse; terminal elapsed is decisionNow, not B's E-1.

The brief's `owner-runtime-decisions.json` does not exist at its stated path. The actual `owner-decision.json`, explicitly referenced by common profile and implementation briefs, contains both numbered owner answers and was used. Actual payload path is `ac-shared/`, not the brief's `ac-serial-data/`.

Method: Python text/JSON reads, searches, SHA-256 and field arithmetic only. No shell/native/project commands, project imports, compilation, simulation, DUT rerun, checker, dependency/tool install, Notion access, private writes, architecture change or repository/old-evidence edits. Only this report and `source-readback.json` are new files. Constants changed: **[]**.

All six reviewed SV source texts were unchanged at final recheck and byte-identical to their applicable initial frozen smoke snapshots:

| Reviewed file (repo-relative) | SHA-256 |
|---|---|
| `examples/g2-connected-model/candidate-a/runtime/g2_a32.sv` | `8cd22775c4406ce6b0bdfc98bb29b2e38d0b5c92a94a5fd637311adeaf5a64d7` |
| `examples/g2-connected-model/candidate-c/runtime/g2_c128.sv` | `a7ddf3e33c13b424a6343851bb2b9e07d1ff0c9cac1d8af24f2b20297cc9c688` |
| `examples/g2-connected-model/ac-scalar-decode/g2_ac_scalar_decode.sv` | `a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4` |
| `examples/g2-connected-model/ac-shared/g2_ac_serial_payload.sv` | `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84` |
| `examples/g2-connected-model/ac-pins/g2_ac_pins.sv` | `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4` |
| `examples/g2-connected-model/g2_record_fetch.sv` | `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150` |

The A README changed concurrently from SHA `0ebf209ef2bcc6dc5dae9284ddfd2bc805be5857aba2ef54330ba143fcd5ee2e` to `b565f3fe04b05607bb3f089483b71434b3b426a7212ecc1c30fbfb8f0886c2ba`. Its added disjoint cost-category explanation was read; no source logic changed during this review. Exact read/recheck identities, authority paths, cost snapshots and frozen-source joins are in `source-readback.json`. These documentary joins do not independently attest native command execution.

## 2. Confirmed material defects

### SR-1 — Reserved SCALAR FAULT reason participates in arbitration; C reason00 defeats the fault entirely

**Affected:** C `g2_c128.sv:345–357`, especially355–356; A `g2_a32.sv:101–121`, especially113–116. Shared scalar decoder correctly marks reserved FAULT operands illegal at106–110; it is not the defect.

**Contract:** OP16 permits only reasons11/12/13/18. Invalid reason encoding is ILLEGAL_EXECUTION13. Raw static legality and fault reasons must retain their meaning; arbitrary invalid operand bits are not execution-reason candidates. Every static-invalid old-held row must globally veto effects.

**Minimal C loaded scenario (source-derived, not run):** publicly load two 16-byte rows, seal, ARM TXcount0/RXcapacity0, START entry0 with zero initial policy/OE and no due/limit. Row0 is SCALAR OP16, STAMP0, ARG0, NEXT=ALT=1, padding0. It is an intentionally illegal raw row; the offline assembler should reject it. Row1 is legal END01 with NEXT=ALT=1.

- Row0 128-bit hex: `011b0000000000000000000000000000`.
- Row0 public little-endian bytes: `00 00 00 00 00 00 00 00 00 00 00 00 00 00 1b 01`.
- Row1 hex: `011a8000040000000000000000000000`.
- Let START be tick0. Request is tick1; first old-held eligible row is tick19. These are static latency derivations, not observations.
- At tick19 `static_illegal=1` and line354 selects13. The following programmed-FAULT block sees OP16 and ARG00, compares00<13 and **assigns independent_reason=00**. No other fault is needed. `reject_now=0`, `fire=1`, descriptor consumes and PC retires to row1. The row does not fault; the later END can complete normally.
- **Expected:** tick19 fault13, no ordinary/automatic commit or retirement, cancel validity and release outputs. **Actual logic:** the invalid FAULT clears its own rejection and acts like a retiring no-op. It can also allow an otherwise pending automatic stage on that edge.

C invalid reason01 similarly changes the diagnostic to FAULT01 rather than13. A's `earlier()` treats00 as absent, so A reason00 does not erase13, but A invalid reason01 still wins minimum arbitration and latches FAULT01. A minimal row0 is hex `b0200001` (`01 00 20 b0`), NEXT1; legal END01 row1 is `a8200001`. At its first old-held action tick7, expected reason13 becomes actual01. Earlier independent watchdog/expiry reasons remain separate and must retain their existing priority.

**Minimum fix suggestion:** admit a programmed-FAULT operand into reason arbitration only when that FAULT encoding is statically legal. Keep static_illegal/static_bounds independent and preserve existing reason order and STOP. Do not fix only zero, clamp an invalid operand to a valid reason, widen allowed reason encodings or weaken decoder checks. Bounds versus a separately valid programmed fault remains governed by the existing simultaneous-fault contract; no new priority decision is proposed here. Add independently frozen raw-image cases for at least C00 and A/C01 before claiming the fix.

### SR-2 — Public RX-read is omitted from RUN host rejection; illegal read cannot veto concurrent effects

**Affected:** A `g2_a32.sv:64–71` / payload connection149; C `g2_c128.sv:81–90` / connection176. Payload `g2_ac_serial_payload.sv:87` only suppresses read-valid while RUN; it does not emit a raw fault for rx_re.

**Contract:** public interface says `rx_re` is offRUN read only. Fixture lifecycle qualification says: “All onRUN host controls reject. Current ordinary and pending automatic effects are vetoed atomically.” This is the isolated fixture rule, not a new framed-host/G1 transport rule.

Both supervisor command counts contain only begin_load/image_we/seal/tx_we/arm/start. Neither host_illegal predicate includes rx_re. Thus a sole RUN `rx_re=1` is silently ignored rather than rejected, and the normal action/automatic stages remain enabled.

**Minimal loaded causal scenario (not run):** two rows, row0 GPIO P0=0/OE1, successor1; row1 END01. START with drive_allow01, open_drain00, initial value00/OE00 and valid ARM. Assert only rx_re on the first old-held action edge (A tick7; C tick19), with other host controls0 and STOP0.

- A GPIO row0 hex `08200010`; C row0 hex `01108000400000000000000000000000` (NEXT=ALT1).
- No source/encoding/policy fault exists. command count is0, host_illegal0, reject_now0; GPIO commits OE1 and RUN continues, while read_valid merely stays0.
- **Expected:** reject13 and global veto; no GPIO write, terminal output release. The same omission permits an old pending RX q+1 publication to commit if rx_re alone is asserted on that edge.

**Minimum fix suggestion:** include RUN rx_re in independently derived top-level host legality (or include RX read in complete command accounting), so the existing reason13/veto/cancel path covers it. Keep offRUN complete-prefix read gating. The supplied wording does not separately enumerate harmless offRUN read+mutator simultaneity; this report does not invent a second defect or require a new sticky status for that ambiguity. No shared component edit, new port, architecture or constant is required.

Both defects were reported to the parent before this final report. First SR-2 send was refused by the parent queue limit; a progress note and a later queued explicit message recorded it. No worker source was edited by this reviewer.

## 3. Focused source consistency observations — not passes or coverage

No further material defect was found in the reviewed C PHASE/BYTE paths. This is a finite source-reading result, not an exhaustive proof. The following observations explain the reviewed scope; they do not turn unexecuted classes into test evidence.

| Area | Source correspondence observed |
|---|---|
| C type/static validation | C203–218 keeps PHASE/BYTE out of SCALAR encoding checks, validates both whole NEXT/ALT extents before D, reserved KIND/padding/selectors, both phases' duration/offset/mode/gate/route legality, and BYTE field combinations. |
| Gated PHASE | C262–319 starts gate testing only under old started, hence B+1; ORIGIN1 equality uses current old-observation predicate to enable event0 at G without reading new gate_seen. ORIGIN0 miss uses strict Now> each enabled event/end while waiting; an earlier missed deadline vetoes later equality recognition. Disabled offsets add no deadlines. Recognized gate stays latched. |
| Gate bounds and time | Gate entry rejects limit0 and widened B+limit overflow of21-bit epoch; gate wait expiry is widened and active only awaiting recognition. Shared L and actual2M watchdog remain live during fetch/phase/BYTE. Scalar arming uses22-bit Now<target<2M and rejects D overwrite. WCFG17 is non-timer and permits unchanged armed-L reason. |
| Resident transition / final tail | On finish, C278–307 selects the other resident phase and its entry0 actions on the same edge. Old phase1 remaining>1 decrements; remaining1 applies unconditional exit/old tail and retires without entering0. Tail reads old F/counts/observation. Repeat initialization supports1..16 pairs. |
| Serial / policy atomicity | Both entry effects and old-endpoint DRIVE+SHIFT go through unchanged payload/pin raw guards before fire. SAMPLE_MODE3 writes F only; shift needs valid/nbit<8; pin attach+nonhold same RoutePin rejects, selected-pin GPIO/exit detaches, duplicate detach is harmless. Proposed next Driven is policy checked but actual route stays connected to Driven Q. |
| BYTE all nine paths | C320–340 realizes literal S/retireS+1; optional driveS+1/retireS+2; TX reqS/responseS+1/loadS+2/retireS+3, optional driveS+3/retireS+4; PUSH adds snapshotS/commitS+1 and continuationS+2; PUSH-only retiresS+2. PUSH+literal/TX with/without drive follows the specified totals throughS+6. No consume-existing-TX-response shortcut or extra retirement bubble was found. |
| Automatic stages / fetch | Payload83–86,140–150 allow old TX/RX pending automatic stages independently of action_accept; global veto/cancel suppress both and clear validity. Fetch request/consume intent does not depend on its own reject; external fetch cancel excludes fetch_reject. Neither controller clears fetch on START, and only old held-valid generates action intent. |
| WAIT / terminal | Fresh count/seen on retirement; firsttrue count0, N subsequent true, false resets only interval; STAMP on firsttrue/retry, not completion. WAIT+due immediate and missing-L eligible. END accepted STAMP, STOP/newfault arbitration, firstterminal hold, decisionNow on every oldRUN terminal edge, then offRUN freeze are present, subject to SR-1's invalid operand arbitration defect. |
| Lifecycle other than SR-2 | Accepted offRUN begin drives existing payload control clear, not array reset; host collision cancels rather than clearing prefix. TX writes require loading; seal prevents writes; ARM compares the sole initialized extent, stores only RXcapacity; START preserves image/TXextent, consumes arm, initializes finite state. Fault/STOP require begin by terminal truth; END permits rearm. |

## 4. State and qualification boundary

Text-only declaration/ledger reconciliation found A supervisor173 + fetch85 + payload62 + pins38 = **358 nonarray bits**. C controller226 + fetch189 + payload62 + pins38 = **515 nonarray bits**. Arrays add1280/2304 bits at128/256-byte variants, yielding A1638/2662 and C1795/2819 stored bits. These include diagnostic fetch Q, arm RXcapacity5 and payload RXcapacity5. Combinational `reg` variables assigned in complete combinational blocks are not extra stored Q. The two cost files' execution category subtotals differ in classification and must not be compared as like-for-like execution savings; whole declared totals and named ownership are consistent.

No236/391 proposal subtotal or shared318/38 component count is treated as whole-candidate cost. All eight categories and unknown/null full-host, conditioning/CDC/filter/pad, asynchronous reset/selection/clock-loss and physical clock/area/delay/power support remain visible. These missing G1 capabilities are limitations, not newly invented .01 defects or permission to implement unapproved reset hardware.

Assumptions: nominal20MHz/50ns fixture clock; ideal registered actual resolved observation consumed as old state; initialized-binary logic scope with X/Z retained observationally, not a four-state/CDC proof. Physical timing/electrical behavior is unqualified. Existing A SPI>=28ticks/bit and C Fast-I2C>=19tick descriptor-boundary conflicts remain failures/analysis with their original maturity, not repaired by this review. No full baseline mapping, held-out selection, G2.01/G2 completion or final architecture/ISA/winner is claimed.

**Disposition:** correct SR-1 and SR-2 in a new identified source revision and independently test them before broad completion claims. No additional architecture/owner timing question is opened. Native coverage and execution-checker work remain a separate task.
