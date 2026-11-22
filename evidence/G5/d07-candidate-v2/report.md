# D07-v2: local simulation of fault handling and three related fixes

Both the host image-valid flag and the core execute-permission flag clear on the two tested address faults and the tested receive overflows. A fault does not discard bytes that were fully received. This fixes the observed behavior in this candidate; it does not change the frozen B17 design or promote D07-v2.

| Check | Result |
|---|---|
| [Existing host-interface regression](wire-regression/summary.json) | 10/10 passed, including the six cases that failed on v1. The two 17-byte declarations leave EMPTY with RANGE/05 and zero accepted bytes. Incomplete and bad-checksum COMMIT retain 07 and 08 respectively and report LOAD_INVALID/19. A malformed command does not set 19. RECOVER returns zero buffer counts; a fresh load runs. |
| [Integrated address bounds](address-bounds/captures/results.json) | 5/5 passed, 86 CRC-checked request/reply pairs. Legal final rows ending at 240 and 256 ran; the legal GPIO control drove P0 for 19 ticks. Both invalid successors faulted at tick 19 without retiring the row or driving a pin. Both still reported 32 loaded bytes, but neither retained permission. |
| [SPI overflow and preservation of received bytes](prefix-verification/replay/manifest.json) | 10/10 passed, including separate first-error re-arm and keyed-start trials. Capacities 0, 1 and 15 faulted on the first excess byte; capacity 16 completed normally. In the cap-15 case, both flags were set at ARM and RUN and cleared at the first settled host FAULT/17. Fifteen bytes were readable, the last was repeatable, and reading past the end gave RANGE with no RAM read. RECOVER then cleared the counts. |

**Where the issue was found.** The [D07-v1 image-boundary report](../d07-candidate-v1/image-buffer-boundaries/report.md) and [independent frozen B17 confirmation](../g504-sensitivity-2026-11-21/integrated-row-bounds/report.md) showed FAULT and released pins, but STATUS byte `98` and an internal execute-permission flag still set. A restart was not observed. The local D07-v2 changes are in `g303_nibble_host.sv` (reporting, load validation and recovery), `g2_c128.sv` (new execution fault signal), and `g2_record_fetch.sv` (revocation without erasing the loaded extent). Four other files are byte-identical to D07-v1. See [candidate source hashes](candidate-source-sha256.json).

**Why this result is stronger than a restart refusal.** In both address trials the monitor witnessed the prior permission grant, checked the core permission on the core fault edge, and saw both host and core flags zero at the first settled host FAULT. It checked 230 host FAULT samples per trial through denial of a later command. In the [cap-15 SPI run](prefix-verification/replay/cap15-mode1-trial0.log), the first settled host FAULT was cycle 6278, with RUN, OE and instruction/action enables zero. Across 199 FAULT samples the completed prefix remained `00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d`; offset 14 returned `2d` a second time. Offset 15 returned no byte and made no RAM read. These are digital simulation clock observations, not physical measurements.

### Reproduce from the repo root

Use fresh output directories. Each native simulation is serial and capped at 20 s and 512 MiB. The original B17 bounds checker is reused with `--require-invalidate`, not observation-only mode.

```sh
python3 -B evidence/G5/d07-candidate-v1/wire-regression/run.py candidates/d07-v2/src /tmp/new-v2-wire
python3 -B evidence/G5/d07-candidate-v2/address-bounds/run.py /tmp/new-v2-address
python3 -B evidence/G5/d07-candidate-v2/prefix-verification/run.py /tmp/new-v2-prefix
```

No changes to the top-level pin interface, clock, watchdog constant, protocol programs or RX capacity. Only the local candidate is modified. The 25 case runs are directed evidence, not exhaustive coverage. The remaining [validation plan](validation-plan.md) includes the extended entry and COMMIT priority cases, fresh distinct-data reload, and replay of legacy reset, STOP and switching tests. No gate, release, physical qualification, or new freeze is claimed.
