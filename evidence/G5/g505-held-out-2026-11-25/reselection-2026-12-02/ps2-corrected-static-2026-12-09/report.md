# G5.05 PS/2 Corrected Static Study (device-clocking rework)

Date: 2026-12-09
Scope: paper-only corrected static rework of the PS/2 feasibility schedules,
responding to the delegated owner review of 2026-12-03
(`ps2-static-feasibility-2026-12-03/advisor-qualified-review-2026-12-03.md`),
which qualified the study (not approved) with three concrete gaps. Under the
2026-11-25 blanket authorization of the G5.05 selection task. No HDL, no
synthesis/STA, no native run, no hardware, no gate status change. The original
study (2026-12-03) is preserved unmodified.

## 0. Verdict

With the three review gaps corrected, PS/2 is **statically feasible in both
single directions** as single-run, single-image B17 programs within the
16-row / 256-byte budget, now **source-conformant** against the pinned
`ps2-gpio.c` contract:

- **A' (device→host, byte 0xFA, DEVICE clocks): 16 rows / 256 B** (image
  `fbecf0dd…`).
- **B' (host→device, byte 0xFF reset, DEVICE clocks, stop + clock-qualified
  ACK verified): 14 rows / 224 B** (image `5f428e1c…`).

A tick-level model replay (`model/ps2-corrected-replay.py`, output
`model/replay-output.txt`) of both corrected schedules against the frozen B17
record semantics and the pinned PS/2 protocol **passes all 21 assertions**,
including the three gap-specific properties and the six properties of the
delegated review. As with the original study, this is static/model-level
evidence only; HDL/native execution remains a separate later step requiring
its own authorization.

## 1. Gap-by-gap corrections (with the authoritative citations)

Pinned `ps2-gpio.c` (provenance in
`../ps2-static-feasibility-2026-12-03/sources/pinned-source-provenance.json`):
- L53–54 (waveform comment L47–63): *"The data line must be sampled after
  ~30us to 50us after the falling edge, since the device updates the data
  line at the rising edge."* — the sampling-edge convention used by both
  corrected peers and the DUT schedules.
- TX (L303–341): data/parity set per clocked edge (L317–323); **stop =
  release the data line (L325–327)**; **ACK = a clocked bit the host samples,
  DATA Low = ACK (L329–334)**.
- RX (L200–248): start-Low (L201–206), LSB-first (L208–219), odd parity
  (L220–227), **stop-High (L229–234)**.

**Gap 1 — A clocking not source-conformant: FIXED.** The original A v2 had
the DUT (host) drive the clock for the device→host frame. Corrected A' inverts
clock ownership per the pinned RX contract: the **device drives CLK and DATA**
(new peer `PeerDev2HostClocked`: start Low unclocked, then 10 clocked cells —
8 data + parity + stop — placing each bit at the previous rising edge and
releasing DATA for the stop at the parity rising edge; T_LOW=800 t,
T_HIGH=450 t, period 1250 t = 62.5 µs = 16.0 kHz, in the pinned 10–16.7 kHz).
The DUT schedule now **follows** the device clock: WAIT-based start framing,
then one gated-PHASE bit cell per clock (P0 `gate=1` origin=1 waits for the
falling edge, 600 t; P1 samples DATA at +100 t = 35 µs after the falling edge,
inside the pinned [30,50] µs window and before the rising-edge update at
+800 t, capture+shift LSB-first), RX_PUSH, parity cell (`sample_mode=3` →
flag F), stop framing (falling-edge wait, DATA-High level check on the 10th
cell per L229–234, rising-edge wait), parity BRANCH, and the **host ACK as a
real transaction**: GPIO drives DATA Low, a PHASE row drives the host CLK
pulse for 3000 t = 150 µs (in the pinned [100,200] µs), the device samples
DATA Low at the falling edge, and the DUT releases DATA. The DUT never drives
CLK during the data frame (asserted: the peer flags any DUT CLK drive while it
drives; 0 violations; DUT CLK drive ticks = 3000, all inside the ACK pulse).

