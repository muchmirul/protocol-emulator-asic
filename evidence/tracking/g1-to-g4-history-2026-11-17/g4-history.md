# G4 progression history — retrospective report

Recorded 2026-11-17T10:09:42+00:00. Historical results are evidence-scoped; this report does not pass the gate or change Notion status properties.

## G4.01 — Complete UART transmit and receive programs

Current: **Simulated acceptance 10/10 PASS; Notion property remains Backlog**. [Notion card](https://www.notion.so/3f8c71b6018381ab8679eff09eae3e82).

- 2026-11-16: UART TX/RX acceptance matrix complete: all 256 byte values, adjacent RX, mismatch, framing errors and reset interruption; B16 host + C128 (commit `7909dc3`).

Evidence: `evidence/G4/g401-uart-2026-11-16/report.md`.

Limits/remaining: Simulation evidence, not silicon validation; UI property was not changed.

## G4.02 — Implement SPI controller modes 0–3

Current: **Simulated acceptance 8/8 PASS; Notion property remains Backlog**. [Notion card](https://www.notion.so/3f8c71b6018381f78a96fd2c5c036bda).

- 2026-11-17: Four SPI mode configurations, independent peripheral model and VCD timing decode; 16-byte and all-256 matrices pass (commit `8246329`).

Evidence: `evidence/G4/g402-spi-2026-11-16/report.md`.

Limits/remaining: 1 MHz within active CS windows, not guaranteed continuous byte throughput; simulation maturity.

## G4.03 — Implement I2C controller transactions

Current: **Simulated acceptance 10/10 PASS; Notion property remains Backlog**. [Notion card](https://www.notion.so/3f8c71b60183817688c2e8f3aac814d4).

- 2026-11-17: 100/400k write/read, ACK/NACK, repeated start, stretch/timeout, recovery; eight programs, 234 frames, zero response CRC failures (commit `aa928c5`).

Evidence: `evidence/G4/g403-i2c-2026-11-17/report.md`.

Limits/remaining: Digital low/release model; no analog rise-time or board electrical validation.

## G4.04 — Test protocol switching and exceptional integration

Current: **REOPENED after audit; selected six scenarios PASS, not whole-card closure**. [Notion card](https://www.notion.so/3f8c71b601838120a7ebc80f2a478f50).

- 2026-11-17: Initial six-scenario matrix 574 frames/23 runs passed earlier checker; draft claimed closure too broadly.
- 2026-11-17: Independent audit found missing reset, pin assertions, builder drift, sparse STATUS ticks, omitted i2cnk/i2cack; closure reopened.
- 2026-11-17: Builder synchronized 6/6 specs; reset added to s5; checker fails missing READRX/unintended run/pin corruption/missing reset; fresh 6/6 pass: 578 frames, 31 probes, 1 reset, 23 runs; 4 mutations rejected.

Evidence: `evidence/G4/g404-switching-2026-11-17/PROGRESS.md`, `evidence/G4/g404-switching-2026-11-17/report-v1.1-audit.md`, `evidence/tracking/g1-to-g4-history-2026-11-17/g404-closure-audit.md`.

Limits/remaining: Two I2C programs absent from switching sweep. B16 wire STATUS loses six run_ticks bits; no hardware change made. G4.04 remains open.

## G4.05 — Reconcile timing, memory and host budgets

Current: **Not started; Backlog**. [Notion card](https://www.notion.so/3f8c71b601838130ac8fca074a2410a0).

- No completed engineering step found or claimed.

Evidence: `Notion task acceptance/dependencies fetched in sources-g4/G4.05.json`.

Limits/remaining: Program/configuration storage fits; every critical interval accounts for branches, synchronization, memory and stalls; finite transfer/service assumptions match tests.

## G4.06 — Harden the complete baseline design

Current: **Not started; Backlog**. [Notion card](https://www.notion.so/3f8c71b6018381cd9408eba9e39c2f95).

- No completed engineering step found or claimed.

Evidence: `Notion task acceptance/dependencies fetched in sources-g4/G4.06.json`.

Limits/remaining: All actual memories, loader and pin logic included; allocation/clock feasibility checked; deviations reopen the relevant decision rather than being omitted.

## G4.07 — Review baseline and freeze hardware

Current: **Not started; Backlog**. [Notion card](https://www.notion.so/3f8c71b60183813b99c1ff2c39d6bc43).

- No completed engineering step found or claimed.

Evidence: `Notion task acceptance/dependencies fetched in sources-g4/G4.07.json`.

Limits/remaining: Baseline acceptance results reviewed; exact RTL, synthesis parameters, mapped hardware and loader/interface hashes frozen before selecting the held-out previously unimplemented protocol distinct from UART/SPI/I2C; residual bugs and change rules documented.


## Local checkpoint after this audit

Commit `fb63e70`: audit repairs/results and preserved history saved locally; G4.04 acceptance remains OPEN. `36a85aa` records local-only tracking and harness-event rule, following `f7814cc` append-only rule.
