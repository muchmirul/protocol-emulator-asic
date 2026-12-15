# G6.07 CASE-3 bounded gate-level GLS diagnostic — RUN CARD

Date: 2026-12-14 (authorized diagnostic executed 2026-12-15 environment date per system clock).
Executor: delegated diagnostic agent (child session sub-61e0df58).
Disposition: **D-20261214-case3-disposition-b** — evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md
(this file sha256 8fb3187b34793a42733a66377fde84cf582c3be88f8dab14789d80dedcfaaf9c, 8765 B).
Scope: exactly ONE new local, functional zero-delay GLS attempt on the frozen D07-v2
mapped netlist. CASE-3 FIRST; predeclared remaining cases only if CASE-3 PASSes.
No commit, no push, no DUT/netlist/RTL edits, no physical rerun, no new tool installs.
Writes ONLY to: runs/gls-d07v2-case3-20261214/ and evidence/tracking/g607-case3-gls-runcard-2026-12-14/.
runs/gls-d07v2-20261214/attempt1/ (attempt1, incl. its T1 FAIL) is READ-ONLY and preserved.

This card was written BEFORE any launch. If any hash below mismatches its pin: STOP,
record, report; do NOT launch.

## 1. Exact netlist (pin verification)

- Path: /home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-20261213/c128/runs/phys-d07v2-01/final/nl/tt_um_g3_c128_256.nl.v
- Required pin (run-artifacts pin): 164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b
- Measured sha256:              164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b  -> MATCH
- Size: 7,741,254 B (matches run-artifacts.json entry final/nl/tt_um_g3_c128_256.nl.v).
- run-artifacts.json: evidence/G6/g6-d07v2-run-20261213/run-artifacts.json
  sha256 a9f673d385fa80fc50861c92fe2a75d076b43b80f1a9923998930531ced418ad (contains the pin above; run_completed=true, error_log_bytes=0).
- Usage: read-only reference (compiled directly from the physical-tree path; NOT copied,
  NOT modified). SDF: NOT annotated (iverilog v12 has no SDF support — disclosed in
  attempt1 report sec.2; this run is functional zero-delay GLS, same evidence class).

## 2. Installed image (candidates/d07-v2/src, 7 files) vs post_pins_d07v2

Receipt: evidence/G6/g6-d07v2-run-20261213/install-receipt-20261213.json
sha256 e1a40e9167b7db2dbf5e7cb93fd2d58017f3e191899029914cc5338303f1afcf (2057 B).

| file | post_pins_d07v2 | measured | match |
|---|---|---|---|
| tt_um_g3_c128_256.v | d205a9e07bcdcb10cbcb5b8ca8a1858bf57e0c98105be934d1c06a2e6b26a751 | d205a9e07bcdcb10cbcb5b8ca8a1858bf57e0c98105be934d1c06a2e6b26a751 | YES |
| g303_nibble_host.sv | 89adb9de0a4b06205a419a6d18447e4efdb6a177172aeb5e2734e851bc2335cf | 89adb9de0a4b06205a419a6d18447e4efdb6a177172aeb5e2734e851bc2335cf | YES |
| g2_c128.sv | c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79 | c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79 | YES |
| g2_record_fetch.sv | b06f115ea22895b3866c1ac9104e7158f7fcb5a288d924b05df04a94c5512cc7 | b06f115ea22895b3866c1ac9104e7158f7fcb5a288d924b05df04a94c5512cc7 | YES |
| g2_ac_scalar_decode.sv | a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4 | a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4 | YES |
| g2_ac_serial_payload.sv | 647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84 | 647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84 | YES |
| g2_ac_pins.sv | 00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4 | 00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4 | YES |

All 7/7 MATCH. The candidate sources are used for OFFLINE reference only (frame decode,
pin-map verification); the DUT under test is the mapped netlist only (no RTL in the sim).

## 3. Cell model variant + tool identities

Cell models (copied byte-identically from attempt1/harness/, read-only; hashes measured here):

