# G5.01 Evidence-Retention Audit (14 first-failing S1b seeds) — 2026-12-04

Records-only, delegated-approval inventory. No task acceptance, no hold lifted, independent of the G5.04 disposition. No fresh HDL, no mass-add of VCDs, no deletion, no upload, no new publication, no hardware/C3, no status/gate change.

## Scope

Per the delegated approval (advisor `fpga chip js`, 2026-12-04): inventory the existing traces/backups and known private artifact index for the **14 original first-sweep-failing S1b seeds**; match them to genuinely original artifacts or record unavailable/unknown with rationale; distinguish original vs final trace identities; add SHA-256 and durable retrieval pointers where substantiated. If no original survives, record the gap and stop; do not re-create as original.

## The 14 original first-failing seeds

From `out/sweep-summary.txt` (git-tracked, `sweep done 2026-11-19T14:31:40Z: pass=111 fail=14`), all type-A/B:

- `s1b-20261221`
- `s1b-20261222`
- `s1b-20261224`
- `s1b-20261225`
- `s1b-20261226`
- `s1b-20261228`
- `s1b-20261231`
- `s1b-20261233`
- `s1b-20261234`
- `s1b-20261236`
- `s1b-20261238`
- `s1b-20261239`
- `s1b-20261240`
- `s1b-20261241`

## Retention finding

The 14 first-sweep FAILs were **generator expectation bugs** (not DUT defects; report §3.2, 3 root causes). The generator was fixed and the 14 scenario files were regenerated (report §3.2: "deterministic regeneration changed only the 14 files — git-verified"); all 14 re-ran PASS.

**Consequence for retention:** the *scenario files* changed between the two commits, so the **original (pre-fix, buggy-expectation) scenario files survive in git history** at commit `137f1d7`, and the **final (post-fix) scenario files survive** at `8d8c519`. The **`trace.vcd` files do NOT survive as original artifacts**: `*.vcd` is git-ignored (`.gitignore:4`), and the on-disk `out/s1b-*/trace.vcd` for all 14 are the **rerun** (2026-11-19 15:16–15:21 UTC, matching the run-record dates), i.e. the PASS attempt, not the first failing attempt. No backup, `.bak`, `original*`, or `*first*run*` copy of the 14 failing traces exists anywhere in the tree (searched). The original per-run `run-record.txt`/`verdict.json` for the 14 were likewise overwritten by the rerun (current on-disk values are the PASS rerun).

So: **original scenario identity = RETAINED (git); original trace identity = NOT RETAINED (overwritten + git-ignored).** Seeds are RETAINED (`scenarios/seeds.json`).

## SHA-256 and durable retrieval pointers

Original scenario files are durably retrievable from git history (`git show 137f1d7:<path>`). No re-creation was performed; these are the genuine pre-fix artifacts.

