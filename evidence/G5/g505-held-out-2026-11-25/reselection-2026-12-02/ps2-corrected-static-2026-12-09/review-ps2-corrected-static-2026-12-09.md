# Independent Review — G5.05 PS/2 Corrected Static Study (2026-12-09)

Reviewer: delegated independent review (records-only + model-level)
Date: 2026-12-09
Basis tip: 8db98ed (at review time, repo HEAD was 81791b0, a records-only
in-flight commit by the parent on top of 8db98ed; no study files are touched
by it)
Subject: evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/
ps2-corrected-static-2026-12-09/ (report.md, receipt.json, model/, programs/)
Scope honored: read-only on all existing files; only the two new review files
added; only python3 executed (frozen assembler + replay model); no
iverilog/vvp, no HDL compile/sim, no MCP tools, no hardware, no job
submission, no gate/status/tracker change, no commits.

## Overall verdict: ACCEPT-WITH-NOTES

Item tally: 8 PASS, 0 FAIL; NOTEs on items 1, 5, 6, 7 (all narrative/hygiene,
none change an engineering result).

## Item 1 — Integrity: PASS (notes)

- All 15 `.sha256` sidecars in the study dir match their adjacent files
  (receipt.json.sha256; model/ps2-corrected-replay.py; model/replay-output.txt;
  6 artifacts each in programs/corrected-a-16row/ and
  programs/corrected-b-12row/). Verified by recomputation.
- receipt.json `files` list: 59 entries covering 30 unique paths = every file
  on disk except the self-referential pair receipt.json /
  receipt.json.sha256 (the latter matches the former, sha
  cfdbdce9b41db6c8be44715d0756c86a9c26eef0848cec9e05a0ab2cb35ceae1).
  report.md IS listed in the receipt (once, sha verified against disk,
  11508 B).
- NOTE 1a: 29 of the 30 unique paths are listed twice in `files` with
  byte-identical (sha256, bytes) entries — a manifest-generation duplication;
  no conflicting entries (0 conflicts checked).
- NOTE 1b: report.md and model/__pycache__/ps2-corrected-replay.cpython-311.pyc
  have no `.sha256` sidecar on disk (both are receipt-listed with matching
  hashes; the pyc is a compiled artifact committed as evidence — unusual but
  covered by the receipt hash).
- Receipt claims vs reality: A' image fbecf0ddcbadfdbf… = recomputed sha256 of
  programs/corrected-a-16row/program.bin, 256 B, 16 rows (source row count =
  16); B' image 5f428e1c88d1ef85… = recomputed sha256 of
  programs/corrected-b-12row/program.bin, 224 B, 14 rows. Source sha256s,
  model sha256 (66da8defcfbb…), original model sha256 (54addd51a9b7…) and the
  replay result (21/21, rc=0) all match (items 2/4).

## Item 2 — Assembler acceptance: PASS

Re-ran the frozen assembler (examples/g2-connected-model/candidate-c/
assemble.py, sha256 2a4aa29d7991dff221676094aa6576c0438672f1b42213aa481fa21d7ff41c4e,
last touched by 0c45c60) with `--capacity 256` on both JSON sources into a
fresh temp dir (/tmp/ps2review-3rvvdwsl, committed artifacts untouched; the
assembler itself refuses to overwrite):
- A' (prog_a2c_dev2host.json): rc=0; produced .bin/.hex/.rows.hex/.lst/
  .meta.json all byte-identical (sha256-equal) to the committed artifacts;
  16 rows / 256 B.
- B' (prog_b3c_host2dev.json): rc=0; all five outputs byte-identical;
  14 rows / 224 B.

## Item 3 — Model faithfulness: PASS

Full-file diff of model/ps2-corrected-replay.py (corrected) against the
original model/ps2-b17-replay.py (original study; sha 54addd51a9b7… verified).
Every difference enumerated:

1. Header docstring rewritten (provenance note) + `from pathlib import Path`
   + `BASE = Path(__file__).resolve().parent.parent` (corrected model L1-33).
   Harness plumbing for loading the corrected program dirs — class (c) context.
2. World.run: `self.b_oe0_ticks=0` (L58) and `if self.b_oe[0]:
   self.b_oe0_ticks += 1` (L62) — documented addition (b); pure observation
   counter, no control-flow effect.
