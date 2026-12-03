# G5.05 PS/2 Static Feasibility Study (fallback candidate)

Date: 2026-12-03
Scope: paper-only static feasibility of PS/2 as the next G5.05 held-out protocol
candidate, after JTAG (qualified-negative) and DS18B20 (qualified-negative).
No HDL, no synthesis/STA, no native run, no hardware. No gate status change.
This study produces corrected image schedules and a model-level replay that
demonstrates the six properties required by the delegated owner review.

## 0. Verdict

PS/2 is **statically feasible in both single directions** as single-run,
single-image B17 programs within the 16-row / 256-byte budget:

- **A (device→host, byte 0xFA, host clocks):** 12 rows / 192 B.
- **B (host→device, byte 0xFF reset, device clocks):** 14 rows / 224 B.

A model-level tick replay (Python, `model/ps2-b17-replay.py`) of both corrected
schedules against the frozen B17 record semantics and the pinned PS/2 protocol
passes all six required properties (distinct clock edges, framing, odd parity,
ACK, correct data, open-drain release) plus timing bounds. **Carry forward as
the next G5.05 candidate.** HDL/native execution is a separate, later step only
if authorized; this study is static and model-level only.

The full round-trip self-test (host sends 0xFF, device responds 0xAA then 0xFA)
is a **three-run** sequence and is out of scope for a single-run single-image
execution; it is disclosed, not claimed.

## 1. Pinned protocol contract (independent source)

Primary pinned reference: Linux kernel `drivers/input/serio/ps2-gpio.c`
(GitHub blob `eae491dda5b0f99b`, `torvalds/linux` master, SHA-256 in
`sources/pinned-source-provenance.json`). Supporting: `libps2.c` (command/ACK
semantics), `include/linux/serio.h`, `i8042.c` (context). A Wikipedia PS/2
article was retained in `sources/` to record that it is connector/history only
and carries no protocol timing.

Protocol facts pinned from `ps2-gpio.c` (line cites):
- Clock 10–16.7 kHz; bit interval 60–100 µs; data sampled ~30–50 µs after the
  falling edge because the **device updates the data line at the rising edge**
  (L47–63, incl. the timing waveform).
- Frame: start bit (unclocked, Low) + 8 data bits (LSB first) + 1 parity bit
  (odd) + stop bit (unclocked, High) + ACK (L200–248 RX, L303–341 TX).
- RX (device→host): start bit must be Low (L201–206); data `byte |= data <<
  (cnt-1)` = **LSB first** (L208–219); **odd parity** check (L220–227); stop
  bit must be High (L229–234).
- TX (host→device): start bit **sent implicitly** at init (L304–308, L282–286);
  data `byte & BIT(cnt-1)` = **LSB first** (L317); **odd parity**
  `!(hweight8(byte)&1)` (L321); **stop = release the data line** (L325–328);
  **ACK = DATA Low, NACK = DATA High** (L329–334).
- `libps2.c`: reset command 0xFF (`PS2_CMD_RESET_BAT 0x02ff`, L29), BAT 0xAA
  (L31), ACK 0xFA (L33), NAK 0xFE (L34).

## 2. B17 record semantics (re-read from frozen sources, not memory)

Frozen RTL under
`/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/src/`
(`g2_c128.sv`, `g2_ac_pins.sv`, `g2_ac_serial_payload.sv`,
`g2_ac_scalar_decode.sv`). Verified semantics the schedules depend on:

- **WAIT** (op 0x14, a SCALAR op): `wait_success = cond && (!seen ? (stable==0)
  : (count>=stable-1))` (g2_c128.sv L256); state `wait_seen`/`wait_count` reset
  when the condition is false (L406) and **cleared on row retirement**
  (`pc<=successor` resets both, L426–427). A re-entered WAIT therefore does not
  require a fresh edge by itself — a WAIT(Low) followed later by another
  WAIT(Low) can both succeed within one continuous Low interval. **Distinct
  edges require an alternating WAIT(High)/WAIT(Low) structure.**
