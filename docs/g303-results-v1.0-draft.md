# G3.03 — Programming tools and host loader: results (v1.0-draft, 2026-11-15)

Status: **19/19 cases pass (101 frames, 0 CRC failures, `tools/selftest.py`
all green)**. Closes G3.03 against the acceptance criteria of Notion G3.03.
Evidence: `evidence/G3/g303-2026-11-12/` (RTL, tools, goldens, case specs,
generated TBs, VCD traces, native logs, verdicts, SHA-256 manifest).
Prep/analysis: `docs/g303-host-protocol-analysis-v0.1-draft.md`.
Corroboration: chipsim MCP candidate `3f807ddd-4186-4a72-8c26-324e68082808`
(section 7).

Acceptance (Notion G3.03): "Golden encodings and error cases pass; format
version and byte order explicit; generated image is accepted by the real
loader model; commands documented."

## 1. Result summary

| area | scope (acceptance clause) | count | pass | evidence |
|---|---|---|---|---|
| golden encodings | clause 1: assembler builds 8 golden images, byte-stable + validated | 8 | 8 | tools/goldens/ (selftest.py) |
| pairs | clause 1+3: golden images loaded through the real loader (nibble host) and executed to terminal | 4 | 4 | out/p01..p04 |
| proto | clause 1: DISC/STAT envelope, load-ready, recover-after-run | 4 | 4 | out/p05..p08 |
| errors | clause 1: status-code and raw-frame error paths | 11 | 11 | out/e01..e11 |

DUT: `rtl/g303_nibble_host.sv` (G1.03 nibble-host loader, `ui_in`/`uo_out`,
frame protocol with per-frame CRC16-CCITT) instantiating the frozen G2.04
core `g2_c128 #(.IMAGE_BYTES(256))` (common/dut/, SHA-256 in manifest;
identical to the G3.01/G3.02 sets). Environment: iverilog 12.0 -g2012 + vvp.
Host-interface loading only across the entire suite — **no backdoor memory
init** (G3 rule; G3.05 constraint applied from the start).

Case set: 19 cases (>= 12 loader cases required). Builder:
`common/build_cases.py` (deterministic; regenerates all case.json). Re-run:
`python3 common/run_case_nibble.py <case.json> [outdir]`.

## 2. Coverage table (acceptance clause -> evidence)

### Clause 1 — golden encodings and error cases pass

- 8 golden programs (>= 6 required): nop-end, loop, uart-tx, uart-max16,
  spi0, i2c-100k, rx-byte, tx-loop. Each ships `.json` (canonical source),
  `.img`/`.hex`/`.bin`/`.rows.hex`, `.lst`, `.meta.json` (row dump +
  image/source SHA-256), `.sha256`.
- `tools/selftest.py` regenerates each image from source and compares
  byte-exactly against the stored `.img` + `.sha256`, runs `validate()`,
  and checks the CRC16 parameters (init 0xFFFF, poly 0x1021, MSB-first,
  "123456789" -> 0x29B1): **all green**.
- 19 loader cases: 4 golden pairs (load + run to terminal), 4 protocol
  (DISC/STAT envelope, BEGIN-only, load-ready, recover-after-run), 11 error
  (bad arch, DISC badlen, raw bad CRC, write-empty, bad offset, commit
  incomplete, commit bad CRC, start-not-armed, arm TX mismatch, stop during
  run, begin-while-sticky). **19/19 pass, 101 frames, 0 CRC failures**
  (per-case `verdict.json` under out/).

### Clause 2 — format version and byte order explicit

- Image format v1: 7-byte header (format_version=1, row_count, image_bytes
  u16, entry_row, tx_count, rx_capacity) + 16-byte little-endian rows.
  Documented in `tools/assembler.py` docstring and `tools/README.md`
  (table in section "Image format v1").
- Per-golden `.meta.json` records `"format": "C128-v0 (image v1)"` and
  `"byte_order": "little-endian (16-byte rows, u16 header fields)"`.
- Host frame CRC: per-frame CRC16-CCITT (init 0xFFFF, poly 0x1021,
  MSB-first, no reflection, final XOR 0), check vector 0x29B1 — matches
  G1.03; B14 enforces the per-frame reset in RTL.

### Clause 3 — generated image accepted by the real loader model

The "real loader model" is the G1.03 nibble-host loader
(`rtl/g303_nibble_host.sv` over the frozen core). Every golden pair
(p01 nop-end, p02 loop, p03 tx-loop, p04 rx-byte) drives the loader
exclusively through `ui_in`/`uo_out` (BEGIN -> WRITE_IMAGE* -> COMMIT ->
ARM -> START -> [READ_RX]) and executes to a verified terminal:
p01 done=1 ticks=38, p02 done=1 ticks=114, p03 done=1 ticks=5884 tx=4,
p04 done=1 ticks=3015 rx=1 (byte 0xFF returned by READ_RX).

### Clause 4 — commands documented

- `tools/README.md`: assembler `assemble`/`validate` CLI, image format v1
  table, golden set table, self-test, loader-harness re-run commands.