**Gap 2 — B stop / clock-qualified ACK not verified: FIXED.** The original B
v3 peer clocked only nine edges and the ACK was an unclocked DATA-Low wait.
Corrected B' implements the full pinned TX sequence on the device (new peer
`PeerHost2DevCorrected`): start Low (host-driven, implicit) → **10 clocked
cells** (8 data + parity + stop; the device samples the host's DATA at each
rising edge; the host releases the line so parity = 1 and stop = released-High
for byte 0xFF, matching "stop = release", L325–327) → **the ACK as the 11th
clocked edge with the device driving DATA Low** (L329–334). The DUT tail is
one PHASE row (three repeated pairs) that walks parity → stop → ACK cells,
sampling DATA into flag F on each cell; the final sample (the ACK cell) yields
F = 0, and the BRANCH ends the run only on that clock-qualified ACK (NACK →
FAULT 0x18). The replay asserts **exactly 11 device clocked falling edges**,
device-side stop-High, device-side odd-parity of 0xFF, and device-side
receipt of 0xFF.

**Gap 3 — B initial setup rejected / model mismatch: FIXED (confirmed report
error).** The original report stated `initial_value=0x02, initial_oe=0x02`,
which the frozen host rejects: `start_policy_bad = (((initial_value|
initial_oe|open_drain) & ~drive_allow) != 0) || ((initial_value & open_drain)
!= 0)` (`g2_c128.sv` L83–84, frozen core SHA-256
`1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253` —
verified on-disk 2026-12-09) faults on both clauses (open-drain-High start
drive; and the start bit must be Low anyway). The corrected configuration is
`initial_value=0x00, initial_oe=0x02, drive_allow=0x02, open_drain=0x02` —
DATA driven Low at run start (the implicit start per the pinned TX contract),
which passes both clauses; this is exactly the setup the original replay model
used (`run_b` in the original model file), so the modeled behavior was
conformant and the report table misstated the setup. The corrected replay
asserts the frozen start-policy check for both corrected configurations.

## 2. Corrected schedules (assembled by the frozen assembler)

Pin map: `CLK = uio0 (pin 0)`, `DATA = uio1 (pin 1)`. Core tick = 49.9950005
ns. Both sources accepted by the frozen assembler
(`examples/g2-connected-model/candidate-c/assemble.py`, capacity 256).
Device clock: T_LOW = 800 t (40 µs), T_HIGH = 450 t (22.5 µs), period
1250 t = 62.5 µs = 16.0 kHz.

### A' — device→host, byte 0xFA, device clocks (16 rows / 256 B, image `fbecf0ddcbad…`)

Host config: `initial_value=0x00, initial_oe=0x00, drive_allow=CLK|DATA,
open_drain=CLK|DATA` (the device drives the start; the host drives only the
ACK transaction).

| # | row | note |
|---|-----|------|
| 0 | LIMITEVT 1,000,000 | WAIT bound |
| 1 | WCFG gate_wait_limit 50,000 | gate (clock-follow) timeout |
| 2 | LIT_LOAD 0, collect 1 | arm RX capture |
| 3 | WAIT DATA Low, stable 100 | **start-bit framing** (device-driven) |
| 4 | PHASE ×8 (rep 7), dir 1, sm 0 | 8 data cells: P0 gate=1 (falling) 600 t; P1 sample +100 t (35 µs after falling, LSB-first shift), 200 t |
| 5 | RX_PUSH | `rx_mem[0]` = data byte |
| 6 | PHASE ×1, dir 1, sm 3 | parity cell → flag F (same cell shape) |
| 7 | WAIT CLK Low, stable 100 | stop-cell falling edge (10th) |
| 8 | WAIT DATA High, stable 100 | **stop-bit check on the 10th clocked cell** (L229–234) |
| 9 | WAIT CLK High, stable 100 | stop-cell rising edge (ACK may follow) |
| 10 | BRANCH F==1 ? ack : fault | **odd-parity self-check** (0xFA → P=1) |
| 11 | FAULT 0x18 | parity mismatch (terminal) |
| 12 | GPIO DATA Low (oe=1) | **ACK value driven** (frozen op 0x01, L239) |
| 13 | PHASE ×1: CLK Low 3000 t (150 µs) + release 600 t | **host ACK clock pulse** (in [100,200 µs]) |
| 14 | GPIO DATA release (oe=0) | return to idle |
| 15 | END 1 | |

### B' — host→device, byte 0xFF reset, device clocks (14 rows / 224 B, image `5f428e1c88d1…`)

