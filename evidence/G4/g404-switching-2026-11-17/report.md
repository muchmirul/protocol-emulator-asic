# G4.04 protocol switching & exceptional integration — results v1.0

**Work package:** G4.04 (Test protocol switching and exceptional integration)
**Date:** 2026-11-17
**DUT:** `g303_nibble_host` B16 (sha256 `08699ef5ec52b919...`) + C128 core (`rtl/dut/`, 5 files, hashes in §8) — identical hardware revision to the G4.01/G4.02/G4.03 baseline
**Toolchain:** Icarus Verilog 12.0 (stock `iverilog`/`vvp`), 1 tick = 50 ns
**Verdict:** **PASS — 6/6 acceptance scenarios (574 host frames, 0 CRC failures, 23 run terminals)**

## 1. Scope

Per the card: "Identical hardware revision runs each program; stop/load/reset
transitions establish specified pin states; invalid requests and interrupted
loads recover without unintended execution." Card extras honored:

- **UART → SPI → I²C and reverse transitions** (s1 forward, s2 reverse).
- **No direct internal-memory initialization in acceptance runs** — every
  program image enters through the host link (BEGIN → WRITE → COMMIT), and the
  partial-load reset in s5 invalidates the image; subsequent programs re-enter
  the same way (G3.01 no-backdoor rule).
- **Reset and program-valid transitions recorded** — every scenario emits
  pin-state probes (`PIN <label> oe=<..> val=<..> raw=<..> run=<..> alert=<..>`)
  at the transition points, and every STOP/RECOVER/COMMIT/ARM frame is logged.

Output per the card: an **external-interface reprogramming regression across all
baseline programs** — the one DUT binary (B16) runs all 13 G4.01–G4.03 baseline
program/envelope configurations in a single simulation (s3) and in
forward/reverse switch sequences (s1/s2), plus the exceptional paths.

## 2. The six scenarios

| # | Scenario | Design |
|---|---|---|
| s1 | forward-sweep | UART TX16 → SPI mode0 → I²C write 100 kHz, one DUT, three full load/run/STOP cycles, peer per protocol, pinmode+peer gating between segments |
| s2 | reverse-sweep | I²C write 100 → SPI mode0 → UART TX16 (the reverse transition order) |
| s3 | full-baseline | All **13** baseline segments in one simulation: UART TX/RX16, SPI m0/m1/m2/m3, I²C w100/w400/rs/stretch-ok/stretch-TO (FAULT 0x11 by design) → RECOVER mid-sweep → I²C r100/r400 |
| s4 | invalid-requests | bad-CRC BEGIN → BAD_CRC 0x03 (sticky); unknown op 0x55 → BAD_OP 0x01; WRITE/ARM/START out of state → BAD_STATE 0x04; RECOVER clears sticky (STAT flags 4→0); full load; bad-key START → BAD_KEY 0x0D (sticky, run never starts); RECOVER; **clean re-load + valid run to DONE** on the same DUT |
| s5 | interrupted-loads | reset during a partial load → EMPTY with pins released and no unintended run; load 1: 2/16 rows + STOP → STOPPED (replace allowed, re-BEGIN succeeds); load 2: 2/16 rows + COMMIT → INCOMPLETE 0x07 traps FAULT (B12 invariant); RECOVER → EMPTY; full valid I²C w16 run then passes — **no unintended execution from the interrupted loads** |
| s6 | busy-run | I²C w16 run started; mid-run ARM[0,0] → BUSYRUN 0x0B (sticky set), DISC and STAT accepted during RUN (STAT shows RUN, run_ticks advancing); run completes at reference ticks; READRX (after STOP clears sticky) returns the 16 ACK bytes; second SPI m0 run + READRX (MISO 0x80..0x8F) on the same DUT |

Item vocabulary (generator `tb/gen_tb_g404.py`): `frame`, `wait_terminal`,
`wait_running`, `delay`, `pin_probe`, `reset_mid`, `set_flag`, `peer_on`,
`peer_off`, `pinmode`; frame items carry `corrupt_crc` to flip the final
frame byte (CRC_HI; wire order is CRC_LO then CRC_HI) for the s4 bad-CRC case.

## 3. Harness