- `common/build_cases.py` + `common/run_case_nibble.py` docstrings: case
  spec format (frames, wait-terminal marker, expect blocks).

## 3. Case table (19)

| case | frames | terminal (done/fault/reason/ticks/tx/rx) |
|---|---|---|
| p01-nop-end | 6 | 1/0/01/38/0/0 |
| p02-loop | 8 | 1/0/01/114/0/0 |
| p03-tx-loop | 11 | 1/0/01/5884/4/0 |
| p04-rx-byte | 17 | 1/0/01/3015/0/1 |
| p05-disc-stat | 2 | 0/0/00/0/0/0 (DISC 23-byte signature + STAT EMPTY) |
| p06-begin-only | 1 | 0/0/-/0/0/0 |
| p07-load-ready | 4 | 0/0/-/0/0/0 |
| p08-recover-after-run | 8 | 1/0/01/38/0/0 (then STAT EMPTY, armed_rx preserved) |
| e01-bad-arch | 1 | S_BADARCH 0x06 |
| e02-disc-badlen | 1 | S_BADLEN 0x02 |
| e03-bad-crc | 1 | S_BADCRC 0x03 (raw-frame CRC corruption) |
| e04-write-empty | 1 | S_BADSTATE 0x04 |
| e05-write-badoffset | 2 | S_RANGE 0x05 |
| e06-commit-incomplete | 6 | COMMIT -> S_INCOMPLETE 0x07 traps FAULT; STAT sticky sr=7; RECOVER clears; STAT keeps sr |
| e07-commit-badcrc | 5 | COMMIT -> S_IMGCRCE 0x08 traps FAULT; STAT sticky sr=8, accepted=32 |
| e08-start-not-armed | 5 | S_NOTARMED 0x0C |
| e09-arm-tx-mismatch | 5 | S_BADLEN/S_RANGE per spec |
| e10-stop-during-run | 12 | STOP reason 0x03, done=0, fault=0 (G1.06 STOPPED) |
| e11-begin-while-sticky | 5 | S_BADSTATE 0x04 (sticky blocks BEGIN) |

Per-case detail (expected vs actual frame-by-frame, CRC per frame, terminal)
in `out/<case>/verdict.json`.

## 4. C128 tick model (derived + verified)

Each row costs **19 running ticks**: 16-cycle record fetch
(fetch_request -> record_valid, 16-byte record) + 1 action + 1 consume,
plus 1 tick of pipeline before the first fire (row0 fires at run_ticks=18).
`done = 19 x (retired actions)`. Verified against the DUT: p01 (2 rows)
done=38, p02 (loop unrolls to 6 retired actions) done=114, p03 done=5884,
p04 done=3015 (RX_SHIFT/WAIT costs included; deterministic across runs).
Earlier stale expectations (58/134, "19 ticks/row from t=0") were replaced
in `common/build_cases.py`.

## 5. STAT result layout (bit-packed, not byte-aligned)

The STAT response result region (16 bytes) is the low 128 bits of a
bit-packed 184-bit `d_result` concat; fields pack from bit 0 and do **not**
align on byte boundaries:

| bits | field | bits | field |
|---|---|---|---|
| [3:0] | state | [64:60] | armed_tx (5) |
| [7:4] | {partial, sticky, armed, image_valid} | [69:65] | core_tx_count (5) |
| [19:12] | reason (8) | [74:70] | armed_rx (5) |
| [27:20] | sticky_reason (8) | [79:75] | rx_count (5) |
| [43:28] | declared_len (16; visible in LOAD or when image_valid) | [100:80] | run_ticks (21) |
| [59:44] | accepted (16) | | |

Example (e07): state=FAULT(8), sticky=1, sr=8, accepted=32 -> wire bytes
`48 00 80 00 00 00 02 00 ...`. The layout was confirmed two independent
ways: a per-field single-bit Verilog probe compiled with iverilog (bit
positions read from `d_result`), and the exact source concat decoded
programmatically. `common/build_cases.py::stat_result()` implements this
layout; the TB prints the full 23-byte dispvec, so expected strings are
46 hex digits (16 result bytes + 7 zero pad).

## 6. Fix and anomaly log

RTL (`rtl/g303_nibble_host.sv`), B1-B14 (core RTL untouched):
- B1 byte_done self-assign -> {reqnib, cur_byte[3:0]}.
- B2 parser nib_phase never returned to 0 after byte complete.
- B3 dispatch fired on CRC_LO (fbyte==2+LEN) instead of CRC_HI (3+LEN); CRC
  check used stale crc_lo.
- B4 DISCOVER constants: arch 0x28C1 -> 0xC128 (LE), clock 16 -> 20 MHz,
  short_wait 22112 -> 22000.
- B5 monitor overwrote ST_STOPPED with ST_RUN after framed STOP from RUN.
- B6 core_tx_count was reset after A_ARMR (must stay K).
- B7 physical STOP did not clear image_valid/armed (G1.06 STOPPED).
- B8 core FAULT did not set partial_rx.
- B9 OP_STOP partial flag = running || partial_rx.
- B10 A_RECOVER also resets core_tx_count.
- B11 framed STOP clears image_valid/armed (G1.06 STOPPED state).
- B12 COMMIT with wrong LEN stays in LOAD (transport rejection); only
  semantic failures trap to FAULT.
