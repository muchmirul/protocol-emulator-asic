# G5.05 JTAG reselection — qualification (2026-12-02)

**Status: JTAG is NOT justifiable within the <=16-row / 256 B B17 budget. JTAG effort STOPPED (per delegated review).**
No HDL, no hardware, no gate move, no publication of a pass. First-failure evidence preserved unchanged under
`jtag-first-failure-2026-12-02/`.

## 1. What the delegated review found (accepted)

The JTAG TMS vector published in `jtag-spec.md` (@ `c69f495` / `679790e`) **fails its own paper oracle**.
Replayed against the 16-state IEEE 1149.1 TAP, the literal 50 bits end in a pause state and **never complete a
DR shift** (no Update-DR, no Update-IR), so **no IDCODE is read**. The "50-TCK IDCODE read, verified against the
TAP state machine" claim was wrong, and the "≤16-row fit" built on it was an unsupported extrapolation from the
pin-action mechanism alone.

Root cause (my error): in `Capture-DR`, TMS=0 goes to **Exit1-DR**, not Shift-DR; entering Shift-DR requires
TMS=1. The step table in `jtag-spec.md` was internally inconsistent with its own bit string.

## 2. Reference / peer contract (pinned)

- **Reference (authoritative):** IEEE Std 1149.1 (JTAG boundary scan), 16-state TAP, TCK rising-edge sampled TMS,
  IDCODE = 32-bit DR read via the IDCODE instruction. This is the oracle, not the candidate.
- **Peer (cross-check):** the 16-state transition table in `jtag-first-failure-2026-12-02/tap-oracle.py`
  (independently written; `Capture-DR:(Exit1-DR, Shift-DR)`, `Capture-IR:(Exit1-IR, Shift-IR)`, pause/exit2 paths
  as in the standard). The oracle reproduces the published-vector failure and the corrected-vector pass.

## 3. Corrected TMS vector (verified, 54 TCK cycles)

Reset -> load IDCODE instruction (Shift-IR, N_IR=4) -> read 32-bit IDCODE (Shift-DR) -> Update-DR -> Run-Test/Idle.

```
TMS (54 bits): 11111 0 1 0 1 1 0000 1 1 1 1 1 00000000000000000000000000000000 1 1 0
```
Oracle: reaches Shift-DR for 32 shift cycles, reaches Update-DR, ends in Run-Test/Idle. (See
`jtag-first-failure-2026-12-02/corrected-vector-PASS.txt`.) **This is a correct vector only — it does not, by
itself, fit the B17 row budget (section 4).**

## 4. B17 row-count proof (the disqualification)

B17 PHASE-row facts (frozen RTL, `g2_c128.sv` kind==1 + `g2_ac_pins.sv`, verified @ `679790e`):
- A PHASE row drives **one** pin via `gpio_write` (`gpio_pin`) **and** one pin via `route_cmd` (`route_pin`,
  serial from the TX FIFO) per phase, plus a `sample_at`; a PHASE row holds a **constant** `gpio` value set at
  phase entry.
- The TCK must alternate Low/High per TCK cycle -> it must be the PHASE `gpio` pin. The TDI must be the serial
  `route` pin. Therefore the **TMS pin is not driven by the PHASE row** and is held by the persistent 8-pin GPIO
  register, which can only be changed by a **SCALAR gpio_write row**.
- Consequence: **each constant-TMS run requires its own SCALAR gpio_write (TMS change) + its own PHASE row(s)**
  (<=16 phase-pairs per PHASE row, so the 32-cycle Shift-DR needs 2 PHASE rows).

The corrected sequence has **10 constant-TMS runs** (TMS alternates 1,0,1,0,1,0,1,0,1,0; none mergeable because
every boundary is a value change). Full expansion:

| # | row | action |
|---|---|---|
| 1 | SCALAR | pin setup (OD/PP profiles, initial TMS) |
| 2 | SCALAR | TX FIFO load: IDCODE instr byte + 0x00 |
| 3 | SCALAR | gpio_write TMS=1 (reset) |
| 4 | PHASE | TCK x5 (reset) |
| 5 | SCALAR | gpio_write TMS=0 |
| 6 | PHASE | TCK x1 |
| 7 | SCALAR | gpio_write TMS=1 |
| 8 | PHASE | TCK x1 |
| 9 | SCALAR | gpio_write TMS=0 |
| 10 | PHASE | TCK x1 |
| 11 | SCALAR | gpio_write TMS=1 |
| 12 | PHASE | TCK x2 |
| 13 | SCALAR | gpio_write TMS=0 |
| 14 | PHASE | TCK x4 (Shift-IR N_IR=4) |
| 15 | SCALAR | gpio_write TMS=1 |
| 16 | PHASE | TCK x5 |
| 17 | SCALAR | gpio_write TMS=0 |
| 18 | PHASE | TCK x16 (Shift-DR part 1) |
| 19 | PHASE | TCK x16 (Shift-DR part 2) |
| 20 | SCALAR | gpio_write TMS=1 |
| 21 | PHASE | TCK x2 |
| 22 | SCALAR | gpio_write TMS=0 |
| 23 | PHASE | TCK x1 |

**Total = 23 rows > 16.** No host offload is available (the B17 must generate the whole waveform on-device), and
the TMS alternation is inherent to the IDCODE-read TAP path (cannot be reduced without leaving the standard
sequence). **Therefore JTAG cannot be justified within the 16-row budget.**

## 5. Disposition

- **JTAG (IEEE 1149.1) reselection: STOPPED — not justifiable within <=16 rows / 256 B.** The pin-action
  mechanism is real (a PHASE row can drive TCK + TDI and sample TDO), but the TMS alternation forces one
  SCALAR+PHASE pair per run, exceeding the budget.
- **DS18B20 note (accepted from review):** the 19-row count is one mapping, not an exhaustive impossibility
  proof; the failed image remains valid grounds to stop that effort.
- **Original evidence intact:** `jtag-spec.md` (@ `c69f495`/`679790e`) and the DS18B20 preflight are unchanged;
  this record and `jtag-first-failure-2026-12-02/` are append-only additions.
- **Next:** re-select a held-out protocol that is genuinely distinct from UART/SPI/I2C **and** expressible in
  <=16 B17 rows with no host offload. A single-master-clock protocol whose control line is constant (or a
  2-wire protocol where the B17's PHASE `gpio`+`route`+`sample` cover all active lines with <=16 rows) is the
  shape that fits; JTAG's per-run TMS alternation is what breaks it.

*Agent decision under the owner's delegation (2026-12-02), exercising the hard safety boundary (no pass claimed,
no gate move, first failure preserved). The advisor is recording a qualified status note in the G5.05 task.*
