# G3 execution context (shared, 2026-11-12)

Compact reference for G3.02-G3.07 work. Everything here is verified against
the RTL and the G3.01 test campaign (176/176 pass,
evidence/G3/g301-2026-11-10/, docs/g301-results-v1.0.md). Read this before
starting a WP; the per-WP prep docs in docs/ carry the WP-specific analysis.

## Repo and governance

- Work repo: /home/dev/protocol-emulator-asic-qwen (this repo — owner
  instruction 2026-11-12: ALL G3-G7 session work happens here). The owner's
  main repo /home/dev/protocol-emulator-asic is reference-only this session;
  do not modify it. Git = artifact authority; Notion = decision authority.
  Workers never run git; the parent verifies and commits.
- Evidence layout: evidence/G3/<wp>-<date>/ per WP. One test = one case
  directory with case.json spec, image files, tb.sv, trace.vcd, native.log,
  verdict.json. Family-level summary.json + summary.md via run_dir.py.
- SHA-256 manifest per WP (manifest.sha256), results doc per WP
  (docs/<wp>-results-v1.0.md), append-only work-log entry (docs/work-log.md).
- No testbench backdoor memory initialization anywhere in G3 (G3.05
  constraint applied preemptively): host-interface loading only.
- Toolchain: iverilog -g2012 + vvp (stock wrappers on PATH). iverilog does
  NOT support `break` in while loops (use for/condition). A $display task
  call needs a trailing semicolon even before `end`.

## DUT and harness

- DUT: g2_c128 #(.IMAGE_BYTES(256)) + g2_ac_scalar_decode +
  g2_ac_serial_payload + g2_ac_pins + g2_record_fetch (frozen copies in
  evidence/G3/g301-2026-11-10/common/dut/). C_SCALAR=1, RECORD_BYTES=16.
- Shared harness: evidence/G3/g301-2026-11-10/common/ (gen_tb.py,
  run_case.py, run_dir.py, README.md, dut/). Copy common/ into the WP
  evidence dir (or reference it read-only) and extend in place as needed.
  - run_case.py CASE.json [OUTDIR] -> verdict.json (vvp timeout 900s; long
    cases need "ticks_bound" in the case JSON).
  - run_dir.py CASEDIR -> summary.json/summary.md (excludes summary.json
    from the case glob).
  - Case JSON fields: name, rows or image_bytes (FLAT list of ints,
    little-endian 16-byte rows concatenated), entry_row, tx_count,
    tx_pattern, rx_capacity, initial_value/initial_oe/drive_allow/
    open_drain, host_script, host_events ([{at, action, probe?}]),
    tb_events, peer, rx_read, ticks_bound, assembler_reject, f3tb
    ({bound, post_script, post_run}), probe ([{at, ...}]), expect
    ({done, fault, reason, tx, rx, ticks, ticks_max, caps, caps_count,
    rxdata, peer_starts, peer_stops, probe}).
  - host_events actions: clear, begin_load, image_we, tx_we, seal, arm,
    start, stop (mapped to the DUT signal names).
  - Wait loop is wall-tick bounded (wt); t counts running ticks. A
    mid-run clear cannot hang the loop.
- Host sequence (normative): clear -> begin_load -> image_we[N] ->
  tx_we[K] (TX writes MUST be while loading=1, before SEAL) -> seal -> arm
  -> start.
- Arm constraint: arm_tx_count must equal initialized_tx_count;
  arm_rx_capacity <= 16; arm_tx_count <= 16.
- start_accept = start && !running && !host_illegal && !start_bounds &&
  !start_policy_bad && !stop && !clear_execution. start_bounds:
  entry_row*16+16 > loaded_count -> 0x14. start without seal/arm -> 0x13 (host_illegal: start && (!executable_valid || !armed)); 0x15 is the pre-RUN pin policy only (corrected 2026-11-12 per G3.02 worker + RTL; G3.01 f3-config-start-no-arm/-before-seal pin 0x13).

## Row encoding (128-bit rows, 16 bytes little-endian)

word = (kind << 124) | (next << 120) | (alt << 116) | payload
- kind [127:124]: 0=SCALAR, 1=PHASE, 2=BYTE; 3..15 illegal (0x13).
- SCALAR payload: op[115:111], stamp[110], arg[109:90], bits[89:0]=0.
- PHASE: header[115:96] (repeat_minus_one[115:112], tail_cond[106:102],
  tail_invert, gate[101:96]), phase0[95:48], phase1[47:0].
- BYTE: fields[115:102], bits[101:0]=0; alt must equal next; load_kind=3
  illegal; load_kind=0 requires push_rx=1, collect=drive_after=0; literal
  nonzero only with load_kind=2; dir requires drive_after.
