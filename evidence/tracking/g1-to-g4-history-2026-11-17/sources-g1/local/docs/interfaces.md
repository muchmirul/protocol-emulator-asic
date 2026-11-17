# G1.03 — Host, pin and external-component contract

> **Owner approval — 2026-10-16:** G1 is approved as a **provisional baseline for G2**.
> See [g1-approval.md](g1-approval.md) for the questionnaire decisions and conditions.
> Resource targets are temporary; detailed timing/electrical/interface proposals
> remain assumptions to test. Material changes need owner review. Pending-approval
> wording in the earlier review text below is historical, not the current status.
> This approval is not hardware verification or public-release permission.

Revision 0.1, 2026-10-16. Specification proposal for parent integration and G1 review; not implemented or hardware-verified. G1.01 scope is owner-approved according to the current task instruction. The original repository scope snapshot is dated history; its current package header records the owner approval and preserves the original evidence. REQ-002/003/004/006/008/012/013/014/019/020 are the principal links.

## 1. Decisions, authority and reasoning

1. **Reserve a synchronous four-bit host path and all eight bidirectional pins for programmable protocols.** Four input data wires, ready/valid, and a dedicated STOP fit within the existing budget without multiplexing the protocol pins. The interface is a project engineering choice, not an organizer protocol requirement.
2. **Preload, commit, arm, then execute; no host payload transfer during RUN.** A local MCU/FPGA adapter generates the system clock and handles every host edge. A user PC may prepare images and issue adapter requests, but is not the hard-real-time service agent. No refill interrupt, indefinite streaming, or host/core concurrent data-memory arbitration is promised.
3. **Transport architecture-specific opaque bytes, not a selected ISA.** Candidates expose a discoverable 128–256-byte program-image capacity; transport bounds are 256 bytes. A distinct architecture ID and image-format revision prevent accidental cross-candidate use. G2 must define each candidate's encoding and entry-boundary validator. G1 does not prescribe instruction widths or dedicated UART/SPI/I2C executors.
4. **Separate 16-byte TX and 16-byte RX storage and validity lengths.** These bound storage, not every workload's legal transaction shape. G1.02 defines the legal UART/SPI/I2C workload lengths. New protocols remain possible through different programs/configuration on identical silicon, within these same finite resources and timing/electrical limits.
5. **Make STOP independent of frame parsing and execution.** A damaged host frame or stalled program cannot prevent a synchronous STOP. Asynchronous reset provides a separate control path, subject to its physical reset/pad qualification.
6. **Use frame CRC plus explicit image commit.** These detect accidental corruption and incomplete loads without resetting every RAM word. CRC is not authentication or proof that a program is safe or correct. Checked execution bounds and output-policy enforcement are still required.

Source authority: Jane Street, *Can you design a chip? Announcing the protocol emulator ASIC competition*, 2026-09-10, sections “The challenge,” “The rules,” “How much fits?”, public source https://blog.janestreet.com/protocol-emulator-asic-competition/ (repository G0 snapshot inspected). It requires post-fabrication flexibility within timing/I/O constraints, not this host format or clock. D02 rev0.1, sections “I/O budget and safety,” “Contract template,” and “Baseline approval blockers”; D07 rev0.1 “Review policy”/“Change request fields”; D09 rev0.1 “Source authority”/“No false assurance.” The 8/8/8 plus clock/reset rule and reset/deselection policy are retained from the source register's organizer FAQ dated 2026-10-10; the original private email was not reread. The frozen G0 wrapper corroborates digital port widths and active-high `uio_oe`, not pad voltage or timing. No private mailbox link is published.

## 2. Complete pin map

`ui_in` and `uo_out` are permanently the host interface. The host never drives `uo_out`. The host does not connect its push-pull drivers to `uio` during an active workload.

