# B17 UART TX: the 1.5 ms deadline and the bytes on P0

**The final stop finished within 1.5 ms of the first start. The transfer did not deliver the loaded bytes in the specified format.** A nominal 115200-baud, LSB-first 8N1 receiver reads eight wrong bytes. The starts also fall farther apart than ten bit times. These are separate findings under `docs/workloads.md` §§4.1–4.3.

## Which run was scored

The primary VCD is `evidence/G5/g501-adversarial-seeded-2026-11-19/out/h1-uart-midrun/trace.vcd`. The first RUN was reset; it is not part of the elapsed time or payload score. The second RUN is the complete fresh load. The six simulated host/core RTL hashes match the frozen B17 inventory (`57c21a7`); this fixture drives the host/core directly, not installed pads. The clock toggles every 25 ns (20 MHz), and the VCD unit is 1 ps. The resolved digital P0 has an ideal pull-up and no peer drive. [Input hashes](inputs.json) cover both traces and the primary fixture, binary, RTL and requirements.

The checker reconstructed all 818 accepted request bytes from the host nibble bus immediately before rising clock edges. They match all 44 generated CRC-valid frames. Both sets of sixteen WRITE rows reproduce the 256-byte golden image `a86b709c…`; the fresh ARM_DATA payload starts with counts `10 10`, then the 16 TX bytes below. The historical log reports zero bad reply CRCs, DONE/01, TX=16, RX=0, and 29113 ticks from RUN. None of those fields determines UART bit order.

## Pin-level score

| Endpoint | VCD time (µs) | From first start (µs) |
|---|---:|---:|
| Fresh RUN | 248.275 | −0.950 |
| First P0 start fall | 249.225 | 0 |
| Last P0 start fall | 1614.075 | 1364.850 |
| Last P0 stop rise (preceding data bit low) | 1693.325 | 1444.100 |
| One 174-clock stop elapsed (inferred; no edge) | 1702.025 | 1452.800 |
| RUN ends and OE releases; P0 stays high | 1703.925 | **1454.700** |

The last high was actively driven for 10.600 µs, longer than one nominal bit (8.680556 µs) or one 174-clock bit (8.700 µs). Even using the later observed release, the timing margin is **45.300 µs**. A high stop sample alone would not prove a full stop. On frames ending with high data there need not be a transition at stop onset.

The decoder reacquires each falling start edge after the previous stop center. With exact `T = 1/115200 s`, it checks a low start at 0.5T, assigns the 1.5T through 8.5T samples to bits 0 through 7, and checks stop at 9.5T. Sampling uses only resolved P0; CAPs and the expected payload are not used to locate starts or select a baud. [All 16 starts and stop samples](result.json).

```
loaded:    00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d d2
LSB first: 00 ff a5 5a f0 0f 81 7e 3c c3 aa 55 80 7f b4 4b
```

All 16 stop samples are high. First mismatch: byte 4 (zero-based), `0f` → `f0`. All eight asymmetric bytes are bit-reversed; the other eight are unchanged by reversal. The fixture's CAP receiver placed the first sampled bit at `sr[7-bii]`, starting at bit 7. It got 16/16 and no framing errors under **its own** check. Both results are reproducible; only the independent LSB-first result tests the specified order.

There are 15 start-to-start intervals: 93.650 µs once and 90.800 µs fourteen times, versus 86.805556 µs for ten nominal bits. Even ten bits at the slowest allowed local baud plus 0.04 bit of differential start-edge jitter is only 87.591 µs. On byte 0, stop rises 82.100 µs after start and stays high 11.550 µs before the next start: 2.850 µs beyond one 174-clock stop. Reacquiring each start enables the fixture to pass despite the extra idle. An [independent review of the G4.04 B17 s1 trace](s1-independent-review.md) found the same relative endpoints, spacing and order at different absolute timestamps.

From the repository root: `python3 -B evidence/G5/g503-cdc-2026-11-21/uart-tx-wire/audit.py --strict` (expected exit 2: payload and adjacency). Without `--strict`, exit 0 prints the identical measurement; it is not workload acceptance. No simulation, board access, parameter, RTL, or golden change. This is a directed nominal TX16 observation, not proof for all lengths, clock/baud/jitter extremes, pads, or UART RX. G5.03 remains open.
