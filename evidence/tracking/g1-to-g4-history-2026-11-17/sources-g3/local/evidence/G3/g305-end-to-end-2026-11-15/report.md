# G3.05 — End-to-end acceptance: S1-S10 PASS (2026-11-15/16)

**Verdict: 10/10 scenarios PASS.** All simulations ran on iverilog 12.0 + vvp
(no chipsim, per task constraint), each in <4 s wall (budget: <2 min).
DUT: the frozen G3.05/G3.06 host (B16, see §2) + frozen C128 core, driven
exclusively through the G1.03 nibble host interface and observed through the
pin-level VCD. No testbench backdoor (verified, §6).

## 1. Acceptance coverage

Plan: docs/g305-end-to-end-test-plan-v0.1-draft.md.
Acceptance (verbatim): "Reset-load-commit-start-execute-status works via
external interface; checker verifies framing and timing; no testbench
backdoor memory initialization is used for this acceptance test."

| id  | scenario                    | result | primary evidence |
|-----|-----------------------------|--------|------------------|
| S1  | reset-disc-stat             | PASS   | pins released (OE=0, pullup High, ALERT=0, H_READY=1); DISC OK + constants; STAT EMPTY |
| S2  | golden-flow (16B UART TX)   | PASS   | 24 frames all OK (CRC-checked); 16/16 UART bytes on pin0, 8N1 MSB-first, 174-tick bit, 1816 period; done=1 ticks=29113 tx=16; READ_RX 0x0F; STOP releases |
| S3  | bad-crc-retry               | PASS   | corrupted WRITE -> 0x03, state unchanged (LOAD, acc=0); RECOVER; full retry completes (ticks=38) |
| S4  | incomplete-cannot-start     | PASS   | START in LOAD -> 0x04 (no execution, runstarts=0); fresh load + COMMIT 16/32 -> 0x07 traps FAULT; RECOVER -> EMPTY |
| S5  | wrong-start-key             | PASS   | START [C3 3D] -> 0x0D, state unchanged (READY, armed, iv=1); RECOVER; correct-key retry completes (ticks=38) |
| S6  | busy-run                    | PASS   | WRITE during RUN -> 0x0B; DISC/STAT allowed mid-run (STAT: RUN, acc=256, atx=16); run completes identically (ticks=29113, 16/16 UART bytes) |
| S7  | reset-mid-run               | PASS   | rst_n mid-run: pins released, run aborted; after release EMPTY; full reload re-runs (2nd RUNSTART), same 29113 ticks, 16/16 UART bytes (anchored on 2nd RUNSTART) |
| S8  | tx-empty-fault              | PASS   | 1-row TX_REQ image + ARM(0,16): fault 0x16 at ticks=19, ALERT=1, pins released, **no partial byte on the wire** (pin0 never Low after run start); RECOVER -> operable (DISC OK, STAT EMPTY, arx=16 preserved) |
| S9  | ena-deassert                | PASS   | ena=0 mid-run: run aborted, OE=0, ALERT=0 (up=0); ena re-assert -> EMPTY, DISC/STAT OK |
| S10 | link-timeout                | PASS   | 1 partial STAT nibble + idle: LINKBLOCK at exactly wt=65536 (H_READY=0, R_VALID=0, ALERT=1); physical STOP -> STOPPED (core reason 0x03); 70000-tick clean idle does NOT re-block; DISC/STAT stay OK |

Per-scenario frame status sequences (opcode -> response status), all
CRC-checked (crcok=1 on every frame, B16 DUT):

```
s01: 00->00 01->00
s02: 00->00 10->00 11->00 x16 12->00 20->00 21->00 01->00 22->0f 7f->00
s03: 00->00 10->00 11*->03 01->00 02->00 10->00 11->00 11->00 12->00 20->00 21->00
s04: 00->00 10->00 11->00 21->04 01->00 02->00 10->00 11->00 12->07 01->00 02->00 01->00
s05: 00->00 10->00 11->00 11->00 12->00 20->00 21->0d 01->00 02->00 10->00 11->00 11->00 12->00 20->00 21->00
s06: 00->00 10->00 11->00 x16 12->00 20->00 21->00 11->0b 00->00 01->00 7f->00
s07: 00->00 10->00 11->00 x16 12->00 20->00 21->00 [rst] 00->00 01->00 10->00 11->00 x16 12->00 20->00 21->00 7f->00
s08: 00->00 10->00 11->00 12->00 20->00 21->00 [fault] 01->00 02->00 00->00 01->00
s09: 00->00 10->00 11->00 x16 12->00 20->00 21->00 [ena0] 00->00 01->00
s10: 00->00 [1 nibble] [linkblock@65536] [STOP] 00->00 01->00 [idle 70000] 00->00 01->00
```
(11* = corrupted-CRC WRITE frame; opcode hex per G1.03.)