| Pin | Owner and meaning | Reset/inactive value |
|---|---|---|
| `ui_in[0]` | Host request nibble bit 0 | Host drives 0 |
| `ui_in[1]` | Host request nibble bit 1 | Host drives 0 |
| `ui_in[2]` | Host request nibble bit 2 | Host drives 0 |
| `ui_in[3]` | Host request nibble bit 3 | Host drives 0 |
| `ui_in[4]` | `H_VALID`: host has request nibble | Host drives 0 |
| `ui_in[5]` | `R_READY`: host accepts response nibble | Host drives 0 |
| `ui_in[6]` | `STOP`: active-high synchronous stop/link resynchronization level | Host drives 0; assert to abort |
| `ui_in[7]` | Reserved; host shall drive 0; ignored by revision 1 receiver | 0 |
| `uo_out[0]` | Response nibble bit 0 | 0 when `R_VALID=0` |
| `uo_out[1]` | Response nibble bit 1 | 0 when `R_VALID=0` |
| `uo_out[2]` | Response nibble bit 2 | 0 when `R_VALID=0` |
| `uo_out[3]` | Response nibble bit 3 | 0 when `R_VALID=0` |
| `uo_out[4]` | `H_READY`: device can accept a request nibble | 0 in reset/STOP/link-blocked |
| `uo_out[5]` | `R_VALID`: stable response nibble available | 0 in reset/STOP/link-blocked |
| `uo_out[6]` | `RUNNING`: live execution-state indication | 0 except RUN |
| `uo_out[7]` | `ALERT`: execution FAULT or sticky host error or blocked link | 0 on reset |
| `uio[0]` | Generic protocol pin P0; baseline UART TX / SPI SCLK / I2C SCL | OE=0, internal output value=0 |
| `uio[1]` | Generic P1; UART RX / SPI MOSI / I2C SDA | OE=0, value=0 |
| `uio[2]` | Generic P2; UART reserved / SPI MISO / I2C reserved | OE=0, value=0 |
| `uio[3]` | Generic P3; UART reserved / SPI CS_n / I2C reserved | OE=0, value=0 |
| `uio[4]` | Generic P4; reserved in all baseline workloads | OE=0, value=0 |
| `uio[5]` | Generic P5; reserved in all baseline workloads | OE=0, value=0 |
| `uio[6]` | Generic P6; reserved in all baseline workloads | OE=0, value=0 |
| `uio[7]` | Generic P7; reserved in all baseline workloads | OE=0, value=0 |
| `clk` | Adapter-supplied continuous system clock | External responsibility |
| `rst_n` | External active-low reset | Assert before initial use/reselection |
| `ena` | Platform selection signal, not an extra user pin | When low, outputs released and session invalid |

Budget: eight dedicated inputs, eight dedicated outputs, eight bidirectional pins; clock/reset separate. `uio_in/out/oe` are three internal vectors for the same eight pads, not 24 extra pads. Baseline-reserved protocol pins are not permanently disabled: a later image can use P0–P7 through the generic policy below. Future protocols do not acquire more host pins, analog capabilities, simultaneous instances, or extra storage.

## 3. Clock and handshake contract

The selected exploration point is **20,000,000 Hz ±100 ppm**, not an achieved silicon frequency. A local synchronous adapter, rather than an asynchronous USB/PC interface, supplies `clk`, request data, `H_VALID`, `R_READY`, and STOP. Do not place independent synchronizers on individual nibble bits: that would corrupt multibit coherence. Any USB/other-clock crossing belongs in the adapter.

Conditional package-level host budget for evaluation: input setup **10 ns**, input hold **5 ns** around each rising edge; device outputs valid within **15 ns** after their generating rising edge; clock high and low widths each **at least 20 ns**. Board delay/skew must fit these budgets. These are selected constraints to qualify, not existing pad measurements. Pad supply, input thresholds, propagation delay, output drive and loading remain unknown; the external-speed claim is conditional until template/PDK/pad and board evidence demonstrates these numbers. If qualification fails, reduce clock/rebudget through D07 review; do not relabel a failed target as passing.

At rising edge `k`, a request nibble transfers exactly when the pre-edge `H_VALID && H_READY` are 1, and a response nibble transfers exactly when pre-edge `R_VALID && R_READY` are 1. Producer holds valid and data stable until a transfer; valid may remain high across consecutive transfers with the next nibble presented after the preceding edge. The receiver may pause between nibbles. No byte/nibble is transferred while either handshake term is zero. Each byte is **low nibble first**, then high nibble. Multibyte integers are **little-endian**. This host ordering does not change UART/SPI/I2C wire ordering.

