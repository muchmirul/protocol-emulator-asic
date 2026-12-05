# G5.04 Gap D — split oracles on frozen B17 (exceptional control)

Owner-authorized ("solve it", 2026-12-04), attempt-1, 2026-12-04. First attempt per bench is the record; no retries. This run re-executes the three unchanged D07-v1 split oracles against the frozen B17 top to formally confirm the known reset/deselect/STOP discrepancy. It is digital simulation of the wrapper, not installed-pad or silicon evidence.

## Scope and provenance

- Benches (unchanged D07-v1 oracles, sha256-verified against the "benches" block of `evidence/G5/d07-candidate-v2/reset-stop-switching/controls/captures/results.json`, 3/3 match):
  - `reset_tb.sv` `68f6a4f3...bcf124`
  - `edge_tb.sv` `892840b1...82032f`
  - `stop_tb.sv` `5368a408...bdb644c`
- DUT: frozen B17 top, 7 sources at `evidence/G5/glasgow-c3-planning/spi-loopback/sim/rtl/`, sha256 re-verified read-only before compile against the `rtl_and_reviewed_semantics` set of `evidence/G4/g407-freeze-20261118/freeze-manifest.json`, 7/7 match (B17 `g303_nibble_host.sv` = `5d9b2903...81e10`).
- Exact argv per phase and all exit codes: [provenance.json](attempt-1/provenance.json). Order as in the recorded D07-v2 controls argv: bench first, then the seven sources.
- Envelope per native invocation (smoke-2026-12-04 pattern): `cd` repo root, `( flock -n 9 || exit 75; ulimit -v 524288; timeout -k 5 20 <command> ) 9>evidence/G5/native.lock 1><log> 2><stderr>`. No invocation hit flock-busy (75), and none exceeded 20 s / 512 MiB (compile 0.04-0.07 s, run 0.03-0.06 s wall).
- Tools: iverilog 12.0 (stable), vvp `/home/dev/.local/bin/vvp`; repo HEAD before run `309ce60`.
- No bench in this set contains `$dumpfile`; no `trace.vcd` was produced.

## Per-oracle result on B17 (recorded transcripts, attempt-1)

| Oracle | Expected on B17 | Actual (first attempt) | Verdict |
|---|---|---|---|
| `reset_tb` (reset/deselect) | FAIL — OE persists under reset/deselect | **FAIL** — vvp exit 1, `reset_tb.sv:69` `not EMPTY at edge 3` at 576 ns. Fails in the `start_driving` reset-release prelude, before modes 0-3 are reached. | oracle violated |
| `edge_tb` (first sampled physical STOP) | pass or partial, record actuals | **FAIL** — vvp exit 1, `edge_tb.sv:69` `not EMPTY at edge 3` at 576 ns. Same reset-release prelude failure; the STOP edge-1 sequence is never reached. | oracle violated |
| `stop_tb` (eight groups incl. collisions) | pass or partial, record actuals | **FAIL** — vvp exit 1. Group 1 collide=0 passes (`loader collide=0 checked first core RAM WE + next host shadow byte`); collide=1 fails at `stop_tb.sv:149` `same-edge fetch RAM WE` at 18,252 ns (fetch RAM write not cancelled by same-edge physical STOP). Groups 2-8 (pending START, GPIO, RX commit, END/overflow, framed STOP, collision groups) not reached. | oracle violated |

Per-transcript failure detail (from [reset_tb.log](attempt-1/reset_tb.log), [edge_tb.log](attempt-1/edge_tb.log), [stop_tb.log](attempt-1/stop_tb.log)):

- `reset_tb` / `edge_tb`: `check_release` requires EMPTY + request-ready (`uo=8'h10`) at the third rising edge after reset release (G1.06 reset/selection sequence step 2). On B17 the DUT is EMPTY in state but request-ready asserts one edge late (fourth rising edge), so the prelude fatal fires at edge 3. The recorded transcripts contain no further output; the mode 0-3 stopped-clock reset/deselect sequences and the edge-1 STOP sequence are therefore not exercised in the recorded evidence.
- `stop_tb`: the recorded collision failure is a direct D07 STOP-priority violation — on the STOP edge the fetch unit's RAM write enable remains asserted (`fetch_write!==0`), i.e. the loader write is not aborted by the sampled physical STOP (priority rule 2 in `docs/reset-recovery.md` §3).

## Diagnostic characterization (not oracle evidence)

To state the observed OE behavior precisely, two read-only diagnostic probes were run in `/tmp/b17-diag-probe` (outside the repo, not committed; same 20 s / 512 MiB envelope; unchanged bench frame prefix verbatim, tolerant ready-wait only). They confirm B17 exhibits the known discrepancy in all three control modes:

