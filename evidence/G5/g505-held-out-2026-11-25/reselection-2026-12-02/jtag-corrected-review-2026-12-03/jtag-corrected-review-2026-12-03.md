# G5.05 JTAG — corrected review (2026-12-03)

**Status:** paper-only correction of the edf1e43 JTAG qualification. No implementation, no HDL,
no hardware, no gate move, no pass published. **The stop on JTAG implementation/HDL/hardware is
maintained** (per the delegated review, 2026-12-03). Originals preserved unchanged.

**Trigger:** delegated-review correction from advisor `fpga chip js` (on the owner's behalf,
2026-12-03): "the 54-clock PASS is false against the standard TAP. The bundled tap-oracle.py
reverses TMS=0/1 at Select-DR-Scan, Select-IR-Scan, Capture-DR and Capture-IR. ... Replaying the
exact 54 bits with the correct table yields zero IR/DR shift edges and ends in Capture-IR."
Also: "the 23-row count is for that proposed mapping, not a bound for a valid vector or for JTAG.
A standard-model paper path with 52 clocks, 4 IR/32 DR shifts, and 8 TMS runs exists; that is a
sanity check only, not peer or B17 fit verification."

## 1. The correction is confirmed — independently sourced table

Independent sources pinned in `sources/` (see `SOURCES.md`):

- OpenOCD v0.10.0, `src/jtag/interface.c`, `tap_state_transition()` — full 16-state table, plus
  hardware-validated TMS path tables (Jeff Williams, 3/30/2009).
- urJTAG (shuckc/urjtag @ `a3b604f1`), `src/svf/svf.c`, `urj_svf_goto_state()` — cross-check.

Both agree with each other and with the table stated in the delegated review. Standard table
(state -> next on TMS=0, next on TMS=1):

| State | TMS=0 | TMS=1 |
|---|---|---|
| Test-Logic-Reset | Run-Test/Idle | Test-Logic-Reset |
| Run-Test/Idle | Run-Test/Idle | Select-DR-Scan |
| Select-DR-Scan | **Capture-DR** | **Select-IR-Scan** |
| Capture-DR | **Shift-DR** | **Exit1-DR** |
| Shift-DR | Shift-DR | Exit1-DR |
| Exit1-DR | Pause-DR | Update-DR |
| Pause-DR | Pause-DR | Exit2-DR |
| Exit2-DR | Shift-DR | Update-DR |
| Update-DR | Run-Test/Idle | Select-DR-Scan |
| Select-IR-Scan | **Capture-IR** | **Test-Logic-Reset** |
| Capture-IR | **Shift-IR** | **Exit1-IR** |
| Shift-IR | Shift-IR | Exit1-IR |
| Exit1-IR | Pause-IR | Update-IR |
| Pause-IR | Pause-IR | Exit2-IR |
| Exit2-IR | Shift-IR | Update-IR |
| Update-IR | Run-Test/Idle | Select-DR-Scan |

(bold = the four states the bundled oracle got wrong)

Diff vs the bundled oracle (`../jtag-first-failure-2026-12-02/tap-oracle.py`):

| State | Bundled oracle (wrong) | Standard |
|---|---|---|
| Select-DR-Scan | 0→Select-IR, 1→Capture-DR | 0→Capture-DR, 1→Select-IR |
| Select-IR-Scan | 0→Select-DR, 1→Capture-IR | 0→Capture-IR, 1→Test-Logic-Reset |
| Capture-DR | 0→Exit1-DR, 1→Shift-DR | 0→Shift-DR, 1→Exit1-DR |
| Capture-IR | 0→Exit1-IR, 1→Shift-IR | 0→Shift-IR, 1→Exit1-IR |

Internal-consistency check: OpenOCD's hardware-validated TMS path table (e.g. RESET→DRSHIFT =
`11110100` LSB-first) walks only through states of the standard table; under the bundled oracle
the same bits would take a different route. The path table therefore corroborates the standard
table and contradicts the bundled oracle.

**Conclusion: the bundled oracle was wrong on exactly the four states the review named. The
review's correction is confirmed.**

## 2. Both recorded vectors, replayed exactly (standard table, per edge)

### Vector A — published 50-bit (`jtag-spec.md` @ `c69f495`/`679790e`)