- Ops 0x00..0x17 (NOP..WCFG); 0x18..0x1F unconditionally 0x13.
- Assembler: examples/g2-connected-model/candidate-c/assemble.py (hard cap
  16 rows).

## Timing model (empirically verified, 50ns clock)

- Row i fires at Now = 20 + 19*i (fetch cost 19 ticks; first row held at
  run_ticks=19). done tick = last row fire Now + 19.
- run_ticks is RELATIVE to run_start. TABS fires at absolute Now; due
  expiry at Now = D+1.
- WAIT: N=0 poll (success first true tick); N>0 first-true + N ticks
  (+1 per unit). WAIT requires a valid limit else 0x13; WAIT with active
  due -> 0x13.
- Terminal chain priority: clear_execution > stop > reject_now >
  start_accept > begin/arm > end_intent. Host STOP -> reason 0x03, done=0,
  fault=0. clear_execution resets run/done/fault/reason/armed/timers/counters
  (image store untouched; store control also cleared: executable_valid,
  loading, loaded_count).
- Fault model: final reason = MINIMUM hex code among active conditions:
  0x10 watchdog (>=2M ticks) > 0x11/0x12 WAIT/limit/gate expiry (0x11 when
  wait_busy_reason=0, 0x12 when 1) > 0x13 illegal family (host/static/
  dynamic/data/pin, due expiry, phase_missed, LOOP counter=0, WAIT without
  limit, WCFG busy mismatch, gated phase without WCFG limit) > 0x14
  boundary > 0x15 policy > 0x16 TX-empty > 0x17 RX-full > 0x18 programmed.
  0x03 = aborted (begin_load mid-run or host STOP).
- Same-tick: reject_now (fault) blocks fire (success) — fault wins.
  phase_missed (0x13) preempts gate expiry (0x11/0x12).
- LOOP: counter>1 -> alt (loop-back), counter==1 -> next (exit),
  counter=0 -> 0x13.
- PHASE: P0/P1 alternate; entering sets B=O=Now; gate decoded 0=none,
  1=pin Low, 2=pin High, 3=tail, 4=!tail; gated phase requires
  WCFG gate_wait_limit != 0 else 0x13; gate must be recognized within
  phase duration else phase_missed.
- is_timer_bypass ops (0x0F..0x13, WCFG 0x17) cannot be used with stamp=1.

## Pins and config

- 8 protocol pins, uio[0:7] reserved for protocol use (G1.03 pin map).
- initial_value/initial_oe/drive_allow/open_drain applied atomically on
  RUN entry; pre-RUN policy check: (od|oe|value) & ~allow -> 0x15.
- Route modes: 0=none, 1=drive (requested_value=driven, oe=goe),
  2=open-drain (oe = goe && !driven). Routed pin output continuously
  reflects `driven`. GPIO write to a routed pin deactivates the route.
- Released pins read High in the harness (pullup model).
- Condition codes (CMP/BRANCH): 0=false, 1=true, 2..9=observed[0..7],
  10=flag F, 11=loop0==0, 12=loop1==0, 13=TX-not-empty, 14=RX-not-full,
  15=(observed&cmask)==cvalue, 16=loop0==1, 17=loop1==1,
  18=(nbit==8)&&collect.
- SHIFT: bit_in -> bit0 in both directions (dir=1 left, dir=0 right).
  DRIVE latches dir?shift[0]:shift[7] onto the route pin.
- UART bit period = 174 ticks (50ns clock). I2C: SCL=uio0, SDA=uio1,
  open-drain only (mode 2), external pullup.

## G1.03 host protocol (normative for G3.03)

Dedicated nibble host path (NOT the G2.05 byte-strobe experiment):
ui_in[0:3]=request nibble bits, ui_in[4]=H_VALID, ui_in[5]=R_READY,
ui_in[6]=STOP, ui_in[7]=reserved 0; uo_out[0:3]=response nibble bits,
uo_out[4]=H_READY, uo_out[5]=R_VALID, uo_out[6:7]=reserved. Frame-based:
OPCODE, LEN, PAYLOAD, CRC16; 9 opcodes; 16 status codes; 16/256/512-cycle
response budgets; START key C3 3C with START_PENDING. Full contract:
docs/interfaces.md (rev 0.1, owner approved). The G2.05 adapter
(byte-strobe 0x01..0x0D over uio[4:7]) is an experiment artifact, NOT a
G1.03-compliant loader.

## G1.06 reset contract

docs/reset-recovery.md (owner approved 2026-10-16). 0x00 RESET/UNSELECTED
is a state code, not an opcode.
