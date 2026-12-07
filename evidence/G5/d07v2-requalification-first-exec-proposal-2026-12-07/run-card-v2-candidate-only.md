# Run card v2 — G5.04 Gap A 22,000-edge directed per-wait expiry on D07-v2 (candidate-only, CORRECTED) — pending separate execution review

**Status:** corrected after advisor "fpga chip js" execution review of 519f9aa (2026-12-07): **not approved for native execution**; decisive blocker was that r1's T3/T6 (and run-card v1 §7) asserted B17's **post-STOP** values (execution_reason 0x11, ALERT=1) into a candidate verdict, while the D07-v2 source **predicts** STOPPED/0x03 (HOST_STOP) and ALERT clear on an accepted off-run framed STOP (g2_c128.sv:383-385; g303_nibble_host.sv:156, 401, 666 — verified read-only; a source-based prediction, not an observed result). Run card v1 (`run-card.md`) preserved as-is; its pre-STOP content stands, its post-STOP expectations are corrected here.

## 1. Oracle (corrected)

`check_gapA_d07v2_r2.py`, SHA-256 `79c14f983d7b3dcdde963e5562d64f0e46c04051fe6d022d9cff18dd6d8d0776` (parse-verified, **UNVALIDATED — no execution in the producing follow-up**).
- `--mode control` (B17 replay): asserts the saved B17 OBSERVED post-STOP values (0x11 / sticky 0 / ctx 1 / elapsed==WAITEND / probe alert=1) — reproduces qualified r1 semantics.
- `--mode candidate` (D07-v2 run): **records** post-STOP values, asserts **nothing** on them; source-based candidate expectation (STOPPED/0x03/ALERT clear) reported in the verdict. **This candidate branch is explicitly unvalidated** (no candidate capture exists; it is never executed as part of checker qualification).
- First action at the next handoff: one control-mode replay on the saved B17 GA3 capture (expected 29/29; first outcome recorded; any mismatch is a checker-side qualification finding to report, not a DUT result).

## 2. Split checks (the correction)

### Part 1 — PRE-STOP per-wait expiry (asserted for the CANDIDATE; the requalification target; DUT-agnostic)
- **W1–W7 (VCD, exact integer-ps ticks):** T* = unique SCL OE[0] 1→0 in RUN window with peer actively driving low; exactly one ALERT rise; **raw delta ALERT − T* = 22,000 × 50 ns EXACTLY**; **continuity** over (T*, ALERT) — sampled SCL low and peer holds low at every instant (strict pre-edge at ALERT); peer released at ALERT ts; stretch held to fault (0 STRETCHEND, 1 PEERABORT).
- **BD1/BD2 (WAITEND — BENCH DEBUG, labeled, NOT a host STATUS observation):** terminal fault fields fault=1, reason=0x11, running=0, done=0, tx=1, rx=0; ticks recorded.
- **T5 (bench-debug consistency, pre-STOP):** WAITEND.ticks == ALERT tick (run-relative) + 1.