One request may be outstanding. After its last nibble, `H_READY=0` until its response drains. `H_READY` rises no earlier than the cycle after the final response transfer. The device never interleaves responses. `R_VALID` and response data remain stable under backpressure. Request and response storage cannot race execution state. Invalid output data when `R_VALID=0` is driven to zero rather than exposing RAM.

A no-progress count starts after the first request nibble and resets on each accepted request nibble, or starts when a response becomes valid and resets on each accepted response nibble. **65,536 consecutive rising edges without progress** block the link. An idle parser with no partial frame has no timeout. A blocked link deasserts both ready/valid, sets sticky `LINK_TIMEOUT`, and accepts only physical STOP or reset. It does not guess a new frame boundary. A response timeout in START_PENDING cancels the pending start, invalidates image/arm, and enters STOPPED while the link stays blocked; no protocol OE is enabled. Physical STOP/reset is required to restore framing. An already running program is not stopped merely by host-link backpressure; it remains bounded by execution watchdog/physical STOP/reset.

After the last request nibble, first response-valid appears within **16 cycles** for discovery/status/begin/arm/read/recover/start/stop and ordinary rejected commands; **256 cycles** for WRITE_IMAGE; **512 cycles** for COMMIT. These are implementation requirements, not measured latencies. Image CRC is accumulated while ordered blocks are accepted, avoiding a fresh bit-serial 256-byte CRC pass at commit. No host command can wait indefinitely for the core or memory. An internal service overrun is an execution/control fault, releases protocol OEs, invalidates the image and reports `SERVICE_TIMEOUT` if the link remains usable. START does not execute until its complete success response has been accepted.

## 4. Frames, integrity and response codes

Request bytes: `OPCODE, LEN, PAYLOAD[LEN], CRC_LO, CRC_HI`. `LEN` is 0–24, excluding header and CRC. Response bytes: `OPCODE|0x80, LEN, STATUS, RESULT[LEN-1], CRC_LO, CRC_HI`, with 1–24 payload bytes. Both CRCs cover opcode, length and payload in that byte order; CRC bytes are excluded.

CRC parameters: 16-bit register initialized `0xFFFF`; polynomial `0x1021`; input bytes processed most-significant bit first; no input/output reflection; final XOR `0x0000`. A common check vector is ASCII `123456789` → `0x29B1`. The image CRC uses the same algorithm over the declared image bytes only. The BEGIN frame CRC protects its metadata. Neither checksum authenticates the host or proves instruction semantics; undetected CRC collisions and post-commit memory corruption remain outside integrity guarantees.

A sane-length frame is fully received and CRC-checked before any mutation. A bad frame CRC causes a `BAD_CRC` response and no command action. Invalid `LEN>24` blocks the link immediately (`BAD_LENGTH`); it cannot be safely skipped without an accepted frame boundary, so no response is promised. A valid CRC but wrong command-specific length returns `BAD_LENGTH` without mutation. Invalid commands are not partially applied. Validity and accepted-byte counters, not RAM reset contents, control all accesses.

| STATUS | Meaning |
|---|---|
| `0x00` | OK |
| `0x01` | BAD_OPCODE |
| `0x02` | BAD_LENGTH |
| `0x03` | BAD_CRC |
| `0x04` | BAD_STATE |
| `0x05` | RANGE |
| `0x06` | BAD_ARCH_OR_VERSION |
| `0x07` | INCOMPLETE |
| `0x08` | IMAGE_CRC |
| `0x09` | BAD_ENTRY |
| `0x0A` | BAD_PIN_POLICY |
| `0x0B` | BUSY_RUN |
| `0x0C` | NOT_ARMED |
| `0x0D` | BAD_START_KEY |
| `0x0E` | LINK_TIMEOUT or SERVICE_TIMEOUT (distinguished in status reason) |
| `0x0F` | NO_DATA |

The first nonzero host error is sticky until RECOVER/reset/physical STOP; each response still identifies that request's own error. Reserved values are rejected, not alternative executable modes. Error priority is specified in G1.06. Host retries are **not automatically idempotent**: if the response is lost, issue STOP/recover/reload instead of blindly replaying a mutating request. No transaction-ID/replay cache is required.

