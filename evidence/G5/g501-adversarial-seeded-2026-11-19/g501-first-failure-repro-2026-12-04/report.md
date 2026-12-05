# G5.01 first-failure reproduction (attempt-1, 2026-12-04/05) — INCOMPLETE under the 20 s envelope

**Status: 14/14 attempts recorded; 14/14 simulations exceeded the 20 s per-invocation cap (vvp rc 124). This is a record of incomplete attempts — not a full reproduction and not acceptance.**

- **Scope / authority:** owner "solve it" (2026-12-04); worker `g501-first-failure-repro`; first attempt per seed is the record; no retries; limit-exceeded seeds recorded, not rerun (advisor-delegated closeout: no longer-time reruns, no acceptance claim).
- **Purpose:** the 14 first-sweep FAIL waveforms (2026-11-19) are not recoverable (retention audit); the scenarios are deterministic and the DUT (frozen B17) unchanged, so re-running the original pre-fix scenarios should reproduce the same first-failure records.

## Provenance

- Originals: 14/14 staged `originals/*.json` **byte-identical to git `137f1d7`** (SHA-256 verified against the retention-audit table; see `extraction-verify.json`). The scenarios carry no VCD field; the per-attempt VCD destination is injected in memory and appears only in each `attempt-1/<seed>/scenario.json` (canonical-runner pattern).
- DUT: the six staged B17 RTL files under `../rtl/` re-verified read-only against the G4.07 freeze manifest `rtl_and_reviewed_semantics` set (6/6 match; the seventh manifest file is the `tt_um_g3_c128_256.v` wrapper, not in this bench's source list). Baseline `57c21a7` unchanged.
- Envelope: per native invocation `flock -n` on `evidence/G5/native.lock` + `ulimit -v 524288` + `timeout -k 5 20` (smoke-2026-12-04 pattern); driver `driver.py` (phase A pure-python gen, B compile, C sim, D canonical `tb/check_g501.py` verdict). Tools: iverilog/vvp 12.0 (stable) (`batch-summary.json`).

## Per-seed record (attempt-1)

| seed | compile | vvp (20 s cap) | frames reached | recorded signature in partial verdict | trace.vcd (sha256, bytes) |
|---|---|---|---|---|---|
| s1b-20261221 | rc 0 | rc 124 @ 20.004 s | actual=328/354 | yes (all recorded errors present) | `b0d0392da9d1aff1…`, 452,566 B |
| s1b-20261222 | rc 0 | rc 124 @ 20.004 s | actual=320/354 | no (truncated before failure point) | `abef2bd93723c27b…`, 454,856 B |
| s1b-20261224 | rc 0 | rc 124 @ 20.004 s | actual=334/354 | yes (all recorded errors present) | `8336a624a64d2832…`, 467,003 B |
| s1b-20261225 | rc 0 | rc 124 @ 20.004 s | actual=306/354 | no (truncated before failure point) | `b763f49dd8a5b592…`, 438,102 B |
| s1b-20261226 | rc 0 | rc 124 @ 20.003 s | actual=328/354 | yes (all recorded errors present) | `b5ec0ed89c399abd…`, 456,276 B |
| s1b-20261228 | rc 0 | rc 124 @ 20.004 s | actual=328/354 | yes (all recorded errors present) | `12114260d274b0c5…`, 459,767 B |
| s1b-20261231 | rc 0 | rc 124 @ 20.004 s | actual=328/354 | yes (all recorded errors present) | `99763a9456369096…`, 454,737 B |
| s1b-20261233 | rc 0 | rc 124 @ 20.005 s | actual=328/354 | yes (all recorded errors present) | `cc6d3f5910a857d8…`, 455,067 B |
| s1b-20261234 | rc 0 | rc 124 @ 20.004 s | actual=306/354 | no (truncated before failure point) | `565fb90ae0d52974…`, 437,497 B |
| s1b-20261236 | rc 0 | rc 124 @ 20.004 s | actual=328/354 | yes (all recorded errors present) | `b3da1777ee99aeb7…`, 452,421 B |
| s1b-20261238 | rc 0 | rc 124 @ 20.004 s | actual=328/354 | no (truncated before failure point) | `efbdc94c0219878b…`, 452,291 B |
| s1b-20261239 | rc 0 | rc 124 @ 20.004 s | actual=328/354 | yes (all recorded errors present) | `ee80f0195663d07d…`, 455,280 B |
| s1b-20261240 | rc 0 | rc 124 @ 20.004 s | actual=328/354 | yes (all recorded errors present) | `ecd67121642b3e96…`, 451,848 B |
| s1b-20261241 | rc 0 | rc 124 @ 20.004 s | actual=328/354 | yes (all recorded errors present) | `887ce39035d5a8b3…`, 447,488 B |

All 14 partial `trace.vcd` hashes re-verified against `batch-summary.json` at closeout (14/14 match; `closeout-analysis.json`). All 14 verdicts FAIL (truncation + the original expectations); verdicts are first-attempt records of incomplete runs.

## Finding

- The historical first-sweep runs of these scenarios took **21–22 s** (recorded in `../out/sweep-progress.log`); the current **20 s per-invocation cap therefore truncates all 14** (each at 20.004 s wall, vvp rc 124).
- **10/14 partial verdicts contain the complete recorded first-failure signature** (all recorded error strings present) — the runs reached the recorded failure point before the cap: the failure behavior is reproduced so far as the partial evidence shows.
- **4/14 truncated before the recorded failure point** (e.g., s1b-20261222 stopped at frame 320; recorded failure at frame 331) — no claim for those four beyond the partial trace.
- **Completing the reproduction requires a new owner grant** (e.g., a longer per-invocation time budget, such as 30 s, for these 14 named scenarios under the same 512 MiB bound and lock). No longer-time rerun was performed (advisor closeout rule).

## Scope limits

- Incomplete attempts only: no full reproduction established, no recovery claim, **no acceptance claim**. G5.01 acceptance remains blocked on the missing first-run records per the reviewer REJECT; the post-fix 149/149 sweep result is separate evidence and is not conflated with this attempt record.
- `sim.vvp` binaries (3.7 MB each) are regeneratable build artifacts (exact `tb.sv` + six staged RTL files are retained); they are not committed — their SHA-256 values are recorded in `closeout-analysis.json`. The 14 partial `trace.vcd` files are pinned as tracked evidence (retention precedent; blanket `*.vcd` ignore unchanged).
- **Reviewer:** AGENT SELF-REVIEW (qwen session) — disclosed per D05; advisor records-only verification at closeout (staged JSONs vs `137f1d7`, 14 compile rc 0 / vvp rc 124, 14 partial trace hashes).
