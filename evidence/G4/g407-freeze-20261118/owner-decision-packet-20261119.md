# G4.07 owner decision packet (evidence addendum)

Date: 2026-11-19T18:44:43Z | Status: **DRAFT support — no freeze, tag, or acceptance is claimed or altered.**
This packet adds new evidence and recommendations to `review-record.md` (unchanged).
Baseline HEAD at preparation: `8d8c51997cbde2aa6e4b847a4e3a8741b332e315`.

## Decision 1 — G4.07 review decision + G4 gate acceptance (owner/named reviewer)
Evidence now on file (all evidence level, all committed):
- G4.01 UART 10/10 (`7909dc3`), G4.02 SPI 8/8 (`8246329`), G4.03 I2C 10/10 (`aa928c5`), G4.04 closed (`fa3534c`) on B17.
- G4.05 15/15 per-row exact closures + B17 15/15 re-verification (`201b308`); chipsim 0.3.0 cross-check i2c-rs 3499 exact.
- G4.06 COMPLETE attempt 2 (`b4ec5b0`): B17 8x4 die 69.2233% util, DRC 0, LVS match, antenna 0, 0 timing violations 3 corners, power 8.480 mW.
- G5.01 COMPLETE (`8d8c519`): 149/149 adversarial+seeded scenarios PASS, zero DUT defects, 10 oracle pins, 3/3 negative controls detected.
- NEW (2026-11-19T18:44:43Z): cross-toolchain corroboration on chipsim managed iverilog — h5-crc8 and h4-seal-zero directed scenarios both pass the full G5.01 checker (stage 1.0/1.0 each; jobs `aa193313-1e77-45ec-b524-39df450aeb72`, `54b57365-3913-4f66-8aa8-94df43a0c4ae`; evidence `evidence/G5/g501-corroboration-chipsim-2026-11-19/`).
- NEW: red-team evolutionary stimulus search (pi-durateam job `4d8c398b-fb78-4d71-b8fe-864f0e5009d5`, 20 iterations, command-evaluated against B17) running; result to be appended when verified.
Recommendation for the owner's consideration: **pass** the G4 gate, subject to D1–D3 dispositions below.

## Decision 2 — Freeze revision and tag
Suggested tag remains `baseline-hw-v0.1` (proposal only). The draft inventory bound to
`51cd2ad1556c23d688e7c991f337586b05263290`. Post-draft commits (`2ba661c`, `d52135e`,
`137f1d7`, `8d8c51997cbde2aa6e4b847a4e3a8741b332e315`) added G4.07 draft documentation and G5.01 evidence only — no baseline
artifact changed (see Decision 5 evidence). Owner may freeze at either commit; freezing at
the current HEAD `8d8c51997cbde2aa6e4b847a4e3a8741b332e315` is recommended so the tag covers the G5.01 verification evidence.

## Decision 3 — Open defects D1–D3 (dispositions)
- **D1** B17 slow-corner setup margin +3.112 ns (B15 was +3.622 ns): 0 timing violations at
  all 3 corners in the G4.06 B17 run. Recommendation: **accept** as a recorded characteristic
  (positive margin; no mitigation required in G4 scope).
- **D2** max-slew slow corner 18 vs 7, within checker tolerance: no DRC violation raised.
  Recommendation: **accept** within checker tolerance, recorded.
- **D3** provisional 40%-utilization objective NOT MET (69.2233% vs 40%, carried from G3.06):
  Recommendation: **confirm CD-1 retirement** of the provisional objective and record
  69.2233% as the frozen PPA baseline (utilization was a provisional screening objective,
  not a challenge pass criterion). Owner call.

## Decision 4 — Contract promotion + assembler format reference selection
Both candidates exist and are hashed in the freeze manifest:
- `docs/operation-config-contract-v1.0-draft.md` sha256 `501a9b6e8461020e73b087b818e185ae3fcbff986ac7bf9f0bd030975fd35a6f` (G2.07 draft; the host-frame/operation contract all 15 baseline programs and all 149 G5.01 scenarios were built against).
  Recommendation: **promote to v1.0 at freeze** (content unchanged or minor edits at owner's option).
- `examples/g2-connected-model/candidate-c/ASSEMBLER.md` sha256 `e5caf894596d4a94ad001ec548869882d4bb27fc1b28a5b9dc2ecb00cca904f7` (+ `assemble.py` `2a4aa29d7991...`) — the C128 v0 experimental assembler format (per the G2.01 candidate-ac control-formats proposal).
  Recommendation: **pin this revision** as the operation/assembler format reference; golden program.json format (per-WP `tools/goldens/*/program.json`) remains the de-facto program description format for the 15 baseline cases.

## Decision 5 — Baseline commit confirmation (NEW EVIDENCE)
Read-only re-verification of the freeze manifest against the current disk state as of HEAD
`8d8c51997cbde2aa6e4b847a4e3a8741b332e315` (2026-11-19T18:44:43Z): **140/140 file hashes match, 0 mismatch, 0 missing** (all `path`+`sha256`
entries across the six sets, including the 21-file tt deck inventory). The baseline artifact
set is byte-identical to the draft inventory; the intended baseline commit remains valid —
no re-freeze at a different commit is required.

## Not decided here (owner-only, per draft discipline)
- **D4**: G3 owner acceptance + CD-1/CD-2 sign-off — not evidenced locally; owner to locate or disposition.
- **D5**: G5.05 held-out protocol selection — owner decision post-freeze (G5.05 depends on G5.04); deliberately not suggested.

## Method note (self-review disclosure)
Prepared by the same agent session that built the G5.01 evidence (no independent reviewer).
Hash re-verification was read-only (sha256 recompute; no file touched). The chipsim
corroboration ran on the managed iverilog (separate process tree from the local Icarus 12.0
runner) with the identical B17 RTL (hash-verified in the benchmark fixed-inputs) and the
identical G5.01 checker; both stage reports are 1.0/1.0 with zero failure cases.