`11111011000001010000000000000000000000000000000001`

  0: Test-Logic-Reset
  1: Test-Logic-Reset
  2: Test-Logic-Reset
  3: Test-Logic-Reset
  4: Test-Logic-Reset
  5: Test-Logic-Reset
  6: Run-Test/Idle
  7: Select-DR-Scan
  8: Select-IR-Scan
  9: Capture-IR
 10: Shift-IR
 11: Shift-IR
 12: Shift-IR
 13: Shift-IR
 14: Exit1-IR
 15: Pause-IR
 16: Exit2-IR
 17: Shift-IR
 18: Shift-IR
 19: Shift-IR
 20: Shift-IR
 21: Shift-IR
 22: Shift-IR
 23: Shift-IR
 24: Shift-IR
 25: Shift-IR
 26: Shift-IR
 27: Shift-IR
 28: Shift-IR
 29: Shift-IR
 30: Shift-IR
 31: Shift-IR
 32: Shift-IR
 33: Shift-IR
 34: Shift-IR
 35: Shift-IR
 36: Shift-IR
 37: Shift-IR
 38: Shift-IR
 39: Shift-IR
 40: Shift-IR
 41: Shift-IR
 42: Shift-IR
 43: Shift-IR
 44: Shift-IR
 45: Shift-IR
 46: Shift-IR
 47: Shift-IR
 48: Shift-IR
 49: Shift-IR
 50: Exit1-IR

**Result: FAIL.** Ends in **Exit1-IR**. Never visits Update-IR or Shift-DR; **zero DR shift
clocks**. The 37 TCKs spent in Shift-IR are an unintended IR-domain wander (entry at clock 10,
pause excursion clocks 14-16, re-entry clock 17, through clock 49) — no IR is ever latched
(no Update-IR) and no DR is ever read. No IDCODE read occurs.

This trace differs from the one preserved in
`../jtag-first-failure-2026-12-02/published-vector-FAIL.txt` (replayed on the bundled oracle:
ended Exit2-DR via the DR branch). Both are preserved; **both fail**. The earlier root-cause
line ("Capture-DR + TMS=0 → Exit1-DR") is inverted against the standard: under the standard the
vector wanders the **IR** branch, not the DR branch.

Consistent with the delegated review's first pass (clock 14 Shift-IR→Exit1-IR, 15→Pause-IR,
16→Exit2-IR, 17→Shift-IR; never Update-IR or Shift-DR; zero DR shift clocks). ✓

### Vector B — "corrected" 54-bit (`edf1e43`, `corrected-vector-PASS.txt`)

`111110101100001111100000000000000000000000000000000110`

  0: Test-Logic-Reset
  1: Test-Logic-Reset
  2: Test-Logic-Reset
  3: Test-Logic-Reset
  4: Test-Logic-Reset
  5: Test-Logic-Reset
  6: Run-Test/Idle
  7: Select-DR-Scan
  8: Capture-DR
  9: Exit1-DR
 10: Update-DR
 11: Run-Test/Idle
 12: Run-Test/Idle
 13: Run-Test/Idle
 14: Run-Test/Idle
 15: Select-DR-Scan
 16: Select-IR-Scan
 17: Test-Logic-Reset
 18: Test-Logic-Reset
 19: Test-Logic-Reset
 20: Run-Test/Idle
 21: Run-Test/Idle
 22: Run-Test/Idle
 23: Run-Test/Idle
 24: Run-Test/Idle
 25: Run-Test/Idle
 26: Run-Test/Idle
 27: Run-Test/Idle
 28: Run-Test/Idle
 29: Run-Test/Idle
 30: Run-Test/Idle
 31: Run-Test/Idle
 32: Run-Test/Idle
 33: Run-Test/Idle
 34: Run-Test/Idle
 35: Run-Test/Idle
 36: Run-Test/Idle
 37: Run-Test/Idle
 38: Run-Test/Idle
 39: Run-Test/Idle
 40: Run-Test/Idle
 41: Run-Test/Idle
 42: Run-Test/Idle
 43: Run-Test/Idle
 44: Run-Test/Idle
 45: Run-Test/Idle
 46: Run-Test/Idle
 47: Run-Test/Idle
 48: Run-Test/Idle
 49: Run-Test/Idle
 50: Run-Test/Idle
 51: Run-Test/Idle
 52: Select-DR-Scan
 53: Select-IR-Scan
 54: Capture-IR

**Result: FAIL — the earlier "PASS" was false.** Ends in **Capture-IR**. **Zero IR shift edges
and zero DR shift edges**: the sequence never enters Shift-IR or Shift-DR at all. Under the
standard table the bits route TLR(1-5) → RTI(6) → Select-DR(7) → Capture-DR(8) → Exit1-DR(9) →
Update-DR(10) → RTI(11-14) → Select-DR(15) → Select-IR(16) → **Test-Logic-Reset**(17-19) →
RTI(20-51) → Select-DR(52) → Select-IR(53) → Capture-IR(54).

This exactly matches the delegated review's claim ("zero IR/DR shift edges and ends in
Capture-IR"). ✓