| seed | original scenario SHA-256 | original durable pointer | final scenario SHA-256 | final durable pointer | original trace.vcd | current (rerun) trace.vcd SHA-256 / pointer |
|---|---|---|---|---|---|---|
| s1b-20261221 | `07211723cbfd09252ba46b4745f8d3344d240eb1d0d41e348b1e2f10f66c37a4` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261221.json` | `c0c56761284078b322018aeeb10083b4597be6c3190f984021776afa51ea63ac` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261221.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `acb17eab0833a204ea13b64f2d2f5f4f675e5077c638551d7844325b5cb04e16` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261221/trace.vcd` (rerun, PASS) |
| s1b-20261222 | `9c90fe46fd9541bbf4b92d26a17139097a55d0f7f8915c35514f6a2e83ec711c` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261222.json` | `8786557ca5829521bcf258fbf621e3e50b54c299b2bce54d9f36a1e521d61e86` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261222.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `a2de148c73deb797c9fc357e49e87b4aedfb08e4b150d99fda5caa6e1fb6a3b8` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261222/trace.vcd` (rerun, PASS) |
| s1b-20261224 | `652ab0cc424a9c2abdb80fa12c6397778da3e000aa2acf97c92ef5ac67128619` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261224.json` | `454ff30ee7709e7d41f98760aaa809f85a088500bfbb971a1cc98365756320f4` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261224.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `9c3ae8073f51541cc8e9bf38bc54dde6d80e21ef47b5baba3f2f49614fc55aeb` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261224/trace.vcd` (rerun, PASS) |
| s1b-20261225 | `4d96a795cde80b32ebddf0067ffdffe3d4e7268f2bd523c0d0c8b3d218884cbc` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261225.json` | `003c4aaf4b7ae0bd5a4b2dca8411954b3bd1696a323eb623309e382812570119` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261225.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `2b15e24d1eb13077e445a0ee1c7e9bc435c9266cc75040a51b7da52cd4275931` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261225/trace.vcd` (rerun, PASS) |
| s1b-20261226 | `ccf30aa62f9bef41bd3be97597c467e6786fac28d5a0fc9918cb14f98fe6f1ff` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261226.json` | `24d32e07c479afcc2c9c9fa7c32ff9de173d7f4871a150e3eb985af03bb47d20` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261226.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `ca3b2f18b7a48f6013bb3cb4edcceaa76be04dbc5a62454eaee7fb732c2d218c` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261226/trace.vcd` (rerun, PASS) |
| s1b-20261228 | `32c99f1d9169591f2a8e1bc415b102e8631209feb7ebd97338cff839c9728893` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261228.json` | `5ed6998a148fef32c22cabd7f66d093c7695f35f70df2cbe720484c498a8da43` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261228.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `ed42b7fbb68acc8d49197ce98019c00255b6e4051c6060e8e07acc8626054943` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261228/trace.vcd` (rerun, PASS) |
| s1b-20261231 | `ceaefe208727dc35befe6885f3d63e7c3be5da096ae6eace53584e218ceabeff` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261231.json` | `f5011aceb455a77ea094db7da917851cb996583d6d922d230f431a732509bfbd` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261231.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `67fd91c858050738e3e31ce72db58b54fbef9432a10c789de7886ce3760fd36a` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261231/trace.vcd` (rerun, PASS) |
| s1b-20261233 | `c9e2b7ed6f5fcdc54e4ccf350fd9dc14e63c4762d9ebbcc913b5f5c7711d0ae8` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261233.json` | `fa2500f6d507274936f4df588742dfd755b23cf43b53717cfecc7bcf0400f396` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261233.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `8d5830ceffc9040e6360ec21d8dc46d9d4bd925910c365784bfa83bf5d252ca4` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261233/trace.vcd` (rerun, PASS) |
| s1b-20261234 | `a46ef726e4943daf35d8b39b6a56db75a16e769693e8ca6ef49a88b658409947` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261234.json` | `87ec4ebd46c9e1b919f0399eb08ae04aacc34cd63ae71866e177a833dc4fae92` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261234.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `d0d039e5d6944f080c1ac37ca20e470d3083cd41fdbdc464c01b92e354111cd2` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261234/trace.vcd` (rerun, PASS) |
| s1b-20261236 | `913c5c8e2be6733befe2f0967e85ed3a29cfb1cc17a40b046d40ef09fdb2d9c7` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261236.json` | `7355fc1660a9f1f85e391728485b0a9f82ca5f1c9095917ca2515ca4bfc49b78` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261236.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `6ebb92370a0a4813f8789b526f02274eabeafd62551c03ca2e55d8f62dc51a2e` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261236/trace.vcd` (rerun, PASS) |
| s1b-20261238 | `15f375eeb2e75d6d23fcea91de74b7105e1f0839d900cd6253227a5b770c9fc2` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261238.json` | `5b6ceff55982463f2a08cc41d5f95a12a41238d964938d91e99bc54f704486f6` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261238.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `d67c45fd9f7b8fadc3c036ee3988f1b31c09340c5a64e39092673cd0aa6cfb23` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261238/trace.vcd` (rerun, PASS) |
| s1b-20261239 | `3b8153fd4fc2fececafd9d42a326214b3db7c841102c225ac534c4d7425ad7d5` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261239.json` | `8c06678b6644bc41ee1824278f276b2e1907174d7cdbb39321f05f7d98a204ae` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261239.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `22ebc15483a8698dc8f36aaeab615191c628a6775486849250cf50f7e05154b3` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261239/trace.vcd` (rerun, PASS) |
| s1b-20261240 | `743e5dbf513a472c6a8441c9ecc01d92c2561deef6c1f02208077c7af36e4320` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261240.json` | `9503f691f3454a30ce210820b166e340a4b047df1e2f2e30b2bc0bc9fd007215` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261240.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `e470a9a180b913fec0b515bdb6c6a411b7d283400ff58e28aa2861ae39f5dc30` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261240/trace.vcd` (rerun, PASS) |
| s1b-20261241 | `616461dc991014e5794b6d55b75b06321d2b3f2ca06cf50dedb7c278d11f3b7a` | `137f1d7:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261241.json` | `294a5f0be3154fbab11c7405eed38540d70490c02f0aa2c56a38ad66f5d75340` | `8d8c519:evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/s1b-20261241.json` | NOT RETAINED (overwritten; `*.vcd` git-ignored) | `38804a4838bd0409a553e9f65d16d77b4960dd3c52fc7248e2f14ce1a80a84b4` | `evidence/G5/g501-adversarial-seeded-2026-11-19/out/s1b-20261241/trace.vcd` (rerun, PASS) |