- **Pin model:** per-pin OD/PP switching — `pin_od_mode[g]` selects open-drain
  wired-AND (peer+DUT) or push-pull (DUT) per pin; implemented as a `generate`
  block of per-pin `assign`s (see §7.1). `raw_pins` feeds the DUT, `pin_value`/
  `pin_oe` (DUT outputs) and `peer_val`/`peer_oe` (peer outputs) feed the peer
  side and the probe log.
- **Peer families** (gated by `peer_on`/`peer_off`, one active at a time):
  - UART `tx_capture` (bit 174, start-bit aligned sampling) / `rx_drive`
    (G4.01 peer, `gap`/`start_delay` per reference case);
  - SPI mode-parameterized slave (G4.02 peer, modes 0–3 with CS/SCK contract);
  - I²C write/read/stretch target (G4.03 peer, 100/400 kHz, re-START, NACK,
    one-shot stretch).
- **Host link:** B16 host + C128 core, identical to G4.01–G4.03. Nibble
  half-byte link, per-op response latency limits (typically 16 ticks; load
  completion commands use larger limits), frame CRC-16 (CCITT, init
  0xFFFF) checked by the TB (`crcok`).
- **Independent checker** (`tb/check_g404.py`): re-parses the native log,
  decodes every STATUS response with the verified `decode_status()` (state,
  flags{sticky,partial,armed,iv}, reason, sticky_reason, dlen, acc, atx/ctx/
  arx/rx, sparse run_ticks witness), cross-checks peer CAP/READRX byte streams against
  the scenario's expected segments, checks WAITEND terminals and reference
  tick counts, and pin-probe states.

## 4. Acceptance matrix and results

| Scenario | Frames | CRC bad | Run terminals | Verdict |
|---|---|---|---|---|
| s1 forward-sweep | 70 | 0 | 3× DONE (29113 / 5049 / 27971) | **PASS** |
| s2 reverse-sweep | 70 | 0 | 3× DONE (27971 / 5049 / 29113) | **PASS** |
| s3 full-baseline | 290 | 0 | 12× DONE + 1× FAULT 0x11 (stretch-TO by design); RECOVER before final read runs | **PASS** |
| s4 invalid-requests | 56 | 0 | 1× DONE (29113) after recovery; 6 rejected frames with expected codes | **PASS** |
| s5 interrupted-loads | 37 | 0 | 1× DONE (27971); 1 INCOMPLETE 0x07 → FAULT → RECOVER | **PASS** |
| s6 busy-run | 51 | 0 | 2× DONE (27971 / 5049); 1× BUSYRUN 0x0B mid-run | **PASS** |
| **total** | **574** | **0** | **23** | **6/6 PASS** |

Expected-status checks (independent checker): all `status_frames` entries
(state+flags) and all fault/INCOMPLETE/BAD_* code checks pass in every
scenario, including sticky-flag bookkeeping (sticky set by every non-OK status
— incl. BUSYRUN 0x0B — and cleared only by STOP/RECOVER).

## 5. Independent verification

- **Reference-exact tick counts** on identical DUT+programs (table in §6):
  every completed run in s1/s2/s3/s4/s5/s6 lands exactly on its G4.01/02/03
  reference tick count (22/22).
- **Byte-exact data paths:** s1/s2/s6 CAP and READRX streams match the
  scenario constants (TXPAT16, MISO 0x80..0x8F, I²C ACK ring 0x00×16); s5
  proves the interrupted loads never armed a run (the subsequent valid run is
  the only one that executes).
- **Pin-state probes** at the declared transition points (31 probes, including
  the added partial-load reset): `oe=00`, `raw=11111111`
  (released, pulled high), `run=0`, `hrdy=1`; `alert` matches the sticky
  context (1 after BAD_CRC/INCOMPLETE, 0 after RECOVER/STOP).
- **Response integrity:** 574/574 frames `crcok=1`; STATUS words decoded with
  `decode_status()` with the actual nibble-packed B16 layout, checked against
  the DUT expression during G4.04. State is bits [3:0], flags [11:4], reason
  [19:12], sticky_reason [27:20], declared length [43:28], accepted [59:44],
  four 5-bit buffer counts [79:60], then three 5-bit tick slices [94:80].
  STATUS omits run_ticks bits [7:5] and [15:13]; it does **not** convey a
  complete 21-bit counter. Reference timing checks use the full WAITEND signal,
  not this lossy STATUS witness.