## 2. DUT under test (provenance)

Frozen copies under this evidence dir, `rtl/` (never modified in place):

- `rtl/g303_nibble_host.sv` — sha256
  `08699ef5ec52b9192d9b3da9f13fe00f08bf3d60eacb3bcf41b2b0d986cf2535`
  **B16** (G3.03 frozen copy for G3.05/G3.06, evidence/G3/g303-2026-11-12/rtl/).
  B16 = B15 + one-condition fix: READ_RX *rejection* responses (A_NONE)
  now carry the valid d_crc (G1.03 requires a valid CRC on every response);
  the A_READ success path still defers CRC to the action engine (rvec_crc).
- `rtl/dut/g2_c128.sv` + 4 helper files — sha256-identical to
  evidence/G3/g303-2026-11-12/common/dut (commit 6293e0c core, frozen):
  g2_ac_pins 00c2aee1..., g2_ac_scalar_decode a7c3c951...,
  g2_ac_serial_payload 647f631c..., g2_c128 1ff81bd5...,
  g2_record_fetch 197b805d...

Note: this WP initially held the B15 host (e54ec537..., the pre-B16 copy
used for G3.06 phys-01 PnR). The first S2 probe run on B15 exposed the
READ_RX rejection CRC gap (S2 frame 22 crcok=0). Per G3.03 PROGRESS
(2026-11-15: "B16 ... now the frozen copy for G3.05/G3.06"), the suite was
re-validated on B16, and the TB's CRC check was extended to READ_RX
rejection frames (B16 supplies a valid CRC there). All 10 scenarios pass
on B16 with every frame CRC-checked.

## 3. Testbench / checker architecture

- `tb/gen_tb_e2e.py` — scenario-driven TB generator. Extends the proven
  G3.03 nibble-host TB pattern (gen_tb_nibble_clean.py): G1.03 nibble
  master (H_VALID/H_READY request, R_VALID/R_READY response), frame builder
  with CRC16-CCITT (init 0xFFFF, poly 0x1021, MSB-first), per-frame response
  budget measurement (16/256/512 cycles, last request-nibble accept ->
  first R_VALID), controllable `ena` (S9), `rst_n` pulses (S7), physical
  STOP pulse (S10), single-nibble sends (S10), wait blocks (terminal /
  running / ticks / link-block), pin probes (OE/value/raw + uo status),
  RUNSTART markers. The TB only observes and prints; it holds host
  stimulus (frame bytes) in its own regs and never touches DUT memory.
- `tb/build_scenarios.py` — builds the 10 scenario specs (items + expect).
  Images are transported only via BEGIN/WRITE frames; TX bytes only via
  ARM_DATA.
- `tb/run_scenario.py` — per scenario: generate TB -> `iverilog -g2012`
  (DUT + frozen core + TB) -> `vvp` (110 s wall budget) -> checker.
- `tb/check_e2e.py` — independent checker: parses the TB log (FRAME/BUDGET/
  WAITEND/PIN/RUNSTART/LINKBLOCK) and decodes pin0 of the VCD as an
  independent UART receiver (start-edge lock + 174-tick bit centers,
  G2.04-verified grid: byte0 start bit 212 / data@+212 / stop@+1642,
  bytes 1-15 155/1585, period 1816). STAT results are decoded from the
  bit-packed d_result and compared field-wise (volatile fields as ranges).
  No DUT internals are read by the checker.

Clock: 20 MHz (50 ns). Timescale: explicit `timescale 1ns/1ps` in the
generated TB; VCD in ps.

### UART evidence (S2/S6/S7)

Independent receiver result (pin-level VCD, 16 bytes each run):

