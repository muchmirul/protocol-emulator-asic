# Protocol Emulator — Architecture Specification (C128)

Version: **v1.0-draft** (G2.07 output, pending G2 gate acceptance)
Date: 2026-11-10
Status: draft — subject to G2.07 review record (docs/g2-architecture-review-2026-11-10.md)
and owner acceptance of the G2 gate. Baseline for G3+ per draft ADR-001.
Change control: REQ-025 — post-baseline changes must record impact and required
revalidation in docs/change-record.md.

## 1. Scope and basis

This specification defines the selected provisional architecture (candidate C,
C128 descriptor engine) for the Jane Street protocol-emulator ASIC challenge: a
new-protocol programmable core on fixed fabricated hardware (IHP 130nm,
ihp-sg13cmos5l, 8x4 tiles), with finite area, I/O, memory and real-time budgets.
Basis: G2.01 semantics/harness, G2.04 mapping evidence (all six baseline
protocol mappings + three extended I2C behavior probes PASS), G2.05 synthesis
and full-PnR evidence, G2.06 comparison and selection (draft ADR-001).

RTL root: examples/g2-connected-model/ (work repo commit 6293e0c):
candidate-c/runtime/g2_c128.sv (top), ac-scalar-decode/g2_ac_scalar_decode.sv,
ac-shared/g2_ac_serial_payload.sv, ac-pins/g2_ac_pins.sv, g2_record_fetch.sv.
Assembling tool: examples/g2-connected-model/candidate-c/assemble.py
(program.json -> image.hex/.rows.hex/.lst/.meta.json).

## 2. Top-level structure

Single synchronous design, one clock (`clk`), one reset (`clear_execution`).
Blocks:

1. **Image store + fetch FSM** (g2_record_fetch): 256-byte (or 128-byte) FF
   array of 8-byte row descriptors; 19-tick row fetch pipeline (measured,
   20 MHz); host write port (begin_load/image_we/seal), seal/armed/executable
   bookkeeping.
2. **Scalar decode** (g2_ac_scalar_decode): 128-bit held record -> kind, row
   pointers, op, arg; per-op legality (allowed arg mask + extra_illegal);
   condition decode (cond 0..18, invert).
3. **Serial payload** (g2_ac_serial_payload): 8-bit shift register, 16-byte TX
   FIFO (tx_mem), 16-byte RX FIFO (rx_mem), serial load/drive/shift/push
   pipeline, byte-step state machine.
4. **Pin model** (g2_ac_pins): 8 general pins; per-pin push-pull or open-drain
   drive; one serial route pin (ROUTE mode 1 = continuous driven, mode 2 =
   open-drain driven); drive policy (drive_allow, open_drain, initial_value,
   initial_oe) with raw_policy faults.
5. **Control** (g2_c128 body): PC (8-bit), program counters L0/L1 (5-bit,
   1..16), timers E/D/L (21-bit) + absolute limit + due/limit events, WAIT
   (condition + stable_ticks), PHASE pair machine (even pairs, P0/P1
   alternate, retire at end of last P1), branch/loop successor selection,
   armed/running/done/fault/reason, run_ticks (21-bit, relative to start).

## 3. Row (descriptor) format — 128 bits

Common header:

| bits | field | meaning |
|---|---|---|
| 127:124 | kind | 0=SCALAR, 1=PHASE, 2=BYTE (values 3..15 illegal) |
| 123:120 | next | fall-through successor row (4-bit, 0..15) |
| 119:116 | alt | alternate successor (BRANCH true / LOOP exit) |

SCALAR rows (kind=0):

| bits | field | meaning |
|---|---|---|
| 115:111 | op | one of the 28 ops in section 4 |
| 110 | stamp | 1 = stamp the event timer (forwards); timer ops require stamp=0 |
| 109:90 | arg | op-specific operands (section 4) |

PHASE rows (kind=1):

| bits | field |
|---|---|
| 115:112 | repeat_minus_one (4-bit; total phases = 2*(repeat_minus_one+1); even pairs P0/P1 only) |
| 111 | dir (0: bit_in -> shift bit 0; 1: bit_in -> shift bit 7) |
| 110:107 | input_src (shift bit select for capture) |
| 106:102 | tail_cond (condition code checked after last phase; 0..18) |
| 101 | tail_invert |
| 100:98 | exit_pin (3-bit) |
| 97:96 | exit_cmd (2-bit pin command applied on exit) |
| 95:48 | phase0 (48-bit, section 5) |
| 47:0 | phase1 (48-bit, section 5) |

(Header = bits 115:96, fully allocated; unallocated bits in any row are 0 —
the assembler emits 0 for every unlisted field.)