| file | sha256 | role |
|---|---|---|
| sg13cmos5l_stdcell_func.v | c19d0c01993f96cfcf0237880a56ef13e05337db84b39cc45c6c9196217a882f | functional variant used in compile (delayed_* wires direct-connected; attempt1 report sec.3, disclosed) |
| sg13cmos5l_stdcell_func.diff | cff7b818d8517ee2e63488e0183471254c399ffd3f9ca2fabd1c5d4fb128bf11 | diff stock->func variant (581 lines: 16 decl removals + renames) |
| sg13cmos5l_stdcell.v | b0adbc84c8f78feb01c3d8d9d55e9818ee6502347d336f3a1f846e6a5d64e0a2 | stock PDK variant (reference only; matches attempt1 input-manifest pin b0adbc84...) |
| sg13cmos5l_udp.v | 5491a3edf7468792b5222e7abe057e0583a407c01b2086d4fd44a55b6cf88055 | UDP primitives (matches attempt1 input-manifest pin 5491a3ed...) |

Only sequential cell used by the netlist: sg13cmos5l_dfrbpq_1 (5,613 instances, attempt1 report).

FF unit-test record: attempt1 verdicts.json cell_model_unit_test = PASS ("sg13cmos5l_dfrbpq_1
reset/data/async-reset OK under functional variant"; note: attempt1 report cites out/cell-run.log
which is NOT present in attempt1/out — discrepancy recorded, attempt1 left untouched).
This run RE-EXECUTES the unit test (tb_cell.sv, byte-identical copy from attempt1/harness/)
and saves its own log: runs/gls-d07v2-case3-20261214/out/cell-run.log. Result recorded in verdicts.

Tools (actual captured output):
- `iverilog -V` -> "Icarus Verilog version 12.0 (stable) ()" (preprocessor + elaborator same version)
- `vvp -V` -> "Icarus Verilog runtime version 12.0 (stable) ()"
- wrapper /home/dev/.local/bin/iverilog sha256 922003963cefc46b... (shell exec wrapper);
  real binary /home/dev/.local/share/chipsim-hdl-tools/usr/bin/iverilog sha256 a6071e4b4a68feaf...;
  vvp wrapper 7c66189ee6eca9c5...; real vvp a10bd7d4a0850308...
- Known non-fatal compile warnings (same as attempt1): "sorry: ifnone with an edge-sensitive
  path is not supported" (specify blocks) and "Timing checks are not supported and delayed
  signal ... will not be driven" (stock specify paths in func variant; ignored by iverilog).

## 4. Harness: new gate-level tb vs attempt1 tb_gls.sv

New tb: runs/gls-d07v2-case3-20261214/harness/tb_case3_gls.sv (this run; hash recorded in verdicts).
attempt1 tb: runs/gls-d07v2-20261214/attempt1/harness/tb_gls.sv sha256 e7fa0d04893304044ef0d1390fa7734efdd1ea2c0dec34b14e6a1b87665854fd
(= /home/dev/chipsim-projects/js-challenge-d07v2/test/tb.sv sha256 a8ffa3ccb8508c376aba0318eeeef8a99b4659dd997e263f2ae2bb94ac6e935a + the one
disclosed xmon_gls instantiation edit, tb_gls.diff; input-manifest pin a8ffa3cc... refers to the
tb.sv source).

Differences (tb_case3_gls.sv is NOT a modification of tb_gls.sv; it is a new port of the
CASE-3 watchdog scenario):
- Stimulus source: CASE-3 directed near-deadline scenario ported from
  evidence/G5/d07-candidate-v1/watchdog-priority/watchdog_tb.sv sha256 e677c2114b7da5e2a952780707965fbcee21fac7d38128bbf6ba3d9b5d610380
  (the bench of the RTL-level D07-v2 CASE-3 PASS; reference log
  evidence/G5/g504-sensitivity-2026-11-21/watchdog-d07v2-case3-2026-12-05/attempt-1/case3.log
  sha256 5dd3bbd77dee3207705da61ee3dc857f91a0aecf1bea9d08068b9f82951f732f).
- Pad framing: watchdog-bench convention (section 7), NOT the acceptance tb registered
  pull-up pad model. Disclosed; CASE-3 expectations were recorded against the watchdog bench.