- **PHASE**: `remaining = repeat_minus_one+1` (L415); decremented **only on a
  P1→P0 transition** (`transition && phase`, L416); retires **only on a P1
  finish with remaining==1** (L280). So `repeat_minus_one=7` yields 8 (P0,P1)
  pairs = 8 clocked bits. `pin_cmd` is applied **at phase entry** (L296–298):
  1=drive Low, 2=drive High (open-drain policy fault), 3=release. A gated phase
  (gate=2) waits for the observed pin High; with `origin=1` the origin (and thus
  `drive_at`/`sample_at`) is set to the **gate-recognition (rising) tick**
  (L266, L271); `phase_finish` is `old_origin + duration` (L278).
- **Sample/shift** (L308–317, L424): `sample_mode` 0=capture+shift (shift in the
  captured bit), 1=shift 0, 2=shift 1, **3=capture only → flag F**.
- **Serial payload** (`g2_ac_serial_payload.sv`): `driven = dir ?
  shift_data[0] : shift_data[7]` (L82, L167); `shift_data = dir ?
  {bit_in,shift_data[7:1]} : {shift_data[6:0],bit_in}` (L169); LIT_LOAD sets
  `shift_data=literal` (L153); **RX_PUSH requires `nbit==8 && collect`** (L75).
  Consequently, capturing **LSB-first** data so that `shift_data` equals the
  byte (bit 0 at bit 0) requires **dir=1** (left shift); dir=0 reverses the bit
  order. (This is the bit-order subtlety the delegated review flagged.)
- **SHIFT src** (`g2_ac_scalar_decode.sv` L151–162): 0=const 0, 1=const 1,
  2–9=observed[0–7], 10=flag F.
- **LOOP** (L401, scalar_decode L58): `old=Lx; Lx=Lx-1; successor = old>1 ?
  alt : next`. So `LSET value=9` runs the body 8×.
- **Route open-drain** (`g2_ac_pins.sv`): mode 2 = `value 0, oe = base_oe &&
  !driven` (L78) — i.e. **driven 0 = drive Low, driven 1 = release (High)**;
  the open-drain policy faults only on `oe && value && open_drain` (L86), which
  mode 2 can never trigger. This is exactly the PS/2 open-drain data semantic.

## 3. Delegated owner review — points, verification, and disposition

The owner's delegated review (2026-12-03) verified the draft binaries A
`6cf3476f…` (9 rows) and B v2 `c1563bdf…` (15 rows) and the seven frozen RTL
hashes, and noted assembly/size acceptance is not protocol preflight. Each
point, checked against the frozen RTL:

1. **B: consecutive WAIT(Low) passes re-arm within one Low interval** —
   **CONFIRMED** (L256, L406, L426–427). Fixed by restructuring the B loop body
   to `WAIT(CLK Low) → DRIVE → WAIT(CLK High) → SHIFT`, so each iteration is
   re-armed by the intervening rising edge (a real edge is required per bit).
2. **B: `DRIVE`/`SHIFT` dir=0 emits MSB first** — **CONFIRMED** (L82, L167,
   L169). Fixed: B uses `DRIVE dir=1` / `SHIFT dir=1` so the TX FIFO byte is
   emitted **LSB first** (PS/2 wire order), with zero-fill `SHIFT src=0`.
3. **B: parity row cannot assume literal 1 + dir=0 releases DATA** —
   **CONFIRMED** (with dir=0, `driven=shift_data[7]`; a non-all-ones literal
   would not release). Fixed: parity BYTE uses `literal 1, dir=1` →
   `driven=shift_data[0]=1` → route mode 2 **releases** DATA = parity High.
