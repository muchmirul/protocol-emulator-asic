# G4.01 UART TX/RX — results v1.0

**Work package:** G4.01 (UART TX/RX through the B16 nibble-host stack)
**Date:** 2026-11-16
**DUT:** `g303_nibble_host` B16 (sha256 `08699ef5ec52b919...`) + C128 core (`rtl/dut/`, 5 files, hashes in §8)
**Toolchain:** Icarus Verilog 12.0 (stock `iverilog`/`vvp`), 1 tick = 50 ns
**Verdict:** **PASS — 10/10 acceptance scenarios**

## 1. Scope

Prove the G1.02 UART contract (115200-equivalent 8N1, MSB-first, 174-tick bit on the
50 ns tick) end-to-end through the full B16 host stack (frame protocol → image load →
ARM/START → pin execution), in both directions, plus the acceptance extras from the
Notion G4.01 goal: all 256 byte values, adjacent frames, approved clock mismatch,
framing errors, and reset interruptions.

## 2. Harness

Generated per-scenario testbench (`tb/gen_tb_g401.py`) around the real DUT:

- **Pin model:** `raw_pins[g] = pin_oe[g] ? pin_value[g] : (peer_oe[g] ? peer_val[g] : 1'b1)`
  — released pad reads 1 (pulled-up). `observed_pins_g` = posedge-sampled pad (the
  DUT's `observed_pins` input).
- **Peers:** `tx_capture` (passive 8N1 receiver on uio0, samples data bit k at
  `S+242+174k`, stop at `S+1759` — the DUT TX drive grid decoded from the base VCD:
  start Low 155 t, data k in `[S+155+174k, S+329+174k)`, stop at `S+1547+19`, byte0
  stop late at `S+1642`, byte0→byte1 1873 t, period 1816 t) and `rx_drive` (drives
  8N1 MSB-first bytes on uio0; options: multi-run, per-run count, gap, bad stop at a
  given byte, hold-after (persistent break), release-on-fault, main-block flag gate).
- **Host driver:** the G3.05 nibble master (frame protocol, per-frame CRC, budgets).
- **Checker:** `tb/check_g401.py` — independent parser of the TB log grammar
  (FRAME/BUDGET/WAITEND/CAP/UARTDONE/TXDRIVE/PIN/RESETMID/PEERDONE); verifies frame
  CRCs, terminal states (incl. first-vs-last WAITEND for multi-run scenarios), UART
  capture/readback byte sequences, pin probes.

Scenarios: `scenarios/*.json` (10). Runner: `tb/run_g401.py` →
`out/<scenario>/{scenario.json, tb.sv, sim.vvp, native.log, trace.vcd, verdict.json}`.

Goldens: G2.04 `uart_tx` (sha `a86b709c...`) and `uart_rx` (sha `b7f6bbb9...`)
byte-identical copies; `uart_rx_fastlimit` = `uart_rx` with row0 LIMITEVT offset
1048574 → 200000 (re-encoded via the G3.03 assembler, round-trip validated; only
row0 differs) for the bounded framing-error test.

## 3. Acceptance matrix and results

| # | Scenario | What it proves | Result |
|---|----------|----------------|--------|
| g1 | `g1-base-tx` | G2.04 16-byte TX pattern via full B16 stack; peer captures 16/16 | **PASS** |
| g2 | `g2-adjacent-rx` | 16 RX bytes, peer drives **adjacent frames** (1740-t period, zero gap); READRX 16/16 | **PASS** |
| g3 | `g3-all256-tx` | **All 256 byte values** transmitted: 16 reprogram runs × 16-byte TX FIFO; peer captures 256/256 = 0..255 | **PASS** |
| g4 | `g4-all256-rx` | **All 256 byte values** received: 16 runs × 16 adjacent frames; per-run READRX 256/256 | **PASS** |
| g5a | `g5a-tx-peer175` | Clock mismatch +0.57%: peer capture grid 175 t/bit; 16/16 decoded | **PASS** |
| g5b | `g5b-rx-peer173` | Clock mismatch −0.57%: peer drives 173 t/bit; 16/16 received | **PASS** |
| g5c | `g5c-tx-peer173` | Clock mismatch −0.57%: peer capture grid; 16/16 decoded | **PASS** |
| g5d | `g5d-rx-peer175` | Clock mismatch +0.57%: peer drives; 16/16 received | **PASS** |
| g6 | `g6-framing-error` | 2 good bytes + byte with stop=0 + persistent Low break → DUT retains rx=2, faults on the 200000-t limit (reason 0x11, done=0), no auto-resync; RECOVER + fresh run 16/16 | **PASS** |
| g7 | `g7-reset-interruption` | `rst_n` pulse mid-TX (after 5 complete bytes) aborts, pins release; shared reset → host EMPTY; reload + re-run 16/16 | **PASS** |

Totals: **886 frames, 0 CRC failures**, 10/10 verdicts PASS.

## 4. Per-scenario evidence

- **g1:** 23 frames all `crcok=1`; `WAITEND run wt=29115 ticks=29113 done=1 fault=0 tx=16`;
  16 CAP bytes == TXPAT16; `UARTDONE count=16 fe=0`.
- **g2:** 24 frames; `done=1 ticks=28084 rx=16 reason=01` (16×1740 = 27840 + overhead);
  READRX returns TXPAT16 exactly. VCD: all 15 inter-start gaps = 1740 (adjacency on the wire).
- **g3:** 323 frames (16 × (BEGIN+16 WRITE+COMMIT+ARM+START) + DISC+STAT+STOP); every run
  `done=1 ticks=29113 tx=16`; 256 CAP bytes == 0..255 in order; `fe=0`.
- **g4:** 338 frames; every run `done=1 ticks=28084 rx=16`; 16 READRX responses, each a
  16-byte window of 0..255 in order.
- **g5a/g5c (TX):** DUT holds its 174-t grid (VCD decode 16/16); peer at 175/173 t/bit
  still decodes 16/16 → external-peer tolerance holds both signs.
- **g5b/g5d (RX):** peer at 173/175 t/bit, DUT samples its own 174-t grid: 16/16 received;
  run ticks 27934 / 28234 track the peer period.
- **g6:** run1 `WAITEND run1 wt=200000 done=0 fault=1 rx=2 reason=0x11`; VCD: byte2 stop
  sampled Low, then a single Low run from tick 6542 to 201196 (= RUNSTART 1196 + 200000
  limit) — the persistent break, no resync; peer releases exactly at the fault tick.
  run2 (standard-limit image, flag-gated peer) `done=1 rx=16`, READRX 16/16.
  Note: the limit-expiry fault code is **0x11** (g2_c128.sv:358-360 — `limit_valid &&
  Now>=L` maps to 0x11/0x12 under the min-hex fault model), not 0x13 (0x13 = due/phase
  miss).
- **g7:** reset at RUNSTART+10000 (mid byte5); pin released (VCD: line High after the
  reset); captured bytes 0-4 == TXPAT16[0:4] (clean prefix, stop=1), byte5 partial as
  expected; run2 `done=1 ticks=29113 tx=16`.

## 5. Independent verification

- **VCD wire decode (state-machine 8N1 MSB-first, independent of the TB peers):**
  - g1: 16/16 == TXPAT16, all stops High.
  - g2: 16/16 == TXPAT16, all stops High, all 15 inter-start gaps = 1740.
  - g3: 256/256 == 0..255 in order.
  - g5a/g5c: 16/16 == TXPAT16 (DUT grid intact under peer clock skew).
  - g6: bad stop + 194654-tick persistent Low run ending exactly at the limit tick.
- **Frame/CRC tally:** 886 frames across all 10 logs, every `crcok=1`, every status 0x00
  (no NACK/reject in the passing paths).
- **Terminal cross-check:** last WAITEND per scenario matches the expected done/fault/
  ticks/tx/rx; g6 first WAITEND matches the fault terminal.

## 6. Limitations and notes

1. **iverilog 12 `$dumpvars(1, <list>)` does not record 1-bit signals** (running/done/
   fault/alert/hready/rvalid/hvalid/rst_n show zero transitions despite changing).
   Multi-bit signals (raw_pins, pin_value, pin_oe, reason, uo, ...) record normally.
   Consequence: 1-bit DUT status is evidenced by the TB log lines (same signals,
   $display'd) — the VCD corroborates pin-level behaviour. Worked around by the log
   grammar; no evidence gap (fault timing in g6 is cross-confirmed by the peer-release
   edge in the VCD at the same tick).
2. **iverilog 12 has no `break` statement** — peer loops use a flag-exit
   (`dc`/bounded waits); recorded in the toolchain-quirks memory.
3. **Peer sampling grid** (242/174/1759 offsets) is derived from the DUT TX drive grid
   decoded out of the base-run VCD; for RX scenarios the peer drives and the DUT samples,
   so the grid only bounds the peer's own timing.
4. **g7 capture count:** the capture peer continues into run2's first bytes after the
   reset (max_wait=4000 per gap); the acceptance assertion is the clean 5-byte prefix +
   release behaviour, not the total count.
5. Clock-mismatch coverage is ±0.57% (173/175 vs 174), inside the G1.02 ±1.5%
   external-peer envelope; the ±1.5% boundary itself is not exercised (would need
   171/176-t grids — available in the builder if the gate record requires it).
6. No testbench backdoor memory initialization anywhere: all images enter via the host
   frame protocol (G3.05 rule, extended to G4).

## 7. DUT disposition

No DUT bugs found. B16 (READ_RX rejection CRC fix) stands as the G4 baseline; UART TX/RX
paths behave per the G1.02 contract across the full matrix.

## 8. Artifact hashes

| File | sha256 |
|------|--------|
| `rtl/g303_nibble_host.sv` (B16) | `08699ef5ec52b9192d9b3da9f13fe00f08bf3d60eacb3bcf41b2b0d986cf2535` |
| `rtl/dut/g2_c128.sv` | `1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253` |
| `rtl/dut/g2_record_fetch.sv` | `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150` |
| `rtl/dut/g2_ac_serial_payload.sv` | `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84` |
| `rtl/dut/g2_ac_pins.sv` | `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4` |
| `rtl/dut/g2_ac_scalar_decode.sv` | `a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4` |
| `tools/goldens/uart_tx/image.bin` | `a86b709c74422c3c...` (= G2.04) |
| `tools/goldens/uart_rx/image.bin` | `b7f6bbb9b2cb6b65...` (= G2.04) |
| `tools/goldens/uart_rx_fastlimit/image.bin` | `df62a4b8dd66e471...` |

Full per-file manifest: `manifest.sha256`.