- Adds: preregistered time-zero deposit block (section 5), one-time run_ticks directed
  fast-forward (section 6), hierarchical probes into the mapped netlist (section 8),
  pin-level X-escape monitor xmon_gls.sv (byte-identical copy from attempt1/harness/,
  sha256 af1fa1d4f6041b4774de72f5211c994b427eaefd007a584e1c90b5ee9393bec6) — any X/Z sampled on uo_out/uio_out/uio_oe/pad after reset release
  (+2-cycle settle) prints XMON-FAIL; abort >20 events.
- X policy: every check uses !== against KNOWN expected values (X never matches); any X on a
  checked/sampled net = FAIL for the case. No suppression, no skip.
- The acceptance tb (tb_gls.sv) is NOT used for CASE-3; T2-T6 (if reached) will be ported
  from it with its own conventions, in a separate binary, after the CASE-3 verdict is recorded.

### 4.1 Preregistered initial-assignment block (power-up modeling), VERBATIM

Determination: power-up modeling IS necessary. attempt1 established (cone analysis + T1 FAIL
evidence) that 129 core datapath FF bits are X at t=0 even during reset (record_data 104,
core.arg 20, core.alt_row 4, data_unit.running 1); RTL masks them via if(X)-fallthrough, the
gate-level mux cones propagate them to uo_out[7:6]/uio_oe (attempt1 T1 FAIL, X root cause).
Without a 0-fill the CASE-3 pins/cones are X-dominated from the start.

Enumeration source: runs/gls-d07v2-20261214/attempt1/cone_ff_leaves.json
sha256 85f4ff321a4db6cb42e7a9ec643a94b3c92ced75f74022c254cbf03799a57f77. VERIFIED against the file: 555 cone FF leaves total; the genuinely
un-reset datapath subset = record_data 104 bits [0..89, 110..115, 120..127], core.arg[19:0] 20
bits, core.alt_row[3:0] 4 bits, core.data_unit.running 1 bit = 129 bits, matching the expected
enumeration (~129: 104+20+4+1). Naming note (verified against the netlist): the netlist contains NO wires named
\dut.core.fetch_unit.record_data[90..109] or [116..119]; the FFs of exactly those record bits
are named \dut.core.arg[19:0] (= record_data[109:90]) and \dut.core.alt_row[3:0] (=
record_data[119:116]), each driven by a sg13cmos5l_dfrbpq_1 instance (e.g. arg[0]=_63500_,
alt_row[0]=_63526_, RESET_B tied high per the cone snapshot). So the 129 deposited bits cover
ALL 128 record_data bits (104 record_data-named + 20 arg-named + 4 alt_row-named) plus the
data_unit.running FF. The file is followed as authoritative.

Values: 0 on every enumerated bit. Rationale: silicon powers up random 0/1; 0-fill is the
documented convention; this tests initial state only; ONE assignment at time zero per bit;
NO persistent forces; NO control/output/sampled-net constraints; control state comes from the
real rst_n interface (reset sequence per section 7). Mechanism: iverilog $deposit (non-binding
initial deposit; the FF's own driver takes over at each clock edge; verified to survive the
first edge by the bring-up probe, section 9).

