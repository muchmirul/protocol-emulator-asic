# Independent bounded G2 search-report evidence review

Date: 2026-10-30. Reviewer: separate AI evidence reviewer, not owner approval or human certification.

## Disposition

**The completed portions support an honest bounded-search report. They do not support original G2 gate acceptance, selection of an architecture, or a whole-baseline/whole-system pass.** The draft states this distinction correctly and should retain it. No further architecture implementation or new tests are required merely to report the search outcome.

Reviewed report: `/home/dev/protocol-emulator-asic/docs/g2-search-report-2026-10-30.md`.
Reviewed snapshot SHA-256: `c8ff6cd85fbebf0f8bdd371d70405fb788d0c102720d605eb82ed43a9a78de15`.
This is the revision containing B's 267/262-bit resource mismatch and I2C checker/peer self-test counts, but still containing final physical/B-regression/evidence-index placeholders. Later edits are outside this review unless explicitly noted.

## Authority and acceptance boundary

Read active `AGENTS.md`, `docs/g1-approval.md`, `docs/workflow-separation.md`, `docs/resource-budgets.md`, and the supplied Notion authority snapshot:

`authority-before-loaded-and-physical.json` SHA-256 `a55678a10d5451272608bf4ca01e488bc856237e309907784023bec867e3803d`.

The snapshot's G2 exit criteria still require at least three bounded candidates compared, a chosen candidate supporting the baseline in the model, and critical implementation evidence. G2.01 requires common assumptions and observable pin events/stalls/memory latency/total cost; G2.05 requires actual latency/cost/integration evidence. A report on a bounded search is not these acceptance claims. The user clarification permits stopping and reporting unresolved results; it does not retroactively establish missing evidence or alter numerical contracts. The draft preserves this correctly, including unselected architecture, incomplete whole-chip evaluator, absent A/C executable mappings, incomplete B baseline, and no preselected held-out protocol.

Resource budgets remain provisional exploration targets, not organizer maxima. The draft correctly records a mismatch rather than widening the 256-bit guardrail or discarding it without owner review. A/C analytical rejection is scoped to their proposed v0 networks, not every possible architecture or encoding.

## Completed claims checked

| Claim | Evidence and finding |
|---|---|
| Connected feature and tests | `feature-validation.json` records existing ChipSim checkout `35ba254382ed9fa579efc2ee11fe087fcfe8a8c9`, 20 passes / 0 failures / 0 skips with actual tools, and retains the wrong-working-directory failed attempt. `chipsim-feature-availability.md` supports old PATH checkout and connected-v1 limits. This was reuse/validation of an existing feature, not a new feature authored in this search. |
| Serial state | `serial-slice-checker/results.json` supports 557,056 one-edge cases, 4,352 sequences, and two wrong-requirement failures. Repository `serial-model-progress.json` and correspondence scope support 2,432 supplied original-HDL cases. One-edge rule coverage is not temporal proof or full-domain HDL equivalence. |
| Fetch primitive | `record-fetch-checker/results.json` supports six 128/256 × R4/R8/R16 variants, 24,126 edges, 847,062 checks, 5,422 writes, and six wrong-latency failures. The draft correctly excludes full host/reset/global consumer safety. |
| Native fetch view | `record-fetch-native-01/review-summary.json` supports 31 public ports at 101 timestamps, literal unknown handling, and partial capture of five nondigital checker strings. The source/RTL/wave view is not a gate netlist or proof of executed-statement tracing. |
| A and C | `candidate-ac-control-formats.md` explicitly defines A's 7-tick retirement-to-action boundary and at least four serialized actions per sustained SPI bit; C's 19-tick transition and 391-bit proposed allocation. The draft labels these analytical proposals, not measured complete implementations. Tentative image counts are not assembled sizes or impossibility proofs. |
| B resources | `candidate-b-state-cost/state-inventory.json` and `report.md` support 267 declared / 262 optimized execution bits as a deliberately favorable lower bound, 107 separately classified support bits, 1280/2304 raw store bits, and 1649/2673 optimized total stored bits. The updated draft reports the mismatch, not a pass. Generic Yosys state counting is correctly distinguished from CMOS5L area. |
| Physical synthesis | `synthesis-results-01.json` and `synthesis-review-01.md` support mapped area 101398.4622 / 192704.3622 µm², 1139/2164 FF cells, 1024/2048 retained image bits, slow setup +16.032889/−15.456334 ns, and worst hold −0.440382/−0.456194 ns. Both exit0 results are correctly not called timing closure. Adapter logic is included, not freely subtracted. |
| Fast-I2C analysis | `fast-i2c-observation-feasibility.md` supports the independent-delay counterexample, endpoint-specific transition uncertainty, 52-tick conditional period bound of approximately 31.319 ns consecutive-delay difference, and limits on ideal three-sample filtering. The draft does not turn a conditional construction into qualified hardware or universal impossibility. |
| I2C test infrastructure | `i2c-candidate-checker/checker-tests-01.log`, `recorder-check-result.json`, and `peer/evidence.json` support 18 checker tests, six recorder crossings, and seven peer self-tests. These are correctly not counted as a loaded candidate/peer/threshold-chain result. |

