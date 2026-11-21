# G5.04 — Invalid image acceptance and execution sensitivity

**G504-20261121-image-validity · 2026-11-21T04:03:49Z · OPEN.** Directed top-level RTL simulation of frozen B17 (`57c21a7`), one intentional integrity-check fault in a disposable RTL copy, and a fresh restore. Relevant to V13-LOAD and V21-TRACE. This test checks loader policy and execution admission through digital pins, not package behavior or full contract conformance.

## Stimulus and independent witnesses

Load the complete 256-byte retained UART TX image, COMMIT it, and observe READY/valid. BEGIN a replacement, then write the exact same 256 bytes in all 16 blocks. The only difference is that BEGIN declares image CRC `03d7` instead of the independently computed `03d6`; the request frame CRC is regenerated and remains valid. STATUS before the second COMMIT shows LOAD, accepted length 256, and valid cleared in all variants. The invalid object here is the image envelope/integrity relationship, not malformed instructions. Keeping the bytes executable tests whether a bypass can actually reach RUN; this design does not erase old RAM to invalidate it. No direct memory or state injection.

| Observation after the bad replacement | Frozen / restored | Scratch mutant (remove the image-CRC comparison only) |
|---|---|---|
| COMMIT | `08` (image CRC error) | `00` (OK) |
| STATUS | FAULT, valid 0, sticky 1 | READY, valid 1, sticky 0 |
| Correctly framed ARM and keyed START | Both rejected with `04` | Both accepted |
| Sampled RUN entries / edges with any protocol OE on | **0 / 0** | **1 / 29,113** |
| Terminal | Still FAULT | DONE `01`, 29,113 RUN ticks |
| RECOVER and correct reload | EMPTY, then clean COMMIT/ARM/START and DONE | Same operational recovery |

The runner validates every transferred response's opcode, frame length and independently recomputed CRC: **195 valid frames** across three runs. The named detector rejected the mutant on the COMMIT, validity, ARM/START and RUN/OE observations. The clean and restore receipts are identical, including all seven source digests, bench digest and raw reply bytes. Both compare against the bad image, not an expected crash or generic checker failure. The live RUN pin and aggregate OE observations come from the integrated TT user-module wrapper. Counts deliberately begin after reset; they do not address clockless isolation, shortest pulses, or D07 reset/STOP timing. The checker decodes the actual nibble-packed B17 STATUS layout, already used by G4.04/G5.01, rather than crediting agreement with G1.03's byte-aligned field description.

## Reproduce

From the repo root with Icarus 12.0 and Python 3.12, with the frozen source paths present:

```sh
python3 -B evidence/G5/g504-sensitivity-2026-11-21/image-validity-2026-11-21/run_image_validity.py /tmp/<new-empty-directory>
```

All seven frozen input files are hash-checked before and after. Each compile and simulation is capped at 12 s and 512 MiB address space; the full run took 8.53 s and 18,488 KiB peak RSS. See the [receipt](results/observations.json), [checked patch](results/disable-image-crc.patch), [run log](results/run-summary.log) and [harness attempt history](results/attempt-history.log). The patch applies to the scratch original with `git apply --check --unidiff-zero -p0`. No RTL, numerical constants, image bytes, gate disposition or held-out protocol changed.

**Scope still open:** one CRC comparator does not cover every independent valid-bit or bounds guard. Existing F2 still covers incomplete COMMIT trap behavior. Timing negative controls and the wider D05/V21 coverage mapping remain open. No gate completion or silicon claim.