```systemverilog
$deposit(dut.\dut.core.alt_row[0], 1'b0);
$deposit(dut.\dut.core.alt_row[1], 1'b0);
$deposit(dut.\dut.core.alt_row[2], 1'b0);
$deposit(dut.\dut.core.alt_row[3], 1'b0);
$deposit(dut.\dut.core.arg[0], 1'b0);
$deposit(dut.\dut.core.arg[1], 1'b0);
$deposit(dut.\dut.core.arg[2], 1'b0);
$deposit(dut.\dut.core.arg[3], 1'b0);
$deposit(dut.\dut.core.arg[4], 1'b0);
$deposit(dut.\dut.core.arg[5], 1'b0);
$deposit(dut.\dut.core.arg[6], 1'b0);
$deposit(dut.\dut.core.arg[7], 1'b0);
$deposit(dut.\dut.core.arg[8], 1'b0);
$deposit(dut.\dut.core.arg[9], 1'b0);
$deposit(dut.\dut.core.arg[10], 1'b0);
$deposit(dut.\dut.core.arg[11], 1'b0);
$deposit(dut.\dut.core.arg[12], 1'b0);
$deposit(dut.\dut.core.arg[13], 1'b0);
$deposit(dut.\dut.core.arg[14], 1'b0);
$deposit(dut.\dut.core.arg[15], 1'b0);
$deposit(dut.\dut.core.arg[16], 1'b0);
$deposit(dut.\dut.core.arg[17], 1'b0);
$deposit(dut.\dut.core.arg[18], 1'b0);
$deposit(dut.\dut.core.arg[19], 1'b0);
$deposit(dut.\dut.core.data_unit.running, 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[0], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[1], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[2], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[3], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[4], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[5], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[6], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[7], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[8], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[9], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[10], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[11], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[12], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[13], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[14], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[15], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[16], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[17], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[18], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[19], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[20], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[21], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[22], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[23], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[24], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[25], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[26], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[27], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[28], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[29], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[30], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[31], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[32], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[33], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[34], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[35], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[36], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[37], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[38], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[39], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[40], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[41], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[42], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[43], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[44], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[45], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[46], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[47], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[48], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[49], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[50], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[51], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[52], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[53], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[54], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[55], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[56], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[57], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[58], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[59], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[60], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[61], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[62], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[63], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[64], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[65], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[66], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[67], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[68], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[69], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[70], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[71], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[72], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[73], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[74], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[75], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[76], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[77], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[78], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[79], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[80], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[81], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[82], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[83], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[84], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[85], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[86], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[87], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[88], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[89], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[110], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[111], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[112], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[113], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[114], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[115], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[120], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[121], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[122], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[123], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[124], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[125], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[126], 1'b0);
$deposit(dut.\dut.core.fetch_unit.record_data[127], 1'b0);
```

Note: this block ONLY initializes state. It constrains nothing else; every later value comes
from the design. If an unexpected X appears later (e.g., from the 24 excluded record_data
bits), it is recorded as FAIL — this block must NOT be used to suppress it.

## 5. Stimulus — CASE-3 directed near-deadline scenario (EXPLICITLY DIRECTED)