### Part 2 — POST-STOP host observation (structural asserted; values mode-specific)
- **T2 (structural, both):** framed STOP (op 0x7F) response S_OK.
- **P1 (structural, both):** post-STOP STATUS frame present, len=16, CRC-ok.
- **P2 (structural, both):** ABI state = STOPPED (0x7).
- **P3 (both):** ABI decoded fields recorded.
- **control mode (B17 replay):** C1 reason=0x11 (retained through STOP on B17), C2 sticky=0, C3 consumed_TX=1, C4 STATUS elapsed==WAITEND.ticks, C5 probe alert=1 — saved B17 OBSERVED values (control pin; r1's 28/28 on the saved capture is the qualified control, preserved).
- **candidate mode (D07-v2):** V1–V5 record execution_reason / sticky+flags / consumed_TX / STATUS elapsed vs WAITEND.ticks / probe alert. **No B17 payload constant is asserted in candidate mode.** Source-based candidate expectation (prediction, cited): execution_reason=0x03 (g2_c128.sv:383-385 clears fault and sets HOST_STOP on accepted off-run framed STOP), ALERT clear (g303_nibble_host.sv:666 fault||sticky||link_blocked; fault cleared per g2_c128.sv:383-385, sticky cleared per g303_nibble_host.sv:401). A divergence from the B17 control values is a **candidate-specific behavioral finding, REPORTED in the run record, not a failure of the expiry check**.

### Unchanged (both modes)
- **S-\*** stimulus binding: image exact (224 B, CRC 0x805F, SHA pinned), frame indices exactly 0..n−1 vs scenario, all responses CRC-ok, all status S_OK, BUDGET exact, pinned `expect.status_frames` decoded.
- **R-run / R-window:** measured RUN window [RUNSTART tick, $finish].
- **I1 [inferred]:** E/L separate, labeled, recorded (single subtraction, run-relative).

## 3. B17 control replay (unchanged)

Saved B17 GA3 capture (pins: trace `246e9e90…`, native.log `1ba2ea61…`, scenario `d91c33d8…`; full SHAs in `checker-qualification-r1-2026-12-07/positive-control/capture-pins.json`). r2 control mode: expected 29/29 (first action at next handoff). The r1 28/28 replay verdict and the n1b W4 rejection remain **checker evidence, not D07-v2 qualification** (per the advisor's review).

## 4. Optional fixture variant — pre-STOP host STATUS (PROPOSAL ONLY)

To confirm execution_reason=0x11 at the **host-ABI level** while still latched (pre-STOP), a fixture variant could insert one OP_STAT frame between the expiry and the STOP:
- **Exact change:** GA3 scenario `items` list: insert `{"type": "frame", "op": 1, "payload": []}` at index 23 — i.e. after item 22 (`wait_terminal run_i2c_st bound=80000`), before item 23 (`peer_off`). 27 → 28 items; frame numbering becomes: inserted STAT = frame 20, STOP = 21, final STAT = 22 (n=23). No other item changes.
- **Timing limits:** the bench sends the inserted STATUS only after `wait_terminal` has observed the terminal condition (expiry fault latched: core fault=1, reason=0x11 per g2_c128.sv:380-382; ALERT set) and the frame must complete before the framed STOP; the host accepts OP_STAT in **any** state (g303_nibble_host.sv:282-296 — the only opcode with no S_BUSYRUN gate), so no host change is needed. Variant assertions: inserted STATUS len=16, CRC-ok, execution_reason=0x11, state recorded (ST_RUN or ST_FAULT), elapsed_RUN_cycles recorded.
- **Status: PROPOSAL ONLY.** A new pinned scenario (fixture variant) with its own SHA pin; r2's S-frames/S-budget adapt (n = scenario frame items). **Not part of the baseline run; does not replace the B17 control; no implicit execution.**

## 5. Phases / tools / attempt path / envelope / stop rules (unchanged from run card v1)

- Phases A–E exact invocations per `run-card.md` §4 (gen_tb_g501 VCD-path injection; iverilog -g2012 -s tb; vvp; oracle — now `check_gapA_d07v2_r2.py <attempt-dir> --mode candidate <attempt-dir>/verdict.json`; records).
- Tools: iverilog 12.0 (stable) `/home/dev/.local/bin/iverilog`; vvp same dir; `/usr/bin/python3` 3.12.3.
- Attempt path: `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/attempt-d07v2-ga3/` (new; B17 `measurement/` untouched).
- Envelope per native invocation: `( flock -n 9 || exit 75; ulimit -v 524288; timeout -k 5 20 <cmd> ) 9>evidence/G5/native.lock` (required run-time guard, §5.2).
- Stop rules: first predicate FAIL, non-zero compile/sim rc, or envelope exit (75/124) → **stop immediately, preserve all artifacts; no retries, no cap bumps, no fixes, no retargeting, no checker adjustment to force a pass**; drift on revision/pins/writer/scope or unexpected failure → report rather than spend a native attempt; first attempt per phase is the record.
- **ChipSim: NOT applicable** (unchanged assessment — managed workflow/benchmark harness; cannot host the pinned iverilog fixture bench, the envelope lock/cap, or the VCD/ABI artifacts). Native iverilog/vvp is the path.

## 6. Boundary

No native compile/simulation, no candidate result, no fixture execution, no RTL or gate changes, no C3, no push or disclosure. The separate combined-transfer attempt stays **conditional and unspent**. `goal.complete()` not called.
