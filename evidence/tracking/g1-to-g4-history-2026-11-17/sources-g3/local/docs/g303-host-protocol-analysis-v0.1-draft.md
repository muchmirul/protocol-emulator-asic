# G3.03 — Host protocol and programming-tool analysis (v0.1-draft, 2026-11-10)

Status: **draft, prepared pre-gate** (G3.03 depends on G3.01; the G2 gate
acceptance releases G3 work). Verified this session against the owner-approved
G1.03 host/pin contract (docs/interfaces.md rev 0.1, approved 2026-10-16),
G1.06 (docs/reset-recovery.md), the G2.05 experiment adapter
(tt_um_g2_c128_256.v), and the C128 core RTL.

Task: G3.03 — Implement programming tools and host loader. Acceptance (Notion):
"golden encodings and error cases pass; format version and byte order explicit;
generated image is accepted by the real loader model; commands documented."

## 1. G1.03 host protocol requirements (the target)

**Pin map (dedicated host path, revision 1):**

| pin | meaning |
|---|---|
| ui_in[0:3] | request nibble bits (host drives) |
| ui_in[4] | H_VALID (host has request nibble) |
| ui_in[5] | R_READY (host accepts response nibble) |
| ui_in[6] | STOP (active-high, synchronous stop / link resync) |
| ui_in[7] | reserved (host drives 0) |
| uo_out[0:3] | response nibble bits |
| uo_out[4] | H_READY (device accepts request nibble) |
| uo_out[5] | R_VALID (response nibble stable) |
| uo_out[6] | RUNNING (live execution indication) |
| uo_out[7] | ALERT (execution FAULT / sticky host error / blocked link) |

uio[0:7] are the eight protocol pins only (P0..P3 baseline UART/SPI/I2C;
P4..P7 reserved). clk/rst_n external; ena = platform selection (outputs
released + session invalid when low).

**Framing and integrity:** request `OPCODE, LEN, PAYLOAD[LEN], CRC_LO,
CRC_HI` (LEN 0-24); response `OPCODE|0x80, LEN, STATUS, RESULT[LEN-1],
CRC_LO, CRC_HI`. CRC16: init 0xFFFF, poly 0x1021, MSB-first, no reflection,
final XOR 0x0000; check vector ASCII "123456789" -> 0x29B1. Image CRC: same
algorithm over the declared image bytes, accumulated while ordered blocks are
accepted. A sane-length frame is fully CRC-checked before any mutation;
BAD_CRC -> no action; LEN>24 blocks the link (BAD_LENGTH, no response
promised); invalid commands never partially apply.

**Opcodes:** 0x00 DISCOVER (24B capability), 0x01 STATUS (17B snapshot),
0x02 RECOVER (not RUN/START_PENDING; releases OEs, sets EMPTY, clears
validity/counts/parser/reason, does not erase RAM), 0x10 BEGIN_IMAGE (13B
envelope), 0x11 WRITE_IMAGE (offset u16 + 1-16 bytes, strict sequential,
atomic CRC-verified write), 0x12 COMMIT (exact count + image CRC +
architecture/version + entry boundary + pin policy -> READY), 0x20 ARM_DATA
(TX count + RX capacity + TX bytes, one-shot arm), 0x21 START (payload
exactly C3 3C; START_PENDING; **RUN begins on acceptance of the last
success-response nibble**, arm consumed), 0x22 READ_RX (off-RUN,
nondestructive complete bytes), 0x7F STOP (any usable link state).

**Status codes:** 0x00 OK, 0x01 BAD_OPCODE, 0x02 BAD_LENGTH, 0x03 BAD_CRC,
0x04 BAD_STATE, 0x05 RANGE, 0x06 BAD_ARCH_OR_VERSION, 0x07 INCOMPLETE,
0x08 IMAGE_CRC, 0x09 BAD_ENTRY, 0x0A BAD_PIN_POLICY, 0x0B BUSY_RUN,
0x0C NOT_ARMED, 0x0D BAD_START_KEY, 0x0E LINK/SERVICE_TIMEOUT, 0x0F NO_DATA.
First nonzero host error sticky until RECOVER/reset/physical STOP.

**Response budgets:** 16 cycles (discover/status/begin/arm/read/recover/
start/stop and rejected commands), 256 (WRITE_IMAGE), 512 (COMMIT).

**Payload layouts:** DISCOVER 24B: [0]OK [1]wire_revision=1 [2:3]arch_id
[4]image_format_revision [5:6]image_capacity [7]TX_cap=16 [8]RX_cap=16
[9]max_frame_payload=24 [10:13]nominal_clock_hz=20000000 [14:17]
run_watchdog_cycles=2000000 [18:19]short_wait_timeout_cycles=22000 [20:23]
host_gap_timeout_cycles=65536. STATUS 17B: [0]OK [1]state [2]flags [3]
execution_reason [4]sticky_host_error [5:6]committed_or_loading_length
[7:8]accepted_bytes [9]initialized_TX [10]consumed_TX [11]armed_RX_cap
[12]initialized_RX [13:16]elapsed_RUN_cycles; flags bit0 image-valid, bit1
tx-armed, bit2 sticky-host-error, bit3 partial-RX. BEGIN_IMAGE 13B: [0:1]
architecture_id [2]image_format_revision [3:4]image_length [5:6]
entry_byte_offset [7:8]image_crc [9]drive_allow_mask [10]open_drain_mask
[11]initial_oe_mask [12]initial_output_value (open_drain and initial_oe
subsets of drive_allow; initial values outside allow mask and initial
open-drain values must be zero; all initial values/OEs take effect atomically
on RUN entry).

