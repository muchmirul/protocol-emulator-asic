# G5.04 — SPI same-terminal interior timing sensitivity

**G504-20261121-spi-interior-timing · 2026-11-21T04:07:16Z · OPEN.** Scoped mode-0 fixture, frozen B17 at `57c21a7`. The [read-only review](independent-timing-review.md) predated this run; its proposed timing contrast is tested below. No timing constants were changed in the real design or loaded image.

In a disposable core copy, change the two phase lengths from 10/10 ticks to 11/9 ticks only at byte PC `0x50` and programmed phase length 10 for this fixture. The loaded image, host traffic, digital peer, and monitor are identical. Drive stable request/response handshakes away from the sampled edge; monitor settled CSn/SCK and OE immediately after the rising clock edge. Tick zero is the edge entering RUN. The pin oracle uses the retained clean reference, not the mutant's internal phase state. Separate fresh simulations produce clean, mutant and restored evidence.

| Observation | Frozen/restore | Injected fault |
|---|---|---|
| First-window SCK edges | Rise 124, fall 134, rise 144 | Rise 125, fall 134, rise 145 |
| CSn first window and full transition calendar | 57–293; 32 transitions | Identical |
| SCK events under selected CSn | 255 | 255; each rise +1, falls unchanged |
| Explicit MOSI capture, READ_RX and reply CRC | All 16 exact MOSI bytes; successful 16-byte READ_RX `80`–`8f`; recomputed CRC for all 25 replies | Identical payloads and valid reply CRCs |
| Terminal | DONE, reason `01`, 5,049 ticks, TX=RX=16 | Identical |
| Legacy checker | Pass | **Pass (misses the fault)** |
| Independent first-window 10/10 SCK timing assertion | Pass | **Fail** |

At the nominal fixture clock, the perturbation is 50 ns. The legacy checker can accept a functionally correct transfer with an incorrect interior edge. The new checker also verifies the complete expected shift pattern, counts, CSn invariance, no readout corruption, and restored identity. This is not a result for the wrong-CPHA case, analog setup/hold, all phase encodings, or the external TT wrapper: the inherited digital bench uses the six-file B17 stack and sampled peer model. All seven selected frozen sources were hash-verified; only one scratch source changed. No earlier artifacts or checker binaries were replaced.

Reproduce using Icarus 12.0 and Python 3.12 from the repository root, with the source paths in the freeze manifest available:

```sh
python3 -B evidence/G5/g504-sensitivity-2026-11-21/spi-timing-2026-11-21/run_spi_timing.py /tmp/<new-empty-directory>
```

[Native receipts](results/observations.json), [source diff](results/phase-split.patch), [run log](results/run-summary.log), [helper digest](results/runner-dependency.json). The patch applies to the scratch original with `git apply --check --unidiff-zero -p0`. The 3-run sequence took 1.46 s, peaked at 19,188 KiB RSS, and used 12 s / 512 MiB caps for each compile/run. No remote push or heavy execution. See [G5.04 obligations](coverage-addendum.md) for open items.