Host config: `initial_value=0x00, initial_oe=0x02` (DATA driven Low = implicit
start), `drive_allow=DATA, open_drain=DATA` (corrected per gap 3).

| # | row | note |
|---|-----|------|
| 0 | LIMITEVT 1,000,000 | WAIT bound |
| 1 | WCFG gate_wait_limit 50,000 | gate timeout for the tail |
| 2 | LIT_LOAD 0xFF, collect 0 | `shift_data = 0xFF` |
| 3 | ROUTE DATA, mode 2, active 1 | open-drain serial drive (1 = release, 0 = Low pull) |
| 4 | LSET L1 = 9 | 8 body iterations |
| 5 | LOOP L1 (alt 6, next 10) | body = rows 6–9 |
| 6 | WAIT CLK Low, stable 100 | **falling edge k (device clock)** |
| 7 | DRIVE dir 1 | bit k (LSB first); for 0xFF all bits = release-High |
| 8 | WAIT CLK High, stable 100 | **rising edge k (device samples the host's data)** |
| 9 | SHIFT src 0, dir 1 | zero-fill, next bit → bit 0 |
| 10 | PHASE ×3 (rep 2): P0 gate=1 600 t; P1 sample +100 t sm 3, 200 t | **parity → stop → ACK cells** (11th edge = ACK); F ends on the ACK sample |
| 11 | BRANCH F==0 ? end : fault | **clock-qualified ACK** (Low = ACK, L329–334) |
| 12 | END 1 | |
| 13 | FAULT 0x18 | NACK / ACK mismatch (terminal) |

The host drives no clock at all in B' (asserted: 0 DUT CLK-drive ticks over
the whole run).

## 3. Replay results (model-level, not HDL)

`model/replay-output.txt` (rc=0, ALL PASS, 21/21):

- A': clean END; device clocked exactly 10 cells; DUT never drives CLK while
  the device drives it; start + stop framing witnessed; peer parity = 1 and
  DUT F = 1 (parity branch taken); `rx_mem == [0xFA]`; **ACK is a real
  transaction — the device sampled host DATA Low at the falling edge and the
  pulse measured 150 µs** (in [100,200]); device clock 62.5 µs intervals
  (16.0 kHz, in [10,16.7 kHz]).
- B': clean END; **device clocked 11 edges (10 data/parity/stop + 1 ACK)**;
  device witnessed start + stop High; device checked odd parity of 0xFF;
  device received 0xFF; **DUT sampled DATA Low on the clocked ACK cell
  (F = 0) and ended**; 0 DUT CLK-drive ticks; 62.5 µs clock intervals.
- Both: no open-drain policy fault (release = oe off; Low pulls only; no
  High drive on any OD pin).

Model provenance: the B17 record-machine class and World harness are copied
verbatim from the original study model (SHA-256 `54addd51a9b7…`), with two
documented additions: (1) the GPIO scalar op (frozen `g2_c128.sv` L239) —
needed by the A' host-ACK DATA drive and never used by the original model;
(2) a `b_oe0_ticks` observation counter in World.run for the clock-ownership
assertion (no semantic change). The peers are new (device-clocking per the
pinned contract). The original model, schedules, drafts and outputs are
preserved unmodified.

## 4. Carried-over disclosures (unchanged from the original study)

- The in-run parity check is `F == expected_parity(byte)`; the data byte is
  captured to `rx_mem` / device state and is host-verifiable after the run,
  not self-checked in-run (B17 architectural limit, disclosed).
- The full round-trip self-test (host sends 0xFF, device responds 0xAA then
  0xFA) is a three-run sequence and remains out of scope for a single-run
  single-image execution (disclosed, not claimed).
- The peers are controlled testbench models; the declared timing contract is
  the fixed 62.5 µs period (16.0 kHz). PS/2 clock stretching by an adversarial
  device is outside this static study's scope (the DUT's WAIT/gated-PHASE
  structure is edge-based and would follow a slower device clock until the
  50,000-t gate/wait bound).

## 5. Non-claims

Records- and model-level only. No HDL, native run, synthesis, STA, hardware,
installation, upload, gate/status change, or publication. This study does not
by itself pass G5.05; the held-out selection remains an owner ratification
(per G4.07-D5), and any HDL/native execution of these images requires its own
per-check authorization.