3. B17.step: `if op=='GPIO': …` (L160) — documented addition (a); matches
   frozen g2_c128.sv L239 (op 5'h01: gpio_pin=arg[2:0], gpio_value=arg[3],
   gpio_oe=arg[4]) and the assembler's SCALAR_OPS "GPIO" (0x01).
4. `class PeerDev2Host` (original L197) replaced by `class
   PeerDev2HostClocked` (corrected L213) — new device-clocking peer, class (c).
5. `class PeerHost2Dev` (original L239) replaced by `class
   PeerHost2DevCorrected` (corrected L281) — new peer, class (c).
6. `load()` (original) removed; `start_policy_ok()` added (corrected L351) —
   class (c).
7. run_a / run_b rewritten (corrected L359/L368: corrected program paths,
   drive_allow/open_drain config fields, new peers) — class (c).
8. report() signature/prints changed (corrected L382-390) — class (c).
9. main() assertion set replaced (corrected L394-434) — class (c).

Verbatim check: the corrected `class World:`..`class PeerDev2HostClocked:`
region equals the original `class World:`..`class PeerDev2Host:` region after
removing exactly the two counter lines, the one GPIO line, and one added blank
line (cosmetic). Header constants (TNS, us, NPN, PolicyFault) identical.
No UNDOCUMENTED semantic change to the original B17/World behavior.

## Item 4 — Reproducibility: PASS

`python3 model/ps2-corrected-replay.py` (run from outside the repo; the model
resolves its program dir relative to its own path):
- rc=0; `OVERALL: ALL PASS`; 21 lines `[PASS]`, 0 lines `[FAIL]`.
- stdout byte-identical to committed model/replay-output.txt (2325 B both;
  sha256 c90199134222… matches the sidecar).

## Item 5 — Protocol conformance vs pinned source: PASS (note)

Pinned sources/linux-drivers-input-serio-ps2-gpio.c (sha per
sources/pinned-source-provenance.json: 19574e07d858…; provenance file present
in the original study dir):
- Waveform comment L47-63: L53-54 read exactly "The data line must be sampled
  after ~30us to 50us after the falling edge, since the device updates the
  data line at the rising edge." — report.md L55-57 cites it correctly.
- TX L303-341: switch at L303; data/parity per clocked edge L317-323; stop =
  release the data line L325-327 ("release data line to generate stop bit");
  ACK = clocked bit the host samples, DATA Low = ACK L329-334 (NACK warn at
  L331-333). Report citations (report.md L34-40) line up.
- RX L200-248: start-Low L201-206; LSB-first L208-219 (`byte |= (data <<
  (cnt - 1))` at L218); odd parity L220-227 (`hweight8` at L222); stop-High
  L229-234. Report citations line up.
- Peer constants in contract (recomputed, tick = 49.9950005 ns):
  T_LOW=800 t (39.996 µs) + T_HIGH=450 t (22.498 µs) → period 1250 t =
  62.494 µs = 16001.6 Hz ≈ 16.0 kHz, within pinned 10-16.7 kHz (L48, L64-65).
  A' host ACK pulse = 3000 t = 149.985 µs, within [100, 200 µs] (replay
  measured ack_dur = 149.9850015 µs). A' sample = P0 600 t + P1 sample_at 100
  t = 700 t = 34.997 µs after the gated falling edge, within [30, 50 µs] and
  before the device's rising-edge data update at 800 t (39.996 µs) — program
  rows verified: A' row 4 (P0 duration=600 gate=1 origin=1; P1 sample_at=100,
  duration=200) and row 13 (P0 duration=3000 pin_cmd=1; P1 duration=600
  pin_cmd=3) of prog_a2c_dev2host.json; B' row 10 (same cell shape, sm=3) of
  prog_b3c_host2dev.json.
