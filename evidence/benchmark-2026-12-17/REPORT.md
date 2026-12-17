# C128 benchmark evaluation - 2026-12-17

Target: tt_um_g3_c128_256 (D07-v2), handle `js-challenge-d07v2`, 20 MHz.
Harness: `benchmark/run_benchmarks.py` (cases: `benchmark/cases.json`).
Transport: `chipsim workbench` CLI / chipsim MCP connection (same managed tool inventory). No raw simulator invocations.

## Runnable case results (7/7 PASS)

| Case | Name | Status | Criterion | Detail |
|---|---|---|---|---|
| E1 | t1_record_binding | PASS | J7 | repo_log_sha_match=True |
| E2 | verdicts_content | PASS | J7 | bridge_sha=8ba61cb1b8bce7c6b2fdd64a329b99f16d1e3e42ed567c21a958452b77e870e4, repo_copy_match=True, t |
| E3 | physical_bindings | PASS | J6 | gds_expected=8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36, precheck_testcases=10 |
| S1 | rtl_hash_pins | PASS | J4 | files=7, all_match=True |
| S2 | final_netlist_digest | PASS | J4 | expected=164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b, actual=164f1be251c3836f6a |
| S3 | image_budget | PASS | J1 | limit_rows=16, limit_bytes=256 |
| S4 | acceptance_case_set | PASS | J4 |  |

Static checks verify RTL hash pins, the final netlist digest, image budget fit and the acceptance case set
against repo records. Evidence checks verify archived verdicts, GDS and precheck results through the
ChipSim bridge (digest-bound `inspect_recorded` / `evidence` / `artifact_read`), including byte-for-byte
comparison of bridge content against the repo copies.

## Jane Street judging criteria (re-confirmed from the competition pages, 2026-12-17)

Jane Street publishes no fixed scoring weights. Flexibility is the main thing; beyond that they look at
which protocols are demonstrated, architectural uniqueness, design/verification quality, and the write-up.

| # | Criterion | Status | Basis | Gap |
|---|---|---|---|---|
| J1 | Flexibility (main) | PARTIAL | Loader/record engine demonstrated at RTL (G4.04 switching 6/6 B17; G5.04 loader/STOP 12/12; G4.05 budget closure 15/15); S3 confirms all program images fit 16 rows/256 B; D07-v2 RTL control 6/6 (E2) | PS/2 execution proof and blind holdout protocol are BLOCKED (P1/P2); no new execution runs authorized |
| J2 | Protocols demonstrated | PARTIAL | UART 10/10, SPI 8/8 (modes 0-3), I2C 10/10 (100/400 kHz), switching 6/6 - archived RTL (A1-A4); PS/2 static-only 21/21 model assertions; held-out C10 qualified-negative disclosure (A6) | Archived results are B17-revision; PS/2 has no execution proof; blind protocol not demonstrated |
| J3 | Architectural uniqueness | DOCUMENTED | Program-as-data microcoded record engine, PHASE-pair timing machine, 16-row image model; G7 release docs | No measured uniqueness metric (none published) |
| J4 | Design and verification | STRONG, gaps disclosed | Multi-level evidence: RTL acceptance 6/6 at D07-v2 (E2), STA 3 corners clean (worst slow +4.3313 ns), DRC 0, LVS unique, physical 72/72, precheck 10/10 (E3 closure-verified), harness re-verifies all digests via bridge (S1-S4, E1-E3 PASS) | GLS T1 FAIL stands (reset idle contract, X-escape at 1.55 us); T2-T6 NOT RUN/HOLD; CASE-3 INCONCLUSIVE, grant spent; no SDF-annotated GLS locally |
| J5 | Write-up | PRESENT | G7 release docs (VERIFICATION, ARCHITECTURE-OPERATION, LIMITATIONS), TOTAL REVIEW, handoff INDEX, benchmark.md + this report | Final entrant AI-use statement is owner-fill |
| J6 | Submission requirements | READY pending owner gates | Public-repo content complete: RTL, tests, passing GDS/precheck (E3), architecture/ISA docs, assembler + example programs (G3 goldens), verification write-up | Repo is local; publication is an owner decision (intended: muchmirul/protocol-emulator-asic, private) |
| J7 | Sign-off (TT flow + precheck; GLS recommended) | OPEN | Clean TT flow + precheck attempt2 10/10 archived and closure-verified (E3) | GLS recommended by Jane Street: T1 FAIL unresolved; criterion (b) unmet until reset study or accepted waiver |

No numeric score is assigned: Jane Street states there is no fixed weighting.

## Blocked cases and required authorization

- **R1 rtl_acceptance_rerun**: No simulation authorization; gate holds unchanged. Authorization: Owner run grant for the exact scope (benchmark.md 'Before any future execution'). Existing TB; historical RTL 6/6.
- **P1 ps2_execution**: Peers unqualified; no grant. Authorization: Separate grant; PS/2 peers/vectors need project-specific qualification (bridge qualification record).
- **P2 blind_protocol**: No sealed selection exists. Authorization: Independent reviewer selects+seals protocol; evaluator access contract; grant.
- **G1 reset_diagnostics**: No grant; T1 FAIL preserved. Authorization: Separate grant for reset-variant study; T1 FAIL stands and is excluded from CASE-3.
- **G2 case3_collision**: Grant spent; verdict INCONCLUSIVE. Authorization: New prospective decision; the one-shot CASE-3 grant is spent (D-20261215-case3-verdict-adjudication).
- **G3 t2_t6_gate**: HOLD; NOT RUN. Authorization: Accepted CASE-3 evidence + explicit enablement; T2-T6 are HOLD.

## How benchmark.md and bridge.md help

**benchmark.md (ASIC repo) turns the judging criteria into a pre-registered case registry.** Each case
declares its criterion mapping, evidence level (static/evidence/rtl/gate/board), MCP route, and
authorization state. This focuses effort on the weakest criteria instead of re-running passes, keeps the
scorecard honest (VERIFIED vs ARCHIVED vs BLOCKED vs NOT DEMONSTRATED), and makes the exact owner
decisions visible. Any evaluator can re-run `list`/`static`/`evidence`/`evaluate` and reproduce the verdicts.

**bridge.md (ChipSim, implemented by the owner) routes every benchmark operation through the managed
workbench interface with digest-bound evidence.** Bindings pin the netlist, GDS, verdicts and precheck
results by SHA-256; `inspect_recorded`/`evidence`/`artifact_read` return authenticated bytes. The harness
uses this to prove archived evidence matches the repo copies byte-for-byte (E2), that the GDS and
precheck closure match the release record (E3), and that the missing-waveform limitation is surfaced
explicitly rather than hidden (E1: status log-only). Future runs stay managed (plan, job, artifacts)
with authorization enforced at the tool layer, so each blocked registry case maps 1:1 to a real
ChipSim capability.

**Together:** benchmark.md defines *what* must be proven and to what standard; bridge.md defines *how*
to prove it reproducibly through one managed interface. The combination converts "we claim PASS" into
"anyone can re-verify digest-bound evidence and re-run the authorized scope."

## Limitations

- No new simulation was run; simulation cases remain BLOCKED pending authorization.
- Archived protocol results are B17-revision; D07-v2 RTL control 6/6 was verified from verdicts.json (E2), not re-executed.
- T1 FAIL stands; no SDF-annotated GLS is possible with the local toolchain.
- Board/silicon: not fabricated; no board result exists (B1 N/A).
- Binding IDs come from the ChipSim bridge qualification record; that record is the binding source of truth.
