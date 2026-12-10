# G5.01 acceptance evidence package — 2026-12-10

**Records only.** Prepared per owner decision list D-20261210 item 4 (G5.01 acceptance held; produce the evidence package for the owner's decision). No simulation, no status change, no acceptance.

## Exact revision basis

- DUT: frozen B17 baseline, G4.07 freeze `57c21a7`. Host `rtl/g303_nibble_host.sv` sha256 `5d9b29037c153e718d553506e7579ceac16d752f86402f229dcf5d8472181e10` + 5 core files (G3/G4 baseline).
- Scope of the DUT under test: **RTL host/core fixture** (Icarus 12.0 testbench), not the integrated TT wrapper and not mapped hardware.
- Evidence commits: harness + 149-scenario suite + report v1.0 `8d8c519` (2026-11-19); retention audit `retention-audit-2026-12-04/` (local receipt `f4bdfb54…`); one-shot smoke `smoke-2026-12-04/` (commits `2a3c0b4`/`0ee8cee`); first-failure reproduction + closeout `g501-first-failure-repro-2026-12-04/` (commits `a18734f`, disclosure `ec440c8`, scope-decision correction `60ab9cc`). All local; no push.

## Inputs (pinned, retrievable)

- 149 scenarios in `scenarios/` (deterministic generator `tb/gen_scenarios.py` + `seeds.json`): H1 reset-during-activity ×4; H2 legal extremes ×2; H3 delay extremes ×3; H4 buffer/state boundaries ×4; H5 malformed requests ×5; F1/F2/F3 negative-control pairs ×6; S1 seeded 15-program streams ×100 (seeds 20261119–20261218); S1b seeded streams with one malformed element ×25 (seeds 20261219–20261243).
- Oracle: `tb/build_g501.py` + `tb/check_g501.py` (per-run terminals, per-frame status map, d_result snapshots, peer capture, run/witness counts); 10 oracle pins measured or RTL-audited.
- Runner: `tb/run_g501.py`. 14 original scenario inputs byte-identical to git `137f1d7` (sha256-verified, 2026-12-05 provenance check); 6/6 staged B17 RTL match the G4.07 freeze manifest.

## Outputs (verified results)

- **149/149 PASS** (post harness-fix): 42,720 host frames status/result-checked; 149 D05 run-records in `out/<scenario>/`; zero DUT defects; all 3 must-detect negative controls detected (verdict inverted).
- Smoke 14/14; directed 24/24; S1 100/100; S1b 25/25 (14 re-verified after generator expectation fixes; DUT oracle-consistent at every first-sweep failure point).
- 2026-12-04 one-shot authorized smoke `h4-arm-noimg`: PASS (5 frames, 0 runs, 0 bad CRC; trace.vcd pinned, 4,343 B, sha256 `b57f1bc0…457ca`); one-time execution grant exhausted.
- 2026-12-05 first-failure reproduction: attempt-1 (20 s/512 MiB envelope) 14/14 rc 124 limit-exceeded, truncated logs at frames 306–334 of 354; 10/14 retain the complete recorded first-failure error list in partial verdicts; 4/14 truncated before the recorded failure point. Out-of-envelope diagnostic (NOT approved, worker-initiated, 120 s safety timeout): 14/14 completed at 21.694–22.631 s, all checker FAIL, error lists exactly equal to the recorded first-failure lines (repeatability under the selected harness; advisor-matched).

## Acceptance clause → evidence

| Clause (G5.01 Acceptance) | Evidence | State |
|---|---|---|
| Reset during activity | H1 ×4 (uart/spi/i2c mid-run, mid-load) | covered, PASS |
| Input phases | S1/S1b 15-program seeded streams (125) + H2 extremes | covered, PASS |
| Host delays | H3 ×3 (slow host, peer pause +700, sdel 299/300 A/B) | covered, PASS |
| Buffer boundaries | H4 ×4 (ARM-no-image, write-after-commit, IMG-257 S_RANGE, seal-zero FAULT) | covered, PASS |
| Malformed requests | H5 ×5 + S1b types A/B/C | covered, PASS |
| Failures produce retained seeds | seeds.json + 14 originals byte-identical to `137f1d7`; per-seed failure summaries retained | retained |
| Failures produce retained waveforms | **14 original first-run failure waveforms NOT recovered**; 149 current VCDs present locally but untracked at the evidence commit; only the smoke attempt-1 trace.vcd is pinned | **unmet as originally worded** |

## Failures and their disposition

- 14 first-sweep failures: all traced to the harness (generator expectation model), root-caused, fixed, re-verified; DUT responses oracle-consistent frame-by-frame.
- Reproduction attempt-1: envelope-exceeded, recorded as-is (first attempt per seed is the record).
- Diagnostic set: NOT approved as an exception or acceptance evidence (no receipt lifting the 20 s/512 MiB scope).
- Advisor scope decision (2026-12-05): no more reruns or limit changes; both sets preserved exactly as local records.

## Limits and open items

1. Named reviewer recommendation (2026-12-04) is REJECT for acceptance on the retained first-sweep record: the live failure-waveform retention criterion is unmet (14 first-run waveforms + per-run verdicts not recovered). The 149/149 post-fix result is separate evidence and is not rejected.
2. The 2026-12-04 audit's stated close path: "verify durable private trace retrieval and label any unavailable first-attempt artifacts rather than recreating them as originals." Durable private retrieval of the 14 original first-run waveforms has not been established; the local G5 archive contains the report/coverage notes, not these waveforms.
3. Fixture scope: results do not extend to the integrated TT wrapper, mapped hardware, or pad timing.
4. No execution grants remain (one-shot smoke exhausted; reproduction scope closed). Any new run would need a new explicit owner grant overriding the 2026-12-05 advisor scope decision.

## Decision options for the owner

- **A — Accept with labeled limitation:** accept G5.01 on the 149/149 post-fix evidence + retained seeds + reproduced (matching) failure lists, with the 14 unrecovered original first-run failure waveforms labeled as unavailable in the G5.01 record (per the 2026-12-04 audit close path). Status → Done.
- **B — Hold:** G5.01 stays Backlog/acceptance-held pending a durable retrieval route for the 14 original waveforms (owner-provided) or a new explicitly authorized reproduction with waveform retention as the criterion.
- **C — Reject and re-scope:** not currently actionable without a new execution grant; would reopen the closed 2026-12-05 reproduction scope.

This package changes no status, no gate, and no authorization.