- NOTE 5a: the report attributes the [100, 200 µs] host-ACK window as
  "pinned" (report.md L61: "in the pinned [100,200] µs"), but that numeric
  window does not appear in the pinned ps2-gpio.c text (grep of the pinned
  files found only the 10-16.7 kHz clock band and the 30-50 µs sample
  window). It is the PS/2 ACK-pulse convention already used by the original
  study (original report §6 lists "100–200 µs" among its "pinned … windows";
  original model PeerDev2Host docstring expects "CLK Low for 100-200 us"),
  and the corrected study's disclosure (report.md L188-192) declares the peer
  timing contract. Constants verified in-contract; the attribution wording is
  the only inaccuracy.

## Item 6 — Frozen inputs: PASS (note)

- Frozen core /home/dev/protocol-emulator-asic-g3-physical/g406-hardening-
  20261118/c128/src/g2_c128.sv: recomputed sha256
  1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253 — matches
  the claimed hash (report.md L86; receipt.json frozen_inputs).
- start_policy_bad at L83-84 exactly as quoted:
  `(((initial_value|initial_oe|open_drain)&~drive_allow)!=0) ||
  ((initial_value&open_drain)!=0)`; enforced at L92 (start_accept) and L350
  (reason 0x15).
- L239 GPIO op: `5'h01:begin gpio_write=1;gpio_pin=arg[2:0];
  gpio_value=arg[3];gpio_oe=arg[4];end` — matches the corrected model's GPIO
  op (L160) field-for-field.
- Python recomputation of both clauses (8-bit masks):
  - A' (iv=0x00, io=0x00, da=0x03, od=0x03): clause1 = 0, clause2 = 0 →
    ACCEPTED (both clauses pass).
  - B' (iv=0x00, io=0x02, da=0x02, od=0x02): clause1 = 0, clause2 = 0 →
    ACCEPTED (both clauses pass).
  - The corrected replay asserts exactly these configs (model L395-397,
    L421-423) and they match run_a/run_b cfg (model L359-373).
- Original 2026-12-03 study tree unmodified: last commits touching it are
  456d634 and 5b95ee3 (both pre-date the corrected study); `git log
  ab167bf..HEAD -- <tree>` is empty; `git status --porcelain -- <tree>` is
  clean; original model sha256 equals the frozen claim 54addd51a9b7… (item 3).
- NOTE 6a: report.md L87 claims the original B config (initial_value=0x02,
  initial_oe=0x02, drive_allow=0x02, open_drain=0x02, per original
  report.md §4 "B v3") "faults on both clauses". Recomputation: clause1 =
  (0x02|0x02|0x02) & ~0x02 = 0x02 & 0xFD = 0 (does NOT fault); clause2 =
  0x02 & 0x02 = 0x02 (faults). Only clause 2 fires. The rejection conclusion
  is correct (start_policy_bad=1 → start_accept=0 at core L92), and driving
  High on the open-drain DATA pin at start is a genuine policy concern — but
  that is the runtime pin-policy concern, not clause 1 of start_policy_bad.
  Narrative inaccuracy only; no artifact or model impact.

## Item 7 — Assertion substance: PASS (notes)

All 21 assertions in model/replay-output.txt were mapped to their code
conditions in model/ps2-corrected-replay.py (assertion block L394-434); every
one implements its claim. Spot checks requested:

- DUT-never-drives-CLK, A' (L406): `not pa.dut_clk_drive_violation`; the flag
  is raised in PeerDev2HostClocked.step while the device holds CLK (state
  'lo', L249-250) whenever w.b_oe[0] is set. The DUT drives CLK only in the
  ACK transaction (rows 12-14 of prog_a2c_dev2host.json), which occurs after
  the device enters 'await_ack' (device released CLK), so the check covers
  the whole data frame with no false positive; replay: 0 violations, and
  b_oe0_ticks=3000 equals exactly the row-13 P0 duration (3000 t), i.e. all
  DUT CLK drive is inside the ACK pulse. Sound.
