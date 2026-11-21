# G5.04 — Open-drain pin-policy discriminator

**G504-20261121-open-drain-policy · 2026-11-21T04:47:58Z · OPEN.** Selected digital observations on the TT user-module boundary of frozen B17 (`57c21a7`), plus a disposable one-condition RTL mutant. No G5 or board/pad qualification and no change to frozen files.

## What the test witnessed

The host loads two 32-byte test images through CRC-checked BEGIN, WRITE, COMMIT, ARM and START. Both configure pin 0 as open drain, allowed, initially driving low. The first instruction in the legal control releases the pin (output enable clear) and the second ends normally. In the fault stimulus that first instruction instead requests drive-high on the same open-drain bit. Each case starts from a fresh driven reset. The bench samples `uio_oe`, `uio_out` and RUN after each rising edge; a logic one counts as active drive only when OE is also one. Reply CRCs are independently computed from the transferred wire bytes. Status is decoded in the actual packed B17 layout.

| RTL / stimulus | RUN entries | P0 low / high driven samples | Terminal wire STATUS | Restart and RECOVER |
|---|---:|---:|---|---|
| Frozen or restored, legal release | 1 | 19 / 0 | DONE, reason `01`, tick 38, flags `01` | START rejected `04`; RECOVER yields EMPTY/flags 0 |
| Frozen or restored, forbidden high | 1 | 19 / 0 | FAULT, reason `15`, tick 19, flags **`09`** | START rejected `04`; RECOVER yields EMPTY/flags 0 |
| Scratch mutant, forbidden high | 1 | 19 / **19** | DONE, reason `01`, tick 38, flags `01` | START rejected `04`; RECOVER yields EMPTY/flags 0 |

The mutant removes only the run-time open-drain high check in `g2_ac_pins.sv`, leaving the disallowed-pin and START checks intact. It completes, so the discriminator catches a specific externally observable digital drive error, not a compile failure or timeout. Its legal control matches frozen behavior. All seven input source hashes match the freeze before/after, exactly one copied source differs in the mutant, and the fresh restored receipt matches the clean run. This is a sampled digital result, not a glitch/timing/analog guarantee or a full I²C scenario. It also illustrates why the legacy G5.02 `ao1` predicate on **proposed** drive can be false even when the DUT vetoes that proposal before it reaches the pins. No assertion proof follows.

## New discrepancy for review: image-valid remains set after execution fault

Clean B17 latches `PIN_POLICY` and releases the pin, but wire STATUS reports flags `09` (image-valid and partial-RX) in FAULT even after 100 wait clocks. `docs/reset-recovery.md:119,126` requires FAULT/release/**invalidate** on this fault edge. `g303_nibble_host.sv:640–647` transitions to FAULT and sets partial-RX without clearing `image_valid`. The bench shows keyed START is rejected `04`, with only the original RUN entry, and RECOVER clears the flag. Thus this is a confirmed **host-visible invalidation discrepancy**, **not demonstrated execution from FAULT**. The runner pins expected *observed* behavior for reproduction; the retained valid bit is not accepted as contract-compliant. Record under D07 for owner disposition before any fix or requirement change. It is distinct from the timing of reset, deselect, and physical STOP.

## Evidence and open items

- [Runner](run_od_policy.py), [bench](tb_od_policy.sv), [observations](results/results.json), [patch](results/no-od-high-veto.patch), [run log](results/run-summary.log). Reproduce from root with `python3 -B evidence/G5/g504-sensitivity-2026-11-21/open-drain-policy-2026-11-21/run_od_policy.py /tmp/<new-empty-directory>` with pinned source paths, Icarus 12.0 and Python 3.12. Run used 0.34 s total and 19,132 KiB peak RSS; child processes limited to 8 s / 512 MiB each. This does not change design timers or configuration.
- The [read-only coverage review](independent-coverage-review.md) maps existing 128- and 256-byte core malformed-image/entry bounds negatives to their source identities, but finds no matching bounds-guard removal. Retained SPI timing mutation shifts an edge timestamp without swapping the receive edge; the true-limit normal watchdog witness does not test a disabled guard. Those named gaps remain. Do not reclassify ordinary bounds rejections as a killed guard-removal mutant.
- This closes only the narrow V21 open-drain-high **checker sensitivity example**, not all V11, V15 or V21 coverage or the release discrepancy. No G5.04 disposition, owner-selected protocol, or G5.06 entry. No physical runs.
