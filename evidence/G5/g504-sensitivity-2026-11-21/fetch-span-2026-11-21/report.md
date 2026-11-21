# G5.04 — Record fetch span guard sensitivity

**G504-20261121-fetch-span-guard · 2026-11-21T05:50:18Z · OPEN.** Unit test of the manifest-identical B17 fetch source elaborated with 256 store bytes and 16 record bytes, matching the integrated parameters but not exercising the full core or host. Inputs load sequential bytes and seal through public unit controls. No state force or frozen edit.

| Sealed extent / base | Frozen and restored | Scratch span comparison removed |
|---|---|---|
| 240 / `0xe0` | Accept; exactly `0xe0`–`0xef` | Same |
| 240 / `0xf0` | Pre-edge reject, post-edge error; no issue or assembly | Accept; **16 reads outside loaded extent**, `0xf0`–`0xff`; record held then consumed |
| 256 / `0xf0` | Accept; exactly `0xf0`–`0xff`, no wrap | Same |

The illegal row is inside physical storage but completely outside the current sealed image. Uninitialized data from the illegal row is not a data oracle. Positives have exact deterministic lane data. Independent calendar checks require reads at +1…+16, assembly at +2…+17, held valid at +17 and consume at +18. The analyzer checks the raw address stream separately from the bench, clean/restored source hashes match, and the single-comparison patch applies against clean scratch source. See [independent review](independent-review.md), [observations](results/observations.json) and [run summary](results/run-summary.log).

Reproduce: `python3 -B evidence/G5/g504-sensitivity-2026-11-21/fetch-span-2026-11-21/run_fetch_span.py /tmp/<new-empty-dir>`. Sequential capped replay: 0.08 s, 17,268 KiB peak RSS. This kills one named D05 bounds mutant in the 256-byte unit; it does not prove integrated accepted-work/reject timing, other bounds, formal masking or silicon. G5.02 and G5.04 stay open.