4. **A: parity bit tested for value, not against the received byte** —
   **ACKNOWLEDGED as a B17 architectural limit.** The in-run self-check is
   `F == expected_parity(0xFA)` (BRANCH on flag F). There is no `rx_mem`
   readback path into control logic, so the **data byte content is not
   self-checked in-run**; it is captured to `rx_mem` and is host-verifiable
   after the run. The model demonstrates `rx_mem == 0xFA`. This is disclosed,
   not claimed as in-run data verification.
5. **A: needs explicit start/stop framing and clock-ownership checks** —
   **ADDRESSED.** A now has a `WAIT(DATA Low)` start-bit check before clocking,
   a `WAIT(DATA High)` stop-bit check after the parity bit, and the P1
   `gate=2` with `gate_wait_limit` so an unexpected held-Low clock (the device
   not letting the host raise CLK) times out to a fault (clock-ownership check).
6. **Preserve exact draft snapshots** — **DONE.** `programs/prog_a_dev2host*`
   (A draft, `6cf3476f…`) and `programs/draft-b-v2-15row/` (B v2,
   `c1563bdf…`) are preserved unmodified with SHA-256.

## 4. Corrected schedules

Pin map: `CLK = uio0 (pin 0)`, `DATA = uio1 (pin 1)`. Core tick = 49.9950005 ns.
Assembly accepted by the frozen assembler (`examples/g2-connected-model/
candidate-c/assemble.py`, capacity 256); assembler unit suite passes
(`programs/assembler-unittest-result.txt`).

### A v2 — device→host, byte 0xFA, host clocks (12 rows / 192 B, image `80c9057c…`)
Host config: `initial_value=0x00, initial_oe=0x00`, `drive_allow=CLK`,
`open_drain=CLK`. Bit cell: P0 = CLK Low 500 t (25 µs) at entry; P1 = release
at entry, `gate=2` (rising, clock-ownership), `origin=1`, sample 150 t
(7.5 µs after rising ⇒ 32.5 µs after falling, in [30,50]), 900 t (45 µs) High.
Bit interval = 1400 t = 70 µs = 14.3 kHz (in [10,16.7 kHz]).

| # | row | note |
|---|-----|------|
| 0 | LIMITEVT 1,000,000 | WAIT bound (50 ms) |
| 1 | WCFG gate_wait_limit 50,000 | gate (clock-ownership) timeout 2.5 ms |
| 2 | LIT_LOAD 0, collect 1 | arm RX capture (nbit=0) |
| 3 | WAIT DATA Low, stable 100 | **start-bit framing check** |
| 4 | PHASE ×8 (rep 7), dir 1, sm 0 | 8 data bits, capture+shift, **LSB first** |
| 5 | RX_PUSH | `rx_mem[0]` = data byte (nbit==8) |
| 6 | PHASE ×1 (rep 0), dir 1, sm 3 | parity bit → flag F |
| 7 | WAIT DATA High, stable 100 | **stop-bit framing check** |
| 8 | BRANCH F==1 ? ack : fault | **odd-parity self-check** (0xFA → P=1) |
| 9 | FAULT 0x18 | parity mismatch (terminal) |
| 10 | PHASE ×1: CLK Low 3000 t (150 µs) + release | **host ACK** (in [100,200 µs]) |
| 11 | END 1 | |

### B v3 — host→device, byte 0xFF reset, device clocks (14 rows / 224 B, image `7f9d9252…`)
Host config: `initial_value=0x02, initial_oe=0x02` (DATA start bit driven Low
at run start — the implicit start, per the pinned contract), `drive_allow=DATA`,
`open_drain=DATA`. `tx_mem[0]=0xFF`.

