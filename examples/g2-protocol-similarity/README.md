# Cross-protocol signal-connection simulation study

Owner-requested search order: protocol similarities -> required connections ->
logic -> timing. Actual ChipSim HDL captures are made for separate UART, SPI
and I2C reference fixtures; see each directory for chosen data, timing, peers,
checks, failed attempts and omissions.

These studies make connection needs observable. They do not show that a single
proposed fixed hardware network can implement every protocol, nor select
hardwired peripherals. Delay tasks, event waits, peer stimulus and checkers are
simulation machinery. A later candidate must explicitly implement/cost finite
state, ports, controls, clocking, fetch, storage, synchronization, host and safety.

## Results

All13 selected bounded cases passed native compile/simulation and instrumented
capture:4 UART,4 SPI modes and5 I2C cases. SPI wrong-data negative failed as
intended. Earlier failed/partial runs are preserved.

- [Parent report](../../evidence/G2/g201-protocol-similarity-2026-10-27/report.md)
- [Evidence and independent checks](../../evidence/G2/g201-protocol-similarity-2026-10-27/README.md)
- [UART source/results](uart/README.md), [SPI](spi/README.md), [I2C](i2c/README.md)
- Combined portable native views: `uart-rx.session.json`, `spi-mode0.session.json`,
  `i2c-stretch.session.json`. Open using `chipsim --hdl-debug PATH`.

Read CONTRACT.md and report limitations before interpreting these results.
G2.01 remains In progress; no common fixed network or full G1 result is established.
