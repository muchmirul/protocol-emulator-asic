# G4.03 I2C 100/400 kHz — results v1.0

**Work package:** G4.03 (Implement I2C master @100/400 kHz)
**Date:** 2026-11-17
**DUT:** `g303_nibble_host` B16 (sha256 `08699ef5ec52b919...`) + C128 core (`rtl/dut/`, 5 files, hashes in §8) — identical to the G4.01/G4.02/G3.05 baseline
**Toolchain:** Icarus Verilog 12.0 (stock `iverilog`/`vvp`), 1 tick = 50 ns
**Verdict:** **PASS — 10/10 acceptance scenarios (100/400 kHz, write + read, NACK, repeated start, bounded stretch, stretch timeout, recovery)**

## 1. Scope

Prove the I2C master at 100 kHz and 400 kHz on the C128 engine through the full B16
host stack, with SDA/SCL as open-drain Low/release signals (uio0 = SCL, uio1 = SDA),
and the acceptance extras: ACK/NACK branches, repeated start, bounded stretching,
stretch-timeout policy (fault 0x11 at LIMITABS), and a recovery test. Output per
the card: **I2C read and write programs**, a **target model**, a **timing checker**,
and a **recovery test**.

## 2. The eight programs

Pin contract: SCL = uio0, SDA = uio1, both open-drain (drive Low or release; the
pad never sees a driven High). 100 kHz: SCL half-period `dw` = 100 ticks (5 us);
400 kHz: `dw` = 25 ticks (1.25 us). Byte = 8 SCL cycles; each data byte is followed
by an ACK/NACK slot (SCL High while SDA is the slave's response).

Six programs are the G2.04 reference I2C programs, **byte-identical to the G2
candidate-C images** (round-trip validated):

| program | rate | structure | G2.04 reference |
|---|---|---|---|
| `i2c100` | 100 kHz | START + 16 write bytes (ACK each) + STOP | yes (ticks 27971) |
| `i2c400` | 400 kHz | same at 25-tick half-period | yes |
| `i2crs` | 100 kHz | START + byte0 + REPEATED START + byte1 + STOP | yes (ticks 3499) |
| `i2cstretch` | 400 kHz | START + byte0 (slave stretches 500t) + byte1 + STOP | yes |
| `i2cnk` | 100 kHz | START + byte0 (slave NACKs) → branch out | yes |
| `i2cack` | 100 kHz | START + byte0 (slave ACKs) + STOP | yes |

Two **new** read programs (16 rows each, this work package):

| program | rate | structure |
|---|---|---|
| `i2c100r` | 100 kHz | START + 16 read bytes (DUT NACKs each) + STOP |
| `i2c400r` | 400 kHz | same at 25-tick half-period |

Read-program design (the new engineering content):

```
route → LSET → sda_hi → start_sda → scl_lo0 → byte_init → PHASE →
rxpush → nack_fall → nack_hi → byte_loop → byte_init → PHASE →
stop_sda_hi → STOP → END
```

- `byte_init` = BYTE row (literal 0x80, collect=1, drive_after=1): loads the
  shift register (arms `shift_valid`) and releases SDA. **A BYTE load row before
  the PHASE is mandatory for RX capture** — the RX_PUSH guard is
  `shift_valid && collect && nbit==8`, and nothing else sets `shift_valid`.
- `PHASE` (repeat 7 → 8 cycles): phase0 = SCL Low via GPIO on entry
  (`pin_cmd=1`, **`drive_at=255`**); phase1 = SCL High + sample SDA into the
  shift (`sample_at=0`, **`sample_mode=0`** = capture+shift).
- Per byte the wire sees 9 SCL falls (p0#1..p0#8 + the NACK-slot fall) and 9 rises
  (p1#1..p1#8 samples + the NACK-slot rise).
- **C128 PHASE interaction documented during development:** a phase0 with
  `drive_at < 255` performs a *serial* SDA drive at p0 entry
  (`driven <= shift[7]`) — the write programs use this to update TX data while SCL
  is Low. A read program must set `drive_at=255` or every p0 entry re-drives SDA
  from the shift register and corrupts the released (NACK) line. The GPIO write
  (SCL Low on entry) is independent of `drive_at` and still fires.
- The DUT NACKs each read byte by simply holding SDA released during the
  NACK-slot SCL High window; `rxpush` (RX_PUSH) reads the captured byte into the
  RX ring; the host retrieves it via the READRX frames.

## 3. Harness

Generated per-scenario testbench (`tb/gen_tb_g403.py`) around the real B16 DUT:

- **Open-drain pin model:** `raw_pins[g] = (pin_oe[g] && !pin_value[g]) ||
  (peer_oe[g] && !peer_val[g]) ? 1'b0 : 1'b1` — both drivers can only pull Low;
  the pad reads the wired-AND. A driven High is physically impossible, matching
  the I2C pad contract.
- **Independent I2C target peer** (edge-triggered on the raw bus, two modes):
  - *write mode:* shift-in SDA on SCL rises, CAP the byte at the 8th rise
    (`capn` counter), respond ACK/NACK (`resp[]`) at the 9th rise by driving SDA
    Low/High for the slot; optional **one-shot** clock stretch on a configured
    byte (drives SCL Low for N ticks, latched off after the first occurrence so a
    later host run in the same sim does not re-stretch).
  - *read mode:* drives TXPAT16 MSB-first on each SCL fall (bit per fall, 8 falls
    per byte), samples its own NACK at the 9th rise (`nackn` counter), advances
    to the next byte; PEERDONE when `nackn >= ntot` at STOP (or `capn >= ntot` in
    write mode — repeated start resets `wbyte`, so the CAP counter is the
    completion witness).
- **Host driver:** the G3.05/G4.01 nibble master (G1.03 frame protocol, per-frame
  CRC, budgets). RX load uses the G3.01 envelope convention (oe=0 for the RX DUT).
- **Checker:** `tb/check_g403.py` — independent log-grammar parser; verifies frame
  CRCs and zero non-zero statuses, per-run terminals (done/fault/tx/rx/reason),
  CAP byte sequence, ACK/NACK counts and levels, READRX readback, VCD wire decode
  (§5), START/STOP counts, and post-STOP pin release.

Goldens: `tools/goldens/{i2c100,i2c400,i2crs,i2cstretch,i2cnk,i2cack}/` (G2.04
references, round-trip validated) and `tools/goldens/{i2c100r,i2c400r}/` (new read
programs; assembler round-trip + `validate` legal, 16 rows, capacity 256).

## 4. Acceptance matrix and results

| # | Scenario | Rate | What it proves | Terminal | Result |
|---|---|---|---|---|---|
| s1 | `s1-i2c100-w16` | 100k | 16-byte write, ACK each, STOP; **G2.04 reference image, ticks 27971 = reference-exact** | done=1 fault=0 tx=16 rx=16 | **PASS** |
| s2 | `s2-i2c400-w16` | 400k | 16-byte write at fast mode (dw=25t) | done=1 tx=16 rx=16 | **PASS** |
| s3 | `s3-i2c-nack` | 100k | slave NACKs byte0 → program branches out, clean exit | done=1 tx=1 reason=02 | **PASS** |
| s4 | `s4-i2c-ack` | 100k | slave ACKs byte0 → STOP | done=1 tx=1 reason=01 | **PASS** |
| s5 | `s5-i2c-rs` | 100k | **repeated start** (clean re-START wire S,S,P; **ticks 3499 = G2.04 reference-exact**) | done=1 tx=2 | **PASS** |
| s6 | `s6-i2c-stretch-ok` | 400k | **bounded stretching**: slave holds SCL Low 500t on byte0; DUT completes | done=1 tx=2 | **PASS** |
| s7 | `s7-i2c-stretch-to` | 400k | **stretch beyond LIMITABS**: fault 0x11 at exactly tick 100000, alert sticky | done=0 fault=1 ticks=100000 reason=0x11 | **PASS** |
| s8 | `s8-i2c100-r16` | 100k | **16-byte read** (DUT NACKs each byte), READRX readback = TXPAT16 exact | done=1 tx=0 rx=16 | **PASS** |
| s9 | `s9-i2c400-r16` | 400k | 16-byte read at fast mode | done=1 rx=16 | **PASS** |
| s10 | `s10-recovery` | 100k | **recovery test**: run1 = stretch timeout (0x11 @100000), RECOVER, run2 = full 16-byte write **ticks 27971 = reference-exact** | run1 fault=1; run2 done=1 tx=16 rx=16 | **PASS** |

Totals: **234 frames, 0 CRC failures, 0 non-zero frame statuses**, 10/10 verdicts
PASS.

## 5. Independent verification

VCD wire decode (independent of the TB peer) on all 10 scenarios:

- **SCL High window durations per byte** (rate-structural, row-pipeline cost
  independent of rate): 7 windows of exactly `dw` + 1 window of `dw+19` (the 8th
  cycle, extended by the ACK-fall row's 19-tick execution) per byte that has an
  ACK/NACK slot; the final byte of the 2-byte programs goes straight to STOP and
  its 8th cycle merges into the tail window. Counts: s1/s2 112×dw + 16×(dw+19);
  s5 14×100t + 1×119t; s6 14×25t + 1×44t; s8/s9 112×dw + 16×(dw+38) (NACK slot =
  59t per byte: 19 loop + 19 byte_init + 21 PHASE-entry fetch) + 1×38t tail.
- **START/STOP counts:** s5 = S,S,P (clean repeated start — SDA already released
  by the `sda_release` row before SCL re-rises, so the re-START never reads as a
  STOP+START); s1/s2/s3/s4/s6/s8/s9/s10 = S,P; s7 = S (timeout, no STOP).
- **Pin release:** post-STOP `oe=00 raw=11111111 run=0 alert=0 hrdy=1` on all
  clean scenarios; s7 pins released at the timeout terminal with alert=1 sticky
  (cleared by RECOVER in s10).

## 6. Reference cross-checks (byte-exact)

- **s1 ticks = 27971** — identical to the G2.04 i2c100 reference run.
- **s5 ticks = 3499** — identical to the G2.04 i2c-rs reference run.
- **s10 run2 ticks = 27971** — identical to the G2.04 i2c100 reference run
  (post-recovery behavior unchanged).
- The six G2.04 program images round-trip byte-identically through the G3.03
  assembler (image v1, 16 rows, capacity 256).

## 7. DUT disposition and development findings

**No DUT changes.** The B16 baseline is retained as the G4 candidate. Every
failure found during G4.03 development was a harness or program-design bug, all
fixed and documented:

1. **Read RX arm:** the first read program (copied from the write structure) never
   armed `shift_valid` before the PHASE — RX_PUSH silently dropped every byte
   (fault 0x13). Fixed with the `byte_init` BYTE row (§2).
2. **PHASE phase0 `drive_at` interaction:** `drive_at=0` (copied from the write
   phase0) re-drove SDA from `shift[7]` on every p0 entry, pulling the released
   NACK line Low and corrupting all non-zero read bytes
   (readback `[0x00,0x80,0x80,...]`). Fixed with `drive_at=255` (§2).
3. **Peer read-mode off-by-one:** the bit-drive state machine advanced past the
   final byte (`rbyte<ntot-1` where `rbyte<ntot` is correct); the final byte was
   never driven. Fixed.
4. **Peer one-shot stretch:** the stretch condition re-fired on the second host
   run of s10 (holding SCL Low for 200000t into the recovery run). Fixed with a
   latched one-shot.
5. **Checker:** WAITEND `reason` is displayed hex (`%02x`); comparisons coerced.
   NACK-slot window model refined (59t, not 57t: the PHASE-entry fetch costs 21t,
   not 19t). 2-byte programs' final byte has no ACK slot (dw+19 count = n−1).

## 8. Artifacts and hashes

- `rtl/g303_nibble_host.sv` — B16 host wrapper (sha256 `08699ef5ec52...`)
- `rtl/dut/g2_ac_pins.sv` — `00c2aee19a1d...`
- `rtl/dut/g2_ac_scalar_decode.sv` — `a7c3c95166c8...`
- `rtl/dut/g2_ac_serial_payload.sv` — `647f631c7a39...`
- `rtl/dut/g2_c128.sv` — `1ff81bd578b7...`
- `rtl/dut/g2_record_fetch.sv` — `197b805d23d8...`
- `tb/gen_tb_g403.py`, `tb/build_g403.py`, `tb/run_g403.py`, `tb/check_g403.py`
- `scenarios/*.json` (10), `tools/goldens/*` (8 programs + images),
  `out/<scenario>/{verdict.json,native.log,trace.vcd,tb.sv,scenario.json}`
- `manifest.sha256` — full evidence manifest (VCDs included, `*.vvp` excluded)

## 9. Limitations and notes

1. **RX ring readback depth:** 16 bytes per run (the B16 RX ring depth); longer
   reads require multiple host runs (the s10 pattern) — consistent with the
   G4.01/G4.02 transfer budget.
2. **NACK is passive:** the DUT NACKs by holding SDA released; there is no active
   NACK drive (open-drain cannot drive High). A slave that also releases its
   response at NACK would see a floating line — real I2C slaves keep the ACK
   response held; the peer here does.
3. **Stretch is peer-modeled:** the DUT's WAIT row parks on SCL High; stretch
   duration is enforced by the peer (one-shot) and the DUT's LIMITABS policy
   (s7/s10) — both sides of the contract are exercised.
4. **VCD debug capture** uses the stock iverilog `$dumpfile`/`$dumpvars`
   (waveform-only; no HDL-internal probes beyond the dumped hierarchy).