**Cross-checks (consistent, verified):** nominal_clock_hz 20 MHz = G2.06
baseline; run_watchdog_cycles 2,000,000 = 100 ms at 20 MHz = C128 watchdog
fault 0x10 threshold and G1.06's 100 ms run watchdog; short_wait_timeout
22,000 = 1.1 ms at 20 MHz = G1.06's 1.1 ms project limit.

## 2. G2.05 adapter as-is (experiment, not a G1.03 loader)

8-bit byte-strobe protocol: hwr = uio_in[4], command/data in ui_in, hrd =
uio_in[5], 8-byte rotating status readout on uo_out (byte0 {flt,dnr,rnr,
rjnw,fir,rxcnt}, byte1 reason, bytes 3-5 run_ticks, byte6 RX data), rvalid =
uio_out[6], fault = uio_out[7]. Commands 0x01-0x0D (CLEAR, IMAGE, TX, SEAL,
ARM, CNT_TX, CNT_RX, ENTRY, START, STOP, CFG0/1/2). No framing, no CRC, no
H_VALID/R_READY handshake, no status codes, no DISCOVER, no START key.
**Host control multiplexed onto uio[4:7]** — a direct deviation from the
G1.03 pin map (uio[4:7] are reserved protocol pins there).

## 3. Command mapping (G2.05 -> G1.03)

| G2.05 | G1.03 | delta |
|---|---|---|
| 0x01 CLEAR | 0x02 RECOVER | RECOVER = clear_execution semantics (verified: OEs released, validity/counts cleared, RAM kept) + EMPTY state + sticky-error clear |
| 0x02 IMAGE (byte writes) | 0x10 BEGIN_IMAGE + 0x11 WRITE_IMAGE | envelope (arch_id, format rev, length, entry, image CRC, 4 pin-policy masks); strict sequential offset; per-block CRC; atomic write |
| 0x04 SEAL | 0x12 COMMIT | adds image-CRC match, arch/version check, entry-boundary + pin-policy validation (BAD_ENTRY/BAD_PIN_POLICY/IMAGE_CRC/BAD_ARCH_OR_VERSION/INCOMPLETE) |
| 0x03 TX + 0x05 ARM | 0x20 ARM_DATA | merged: TX bytes + counts in one frame; one-shot arm; discards prior RX results |
| 0x09 START | 0x21 START | C3 3C key; START_PENDING; RUN on last success-response nibble acceptance; arm consumed |
| 0x0A STOP | 0x7F STOP | frame-level stop with OK response |
| 0x06 CNT_TX / 0x07 CNT_RX / 0x08 ENTRY | 0x01 STATUS / 0x22 READ_RX | snapshot instead of pokes; READ_RX off-RUN only |
| 0x0B/0x0C/0x0D CFG0/1/2 | BEGIN_IMAGE envelope bytes [9:12] | pin policy is image metadata, not separate commands |
| (none) | 0x00 DISCOVER | 24B capability (compile-time constants) |

## 4. Core-side support (C128, from the verified G2 baseline)

The core already exposes everything the loader needs at the command level:
begin_load, image_we (+address), seal, tx_we (+address), arm (+tx_count,
rx_capacity), start (+entry_row), stop, clear_execution; config inputs
initial_value/initial_oe/drive_allow/open_drain (re-applied at RUN entry);
status outputs running/done/fault/reason/consumed_tx/rx_count/run_ticks/
reject_now. G1.03 loader deltas are all adapter/tool level: nibble frame
parser, CRC16 engine, EMPTY/LOAD/READY/START_PENDING/RUN/DONE/STOPPED/FAULT
host state machine, sticky host error, response formatter with 16/256/512
cycle budgets, DISCOVER constants, START_PENDING response-acceptance
handshake, host-gap timeout (65,536 cycles).

## 5. G3.03 acceptance mapping

- **Golden encodings + error cases:** assembler (examples/g2-connected-model/
  candidate-c/assemble.py, G2.01) emits the image; G3.03 adds the envelope
  (architecture_id + image_format_revision + length + entry + image CRC +
  pin-policy masks) and golden vectors; error cases = the 15 non-OK status
  codes exercised through the frame path.
- **Format version + byte order explicit:** image_format_revision +
  architecture_id in BEGIN envelope and DISCOVER; CRC byte order (LO, HI);
  image byte order per the G2.07 operation/config contract (dir/literal
  rules, MSB-first stop-bit literal 0x80 convention).
- **Generated image accepted by the real loader model:** TB host model speaks
  G1.03 frames (nibble path) to the adapter RTL; the C128 core under the
  adapter executes; no backdoor (also the G3.05 acceptance constraint).
- **Commands documented:** this document + the G3.03 command reference.

## 6. Open questions for G3.03 (owner-visible where material)

1. Response budgets (16/256/512 cycles at 20 MHz) are implementation
   requirements — verify in the loader RTL, not just the TB model.
2. START's "RUN on last success-response nibble acceptance" requires the TB
   host to drain the response before execution may begin; the host model must
   implement the R_READY/H_VALID handshake faithfully (the G2.05 byte-strobe
   host does not).
3. host_gap_timeout (65,536 cycles = 3.28 ms) and the blocked-link semantics
   (BAD_LENGTH > 24 blocks the link; physical STOP required to restore
   framing) define the link-failure tests.
4. The G2.05 adapter's uio[4:7] host-control multiplex must be removed in the
   G3.03 loader (uio[0:7] protocol-only per G1.03); the G2.05 artifact stays
   as the G2 experiment record.
5. GAP-4 correction: G1.06's "0x00 RESET/UNSELECTED" is a **state code**
   (link state table), not a host opcode; the G1.03 opcode set above is the
   normative command set. The G3.02 analysis document's GAP-4 line should be
   read accordingly (correction applied in that document).