Seeds: `scenarios/seeds.json` SHA-256 = `54fe34be67b5e0885280279c3e6fde95d798f67cdd74321ea74039801a5b0170` (len 1527; S1 ×100 seeds 20261119–20261218, S1b ×25 seeds 20261219–20261243; deterministic regeneration input).

Sweep summary (records the 14 first failures): `out/sweep-summary.txt` (git-tracked).

## Gap recorded (no original survives)

- **Original `trace.vcd` for the 14 first-failing seeds: NOT RETAINED.** Overwritten in place by the 2026-11-19 rerun and excluded from git by `.gitignore:4` (`*.vcd`). No backup/archive copy exists. Per the delegated instruction, this gap is recorded and **not** re-created as original (re-running would produce the current PASS attempt, not the first failing attempt).
- **Original per-run `run-record.txt` / `verdict.json` for the 14: NOT RETAINED** as first-attempt records (overwritten by the rerun; current on-disk values are the PASS rerun, e.g. s1b-20261221 `verdict.json` = `{"pass": true, "frames": 354, "runs": 15, "crc_bad": 0}`, run-record date 2026-11-19T15:16:25Z).
- **Rationale / what IS retained for the first failing attempt:** the first-failing *input* is fully retained and re-derivable — the original pre-fix scenario files (`137f1d7`, buggy expectations), the seeds (`seeds.json`), and the first-failing *verdict text* in the git-tracked `sweep-summary.txt` (exact per-seed FAIL reasons). The DUT behavior at every failure point was oracle-consistent (report §3.2); only the generator's expected values were wrong. The waveform (`trace.vcd`) of the first attempt itself is the one artifact that does not survive as a distinct file.

## Known private artifact index

No separate named "private artifact index" file exists in the tree. The durable index is the git history of this private local repo: original artifacts at `137f1d7`, final at `8d8c519`, sweep summary and per-run D05 records (run-record/verdict/native.log/tb.sv/scenario.json) git-tracked under `out/`; `trace.vcd` and `sim.vvp` git-ignored. `sim.vvp` is regeneratable (`python3 tb/run_g501.py <scenario>.json`).

## Boundary

Records-only inventory. No gate/status/REQ change, no HDL, no hardware/C3, no release, no public push, no new protocol selection inferred. G5.04's prerequisite is G5.01; G5.05 and G5 stage acceptance are not prerequisite to G5.04 task disposition. Awaiting owner disposition on G5.04.
