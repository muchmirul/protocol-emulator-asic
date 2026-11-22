# D07-v2: interrupted commands and the edge after START

**PASS: 5/5 legacy fixtures and the paired post-START fixture.** The accepted requests and replies in these runs all passed an independent CRC-16 check (234 requests and 234 replies). Seven candidate source files were extracted from `ffe5f64e50abe89df5508f5fe8ece600c89cee1c` and matched the D07-v2 SHA-256 manifest before compilation. No RTL, timing constants, scenarios, or acceptance criteria were changed.

| Fixture | Request/reply pairs | Observed result |
|---|---:|---|
| h1-midload | 30 | Reset after four WRITEs returned EMPTY in STATUS frame 7 with all other status bytes zero. Fresh UART completed at 29,113 ticks. |
| h1-spi-midrun | 45 | Reset interrupted RUN, then fresh SPI completed at 5,049 ticks (TX/RX 16/16). |
| h1-uart-midrun | 44 | Reset interrupted RUN, then fresh UART completed at 29,113 ticks (TX/RX 16/0). |
| h1-i2c-midrun | 45 | Reset interrupted RUN, then fresh I²C completed at 27,971 ticks (TX/RX 16/16). |
| h5-afterstop | 26 | Framed STOP **after** UART terminal. Subsequent ARM returned BAD_STATE (04); STATUS reported STOPPED (7), flags 04. No second RUN. |
| post-start | 44 (22 per trial) | Both final START reply transfers completed. Without STOP, the next edge started SPI; OE=0b, then fetch accepted at tick 1. With physical STOP sampled on the next edge, the host reported STOPPED, reason 03, partial=1 with zero RX, no drive or fetch and zero ticks; no delayed RUN across eight sampled release cycles. |

The five legacy host fixtures had 190 ordered response budgets, 190 CRC-valid replies and eight starts (three intentionally interrupted). All three interrupted RUNs had `running=1` before reset, then `running=done=fault=0`, zero ticks/TX/RX and reason 00 before the fresh start. Each inherited checker passed with zero errors. The separate post-START fixture used the full TT top; it did not test STOP *on* the last transfer. Across the six cases the native logs match the v1 behavioral logs after ignoring only the extra nibble tracing and the `$finish` path/line diagnostic. These are directed digital simulations at the retained 50 ns clock, not exhaustive ordering or physical sign-off. No full seeded sweep or fault-injection mutant was run.

## Evidence and replay

- `results/summary.json`: actual commands, lock, return codes, input/bench hashes and verdicts. In each case directory `compile.log`, `native.log`, `wire.json` (ordered request/reply hex including CRC), and `verdict.json` are retained. Compiled binaries are disposable. The legacy `run-record.txt` files retain generic D05 prose about B17/default runners/VCD; rely on the summary instead. No VCD emitted.
- `replay.py` reads all source, bench, fixture and inherited checker inputs from pinned local Git objects. It verifies the v1 bench hash and hash after removing the absolute historical VCD line from each host fixture. On the scratch benches only, `$display` calls at existing transfer tasks record nibbles for an independent Python `crc_hqx` audit. The audit checks order, opcode, request payload, length, complete little-endian CRC, and absence of extra trailing frames. The original SV/Python response/behavior checkers still run. The archived v1 post-START bench hash and checker hashes were verified as well.
- Actual replay (`cwd` = this bundle): `python3 -B replay.py --repo /home/dev/protocol-emulator-asic-qwen --out results --lock ../native.lock`. Every compile, simulation and inherited checker invocation used exclusive `flock /tmp/d07-v2-broader-a1r232ca/native.lock`, 20 seconds after acquiring the lock, and 512 MiB per-process address-space limit. Icarus/VVP 12.0. `replay.log` is the driver output.
- For a portable repeat, use a local clone containing the pinned commit, Python 3, Git, Icarus/VVP, GNU `timeout` and util-linux `flock`/`prlimit`. Supply a **new** output directory and the common lock path used by other jobs: `python3 -B replay.py --repo /path/to/clone --out /path/to/new-output --lock /path/to/shared/native.lock`. No checkout of the commit or working-tree edits are needed.