Execution: P0 then P1 alternating; phase entry = previous row commit + 19 ticks
(first pair) then contiguous; a phase drives its pin_cmd at entry + drive_at,
samples at entry + sample_at, retires at entry + duration; the row retires at
the end of the last P1; next row enters at retire + 19. tail_cond gates the
exit transition (alt on true, next on false).

BYTE rows (kind=10b):

| bits | field |
|---|---|
| 115 | push_rx |
| 114:113 | load_kind: 0=none, 1=TX byte, 2=literal, 3=reserved |
| 112 | collect (shift into RX path) |
| 111 | drive_after |
| 110 | dir |
| 109:102 | literal (used when load_kind=2) |

TX BYTE (load_kind=1, drive_after=1) fires 5 times (T0 TX_REQ, T0+1 step,
T0+2 TX_LOAD, T0+3 serial_drive, T0+4 retire); literal BYTE (load_kind=2,
drive_after=1) fires 3 times (T0 LIT_LOAD, T0+1 serial_drive, T0+2 retire).
LIT_LOAD/TX_LOAD are illegal when collect=1 or rx_pending_valid=1.
A BYTE row's alt must equal next.

## 4. Scalar operation set (op, arg layout)

| op | code | arg fields |
|---|---|---|
| NOP | 0x00 | - |
| GPIO | 0x01 | pin[2:0], value[3], oe[4] |
| ROUTE | 0x02 | pin[2:0], mode[4:3], active[5] |
| LIT_LOAD | 0x03 | literal[7:0], collect[8] |
| TX_REQ | 0x04 | - |
| TX_LOAD | 0x05 | collect[0] |
| DRIVE | 0x06 | dir[0] |
| SHIFT | 0x07 | src[3:0], dir[4] |
| RX_PUSH | 0x08 | - |
| DROP | 0x09 | - |
| CMP | 0x0A | cond[4:0] (0..18), invert[5] |
| CMASK | 0x0B | mask[7:0], value[15:8] (no masked-zero bits) |
| LSET | 0x0C | which[0], value[5:1] (1..16) |
| LOOP | 0x0D | which[0] (L0/L1; decrements counter; counter>1 -> branch to this row's alt (loop-back), counter==1 -> next (exit)) |
| BRANCH | 0x0E | cond[4:0], invert[5] (true -> alt) |
| TABS | 0x0F | tick[19:0] (stamp=0) |
| TEVT | 0x10 | offset[19:0] (stamp=0) |
| LIMITABS | 0x11 | tick[19:0] (stamp=0; must be > Now at fire) |
| LIMITEVT | 0x12 | offset[19:0] (stamp=0) |
| TCLEAR | 0x13 | clear_due[0], clear_limit[1] (nonzero) |
| WAIT | 0x14 | cond[4:0], invert[5], stable_ticks[19:6] |
| END | 0x15 | reason[7:0] (0x01 normal, 0x02 stop) |
| FAULT | 0x16 | reason[7:0] (0x11/0x12/0x13/0x18) |
| WCFG | 0x17 | busy_reason[0], gate_wait_limit[19:1] |

Condition codes (cond 0..18, from the scalar decode):

| code | value |
|---|---|
| 0 | false |
| 1 | true |
| 2..9 | observed[0..7] |
| 10 | flag F |
| 11 | loop0 == 0 |
| 12 | loop1 == 0 |
| 13 | tx_consumed < tx_initialized (TX not empty) |
| 14 | rx_count < rx_capacity (RX not full) |
| 15 | (observed & cmask) == cvalue |
| 16 | loop0 == 1 |
| 17 | loop1 == 1 |
| 18 | (nbit == 8) && collect (byte collected) |

`condition_value = condition ^ invert` (invert = arg[5] for CMP/BRANCH/WAIT).
SHIFT src select (arg[3:0]): 0 -> 0, 1 -> 1, 2..9 -> observed[0..7],
10 -> flag F; other codes are illegal (decode to x).

## 5. Phase word (48 bits)

| bits | field | meaning |
|---|---|---|
| 47:32 | duration | 1..65535 ticks |
| 31:24 | drive_at | offset from entry; 255=disabled |
| 23:16 | sample_at | offset from entry; 255=disabled |
| 15:13 | pin | 3-bit pin select |
| 12:11 | pin_cmd | 0=none, 1=drive Low, 2=drive High, 3=release |
| 10:8 | gate | 0=open (requires origin=0), else gate selector |
| 7 | origin | update phase origin at fire |
| 6:5 | sample_mode | 0=capture+shift, 1=shift 0, 2=shift 1, 3=capture only |
| 4 | stamp_gate | - |
| 3:2 | route_cmd | route pin command |
| 1:0 | reserved | - |

## 6. Execution cost model (measured at 20 MHz)

- Non-spin row-to-row: 19 ticks (fetch pipeline).
- WAIT (cond first true at t, N=stable_ticks): success at t+N (commit),
  next row at t+N+19; N=0 succeeds on the first tick the condition is true
  (poll). A valid limit (LIMITABS/LIMITEVT) is REQUIRED for any WAIT —
  without one the row is dynamic_illegal (0x13); with one, expiry faults
  0x11/0x12. WAIT with an active due is dynamic_illegal (0x13).
- PHASE row (2*(repeat_minus_one+1) phases, per-phase duration d): phase-activity ticks as programmed (baseline I2C programs use 8 pairs); row entry = previous commit + 19; row retires at the end of the last P1.
- Host protocol (one-time, outside run_ticks): begin_load -> N x image_we ->
  K x tx_we -> seal -> arm -> start; measured 21+N negedges with the
  16-byte TX arm (K included): 128B image = 149 ticks, 256B = 277 ticks.
- run_ticks: 21-bit counter relative to start acceptance.

## 7. Fault and completion model

Completion (done=1, fault=0), reason = END op argument:

| reason | meaning |
|---|---|
| 0x01 | normal END |
| 0x02 | stop-requested END |

Faults (fault=1, done=0). The final reason is the **minimum hex code among
all active fault conditions** (ascending-priority assignment in the RTL);
the run watchdog (0x10) is the minimum and overrides all others:

| reason | class | triggered by |
|---|---|---|
| 0x10 | run watchdog | run_ticks >= 2,000,000 |
| 0x11 | WAIT limit | WAIT or phase-gate expired (Now >= L, or Now >= phase_entry + gate_wait_limit), no busy reason |
| 0x12 | WAIT limit | same, with busy reason (WCFG wait_busy_reason=1) |
| 0x13 | illegal family | host_illegal (multi-command cycle, command while running, rx_re while running, start/arm after fault or 0x03 state), static_illegal (op arg outside allowed mask / extra_illegal; SCALAR bits [89:0] non-zero; BYTE bits [101:0] non-zero; BYTE alt!=next or load_kind=3 or literal with load_kind!=2 or dir without drive_after; PHASE word phase_bad; kind 3..15), dynamic_illegal (LOOP counter=0; TABS tick <= Now or >= 2,000,000; WAIT without valid limit or with active due; WCFG busy-reason mismatch with active limit; gated phase without gate_wait_limit), data_illegal (TX/RX op in invalid state), pin_illegal, due expiry (due_valid && Now > D), phase_missed |
| 0x14 | boundary | start_bounds, static_bounds (target row beyond committed image), fetch reject while running |
| 0x15 | policy | pin_policy (drive beyond allow / High drive on open-drain), start_policy_bad (start without sealed image or arm) |
| 0x16 | data fault | TX operation with empty TX FIFO |
| 0x17 | data fault | RX operation with full RX FIFO |
| 0x18 | programmed | FAULT op (assembler also permits 0x11/0x12/0x13 as FAULT args) |

Abort (neither done nor fault): reason 0x03 is set when begin_load is
accepted during execution or after a clean completion (state reset marker);
start/arm is then rejected as host_illegal (0x13) until the new load
sequence completes.

- Faults freeze execution; outputs release per the G1 recovery semantics;
  recovery requires clear_execution + full reload (G1 approval decision 5);
  rx_mem contents remain readable (host software marks them partial).
- done=1, fault=0, reason in {0x01,0x02} marks a completed run.

## 8. Budgets and assumptions (explicit)

- Area: pre-route 286,154 um^2 (23.4% of the 8x4 die); post-route 418,112 um^2
  (34.6% core utilization) with timing repair — inside the provisional 40%
  objective (G2.05).
- Clock: 20 MHz (50 ns) provisional; screening constraint 49.995 ns; corners
  typ/slow/fast, uncertainty 0.5 ns (G2.05 post-route clean on all corners).
- Memory: 256B FF image store + 16B TX + 16B RX FF buffers; no SRAM, no macros,
  single clock.
- I/O: 4 protocol pins (uio[0..3]) + host byte buses (ui/uo, 8-bit, strobed) +
  status (rvalid, fault); open-drain pins require external pull-ups (assumed
  4.7 k in all evidence); push-pull pins per G1.02 electrical assumptions.
- Pad-level and silicon speed claims: not made (REQ-020); all protocol speeds
  are simulated at the internal 20 MHz clock.

## 9. Interfaces

- Host/loader interface: docs/operation-config-contract-v1.0-draft.md (the
  versioned operation/configuration contract).
- Pin contract: G1.02 baseline (SPI: SCLK=uio0, MOSI=uio1, MISO=uio2, CSn=uio3;
  I2C: SCL=uio0, SDA=uio1 open-drain; UART: TX=uio0, RX=uio1) — per-mapping
  pin assignments are program/config content, not hardware.