### B final-source evidence already available for fan-in

`candidate-b-independent-check/results-final-pin-checks.json` and `independent-research-report.md` report 20 positive nominal single-byte/frame cases, 3 intentionally wrong requirements rejected, and 28,892 positive assertions. I independently summed the recorded per-run assertion counts and checked source/image identities; no simulation was rerun.

- 16 SPI cases: modes0–3 × four TX/RX patterns. Recorded 16 clock edges / 8 samples, 500 ns halfcycles and 550 ns CS lead/lag.
- Four UART TX cases: one 8N1 frame each, 174 nominal ticks / 8700 ns per bit.
- These final checks use `fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`, matching current source and all five final compile snapshots.
- Nine distinct current source/checker/image inputs referenced by the result manifest match their hashes. Earlier source results remain separate historical evidence.
- B image manifest sizes/hashes also match actual binary files: single-byte SPI modes0/2 88 B, modes1/3 72 B, UART TX 64 B; multibyte SPI modes0/2 136 B and modes1/3 128 B. The latter remain assembly-only in this evidence scope.
- Parent defect regression manifest labels late-fill and unused LOOP-target checks **self-authored**, not independent protocol acceptance. Keep this separation in final prose. A non-distinguishing earlier late-fill test is retained and must not be counted as catching the defect.

No UART RX, loaded I2C, 16-byte transfer suite, conditioned-I/O timing, full G1 host/reset/safety matrix, or complete baseline follows from these final B tests. Positive pin cases also do not themselves prove the two malformed/boundary cases were fixed; use the separately labeled parent-review regressions for that statement.

## Area arithmetic and scope

G1 no-macro/no-reservation screening denominator is `0.40 × 902417.2416 = 360966.89664 µm²`. Dividing the measured synthesis totals gives **28.0908% and 53.3856% of that allowance**. The draft's 28.1% / 53.4% figures are correct. They are not die/core utilization, remaining usable capacity, or a whole-system pass. The draft properly keeps the FF image/fetch block distinct from B and from full host/TX/RX/control/conditioning/safety/clock/reset/routing costs. Do not sum generic B bits and this physical block as though that were a mapped candidate-area measurement.

The isolated physical assumptions are explicitly disclosed: clock constraint 20→49.9950005 ns, uncertainty 0.25→0.5 ns, I/O max5/min0 ns, inherited buf4/6 fF/0.15 ns/5% derate. Active approved constants are not changed by these experiments. The cited synthesis-SDC limitation is retained; ABC target is not complete SDC qualification.

## Source identity and preservation checks

Current authoritative source SHA-256 values:

- Serial: `1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4`.
- Fetch: `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150`.
- B: `fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`.

Serial source matches original imported source and independent checker snapshot. Fetch source matches all six independent checker compile snapshots, native review snapshot, and both physical inputs. B matches state-cost snapshot and final independent compile snapshots. All 16 physical input-manifest entries (eight per variant) match current files.

All 13 entries in `protected-start.json` still match current bytes: AGENTS, active counter RTL/test/config/info, and approved requirements/G1/workload/interface/reset/resource documents. This checks that listed protected set; it is **not** an exhaustive fresh byte audit of every historical G0/G1 evidence file or proof of live Notion immutability. Final preservation wording should cite its actual manifest coverage.

## Remaining report corrections / fan-in only

1. **Resolve the temporary physical wording inconsistency.** The overview says “Full 256B physical result is recorded below” while the physical section says pending. At this review there is a launch record and no final physical summary at the physical root. Replace the forward completed-result wording, or fill in the actual final outcome, terminal stage, area/timing/violations and identities. A failed or incomplete run is a valid search result; no repair, relaxation or rerun is required to finish the report.
2. **Replace B's pending final-source placeholder with the now available exact final-source result**, retaining one-byte/ideal-digital scope and separate self-authored boundary regressions. The updated resource mismatch needs no further design work.
3. **Finish the evidence index and preservation coverage.** Provide concrete paths and hashes for the report's claimed evidence, including final B, physical outcome, A/C formats and timing analysis. A promised future index is not itself reproducibility evidence. Do not silently point final-source claims to historical B runs.
4. Optional wording: “existing connected feature, validated in newer checkout” is clearer than “New ChipSim connected feature” under “What was actually built,” because feature reuse is recorded, not new feature implementation in this search.

These are reporting/identity fan-in items, not reasons to reopen architecture search. Missing full baseline, host, conditioning, physical qualification and owner acceptance are legitimate reported limits, not obligations to solve before delivering the bounded-search report.

## Review limits

Read-only source/report/manifest inspection and arithmetic/hash checks. No implementation changes, new tests, synthesis, route, Notion edits, remote actions or gate updates. No constants changed by this review. Physical final-result validation remains outside the reviewed snapshot. No claim of formal equivalence, analog/CDC/PVT/silicon qualification, complete test correctness, human certification, or G2 gate pass.