## 5. Exact command set

Lengths below exclude the outer framing. State names and priorities are defined in G1.06.

| Opcode | Request payload | Preconditions and action |
|---|---|---|
| `0x00 DISCOVER` | none (`LEN=0`) | Any non-reset/non-blocked state, including RUN. Returns 24-byte capability payload below. No image required. |
| `0x01 STATUS` | none | Any non-reset/non-blocked state. Returns one coherent snapshot below. |
| `0x02 RECOVER` | none | Not RUN or pending START. Releases all protocol OEs; sets EMPTY; clears image validity, TX arm/counts, RX count/partial flag, parser errors and execution reason. Does not erase RAM. This deliberately discards unread results. |
| `0x10 BEGIN_IMAGE` | 13-byte envelope below | EMPTY, LOAD, READY, DONE or STOPPED, with no sticky host error. A valid BEGIN immediately invalidates the old image, clears TX/RX valid lengths, stores metadata, starts CRC and enters LOAD at offset 0. Replacing a partial load is permitted. In FAULT, RECOVER/reset is required first. |
| `0x11 WRITE_IMAGE` | offset `u16`, 1–16 image bytes (`LEN=3..18`) | LOAD only. Offset must equal the next unwritten byte and the entire block must fit declared length and physical capacity. CRC-verified block is written atomically before OK; update length and incremental CRC only on success. Reject duplicate, skipped, wrapped or excess ranges. |
| `0x12 COMMIT` | none | LOAD only. Require exact declared byte count, image CRC match, supported architecture/version, valid entry boundary and pin policy. Success sets image-valid and READY. Failure never enables execution; host RECOVER/reload is the recovery path. |
| `0x20 ARM_DATA` | TX count `u8`, RX capacity `u8`, TX bytes (`LEN=2+TX count`) | READY or DONE, valid image and no sticky host error. Both counts 0–16. Writes only supplied TX bytes, sets initialized TX count, clears consumed/RX counts and prior terminal result, and sets one-shot `tx_armed`; enters READY. This explicitly discards previous RX results. Zero TX is still explicitly armed; both counts zero permit future pin-only workloads, not an indefinite stream. |
| `0x21 START` | exactly `C3 3C` | READY, image-valid, armed, clean host state. Validate all guards; form OK response and enter START_PENDING with all protocol OEs off. Transition to RUN **on acceptance of the last success-response nibble**, consuming the arm flag. No earlier execution is allowed. Timeout/STOP/reset before that edge cancels start; host must rearm/reload as specified in G1.06. A corrupt response detected only after final-nibble acceptance cannot retroactively undo RUN; host must immediately assert physical STOP/reset. |
| `0x22 READ_RX` | offset `u8`, count `u8` | DONE, STOPPED or FAULT only; count 1–16 and offset+count ≤ initialized RX count. Returns OK plus requested complete bytes; nondestructive. No RUN read or uninitialized tail exposure. Zero available bytes yields NO_DATA. |
| `0x7F STOP` | none | Any usable link state, including RUN/LOAD. On successful frame acceptance, stop/release/invalidate just like physical STOP; return OK. Cannot bypass a stuck parser, so physical STOP remains mandatory. |

During RUN, only DISCOVER, STATUS and framed STOP are allowed; other well-framed commands return BUSY_RUN without changing the running image, buffers or pins. Host status service shall not stall core execution or steal timing-critical storage cycles. This can use separate control registers or another proved mechanism, not an assumed free memory port.

### BEGIN_IMAGE envelope (13 bytes)

Offsets: `[0:1] architecture_id u16`, `[2] image_format_revision u8`, `[3:4] image_length u16`, `[5:6] entry_byte_offset u16`, `[7:8] image_crc u16`, `[9] drive_allow_mask`, `[10] open_drain_mask`, `[11] initial_oe_mask`, `[12] initial_output_value`.