| # | row | note |
|---|-----|------|
| 0 | LIMITEVT 1,000,000 | WAIT bound |
| 1 | ROUTE DATA, mode 2, active 1 | open-drain serial drive |
| 2 | LSET L1 = 9 | 8 body iterations |
| 3 | TX_REQ | |
| 4 | TX_LOAD | `shift_data = 0xFF` |
| 5 | LOOP L1 (alt 6, next 10) | body = rows 6–9 |
| 6 | WAIT CLK Low, stable 100 | **falling edge k** |
| 7 | DRIVE dir 1 | bit k (**LSB first**) |
| 8 | WAIT CLK High, stable 100 | **rising edge k (device samples); re-arms** |
| 9 | SHIFT src 0, dir 1 | zero-fill, next bit → bit 0 |
| 10 | WAIT CLK Low, stable 100 | parity falling edge |
| 11 | BYTE literal 1, dir 1 | parity P=1 → **release = High** |
| 12 | WAIT DATA Low, stable 50 | **device ACK** (DATA Low) |
| 13 | END 1 | |

Stop bit is the released-High DATA after the parity (no separate clocked row),
matching the pinned "stop = release" contract.

## 5. Model-level replay (the "actually demonstrates" evidence)

`model/ps2-b17-replay.py` is a **tick-level Python model** (tick = 49.9950005
ns) that encodes the verified frozen-RTL semantics for the opcodes used (WAIT
re-arm, PHASE gate/origin/sample, pin_cmd-at-entry, route mode 2, serial
driven/shift, RX_PUSH, LOOP, BRANCH) and a pinned PS/2 peer:
- Peer A (device→host): drives start Low, bit i at rising edge i, parity at
  rising edge 9, holds the parity long enough for the host sample, then releases
  DATA (stop); expects the host ACK (CLK Low 100–200 µs).
- Peer B (host→device): device clock 75 µs (13.3 kHz); detects start (DATA Low),
  clocks 9 bits (samples DATA at each rising edge), expects stop (DATA High),
  then ACKs (DATA Low 150 µs); checks odd parity and the received byte.

`model/replay-output.txt` (exit 0, **ALL PASS**):
- **A:** clean END; ≥9 distinct host-clock rising edges; start/stop framing;
  odd parity F==1; **`rx_mem == 0xFA`**; host ACK 100–200 µs observed by the
  device; data clock 70 µs (14.3 kHz); **no open-drain raw_policy fault**.
- **B:** clean END; 9 distinct device-clock falling edges; start/stop framing;
  odd parity checked by the device; **device receives `0xFF`**; device ACK
  observed by the B17; device clock 75 µs (13.3 kHz); **no open-drain
  raw_policy fault**.

## 6. What the model establishes and does not

Establishes (model-level, against the pinned contract + frozen record semantics):
- distinct clock edges per bit (WAIT re-arm), start/stop framing, odd parity,
  the ACK handshake in both directions, the correct data byte in both
  directions, open-drain release (High = release, never a drive-High policy
  fault), and the clock/sample/ACK timing bounds.

Does not establish (non-claims):
- **Not HDL execution, not a native run, not a claim of silicon behavior.** It
  is a model replay of the frozen record semantics. A native/Chipsim run is a
  separate, later, authorized step.
- **A: data byte content is not self-checked in-run** (parity + framing + ACK
  are; `rx_mem` is host-verifiable after the run).
- **Parity is checked against a constant** derived from the fixed test byte
  (0xFA → P=1; 0xFF → P=1), not a general popcount.
- **The full round-trip self-test (0xFF → 0xAA → 0xFA) is three runs**, not a
  single ≤16-row image; it is out of scope here (pin continuity / host-offload
  concerns apply, as in the JTAG multi-run review).
- Peer clock frequencies (A 14.3 kHz host; B 13.3 kHz device) and the 75 µs /
  30 µs / 45 µs cell splits are model choices within the pinned 10–16.7 kHz /
  60–100 µs / 30–50 µs / 100–200 µs windows.

## 7. Disposition

PS/2 is carried forward as the **next G5.05 held-out candidate** (after JTAG and
DS18B20 qualified-negatives), with both single directions statically feasible as
single-run single-image programs (A 12 rows, B 14 rows). No gate status change,
no HDL, no hardware, no publication follows from this study. Next authorized
step (if pursued): an HDL/native execution of the corrected schedules under the
`native.lock` discipline, or owner direction otherwise.