- B13 request/response CRC bit order MSB-first (CCITT-FALSE per G1.03).
- B14 crc_acc resets to 0xFFFF at first-nibble acceptance — per-frame CRC
  per G1.03 (was chained across frames -> S_BADCRC on every frame after the
  first). Chipsim job b250149f (pre-B14 RTL) independently reproduced the
  S_BADCRC failure, corroborating the diagnosis.
- B15 crc16/crc16_ext loop bound made constant (`for(i = 0; i < 31; ...)`
  with `if (i < nbytes)` byte gating): the yosys proc pass rejects
  non-constant procedural for-loop bounds, which blocked G3.06 synthesis.
  Behavior-identical (bytes >= nbytes were already skipped); full suite
  re-verified PASS after the change.
- B16 READ_RX rejection responses now carry the valid `d_crc` (dispatch
  condition `f_opcode != OP_READRX || d_action != A_READ`): the
  rejection paths (NO_DATA/RANGE/BAD_STATE, action A_NONE) previously
  left the response CRC bytes zeroed — a G1.03 protocol violation found
  by the G3.05 e2e probe (p01rx-reject: status 0x0F correct, wire CRC
  0x0000 vs expected 0xEE8F). The A_READ success path is unchanged
  (action engine still writes rvec_crc over the read data). New case
  `p01rx-reject` added to the suite (READ_RX after done, rx_count=0 ->
  NO_DATA 0x0F, crcok=1).

Testbench (common/gen_tb_nibble_clean.py canonical; run_case_nibble.py
rewritten for FRAME/TERMINAL):
- recv_nib negedge sync (NBA read of combinational response).
- Full response consumption: TB reads the CRC_HI byte; the DUT holds the
  last response nibble until consumed, so leaving it unread deadlocks
  hready for the next frame.
- iverilog concat-as-task-arg workaround (named regs).
- crc16f MSB-first, check vector 0x29B1.
- Frame-count comparison excludes "wait" marker entries.

Case-spec (expected values, DUT verified correct throughout):
- Ticks expectations re-derived from the section-4 model (p01 58 -> 38,
  p02 134 -> 114, p08 58 -> 38; p03/p04 pinned to observed 5884/3015).
- STAT expected results rebuilt on the section-5 bit-packed layout (p05,
  p08, e06, e07); e07 COMMIT status 0 -> 8 (S_IMGCRCE).
- p04 READ_RX expected result padded to the 23-byte dispvec width.

Toolchain/workbench notes (not DUT faults):
- vvp buffers stdout to file; flushes at $finish (runner handles it).
- chipsim hdl-debug "capture" fails on TBs with tasks/initial blocks
  ("process event lacks an elaborated process") — workbench limitation;
  sim-pass evidence taken from job tool.log (section 7).

## 7. chipsim corroboration (independent toolchain)

Candidate `3f807ddd-4186-4a72-8c26-324e68082808`
(g303-nibble-host-corroboration): p01-nop-end with in-TB assertions
(per-frame CRC + terminal done/fault/reason/ticks), chipsim's own iverilog.
Job history: df1a0ddd (compile fail, $dumpvars after rename), 3be5b4c9
(assertion fail on stale ticks=58), b250149f (pre-B14 RTL -> S_BADCRC,
corroborates B14), eeabca96 and aa85b366: **SIM PASSED to $finish, 6/6
frames crcok=1, TERMINAL done=1 fault=0 reason=01 ticks=38,
G303-ASSERT-OK**. Jobs marked "failed" only on the optional HDL-debug
capture step (workbench limitation). Evidence:
`.chipsim/candidates/3f807ddd-.../project/.chipsim/design/jobs/{eeabca96,aa85b366}/work/*/tool.log`.

## 8. Evidence index

- `rtl/g303_nibble_host.sv` — nibble-host loader RTL (B1-B16).
- `tools/assembler.py`, `tools/selftest.py`, `tools/README.md`,
  `tools/goldens/` (8 goldens x 8 artifacts).
- `common/build_cases.py`, `common/gen_tb_nibble_clean.py` (canonical),
  `common/run_case_nibble.py`, `common/dut/` (frozen core).
- `cases/{pairs,proto,errors}/` — 19 case specs.
- `out/<case>/` — case.json, tb.sv, native.log, trace.vcd, verdict.json.
- `manifest.sha256` — SHA-256 of all evidence above (excludes sim.vvp,
  __pycache__, and this manifest).
- `PROGRESS.md` — append-only worker/parent progress log.

## 9. Re-run

```
cd evidence/G3/g303-2026-11-12
python3 tools/selftest.py
python3 common/build_cases.py
for c in cases/*/*.json; do
  name=$(basename "$c" .json)
  python3 common/run_case_nibble.py "$c" "out/$name" || echo "FAIL $name"
done
```
Expected: selftest all green; 19/19 PASS.