Length is 1..reported capacity; transport never accepts >256. Entry is an offset into the image, less than image length and aligned to a valid execution entry according to the discovered image format. G2 candidate definitions must specify which byte ranges are executable and how entry validity is checked; an ISA is not selected here. Commit is not a promise of static proof of all branches. At runtime, instruction fetch/operand/range/opcode checks must prevent illegal side effects before they occur. Each RUN starts at the declared entry with execution control, private registers/flags and consumed/RX counters in the image-format-defined deterministic initial state (zero unless explicitly versioned otherwise). Prior runs cannot supply hidden retained operands. This resets small execution state, not RAM contents.

`open_drain_mask` and `initial_oe_mask` must be subsets of `drive_allow_mask`; initial output values outside the allowed mask and all initial open-drain output values must be zero. For open-drain bits, any enabled output must drive **zero**, never high. All initial values and OEs take effect atomically on RUN entry. At runtime, attempted OE outside the allow mask or attempted driven-high open-drain output causes a fault **before** that update reaches the pad. Direction/value changes within policy remain programmable; inputs remain observable regardless of output policy.

There is no protocol-ID field or UART/SPI/I2C hardware dispatcher. The baseline examples use these masks: UART TX `allow=01, OD=00, initial_OE=01, initial_value=01`; UART RX `allow=00, initial_OE=00, initial_value=00`; SPI controller `allow=0B, OD=00, initial_OE=0B, initial_value=08|CPOL`; I2C `allow=03, OD=03, initial_OE=00, initial_value=00`. Other pin programs can use other valid masks on unchanged silicon. This is a host/safety envelope, not an instruction-set definition.

### DISCOVER payload (24 bytes, including STATUS)

`[0] OK; [1] wire_revision=1; [2:3] architecture_id; [4] image_format_revision; [5:6] image_capacity; [7] TX_capacity=16; [8] RX_capacity=16; [9] max_frame_payload=24; [10:13] nominal_clock_hz=20000000; [14:17] run_watchdog_cycles=2000000; [18:19] short_wait_timeout_cycles=22000; [20:23] host_gap_timeout_cycles=65536`.

Architecture ID and image revision are compile-time candidate identifiers recorded with the generated image, never guessed from filename. The transport revision stays 1 across candidates. Image capacity is immutable per hardware build, never changed post-fabrication to pass a larger workload. A 128-byte candidate rejects a 129-byte image even though the transport can carry it.

PEER_NACK reports only a terminal reason in this wire revision. No NACK
address/phase/byte index is exported; consumed TX count must not be interpreted
as such an index. Independent waveform checkers still verify which ACK failed.

### STATUS payload (17 bytes, including STATUS)

`[0] OK; [1] state; [2] flags; [3] execution_reason; [4] sticky_host_error; [5:6] committed_or_loading_image_length; [7:8] accepted_image_bytes; [9] initialized_TX_count; [10] consumed_TX_count; [11] armed_RX_capacity; [12] initialized_RX_count; [13:16] elapsed_RUN_cycles`.

Flags: bit0 image-valid, bit1 tx-armed, bit2 sticky-host-error-present, bit3 partial-RX; other bits zero. Counts without initialized metadata are zero, not RAM-derived. STOPPED/FAULT retain documented last-run counts for diagnostics even when image-valid is zero; counts do not grant execution permission. A snapshot is captured at the command-dispatch edge after that edge's higher-priority reset/stop/fault/completion transition, then held until fully consumed. RUN may continue while the response is drained; the complete reply describes that one snapshot, not a mixture of times. `RUNNING` is live and can differ from the old snapshot. READ_RX is off-RUN and returns only immutable complete-prefix data.

## 6. Sequence and service limits

1. Connect one selected fixture, a compatible synchronous adapter, supply/ground, and required pulls; prevent other devices from driving protocol outputs. Assert reset on every initial selection/reselection or uncertain session.
2. Release reset with clock present; wait the specified reset-release interval, DISCOVER, then STATUS. Reject incompatible wire/image formats before loading.
3. BEGIN_IMAGE, ordered WRITE_IMAGE blocks, COMMIT. Check each response. Never START after an ambiguous/lost response: STOP/RECOVER/reload instead.
4. ARM_DATA supplies the entire finite TX input and RX bound. START with key; consume its full response. Only then use RUNNING to coordinate an external source such as the UART sender.
5. During RUN the adapter must keep clock running and STOP/reset available, but need not service bytes to sustain the workload. STATUS is optional. No RX/TX read/write/refresh traffic overlaps execution.
6. On DONE, read the initialized RX prefix and terminal reason. An accepted ARM_DATA explicitly discards prior data and allows another finite run of the same valid image. To change image/pin policy, BEGIN only while stopped. On FAULT/STOP, inspect available partial results if wanted, RECOVER and reload.

