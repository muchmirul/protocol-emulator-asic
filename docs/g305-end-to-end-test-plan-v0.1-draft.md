# G3.05 — End-to-end test plan (v0.1-draft, 2026-11-10)

Status: **draft, prepared pre-gate**. Official task (Notion): "G3.05 —
Integrate reset-load-run UART transmission" (deps: G3.02, G3.03, G3.04).
Acceptance (verbatim): "Reset-load-commit-start-execute-status works via
external interface; checker verifies framing and timing; no testbench
backdoor memory initialization is used for this acceptance test."

Note the WP name: the end-to-end flow's protocol output is **UART
transmission** — the checker verifies UART framing and timing, not just
host status codes.

## 1. DUT under test

The integrated G3 design: g2_c128 core (5 RTL files, commit 6293e0c
provenance) + G3.03 G1.03 host loader (frame parser, CRC16 engine,
9-opcode state machine, response formatter, DISCOVER constants, START key
C3 3C + START_PENDING, host-gap timeout 65536) + G3.02 reset-safe storage
and loader hardware (image store 256 B, TX 16 B / RX 16 B, seal/commit
validity, reset clears validity, GAP-1/2/3 reset path) + G3.04
pin/timer/buffer/crossing paths (incl. ena handling, GAP-5). Host path is
the G1.03 dedicated nibble interface (ui_in[0:6]/uo_out[0:7]); uio[0:7]
are protocol pins only.

## 2. Testbench architecture

- **Host model**: G1.03 nibble-protocol master (H_VALID/R_READY request
  handshake, H_READY/R_VALID response handshake), frame builder
  (OPCODE/LEN/PAYLOAD/CRC16, init 0xFFFF poly 0x1021 MSB-first, check
  vector "123456789" -> 0x29B1 as a TB unit check), response reader that
  enforces the 16/256/512-cycle response budgets per opcode.
- **UART peer**: bit-level peer on the TX uio pin, sampling at the 174-tick
  bit period (50 ns clock -> 114,942.5 baud, -0.228% vs 115200) — reuse the
  G2.02/G2.04 peer/checker pattern.
- **Checker**: UART framing (start bit, 8 data bits MSB-first, stop bit)
  and timing (bit period within tolerance per byte); host status codes;
  response budgets; pin-state assertions (released on reset/fault/stop);
  no-backdoor static assertion (see section 5).
- **Clock/reset**: 20 MHz (50 ns) clk; async rst_n driven by the TB with a
  2-stage release sequence per G1.06.

## 3. Scenarios

| id | flow | primary acceptance coverage |
|---|---|---|
| S1 | power-up reset: pins released (OE=0, value=0), host READY/VALID/RUN/ALERT=0; DISCOVER -> OK + constants; STATUS -> EMPTY | reset ... via external interface |
| S2 | golden flow: DISCOVER -> BEGIN_IMAGE (arch/version/length/entry/CRC) -> WRITE_IMAGE[N] -> COMMIT (image CRC ok) -> ARM_DATA (16 B TX) -> START (key C3 3C) -> execute: 16-byte UART transmission -> STATUS done -> READ_RX (NO_DATA) -> STOP | load-commit-start-execute-status; framing + timing |
| S3 | BAD_CRC: corrupted WRITE_IMAGE frame -> status 0x03, image state unchanged, flow retryable | external interface (error path) |
| S4 | incomplete image cannot start: START before COMMIT -> 0x07 INCOMPLETE (or 0x09 BAD_ENTRY for bad entry); no execution starts | G3.02 acceptance (incomplete images cannot start) |
| S5 | wrong START key -> 0x0D BAD_START_KEY, state unchanged | start |
| S6 | host command during execution -> 0x0B BUSY_RUN (except the allowed status path) | execute |
| S7 | rst_n asserted during execution: execution aborts, validity cleared, pins released (async OE), then a full S2 reload works | reset ... status; reset clears validity |
| S8 | fault during execution (watchdog 0x10 via a long WAIT, or 0x16 TX-empty): ALERT set, STATUS reports fault+reason, pins released, RECOVER restores an operable state | execute-status; framing of the aborted byte stream |
| S9 | ena deasserted during execution: outputs released, session invalid; ena re-assert + reset path returns to S1 state | reset-safe paths (GAP-5) |
| S10 | host gap: no host activity for 65536 cycles during an armed-but-not-started state -> link/service timeout behavior per G1.03 (status 0x0E path) | external interface (timeout) |

## 4. Per-scenario checks

- Host: every frame gets the expected status code within its response
  budget (16/256/512 cycles).
- UART (S2, S8): every transmitted byte has valid framing at the 174-tick
  bit period; S8 additionally checks the aborted stream has no partial
  byte presented as complete on the peer side (G1.06).
- Pins (S1, S7, S8, S9): uio_oe released on reset/fault/stop/ena-low
  (requested_oe = running ? goe : 0 contract, plus the GAP-1 async release
  and GAP-5 ena mask).
- State: STATUS transitions EMPTY -> LOAD -> READY -> RUNNING -> (done |
  fault) match the G1.06 link-state table.

## 5. No-backdoor constraint (acceptance)

- Image bytes enter the DUT **only** through BEGIN_IMAGE/WRITE_IMAGE host
  frames; TX bytes **only** through ARM_DATA. No $readmemh/$readmemh
  anywhere in the DUT or the acceptance TB; no initial blocks or force
  statements on image/TX storage.
- Static check: grep of the acceptance TB + DUT sources for $readmemh,
  initial-on-storage, force — recorded in the report.
- The G2.05 TB (which used adapter commands 0x01..0x0D with the
  uio[4:7] multiplex) is a different, non-acceptance flow and must not be
  reused as the acceptance path.

## 6. Reuse from G2.05 / G2.04

- DUT sources and assembler (examples/g2-connected-model/candidate-c/
  assemble.py) — golden image generation for S2.
- UART peer + checker pattern (G2.02/G2.04 C128 UART TBs).
- Run flow: iverilog/vvp + chipsim hdl (`chipsim hdl run <dir>/project.json
  --no-debug --out <dir>/run-1`); VCD parsing utilities.

## 7. Evidence and exit

- Layout: evidence/G3/g305-end-to-end-<date>/{tb/, peer/, checker/, vcd/,
  report.md, input-manifest.json} (hash manifest per the G2.06/G2.07
  pattern; committed-state replay per REQ-026).
- Exit: S1..S10 PASS (waivers only with owner approval), no-backdoor
  static check recorded, report + manifest committed, WP evidence link set.

Cross-refs: g303-host-protocol-analysis-v0.1-draft.md (host contract +
loader delta), g302-reset-analysis-v0.1-draft.md (GAP-1..5),
g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md (pin/fault states,
crossing inventory), g2-acceptance-runbook-v0.1-draft.md (kickoff order).