STATEMENT: the stimulus is DIRECTED. It is NOT 2,000,000 naturally elapsed cycles. The design's
watchdog deadline (Now >= 2,000,000 -> reason 0x10) is reached by a ONE-TIME directed
fast-forward deposit of the internal run_ticks counter to 21'd1999999 at the overflow-observation
negedge, mirroring the RTL bench's own direct write `C.run_ticks=21'd1999999` (watchdog_tb.sv
header: "Only direct testbench write to DUT state: run_ticks deposit at negedge"). Justification
for directed rather than natural: the deadline requires 2M running cycles = 100 ms sim time;
at the measured vvp throughput (~7.8 us sim/s, attempt1 report sec.5) that is ~3.6 h wall —
beyond the 45 min/case and 3 h total budget. The fast-forward skips idle cycles only; it does
NOT constrain STOP, fault/reason arbitration, OE, STATUS, RX, or any sampled output: at the
deadline edge the mapped design itself resolves the STOP-vs-pending-reject collision, and all
expectations are checked with known values.

Application, precisely (watchdog_tb.sv CASE=3 ported):
1. Time zero: the section-4.1 deposit block (129 bits, one assignment each).
2. Reset through the REAL interface: clk 50 ns period (20 MHz); ena=1; rst_n=0 held 8 negedges;
   rst_n=1; 5 negedges. (Same sequence as the watchdog bench and the acceptance tb.)
3. Program load: host nibble protocol on ui_in (hnib=ui_in[3:0], hvalid=ui_in[4],
   rready=ui_in[5], STOP=ui_in[6]); H_READY handshake on uo_out[4]; response bytes on
   uo_out[5]/uo_out[3:0]. Frames 0..19 replayed VERBATIM from watchdog_tb.sv via its saved()
   task (each replay verifies the frame's own CCITT CRC before sending and checks the response
   op/LEN/status + frame CRC). Then OP_ARM 0x20 LEN 18 (tx_count=16, rx_capacity=1, 16 TX bytes
   = expected_byte(i) from frame[20]) and START: frame 21 (0x21, LEN 2, C3 3C) via saved().
4. Natural execution: the mapped program runs; the tb waits (bounded, negedge-sampled) for the
   genuine RX-overflow condition — see section 8 for the exact witness proxy and its fidelity
   basis. At that negedge: log witness values; ONE-TIME directed fast-forward:
   $deposit run_ticks = 21'd1999999 (Now becomes 2,000,000 combinationally):

```systemverilog
$deposit(dut.\dut.core.run_ticks[0], 1'b1);
$deposit(dut.\dut.core.run_ticks[1], 1'b1);
$deposit(dut.\dut.core.run_ticks[2], 1'b1);
$deposit(dut.\dut.core.run_ticks[3], 1'b1);
$deposit(dut.\dut.core.run_ticks[4], 1'b1);
$deposit(dut.\dut.core.run_ticks[5], 1'b1);
$deposit(dut.\dut.core.run_ticks[6], 1'b1);
$deposit(dut.\dut.core.run_ticks[7], 1'b0);
$deposit(dut.\dut.core.run_ticks[8], 1'b0);
$deposit(dut.\dut.core.run_ticks[9], 1'b0);
$deposit(dut.\dut.core.run_ticks[10], 1'b1);
$deposit(dut.\dut.core.run_ticks[11], 1'b0);
$deposit(dut.\dut.core.run_ticks[12], 1'b0);
$deposit(dut.\dut.core.run_ticks[13], 1'b0);
$deposit(dut.\dut.core.run_ticks[14], 1'b0);
$deposit(dut.\dut.core.run_ticks[15], 1'b1);
$deposit(dut.\dut.core.run_ticks[16], 1'b0);
$deposit(dut.\dut.core.run_ticks[17], 1'b1);
$deposit(dut.\dut.core.run_ticks[18], 1'b1);
$deposit(dut.\dut.core.run_ticks[19], 1'b1);
$deposit(dut.\dut.core.run_ticks[20], 1'b1);
```

5. 2 ns later (same cycle): STOP=1 driven on ui_in[6] (pin drive; the core sees stop
   combinationally — D07-v2 mechanism per the 2026-12-05 advisor qualification). 2 ns later:
   pre-edge witness log + checks. Then the NEXT posedge is the DEADLINE EDGE (collision edge:
   STOP + Now=2,000,000 + genuine overflow pending). STOP is released at the following negedge.
6. Post-edge checks (+1 ns after the deadline edge), then STATUS frame (0x01) and READ_RX
   (0x22, LEN 2) via the host protocol, then the held-terminal checks. $finish.

No other internal writes exist in this run besides (a) the time-zero 129-bit power-up deposit
and (b) the single run_ticks fast-forward above. One seed, one assignment, no retry, no seed
search.

## 6. Pre-edge collision + expected post-edge/settled observations

Reference: RTL-level D07-v2 CASE-3 PASS log (case3.log, sha256 5dd3bbd77dee...):
"before edge case=3 actual prior ticks=623 Now=2000000 STOP=1 overflow=1 reject_reason=10" /
"after edge ticks=2000000 running=0 fault=0 reason=03 OE=00 rx= 1 consumed= 2" /
"STATUS state=7 reason=03 ticks=2000000 partial=1 valid=0 rx= 1" / "PASS case 3".
(The task text says "prior overflow at tick 624"; the reference log records prior ticks=623.
The ACTUAL gate-level value is recorded as executed; a mismatch vs 623 is logged, and per the
bench semantics is not itself a PASS criterion — the PASS criteria are the checks below.)

| # | when | observation | expected (known value) | source |
|---|---|---|---|---|
| W1 | pre-edge (check negedge) | STOP pin ui_in[6] | 1 | tb drive (real pin) |
| W2 | pre-edge | run_ticks (Now=run_ticks+1) | 1999999 (Now=2,000,000) | directed fast-forward (disclosed) |
| W3 | pre-edge | rx_count / rx_capacity | 1 / 1 (genuine overflow state) | named FFs, natural execution |
| W4 | pre-edge | rx_mem[0] | expected_byte(0) (frame[20] decode) | named memory FFs, natural |
| W5 | pre-edge | consumed (\dut.consumed_tx passthrough = data_unit.consumed) | 2 | named net |
| W6 | pre-edge | overflow-live proxy (rx full && held record kind0/op0x08 && running && record_valid) | 1 | reconstruction, section 8 |
| W7 | pre-edge | natural prior ticks at proxy fire | reference 623 (logged; task text 624) | observation, not a PASS criterion |
| W8 | pre-edge | running / host state | 1 / ST_RUN=5 | named nets |
| C1 | post-edge (+1 ns) | core running | 0 | \dut.core.data_unit.running (id. check section 8) |
| C2 | post-edge | core fault | 0 | \dut.core.fault |
| C3 | post-edge | core reason | 0x03 (STOPPED; STOP wins collision) | \dut.core.reason[7:0] |
| C4 | post-edge | core done | 0 | \dut.core.done |
| C5 | post-edge | run_ticks | 2000000 (design counted the final sampled RUN edge) | \dut.core.run_ticks |
| C6 | post-edge | uio_oe | 0x00 | pin |
| C7 | post-edge | rx_count / consumed | 1 / 2 | named nets |
| S1 | settled STATUS (0x01 frame decode) | state / reason | 7 / 0x03 | host frame + \dut.state |
| S2 | settled STATUS | ticks / partial / valid / rx | 2000000 / 1 / 0 / 1 | host frame decode |
| R1 | READ_RX (0x22) | response LEN/status, result[0] | 1 / 0x00, expected_byte(0) (RX prefix intact) | host frame |
| R2 | READ_RX | rx_count / consumed after | 1 / 2 | named nets |
| H1 | held terminal (after settle) | running / reason / oe / run_ticks | 0 / 0x03 / 0x00 / 2000000 | named nets + pin |

Any X on any checked/sampled net at any check point = FAIL for CASE-3 (xmon + !== checks).

## 7. D07-v2 pin framing

- ui_in = {1'b0, STOP=ui_in[6], rready=ui_in[5], hvalid=ui_in[4], hnib=ui_in[3:0]} (G1.03 host
  map; identical in watchdog_tb.sv and the acceptance tb /home/dev/chipsim-projects/js-challenge-d07v2/test/tb.sv).
- uo_out: [3:0]=nib, [4]=H_READY, [5]=R_VALID, [6]=RUNNING, [7]=ALERT.
- uio_out/uio_oe: P0..P7 bidirectional protocol pins; uio_in = observed pads.
- CASE-3 pad framing (watchdog bench convention, DISCLOSED): uio_in = {5'b0, (uio_out[1] &
  uio_oe[1]), 2'b0} — combinational P1 loopback, other pins read 0. This differs from the
  acceptance tb's registered pull-up pad model (uio_in <= pad, pad = oe ? out : 1). The CASE-3
  expectations (overflow at ~tick 623, rx=1, consumed=2) were recorded on the watchdog bench,
  so that framing is used here; T2-T6 (if reached) use the acceptance tb conventions.
- Clock 50 ns (20 MHz), stimulus driven on negedge, status sampled on negedge (both benches).

## 8. Mapped-design observation points + unmappable items (disclosure)

The netlist is a single flattened module with escaped hierarchical net names for registers,
memories and ports (e.g. `\dut.core.run_ticks[5]`, `\dut.core.data_unit.rx_mem[0][3]`,
`\dut.state[3]`). Probes use iverilog hierarchical references (read-only).

Mappable (named) observation nets used:
- \dut.core.run_ticks[20:0], \dut.core.fault, \dut.core.done, \dut.core.reason[7:0]
- \dut.core.data_unit.running (ONLY running-related net in the netlist; identification as the
  core running register is confirmed functionally during the run: it must track uo_out[6]
  (RUNNING pin, = up ? running : 0 with up=1) and \dut.state (ST_RUN=5) through START/STOP.
  If it fails to track, the run's running observations are INCONCLUSIVE, recorded as such.)
- \dut.core.data_unit.rx_count[4:0], rx_capacity[4:0], rx_mem[0][7:0]
- \dut.core.fetch_unit.record_valid, record_data[127:0] (held record fields kind/op)
- \dut.core.due_valid, \dut.core.D[20:0]
- \dut.consumed_tx[4:0] (combinational passthrough of data_unit.consumed via host ports)
- \dut.state[3:0] (host state machine), \dut.sticky, pins uo_out/uio_out/uio_oe.

UNMAPPABLE (combinational signals absorbed into unnamed gates in the flattened netlist;
NO named nets exist): data_unit raw_rx_full, core rx_push action output, reject_reason /
independent_reason (combinational), data_unit raw_reason, data_unit.reason chain. The RTL
bench's pre-edge displays `overflow=1 reject_reason=10` and its overflow-time checks
`C.rx_push===1, C.reject_reason===8'h17` therefore CANNOT be witnessed by direct net probe.

Overflow-witness proxy (disclosed reconstruction, used ONLY to time the deposit+stop and to
log W6): overflow_live = running && record_valid && (rx_count >= rx_capacity) &&
(held record kind==0 && op==5'h08). Fidelity basis (offline decode of the CASE-3 program
image from frames 3..18 of watchdog_tb.sv): the program contains NO timer ops (0x0f/0x10/
0x11/0x12 -> due_valid stays 0, so eligible = running && held_valid) and NO kind-2 records
(the only rx_push source is the kind-0 op-0x08 record, row 7, revisited by the loop); hence
for THIS program raw_rx_full == overflow_live cycle-exactly. Cross-check: the proxy fire
tick must equal the RTL reference prior ticks=623; a mismatch is logged as a fidelity
failure of the proxy (and the case verdict reflects it — see stop rule).

Per the disposition: an unmappable REQUIRED observation or unreached condition => INCONCLUSIVE,
not PASS. The required collision witnesses (STOP pin, Now=2,000,000 via run_ticks, genuine
overflow state rx full + push record held + running) ARE observable via named state; the
design's internal combinational reason flags are NOT directly observable. The verdict records
exactly which witness elements are direct-named-net, which are proxy/reconstruction, and which
are unmappable — a human reviewer decides whether the proxy evidence satisfies criterion (b).

## 9. Bring-up steps (not scored cases) + budget + stop rule

Bring-up (harness validation only, logged separately, NOT test-case verdicts):
- B1: FF cell unit test re-run (tb_cell.sv copy) -> out/cell-run.log.
- B2: deposit-survival probe (tb_case3_probe.sv): time-zero 129-bit deposit, reset window,
  release; verifies (a) $deposit reaches the escaped netlist nets, (b) deposited bits hold
  known 0 through the first clock edge(s) and the reset window (record_data hold path D=Q,
  write-enable masked by clear), (c) uo_out[7:6]/uio_oe resolve to 0 after release (the T1-type
  X determinism precondition for this diagnostic; this is NOT a rerun of scored T1).
  If B2 fails (deposit does not survive / X persists): CASE-3 = INCONCLUSIVE (mechanism
  failure), no scored run, preserve logs, return for disposition.

Budget: per-case sim-time cap 2 ms (directed scenario expected ~0.3-0.5 ms sim; RTL reference
reached terminal at 99.4 us bench timeline, $finish 99,426,000 ps); wall-clock cap 45 min/case;
3 h total. Global sim watchdog in the tb ($fatal at 1.9 ms) enforces the sim cap.
Stop rule: STOP on first mismatch, relevant X, timeout, or abort — preserve logs; per-case
verdicts PASS/FAIL/INCONCLUSIVE/NOT RUN; NO retry, NO seed search (exactly one assignment,
one seed). If CASE-3 FAILs/INCONCLUSIVE/times out: T2-T6 = NOT RUN.

Case order: CASE-3 FIRST. Predeclared remaining cases (ONLY if CASE-3 PASSes):
T2 framed_crc_reject, T3 load_arm_run_tx, T4 stop_returns_ready, T5 limit_expiry_fault,
T6 reinit_after_reset (ported from the acceptance tb with its conventions; same rules:
known-value checks, X on checked nets = FAIL, stop-on-first-failure). T1 EXCLUDED: the
original T1 FAIL verdict (attempt1) is preserved and separate; T1 is NOT rerun here.

## 10. Hash verification table (verify BEFORE launch; any mismatch -> STOP, no launch)

| item | pin/expected | measured | match |
|---|---|---|---|
| netlist final/nl/tt_um_g3_c128_256.nl.v | 164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b | 164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b | YES |
| run-artifacts.json | (contains the pin) | a9f673d385fa80fc50861c92fe2a75d076b43b80f1a9923998930531ced418ad | recorded |
| install-receipt (7/7 files) | post_pins_d07v2 | section 2 table | YES 7/7 |
| sg13cmos5l_stdcell_func.v | attempt1 harness | c19d0c01993f96cfcf0237880a56ef13e05337db84b39cc45c6c9196217a882f | recorded |
| sg13cmos5l_stdcell_func.diff | attempt1 harness | cff7b818d8517ee2e63488e0183471254c399ffd3f9ca2fabd1c5d4fb128bf11 | recorded |
| sg13cmos5l_udp.v | input-manifest 5491a3ed... | 5491a3edf7468792b5222e7abe057e0583a407c01b2086d4fd44a55b6cf88055 | YES |
| sg13cmos5l_stdcell.v (stock ref) | input-manifest b0adbc84... | b0adbc84c8f78feb01c3d8d9d55e9818ee6502347d336f3a1f846e6a5d64e0a2 | YES |
| cone_ff_leaves.json | attempt1 | 85f4ff321a4db6cb42e7a9ec643a94b3c92ced75f74022c254cbf03799a57f77 | recorded; enumeration verified 104/20/4/1=129 |
| watchdog_tb.sv | report pin e677c211... | e677c2114b7da5e2a952780707965fbcee21fac7d38128bbf6ba3d9b5d610380 | YES |
| case3.log (RTL reference) | report pin 5dd3bbd7... | 5dd3bbd77dee3207705da61ee3dc857f91a0aecf1bea9d08068b9f82951f732f | YES |
| acceptance tb.sv (js-challenge) | input-manifest a8ffa3cc... | a8ffa3ccb8508c376aba0318eeeef8a99b4659dd997e263f2ae2bb94ac6e935a | YES |
| xmon_gls.sv | attempt1 harness | af1fa1d4f6041b4774de72f5211c994b427eaefd007a584e1c90b5ee9393bec6 | recorded |
| decision-record.md | — | 8fb3187b34793a42733a66377fde84cf582c3be88f8dab14789d80dedcfaaf9c | recorded |
| iverilog/vvp | v12.0 (stable) | version strings section 3 | YES |

Preservation (attempt1 + T1 FAIL + earlier receipts): full sha256 snapshot of
runs/gls-d07v2-20261214/attempt1/ (57 files) taken before launch and saved to
evidence/tracking/g607-case3-gls-runcard-2026-12-14/attempt1-presnapshot.json; re-verified
identical at the end. Key files: verdicts.json 8ba61cb1..., report.md 1991b623...,
input-manifest.json 73d880a6..., cone_ff_leaves.json 85f4ff32..., gls_accept-run.log and
results.xml in out/ (T1 FAIL evidence) — see snapshot file.

## 11. Authorization-chain note (copied from the decision record)

"Disposition on ask agentmsg_31b39aec-36c1-4258-ac7d-152b77262bbb, rendered by the
owner-delegated session 01a2735b-bca1-72c3-bd1a-1524454cd727 (recorded as owner-delegated
via AI session; final release review remains human): AUTHORIZED: exactly ONE new local,
functional zero-delay GLS attempt on the frozen D07-v2 mapped netlist — exercise CASE-3
FIRST; only the predeclared remaining cases run if CASE-3 succeeds. NO waiver or change of
criterion (b). NO automatic fallback to (a). G6.07 remains REQUEST CHANGES. ... Coordinator
authorization-chain note: the delegated session granted this under the owner's standing
routing instruction (owner in-channel direction 2026-12-14 'as that session' on ask
agentmsg_31b39aec). Coordinator assessment: a local functional GLS diagnostic is NOT on the
owner-only list (submission, push, physical rerun, RTL change, refreeze); no separate
owner-only grant is therefore required for launch — stated here for transparency; the owner
may override in-channel at any time before/at launch."

## 12. Conditions statement (mandatory; applies to ANY verdict of this run)

Even a clean CASE-3 result states its conditions and CANNOT erase the T1 FAIL (attempt1,
2026-12-14) or prove reset safety, timing, silicon behavior, or full GLS closure. This is a
bounded diagnostic under D-20261214-case3-disposition-b, NOT a waiver. Conditional-approval
criterion (b) ("GLS passes incl. gate-level CASE-3") remains unsatisfied until an explicit
human disposition. Functional zero-delay GLS with the disclosed cell-model variant: no SDF
annotation, no timing, no pad/electrical behavior, no silicon claim.