- 16/16 start edges, byte0 route-on start, bytes 1-15 on the 1816-tick
  period (all start-to-start gaps within tolerance).
- 16/16 bytes == `00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d d2`,
  MSB-first 8N1, every start bit 0, every stop bit 1, data sampled at bit
  centers on the 174-tick grid.
- S7 anchors the decode on the **second** RUNSTART (tick 2532); S2/S6 on
  the first (tick 1238).
- S8: pin0 never transitions Low after run start (no partial byte on the
  wire — the TX-EMPTY fault fires on row 0 before any ROUTE/drive).

### Terminal / timing evidence (run_ticks, deterministic)

| scenario | event | run_ticks | cross-check |
|---|---|---|---|
| S2/S6/S7 | DONE (16-byte C128 UART program) | 29113 | G3.03 C128 tick model: 19 ticks/scalar action + 1816-tick byte period (G2.04-verified) |
| S3/S5 | DONE (nop-end, 2 rows) | 38 | G3.03 p01: 19*2 = 38 (19/19 G3.03 suite) |
| S8 | TX-EMPTY fault (1-row TX_REQ) | 19 | row 0 fires at 18, fault latched same edge, tap reads 19 |
| S10 | link block after partial frame | wt=65536 | G1.03 contract: 65,536 consecutive no-progress edges |

## 4. Per-scenario expected-vs-actual

Full per-frame expectations (status/len/decoded STAT fields) live in
`scenarios/*.json` (expect) and are checked against `out/*/native.log`
+ `out/*/trace.vcd`; `out/*/verdict.json` holds the machine verdict.
Highlights of the checked fields:

- S1: STAT = EMPTY(1) all-zero; DISC 23-byte constants
  `0128c101000110101800d0310180841e00f05500000100` (matches DUT d_result).
- S2: post-DONE STAT = DONE(6), iv=1, armed=0, atx=16, ctx=16, arx=16,
  rx=0, acc=256, dlen=256, reason=1; READ_RX = 0x0F NO_DATA (rx=0);
  post-DONE and post-STOP pins released.
- S3: post-BAD_CRC STAT = LOAD(2), dlen=32, acc=0, sticky=1 (0x03).
- S4: START-in-LOAD = 0x04 (STAT: LOAD, acc=16, dlen=32, sticky=1/0x04);
  COMMIT-incomplete = 0x07 (STAT: FAULT(8), acc=16, dlen=0, sticky=1/0x07);
  post-RECOVER STAT = EMPTY, sticky_reason=0x07 (latches until reset);
  no RUNSTART ever (runstarts=0).
- S5: BAD_KEY = 0x0D (STAT: READY(3), iv=1, armed=1, acc=32, dlen=32,
  sticky=1/0x0D).
- S6: mid-RUN STAT = RUN(5), iv=1, acc=256, dlen=256, atx=16, arx=16,
  ctx in [0,16] (actual 0 — snapshot precedes first consumption),
  sticky=1/0x0B (latched by the rejected WRITE).
- S8: fault STAT = FAULT(8), reason=0x16, iv=1, arx=16, atx=0, ctx=0,
  acc=16, dlen=16, partial=1 (core monitor sets it on fault, DUT line 638);
  post-RECOVER STAT = EMPTY(1), arx=16 (RECOVER preserves armed_rx).
- S9: post-ena-low pin OE=00 raw=11111111 ALERT=0 (up=0 masks ALERT);
  after re-assert: DISC OK, STAT EMPTY(1).
- S10: LINKBLOCK wt=65536 exact, hrdy=0 rval=0 alert=1; post-STOP STAT =
  STOPPED(7), core reason=0x03; after 70000 clean idle ticks, DISC/STAT
  still OK (no re-block).

## 5. Response budgets

Every frame response measured (BUDGET lines): all within the per-opcode
budgets (16/256/512 cycles, last request-nibble accept -> first R_VALID).
Observed cyc=0 for all frames (response valid on the first negedge after
dispatch) — budgets hold with large margin.

## 6. No-backdoor verification (acceptance static check)

Scan (regex over DUT + frozen core + all 10 generated TBs, 16 files):
`\$readmem`, `\bforce\b`, `\brelease\b`, `\bdut\.\w+\[\d` (memory
access), `\bdut\.(shadow|resp_ram|armbuf|tx_buf|rx_buf)\b` (internal peek).

