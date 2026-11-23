# Shifting B17’s capture clock cannot meet the existing host input contract

**No fixed delay meets both setup and hold across the three frozen macro models.** Even allowing a different delay at each corner would not help at typical or slow. At fast alone the input checks allow a 0.85050 ns range. This is a calculation at the user-macro boundary, not a clock setting or an observation of a missed transfer.

## How much clock shift is allowed?

Keep the host waveform and the intended rising capture edge in the same cycle. Let Δ (ns) be the change in capture-clock arrival relative to the data. A positive Δ delays capture. Under the [host contract](../../../../docs/interfaces.md), the host may change an input as late as −10 ns before the original edge and again as early as +5 ns after it. Relative to the shifted edge, it therefore offers `10 + Δ` ns of setup and `5 − Δ` ns of hold. For a modeled setup requirement S and signed hold requirement H, **Δ must be at least S − 10 and at most 5 − H**. Negative hold is used as recorded, not clamped to zero.

| Modeled corner | Largest setup-derived lower bound (ns) | Smallest hold-derived upper bound (ns) | Intersection |
|---|---:|---:|---|
| Fast | 4.90135 | 5.75185 | 0.85050 ns wide |
| Typical | 12.96945 | 6.15845 | Empty by 6.81100 ns |
| Slow | 26.19862 | 6.91892 | Empty by 19.27970 ns |
| **One shift for all three** | **26.19862** (slow) | **5.75185** (fast) | **Empty by 20.44677 ns** |

The lower bound is set by rising request-data bit 0 at each corner. The upper bound is set by bit 1 rising at fast and slow, falling at typical. These are **data** polarities: every clock reference is rising. Each bound must cover every allowed transfer; the limiting transitions need not occur on the same pin. At fast the interval meets these input checks only. It says nothing about outputs after delaying the generating clock.

**One legal data pulse is enough to see the slow-corner conflict.** Consider three accepted request nibbles, bit 0 low–high–low, with `H_VALID` and `H_READY` high. Rise 10.01 ns before the middle edge and fall 5.01 ns after it; the adjacent edges are 50 ns away. This meets the original timing. Rising setup on this bit needs 36.19862 ns, hence Δ ≥ 26.18862 ns. Falling hold on the *same bit* is −2.92531 ns, hence Δ ≤ 7.93531 ns. No offset satisfies both. This is an analytical example, not a simulated waveform.

## Decision and reproduction

Keep REQ-020 and G5.03 open. A phase shift redistributes the 15 ns guaranteed stable interval; it does not lengthen it. Lowering clock frequency alone also leaves the 10/5 ns promise unchanged. Requiring earlier launches while preserving post-edge hold would be a stronger host promise; changing the receiver would be a design change. Either would need owner review and separate qualification, including handshakes, outputs, and the installed clock/data paths. No oscillator, phase, timing constant, constraint, RTL or protocol program was changed.

`check.py` uses the [84 signed checks](../host-input-budget/result.json) from [the published Liberty input audit](../host-input-budget/report.md), SHA-256 of the input JSON `fadb94425e2edc0ccab074e1caab908ef2c7f0e706d279064c46e5a4d564d789`. It intersects seven used pins × two polarities × two check types × three corners; reserved bit 7 has no timing group. Raw per-pin bounds and the common bounds are in [result.json](result.json). A [separate calculation](independent-review.md) agrees on all limiting bounds and the opposite-polarity same-bit example. No new STA, simulation, hardware run or assumed board delay.

From this directory, `python3 -B check.py | cmp - result.json` compares the report to the saved output. `python3 -B check.py --strict` exits **2** (no common shift); the reporting invocation exits **0** and emits byte-identical JSON.