- **Stopped-clock reset (mode 0):** from RUN (state=5, OE=01), clock stopped, `rst_n=0`: OE stays 01 at +1 ns, +500 ns and +1000 ns (expected: OE=0 within the same assertion). After reset release the core is still RUN (state=5, OE=01) after six edges — the session resumes without a valid selected reset (expected: EMPTY, ready at edge 3).
- **Stopped-clock deselect (mode 1):** from RUN, clock stopped, `ena=0`: OE stays 01 for 1000 ns (expected: OE=0 masked immediately). After reselection without reset the run resumes (state=5, OE=01) — no session lockout (expected: no resume).
- **Running-clock physical STOP:** from RUN, `stop=1`: at edge 1 (first rising edge sampling STOP high) OE persists (OE=01) and reason is still 00; OE clears and reason latches 03 only at edge 2 (expected: OE cleared, reason 03, state STOPPED at edge 1). This is exactly the recorded discrepancy class "OE persists through edge 1 under STOP".

## D07-v2 recorded result (cited, not re-derived)

`evidence/G5/d07-candidate-v2/reset-stop-switching/controls/` (report.md + run.py + captures/results.json): the same three unchanged benches, same argv pattern, passed on all seven hash-verified D07-v2 sources at candidate commit `ffe5f64` — all vvp exits 0, all transcripts identical to the v1 references after host-path normalization (`same_transcript: true` for all three). Per that controls report the D07-v2 candidate closes Gap D at the wrapper simulation level; it is a local candidate, not an installed or frozen revision.

## Conclusion

- **B17 formally exhibits the exceptional-control discrepancy on all three oracles**: `reset_tb` and `edge_tb` fail in the reset-release prelude (request-ready one edge late at edge 3) and `stop_tb` fails the first STOP-collision group (same-edge fetch RAM write not cancelled); the diagnostic probes additionally confirm OE persistence through edge 1 (reset: indefinitely with clock stopped; deselect: indefinitely; STOP: cleared only at edge 2) and session resume across reset/deselection, so B17 violates REQ-008/015/019 as specified in `docs/reset-recovery.md` §2-§3.
- **D07-v2 (candidate-only, `ffe5f64`) is a validated fix path for Gap D at the wrapper-simulation level** per its recorded controls (three unchanged benches, 7/7 hash-verified sources, full transcript match); promotion/install remains an owner decision — nothing in this run changes freeze, adoption, gate, or publication status.
- Limits: wrapper-level digital simulation only; no pad/reset-cell, timing, or silicon claim; `stop_tb` groups 2-8 and `reset_tb` modes 0-3 were not reached on B17 because the oracles fail earlier (recorded as actuals, expectation not forced); diagnostic probes are characterization aids, not oracle evidence.

## Closeout qualification (advisor-delegated, records-only, 2026-12-05)

This section qualifies two wording overclaims in the sections above and records the preservation of the diagnostic probes. It supersedes the inconsistent wording; the recorded per-oracle results and transcripts are unchanged.

1. **"Indefinite" OE persistence — qualified.** The diagnostic probes observed OE=01 through the full **1,000 ns stopped-clock observation window** (samples at +1 ns, +500 ns, +1,000 ns) for both stopped-clock reset (mode 0) and stopped-clock deselect (mode 1). The persistence is **not demonstrated beyond that window**; the word "indefinitely" in the Conclusion is superseded by this bounded observation.
2. **Fetch RAM write — qualified.** The recorded observation is that the fetch RAM **write-enable signal (`fetch_write`) remained asserted before the sampled STOP edge** (the `stop_tb.sv:149` `same-edge fetch RAM WE` assertion at 18,252 ns). This record makes **no claim of a committed RAM update** — RAM contents were not probed in the recorded evidence. "The loader write is not cancelled/aborted" is the D07 priority rule (REQ-015, `docs/reset-recovery.md` §3) that the assertion tests; the B17 FAIL stands as an oracle violation.
3. **Reach limits — no overclaim.** `reset_tb` modes 0-3, the `edge_tb` STOP edge-1 sequence, and `stop_tb` groups 2-8 were **not reached** on B17 (the oracles fail earlier). Recorded as actuals; no claim is made that the remaining sequences ran or passed.
4. **Diagnostic probes — preserved.** The worker's read-only probes from `/tmp/b17-diag-probe` are preserved as a separate local appendix: [diagnostic-probe-appendix/](diagnostic-probe-appendix/) (`probe.sv`, `probe2.sv`, `probe.log`, `p2.log` copied with SHA-256 readback verified; `manifest.json` lists all 12 source files with digests — the 0-byte compile logs and the regenerable `.vvp` binaries are not copied). The probes remain **characterization aids, not oracle evidence**, and their observations are finite (1,000 ns window).
5. **Independent verification (advisor):** 7/7 B17 source hashes, 3/3 bench pins, and 6/6 phase log/stderr pairs independently verified; D07-v2 remains the validated candidate-only fix path for Gap D at wrapper-simulation level; promotion/install is an owner decision.
