# G4.04 s1, first UART TX16 — independent read-only audit

**The nominal 1.5 ms deadline is met in this trace; adjacent-frame spacing and LSB-first byte order are not.** `docs/workloads.md` §§4.1–4.3 calls for 115200 baud, 8N1 LSB first, no gap beyond one stop, and completion after the last full stop within 1.5 ms of the first start.

| Event in `out/s1-forward-sweep/trace.vcd` | Absolute µs | Elapsed from first start, µs |
|---|---:|---:|
| `uo[6]` RUN and `pin_oe[0]` assert; TX idle high | 64.425 | −0.950 |
| `raw_pins[0]` first start fall (byte 0) | 65.375 | 0 |
| Last start fall (byte 15) | 1430.225 | 1364.850 |
| Last stop **begins**, observed low→high | 1509.475 | 1444.100 |
| One full 174-tick stop has elapsed (inferred, not an edge) | 1518.175 | **1452.800** |
| `pin_oe[0]` and `uo[6]` fall together; resolved TX stays high | 1520.075 | **1454.700** |

At 50 ns/tick the final high is actively driven for 212 ticks before release. Even the later END/OE witness is 45.300 µs inside the deadline. `native.log` WAITEND confirms DONE, reason 01, TX=16, 29113 ticks **from RUN**, not first start. The 1-ps VCD resolves pad level (`raw_pins`), function drive (`pin_value`), OE, peer OE and RUN separately; the TB models idle high and the UART peer does not drive the pin (`tb.sv`:10–29).

**Spacing:** the 16 start falls are 1873 ticks apart once (93.650 µs), then 1816 ticks apart 14 times (90.800 µs). Ten nominal bits take 86.806 µs (87.000 µs at the image’s 174 ticks/bit). For byte 0, a visible stop rise at 147.475 µs to the next start at 159.025 µs is 231 ticks high, i.e. 57 extra ticks (2.850 µs) beyond one stop. The same interval appears where later last data bits are low. On bytes with final data high (e.g. FF), no stop-onset transition is observable; high at a stop sample does not locate the boundary.

**Source versus pins:** the TB/JSON’s 16 WRITE rows reproduce `tools/goldens/uart_tx/image.bin` (`a86b709c…`); ARM ends in `2D D2`. The PHASE row has `dir=0`; `rtl/dut/g2_ac_serial_payload.sv`:166–169 takes bit 7 first and shifts left. Sampling the pad at data centers reconstructs all 16 ARM bytes **MSB first**. Last byte D2 therefore sends `11010010` in time order (LSB-first receiver reads 4B); the actual final data bit is **low**, so the last stop rise in the table is visible. TB `tx_capture_uart_tx` (`tb.sv`:1938–1957) stores sample `bii` at `sr[7-bii]`, checks one high stop sample, and reacquires each start. Its matching CAPs and zero framing errors do not verify LSB-first, full-stop length, or adjacency.

**Revision/scope:** G4.04 B17 closure commit `fa3534c`, not B16 as the scenario description and early reports say. Rehashed s1 TB, VCD (`d0bf23a3…`), log, scenario, verdict, host and five core files against that commit’s `manifest.sha256`; all match. Host SHA-256 `5d9b2903…` and the five core hashes also match the G4.07 baseline inventory. This is the archived nominal host/core run with an ideal digital pad, not a wrapped physical device, clock/peer tolerance sweep, all-count proof, or acceptance of the workload. No simulation run, hardware action, or constants changed.