`corrected-vector-PASS.txt` is preserved unchanged as a failed record; its PASS verdict is
superseded by this section.

**Net: neither recorded vector performs an IDCODE read against the standard TAP.**

## 3. Sanity path (paper check only — not peer verification, not B17 fit)

Standard canonical IDCODE path from TLR: TLR → RTI → Select-DR → Select-IR → Capture-IR →
Shift-IR (4 TMS=0 shift clocks, N_IR=4) → Exit1-IR → Update-IR → Select-DR → Capture-DR →
Shift-DR (32 TMS=0 shift clocks) → Exit1-DR → Update-DR → RTI. 49 TCK; with 3 no-op TLR clocks
(TMS=1) it is **52 TCK**; with the standard 5× reset prefix it is 54 TCK.

TMS (52): `1110110000001110000000000000000000000000000000000110`
— **8 TMS runs**: `111|0|11|000000|111|0×34|11|0`.

Verified on the standard oracle (this directory): 4 TMS=0 shift clocks in Shift-IR, 32 TMS=0
shift clocks in Shift-DR, ends in Run-Test/Idle. The 49-TCK (no prefix) and 54-TCK (5× reset)
variants verify the same way. **Matches the delegated review's sanity description (52 clocks,
4 IR/32 DR shifts, 8 TMS runs).**

This is a **sanity check only**: it shows a valid standard vector exists (so JTAG is not ruled
out by vector validity), and it is **not** peer verification and **not** a B17 fit
verification. No B17 row expansion has been done for it.

## 4. Superseded claims (qualified, append-only)

| Record | Claim | Qualification |
|---|---|---|
| `edf1e43` / `jtag-qualification-2026-12-02.md` | "corrected 54-cycle vector verified (PASS)" | **False** against the standard table (§2, Vector B). |
| `edf1e43` / `jtag-qualification-2026-12-02.md` | "23 rows > 16 budget → JTAG not justifiable" | **Void**: computed on Vector B's TMS run structure; Vector B is not a valid standard vector. Not a bound for a valid vector or for JTAG. |
| `edf1e43` | "JTAG reselection effort STOPPED (row-budget disqualification)" | The **stop is maintained** (per the review, 2026-12-03), but the row-budget rationale is void. The ≤16-row fit of a *valid* vector (e.g. the 52-TCK sanity path, 8 TMS runs) is **open — neither proven feasible nor proven infeasible**. |
| `jtag-spec.md` @ `c69f495`/`679790e` | "verified against the TAP state machine" (50-bit vector) | The verification ran on the (wrong) bundled oracle; against the standard table the 50-bit vector **fails** (§2, Vector A). The RTL-based B17 multi-pin mechanism description in that file is unaffected. |
| `edf1e43` | root cause "Capture-DR + TMS=0 → Exit1-DR" | Inverted vs the standard (standard: Capture-DR + TMS=0 → Shift-DR; TMS=1 → Exit1-DR). The 50-bit vector's failure conclusion stands; its route is the IR branch, not the DR branch. |

**No universal infeasibility claim** is made for JTAG within the 16-row/256 B budget. The DS18B20
qualified negative (TREC; 19-row mapping, one mapping) and the Microwire exclusion (SPI subset)
are unaffected by this correction.

## 5. Stop and ownership

- **Stop maintained:** no implementation, no HDL, no hardware, no gate move, no pass published.
- **Originals preserved unchanged:** `../jtag-first-failure-2026-12-02/` (including the bundled
  oracle and the false-PASS record) and `../jtag-qualification-2026-12-02.md`.
- **Notion:** the advisor owns the G5.05 status note; this agent does not duplicate that post.

## 6. Artifacts (this directory)

- `jtag-corrected-review-2026-12-03.md` — this document.
- `tap-oracle-standard.py` — corrected 16-state standard oracle (self-contained; replays all
  three vectors and asserts the results; runs with `python3`).
- `traces/vector-A-50bit-FAIL-standard-table.txt` — full per-edge trace, Vector A.
- `traces/vector-B-54bit-FAIL-standard-table.txt` — full per-edge trace, Vector B.
- `traces/sanity-path-52clock-PASS-standard-table.txt` — full per-edge trace, sanity path.
- `SOURCES.md` + `sources/` — independently pinned sources with SHA-256.

## 7. Next eligible step (pending direction; stop unchanged)

Paper-only, if directed: (a) re-evaluate the B17 row fit for the *valid* standard vector — the
52-TCK sanity path has 8 TMS runs (vs 10 for Vector B), which is the quantity that drove the
row count — and/or (b) re-select the held-out protocol. This review does not lift the stop; the
decision is recorded here for the owner's delegate.