## 6. Reference cross-checks (byte-exact)

| Program | Reference | s1/s2/s3/s4/s5/s6 actual |
|---|---|---|
| UART TX16 (bit 174) | 29113 | 29113 |
| UART RX16 (gap 0) | 28084 | 28084 |
| SPI m0/m1/m3 16 | 5049 | 5049 |
| SPI m2 16 | 5353 | 5353 |
| I²C w16 100 kHz | 27971 | 27971 |
| I²C w16 400 kHz | 8771 | 8771 |
| I²C re-START | 3499 | 3499 |
| I²C stretch-ok | 1521 | 1521 |
| I²C stretch-TO | 100000, fault 0x11 | 100000, fault 0x11 |
| I²C r16 100 kHz | 27654 | 27654 |
| I²C r16 400 kHz | 8454 | 8454 |

## 7. DUT disposition and development findings

**DUT disposition: no B16 defects found.** Every failure encountered while
building this matrix was a harness/program-design bug, not a DUT bug:

1. **iverilog function-in-assign X bug (toolchain, worked around).** A
   `function` called from a continuous `assign` that reads `reg`s driven by a
   module output port evaluates to X (inputs look clean in VCD). Reproduced in
   a minimal case. Workaround: per-pin `generate ... begin: plines
   assign raw_pins[g] = ...; end endgenerate` and DUT output ports declared
   `wire` in the TB — the pattern proven in G4.03.
2. **Peer enable ordering (test construction).** s4 initially enabled the UART
   peer after START, so the peer missed byte 0 (CAP n=15). Moved `peer_on`
   before the run; byte-exact 16/16 since.
3. **RX inter-byte gap (test construction).** s3's uart_rx peer defaulted to
   `gap=76` while the G4.01 reference case uses `gap=0`; the +1140-tick delta
   (+76×15) is fully explained and removed — 28084 reference-exact.
4. **Sticky semantics (documented, DUT correct).** Every non-OK status —
   including BUSYRUN 0x0B — sets `sticky`; only STOP/RECOVER clear it; and
   READRX is rejected while sticky is set. s6 expectations corrected to match
   (flags 0x05 mid-run, READRX placed after STOP).
5. **s4 bad-CRC case (test construction).** The original "bad CRC" frame
   corrupted the payload `val` byte, which the DUT correctly classifies
   BAD_PIN_POLICY 0x0A. Added `corrupt_crc` (flips final CRC_HI byte) → true
   BAD_CRC 0x03.

## 8. Artifacts and hashes

- `rtl/g303_nibble_host.sv` — B16 host, sha256 `08699ef5ec52b919...`
- `rtl/dut/` — C128 core + support (5 files, identical to G4.03):
  - `g2_c128.sv` `1ff81bd578b7334f...`
  - `g2_record_fetch.sv` `197b805d23d83472...`
  - `g2_ac_pins.sv` `00c2aee19a1d8e23...`
  - `g2_ac_scalar_decode.sv` `a7c3c95166c83d1d...`
  - `g2_ac_serial_payload.sv` `647f631c7a39e278...`
- `tb/gen_tb_g404.py`, `tb/build_g404.py`, `tb/run_g404.py`, `tb/check_g404.py`
- `scenarios/s{1..6}-*.json` — the six scenario specs
- `out/<scenario>/{tb.sv, native.log, trace.vcd, verdict.json, scenario.json}`
- `tools/goldens/` — G4.01/G4.02/G4.03 goldens for cross-check
- `manifest.sha256` — full artifact manifest (this directory)

## 9. Limitations and notes

- iverilog 12: no `break`, reserved `ref`, mid-block declarations disallowed —
  TB generated accordingly (same constraints as G4.01–G4.03).
- C128 cap is 16 rows (256 image bytes). s5 deliberately sends partial loads
  before recovery and a complete re-BEGIN for the valid run.
- One peer active at a time (`peer_on`/`peer_off` gating) — matches the single
  external-device model of the G1.01–G1.03 contracts.
- VCD traces included for post-mortem; checker evidence is the native log.
- Notion record properties (Status/State) remain owner-set in the UI; the
  evidence link is appended to the G4.04 page.