Result: **clean**. The only hits for `release` are two comments in the DUT
(lines 75, 417). The TB accesses the DUT exclusively through port
connections (verified: no `dut.<name>` references outside the
instantiation) and holds host stimulus in its own regs (`fdata`, `fcnt`) —
allowed by the constraint (image enters only via BEGIN/WRITE frames, TX
bytes only via ARM_DATA; the TB is the host, not a backdoor).

Commands and output (re-run 2026-11-16 over the final 16 files;
`rc=1` = no match):

```
$ grep -nE '\$readmem' rtl/g303_nibble_host.sv rtl/dut/*.sv out/*/tb.sv
rc=1
$ grep -nEw 'force' rtl/g303_nibble_host.sv rtl/dut/*.sv out/*/tb.sv
rc=1
$ grep -nEw 'release' rtl/g303_nibble_host.sv rtl/dut/*.sv out/*/tb.sv
rtl/g303_nibble_host.sv:75: reg [2:0] rst_cnt;   // B13: H_READY low for 4 edges after reset release (G1.06: >=4 rising edges)
rtl/g303_nibble_host.sv:417:   // ------------------------------------------------------ reset release
rc=0
$ grep -nE 'dut\.[A-Za-z_]+\[[0-9]+' rtl/g303_nibble_host.sv rtl/dut/*.sv out/*/tb.sv
rc=1
$ grep -nE 'dut\.(shadow|resp_ram|armbuf|tx_buf|rx_buf|image_ram|image_mem)' rtl/g303_nibble_host.sv rtl/dut/*.sv out/*/tb.sv
rc=1
```

## 7. Discrepancies and findings (vs. task text / prior evidence)

1. **`tools/goldens/uart-max16.json` (G3.03) is not a 16-byte UART TX
   program** (probe finding P1): its tx list is EMPTY and its 13-row
   literal program does not emit a valid 16-byte UART stream (hand-decode:
   2 invalid frames, no stop bits). S2/S6/S7 therefore use the
   G2.04-verified C128 16-byte TX-buffer program (256 B, 16 rows, entry 0,
   image sha `a86b709c...`), which G2.04 already verified byte-exact at the
   174-tick grid.
2. **C128 UART wire order is MSB-first** (G2.04 verified); the LSB-first
   note in the task text applies to the A32/G2.02 design, not C128.
3. **Request bytes are sent low-nibble-first** on the G1.03 nibble
   interface (G1.03 contract + verified G3.03 TB), not MSB-nibble-first.
4. **START in LOAD returns 0x04 BAD_STATE** (G1.03 contract), not 0x07;
   0x07 is the COMMIT-incomplete status. S4 covers both paths.
5. **Sticky latches on ANY non-OK command status** (DUT lines 524-527) and
   gates BEGIN/WRITE/COMMIT/ARM/START (all fail with 0x04 while set);
   RECOVER clears the flag, but `sticky_reason` latches until reset.
   Consequently "error then direct retry" flows are not legal; S3/S4/S5
   follow error -> STAT (state unchanged) -> RECOVER -> clean re-run.
6. **S8 fault is TX-EMPTY 0x16** (ARM(0,16) + 1-row TX_REQ image -> row 0
   fires with no armed TX bytes). ALERT=1 (fault), pins released,
   RECOVER restores operation. (Plan alternative: watchdog 0x10 via long
   WAIT — not used; 0x16 is the tighter fault path.)
7. **B15 -> B16 host** (see §2): the first S2 probe run exposed the READ_RX
   rejection CRC gap; the suite was re-validated on B16 (the designated
   frozen copy), and the TB now CRC-checks READ_RX rejection frames too.
8. **STAT run_ticks is lossy**: the bit-packed result conveys only rt bits
   0-4, 8-12, 16-20 (5+5+5). The checker therefore takes run_ticks from
   the WAITEND terminal tap (full 21-bit DUT output), not from the STAT
   field; STAT fields are still checked field-wise for the other 13 fields.