Storage: image capacity 128–256 bytes; TX16; RX16; at most24 request-payload staging bytes plus at most24 response-snapshot bytes, control metadata and counters. Request/reply storage can share space only after proving nonoverlap and coherent results. Do not charge this overhead to an imaginary extra image capacity. No program readback, bulk external RAM, continuous stream, host command queue, cryptographic trust or concurrent protocols are required.

At one nibble per clock, N request bytes require 2N accepted edges; pauses add directly. A maximum frame has 28 bytes including overhead (56 nibbles). Host no-progress service bound is 65,536 cycles ≈3.2768 ms nominal; this is a local adapter bound, not a PC scheduling promise. A malicious or faulty adapter may hold an idle session indefinitely, but cannot make an executing program exceed its independent watchdog while clock runs. No bandwidth or end-to-end completion claim assumes unbounded host pauses.

## 7. External components and electrical limits

Required: supported power/decoupling and common ground; a source-synchronous clock/host adapter with the above timing; reset control; only one enabled protocol fixture; compatible logic-level peers. Add suitable level translators whenever supplies/thresholds are incompatible. A UART logic-level fixture is **not RS-232** and shall not connect to bipolar RS-232 voltage without a transceiver. A SPI peer must meet the G1.02 selected-device timing/load contract in all claimed modes; this report does not substitute another peer. I2C requires pull-ups on both SDA/SCL to a qualified pad-compatible supply and an allowed bus load. Sink current, low voltage, rise time and level-shifter behavior must be checked; no pad-tolerant-to-any-voltage assumption is allowed.

Safe passive behavior requires an external weak pull-up on UART TX and SPI CS_n; SPI SCLK may be pulled to the fixture's selected CPOL and MOSI weakly pulled low when released. These pulls are fixture configurations, not simultaneously connected universal values: P0 is multiplexed between UART TX, SPI SCLK and I2C SCL. Choose resistance using confirmed pad/peer leakage, sink/drive and load data; exact resistor BOM is an electrical-qualification follow-up, not silently a proven value. I2C resistor/load inequalities and target numeric fixture are in G1.02. Avoid contention between mixed fixtures. Reserved baseline pins remain disconnected or safely biased and OE=0.

All protocol directions are released in RESET, EMPTY, LOAD, READY, START_PENDING, STOPPED and FAULT. DONE is released after the image completes the required protocol terminal waveform. Release is electrically safe with the stated fixture; it does not repair a half-written peripheral register or guarantee a legal STOP after an emergency interruption. External devices may require their own reset/reinitialization.

## 8. Acceptance obligations and remaining qualification

Document-level decisions close pin allocation, framing, image/entry transport, service bounds and finite buffer policy without choosing an ISA. G2 must demonstrate candidate encoding, entry validator, dynamic bounds, pin policy, always-serviceable STOP, bounded host execution and independent watchdog within total area/storage cost. Verification obligations include every opcode and state; nibble stalls; CRC/length/offset/architecture failures; 128/256 capacity endpoints; last-nibble START; STOP/reset during every phase; coherent RUN STATUS; immutable image/buffers during RUN; RX prefix/tail validity; open-drain never-high; one-active-instance switching; and reset/reselection/reload.

These are planned checks, not pass results. Unknown electrical pad data, actual timing closure, architecture IDs/image encoding, memory implementation and measured capacities are explicit G2/physical outputs, not unspecified host/fault behavior. All newly selected constants in this report are proposals for the G1 baseline and were coordinated with the parent; no tracked RTL/config/test constant was edited. Self-review/AI assistance is not independent certification. ChipSim combined source/waveform review can later inspect an implementation but is not specification authority.