- DUT-never-drives-CLK, B' (L428): `not pb.dut_clk_drive_violation and
  wb.b_oe0_ticks==0`; the World-level counter (L58/L62) counts every tick the
  DUT sets b_oe[0] over the whole run (replay: 0). Stronger, run-wide check.
  Sound.
- B' "11 edges" (L423): `len(bf)==11` where bf = all falling edges on the
  combined CLK line; since the DUT never drives CLK in B' (asserted same
  block), all 11 are device-generated F_1..F_11 (10 data/parity/stop cells +
  the ACK clock edge F_11 at corrected model L319-321). Matches the claim.
- A' ACK sampled by the device at the falling edge (L411): `pa.ack_value==0`;
  ack_value is latched from the DATA line (w.p_obs[1]) on the first falling
  edge seen in 'await_ack' (L272-274), after the DUT drove DATA Low (row 12
  GPIO) and before the pulse release. Measured ack_value=0. Sound.
- Parity F semantics: B17 PHASE sample_mode==3 sets F=bit (corrected model
  L184-185, identical to original L170-171). A' row 6 (sm=3) captures the
  parity bit → F; BRANCH cond=10 (F) at row 10 routes F==1 to the ACK path and
  F!=1 to FAULT 0x18 (row 11). 0xFA has six 1s → odd-parity bit = 1 (peer
  parity formula L224: 1 iff popcount is even) → both peer parity and DUT F
  are 1 (assertion L409). B' device _finish (L344-350) implements odd parity
  on the 8 received bits (0xFF: 8 ones, parity bit 1 → 9 odd → parity_ok).
  Sound.
- Stop-High on the 10th clocked cell, B' (L424 checks `pb.stop_high is True`):
  the device appends one sample per rising edge (L308) and, after the 10th
  sample, checks `self.bits[9]==1` (L318) — index 9 is the 10th clocked cell
  (stop). Matches the claim.
- Remaining assertions (1-5, 6, 7, 8, 10, 11, 12, 13, 16, 17, 18, 19, 20, 21)
  checked against their conditions; all implement their labels, with two
  minor observations below.

- NOTE 7a: "B': framing - device witnessed start + stop High" (L424)
  conditions only on `pb.stop_high`; the start witness is implicit (the device
  state machine cannot begin clocking before DATA-Low-stable detection,
  L292-299, and the run reached 11 edges with recv=0xFF). Label slightly
  broader than the condition.
- NOTE 7b: "A': stop framing - device released DATA before the stop cell; DUT
  WAIT(DATA High) passed" (L408) conditions on `pa.nrising==10 and ba.done==1`
  — an outcome conjunction rather than an explicit ordering assertion.
  Deterministic program flow (DUT row 8 executes only after RX_PUSH + parity
  cell; DATA is High at that point only via the device release) makes it
  sound in context.

## Item 8 — Non-claims: PASS

- No HDL/native-execution, gate-pass, or installation claims: every mention
  is a denial or deferral — report.md L9-11 ("No HDL, no synthesis/STA, no
  native run, no hardware, no gate status change"), L109-110 ("static/
  model-level evidence only; HDL/native execution remains a separate later
  step requiring its own authorization"), §5 (L194-197: "This study does not
  by itself pass G5.05; the held-out selection remains an owner ratification
  (per G4.07-D5)"), replay header (model L8: "NOT HDL execution, NOT a native
  run").
- Disclosure section present and consistent (§4, L180-192): in-run parity is
  F == expected (A' BRANCH on F==1 = expected_parity(0xFA); B' parity is
  device-checked and the DUT in-run check is the ACK), round-trip self-test
  declared out of scope for single-run single-image execution (not claimed
  anywhere), and the peers are declared controlled testbench models with the
  fixed 62.5 µs period (16.0 kHz) and no clock-stretching modeling. Consistent
  with the model code (peer T_LOW/T_HIGH constants; no stretch states).

## Required corrections

None required for acceptance. Optional (non-blocking) narrative fixes for a
future revision:
1. report.md L87: "faults on both clauses" → clause 2 of start_policy_bad
   (initial_value & open_drain) alone faults for the original B config
   (clause 1 is 0 with drive_allow=DATA); keep the open-drain-High-start-drive
   concern as a separate runtime-policy statement.
2. report.md L61: the [100, 200 µs] ACK window is a PS/2 convention carried
   from the original study, not text pinned in ps2-gpio.c — reword
   "pinned" accordingly or cite the convention source.
3. receipt.json: deduplicate the 29 doubled entries in `files` (all
   duplicates byte-identical; no integrity impact).
4. (hygiene) report.md and the __pycache__ .pyc have no `.sha256` sidecars
   (both are receipt-hashed); consider adding a sidecar for report.md.