9. **Pin policy in the BEGIN envelope** (probe finding P2): the G3.03
   loader helper hardcodes the four BEGIN-envelope pin policy bytes
   (drive_allow/open_drain/initial_oe/initial_value) to zero. The DUT
   accepts an all-zero policy (BEGIN pin check and `start_policy_bad` both
   pass), so the core runs and `pin_value[0]` toggles, but `goe=0` at RUN
   start keeps OE=0 and pin0 is released to the pullup — the UART TX is
   invisible on the wire. G3.03 never caught this (it verified terminal
   taps done/tx only, not the pin waveform). The G3.05 scenarios therefore
   use the G1.03 §5 baseline UART-TX policy in the BEGIN envelope
   (allow=0x01, OD=0x00, initial_OE=0x01, initial_value=0x01, matching the
   golden env), which makes pin0 actually drive the stream (S2/S6/S7).

## 8. Reproduction

```
cd evidence/G3/g305-end-to-end-2026-11-15
python3 tb/build_scenarios.py                    # (re)build scenarios/*.json
python3 tb/run_scenario.py scenarios/s02-golden-flow.json   # one scenario
# or all:
for f in scenarios/*.json; do python3 tb/run_scenario.py "$f"; done
```
Each run writes `out/<scenario>/{scenario.json,tb.sv,sim.vvp,native.log,
trace.vcd,verdict.json}`; exit 0 = PASS. Verdicts are independent of this
report (checker re-parses log + VCD from scratch).

Toolchain: iverilog 12.0, vvp (stock PATH wrappers), Python 3.12.3.
No chipsim used (per task constraint). Total suite wall time: ~12 s.

## 9. Directory layout

```
tb/                gen_tb_e2e.py, build_scenarios.py, run_scenario.py, check_e2e.py
images/            nop-end.rows.bin, uart16-c128.rows.hex, txempty.img (+src, meta)
scenarios/         s01..s10 JSON specs (items + expect)
rtl/, rtl/dut/     frozen DUT (B16 host + C128 core), sha256 in §2
out/<scenario>/    per-run evidence (log, VCD, verdict, generated TB)
report.md, manifest.sha256, PROGRESS.md
```
## 10. chipsim corroboration (S2 golden flow, B16) — parent, 2026-11-16

The S2 scenario was additionally run under the chipsim-managed toolchain
(workbench `/home/dev/chipsim-projects/mcp-workbench`, candidate
`4a8c10a0-0262-4001-a61b-3b74dcb25fde`, job `1310fdd1-46b8-4320-a9bd-eeb5e88c1b1f`,
requestId `g305-s02-corrob-07`) as an independent-toolchain cross-check. This is a
parent-level corroboration (same pattern as G3.03); the worker suite in §1–§9 was
run natively and does not depend on it.

- RTL: identical B16 frozen set (host `08699ef5ec52b919…` + 5 core files, hashes in
  `chipsim-corroboration/result.json`).
- TB: the worker's `out/s02-golden-flow/tb.sv` (byte-identical) with a VCD windowing
  patch only (`$dumpon` at run start, `$dumpoff` before `$finish`, 21-signal scoped
  dump, `run_ticks` excluded to stay under the workbench per-signal sample cap);
  all in-TB checks retained. Copy of the exact files in `chipsim-corroboration/`.
- Job state **completed**, no diagnostics; `result.json`: `simulation.ok=true`,
  error=null; Icarus 12.0 (chipsim-managed).
- `job-log.txt`: 24/24 frames `crcok=1`, all budgets ok, RUNSTART tick=1238,
  WAITEND `wt=29115 ticks=29113 tx=16 done=1 fault=0` — identical to the native
  run — PIN post-done/post-stop released (`oe=00 raw=11111111`), `$finish` 1522250000 ps.
- Independent parent decode of `chipsim-corroboration/trace.vcd` (own decoder,
  G2.04-verified 174-tick/1816-period grid, RUNSTART anchor): UART bytes
  `00 FF A5 5A 0F F0 81 7E 3C C3 55 AA 01 FE 2D D2` = expected 16/16 MATCH.
- Workbench limit sequence (for the record): debug capture fails on TBs with
  tasks/initial blocks; waveform-only mode (`debug:false`) inspects the VCD with
  512-signal and per-signal sample caps; windowed `$dumpon/$dumpoff` with
  `run_ticks` excluded is the working configuration (see
  `chipsim-corroboration/notes.md`).

