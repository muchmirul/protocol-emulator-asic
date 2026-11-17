# Protocol Emulator — Operation/Configuration Contract (C128)

Version: **v1.0-draft** (G2.07 output; companion to
docs/architecture-spec-v1.0-draft.md)
Date: 2026-11-10
Status: draft — pending G2 gate acceptance. Post-baseline changes: REQ-025,
record impact + revalidation in docs/change-record.md and bump this version.

## 1. Signal set (top level, g2_c128)

Clock/reset: clk, clear_execution.
Host write: begin_load, image_we, image_address[7:0], image_data[7:0],
tx_we, tx_address[3:0], tx_data[7:0].
Sequencer: seal, arm, arm_tx_count[4:0], arm_rx_capacity[4:0], start,
entry_row[3:0].
Pin config (static, armed with the run): initial_value[7:0],
initial_oe[7:0], drive_allow[7:0], open_drain[7:0].
Wire input: observed_pins[7:0] (1 tick behind the physical pin, registered).
RX read: rx_re, rx_read_address[3:0], rx_read_data[7:0], rx_read_valid.
Pin output: pin_value[7:0], pin_oe[7:0].
Status: running, done, fault, reason[7:0], consumed_tx[4:0], rx_count[4:0],
run_ticks[20:0], reject_now, fire.

## 2. Operation sequence (one transfer)

1. **clear** (optional, after fault/recovery): assert clear_execution for one
   cycle.
2. **begin_load**: begin_load=1 for one cycle. Opens the image write window
   (loading=1).
3. **image_we[N]**: N writes (N = image size in bytes, <= 256) of
   image_address/image_data while loading=1.
4. **tx_we[K]**: K writes (K = arm_tx_count, <= 16) of tx_address/tx_data —
   MUST occur before seal (loading=1); tx_we after seal is host_illegal
   (reason 0x13).
5. **seal**: seal=1 for one cycle. Closes the image (executable image fixed);
   loading=0.
6. **arm**: arm=1 with arm_tx_count (1..16), arm_rx_capacity (1..16).
   Requires image_executable; arms the transfer counters.
7. **start** with entry_row (0..15). Execution begins at the entry row;
   run_ticks starts from 0 at start acceptance; running=1.
8. **poll** status: running/done/fault/reason; on completion, read
   consumed_tx, rx_count, run_ticks and (if any) rx_mem via rx_re/
   rx_read_address (rx_read_valid when in range).
9. **stop** (optional, any time): stop=1 -> execution ends with reason=0x02
   (emergency stop need not finish a graceful transfer; G1 approval
   decision 5).

Host strobe timing: one command per negedge (byte-serial adapter contract,
G2.05): each strobe (begin_load/image_we/tx_we/seal/arm/start) is held for
one cycle; the adapter paces the full sequence at 21+N+K negedges (one-time
cost, outside run_ticks).

## 3. Configuration contract

Static pin configuration (per run, set by the host before arm):

| field | bits | meaning |
|---|---|---|
| initial_value | 8 | value driven at run start for OE pins |
| initial_oe | 8 | output-enable mask at run start (bit = pin) |
| drive_allow | 8 | pins the program may ever enable |
| open_drain | 8 | pins with open-drain policy (Low drive / release only; High drive is a raw_policy fault) |

Policy rules (pin model): during operation, `proposed_oe & ~drive_allow != 0`
-> raw_policy fault; `proposed_oe & proposed_value & open_drain != 0` ->
raw_policy fault (no High drive on open-drain); GPIO writes to the active
route pin deactivate the route.

Route usage: ROUTE op selects pin/mode/active (mode 1 = continuous driven,
mode 2 = open-drain driven). The route pin continuously reflects the driven
register after each DRIVE commit.

Per-protocol parameter sets used in G2.04 evidence (all verified):

| mapping | initial_value | initial_oe | drive_allow | open_drain |
|---|---|---|---|---|
| SPI0 (mode 0) | 0x0A | 0x0B | 0x0B | 0x00 |
| SPI3 (mode 3) | 0x0B | 0x0B | 0x0B | 0x00 |
| I2C 100/400 kHz | 0x00 | 0x02 | 0x03 | 0x03 |
| UART TX 115200 | (per mapping) | (per mapping) | (per mapping) | 0x00 |

(See evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md for the exact
per-mapping tables.)

## 4. Status contract

- running: 1 between start acceptance and END/stop/fault.
- done/fault: mutually exclusive terminal flags; both 0 while running.
- reason: completion = END argument (0x01 normal, 0x02 stop); faults use
  the minimum-hex-code table of the architecture spec section 7 (0x10
  watchdog, 0x11/0x12 WAIT limit, 0x13 illegal family, 0x14 boundary,
  0x15 policy, 0x16/0x17 data fault, 0x18 programmed); 0x03 = aborted by
  new begin_load.
- run_ticks: 21-bit, relative to start acceptance (resets to 0 there).
- consumed_tx: bytes consumed from tx_mem; rx_count: bytes in rx_mem.
- reject_now/fire: debug mirrors of the current reject/fire events.

## 5. Recovery contract

After fault (or stop): assert clear_execution (one cycle) to clear execution
state, then repeat the full sequence from step 2. No in-place resume.
Received bytes in rx_mem remain readable (marked partial by the host
software on fault/stop — G1 approval decision 5).

## 6. Versioning and change control

- This contract is versioned (v1.0-draft). Any change to the signal set,
  sequence, configuration fields, or status semantics is a post-baseline
  change: record it in docs/change-record.md with affected requirements
  (REQ-025), affected tests, and required revalidation.
- RTL provenance for v1.0-draft: work repo commit 6293e0c (hashes in
  evidence/G2/g207-baseline-2026-11-10/input-manifest.json).
