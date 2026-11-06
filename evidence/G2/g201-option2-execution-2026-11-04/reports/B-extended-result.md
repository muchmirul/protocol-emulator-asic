# B64 extended loaded-image result — 2026-11-04

**25 named native SystemVerilog cases passed their scoped checks. G2.01 remains open. No G1/protocol/physical pass, architecture selection or human certification is claimed.** Model/assembler/old harness/protected files unchanged. Parent independent review is still required.

## Reproducible evidence

Final frozen build: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/B-extended-20261104T024607025275Z`.

- Before-command inventory: `source-identity.json` (SHA256 `d5b1b289e9232ca976ff4c95d6621b94426e8f13c1692309468262acc7b98d1a`). It freezes all sources/model/serial/assembler/TB/checker/orchestrator/programs/cost/README/wrapper plus supplied authority and protected inventory. Native tool wrapper and underlying binaries/modules were also copied and hashed **before** commands.
- Exact argv/cwd/environment/start/end/exits/logs: `commands.json`. Compile and all25 assemblies exit0. All25 native processes exit0, all25 checker processes exit0. Expected hardware faults are named positive semantic checks, not G1 successes.
- Final per-case artifacts and SHA256: `result-index.json`, including byte image/listing/rows/meta, native logs, trace, VCD where applicable, native exit and checker output. `artifact-hashes.json` is the post-run inventory; final added review/sensitivity/preservation files are additionally bound by `final-artifact-hashes.json`.
- Version logs: `iverilog-version.log`, `vvp-version.log`, `python-version.log`. Underlying Icarus/vvp and `ivl` tool files have before-command hashes under `tool-identity/`. Commands use the frozen project wrapper, with recorded `.venv` symlink to the existing project environment. HDL inputs are frozen absolute paths; native tool wrapper still executes its recorded installation path, not the copied binary. Hash/cmd chronology is self-recorded, not authenticated attestation.
- Checks: final25 contain **4,372 paired edge records**, including two47-record watchdog landmark captures; **115 immediate pin callback records** across23 short cases. All23 short cases have full VCD/JSONL from startup through their fixed terminal-tail windows. The two long cases have **no full-edge JSONL/VCD**: they execute every native50ns clock edge through host tick2,000,004 with every-edge watchdog assertions plus bounded initial/500k/terminal landmarks. No clock compression or state injection.
- `sensitivity.json`: **11/11 deliberately corrupted checker inputs rejected for the intended reason**, script process exit0; these are not11 extra simulations. Old/new source, lane, immediate callback, truncated tail, tail state, hash, native exit, missing cost/null, prefix and real WAIT tie inputs are covered. Raw corruptions remain under `corruptions/` with command/result records.

## Named cases and preregistered timing

Expectations were recorded in `cases.json` **before assembly/compile** and read-only reviewed by another AI agent. RUN entry is public start edge0. A synchronous STOP/reject at edgeE freezes run_ticks atE−1; normal TERM storesE. Schedules below are edges, not relabeled counter values.

| Case | Image bytes | Expected executed actions / terminal edge | Result |
|---|---:|---|---|
| `route_pp` | 56 | 12:r0, 19:r1, 40:r2, 60:r3, 61:r4, 80:r5, 81:r6; terminal81, reason0x01 | Native0/check0 |
| `route_od` | 56 | 12:r0, 19:r1, 40:r2, 60:r3, 61:r4, 80:r5, 81:r6; terminal81, reason0x01 | Native0/check0 |
| `rx_stop` | 64 | 10:r0, 40:r1, 60:r2, 80:r2, 100:r2, 120:r2, 140:r2, 160:r2, 180:r2, 200:r2, 220:r3, 240:r4, 260:r5; terminal280, reason0x03 | Native0/check0 |
| `rx_full` | 64 | 10:r0, 40:r1, 60:r2, 80:r2, 100:r2, 120:r2, 140:r2, 160:r2, 180:r2, 200:r2, 220:r3, 240:r4, 260:r5; terminal261, reason0x17 | Native0/check0 |
| `tx_empty` | 16 | no accepted action; terminal10, reason0x16 | Native0/check0 |
| `tx_twice` | 24 | 12:r0; terminal19, reason0x16 | Native0/check0 |
| `rx_zero` | 16 | no accepted action; terminal10, reason0x17 | Native0/check0 |
| `branch_true` | 40 | 10:r0, 20:r3, 29:r4; terminal29, reason0x01 | Native0/check0 |
| `branch_false` | 40 | 10:r0, 19:r1, 28:r4; terminal28, reason0x01 | Native0/check0 |
| `control` | 48 | 10:r0, 19:r1, 28:r1, 37:r2, 46:r5, 55:r3, 64:r2, 73:r5, 82:r3, 91:r4; terminal91, reason0x01 | Native0/check0 |
| `zero_loop` | 16 | no accepted action; terminal10, reason0x13 | Native0/check0 |
| `return_empty` | 16 | no accepted action; terminal10, reason0x13 | Native0/check0 |
| `nested_call` | 32 | 10:r0; terminal19, reason0x13 | Native0/check0 |
| `policy_forbidden` | 16 | no accepted action; terminal10, reason0x15 | Native0/check0 |
| `policy_od_high` | 16 | no accepted action; terminal10, reason0x15 | Native0/check0 |
| `fault_priority` | 16 | no accepted action; terminal10, reason0x13 | Native0/check0 |
| `wait_tie` | 16 | no accepted action; terminal15, reason0x11 | Native0/check0 |
| `wait_success` | 16 | 15:r0, 19:r1; terminal19, reason0x01 | Native0/check0 |
| `wait_pulse` | 16 | 16:r0, 19:r1; terminal19, reason0x01 | Native0/check0 |
| `watchdog_wait` | 16 | no accepted action; terminal2000000, reason0x10 | Native0/check0 |
| `watchdog_term` | 16 | 1999999:r0; terminal2000000, reason0x10 | Native0/check0 |
| `finalfill_hit` | 24 | 18:r0, 20:r1, 29:r2; terminal29, reason0x01 | Native0/check0 |
| `finalfill_late` | 24 | 18:r0; terminal20, reason0x13 | Native0/check0 |
| `tx_due_unready` | 16 | no accepted action; terminal10, reason0x13 | Native0/check0 |
| `rx_full16` | 40 | 10:r0, 40:r1, 60:r2, 80:r2, 100:r2, 120:r2, 140:r2, 160:r2, 180:r2, 200:r2, 220:r2, 240:r2, 260:r2, 280:r2, 30… (all listed in cases.json); terminal361, reason0x17 | Native0/check0 |

Actual binary sizes are16–64B for these witnesses (not full baseline mappings). `rx_full16` is40B; its16 copies of3D test address/count/readback capacity, not16 separate received complete bytes. Complete received provenance is specifically `rx_stop`/`rx_full`: eight loaded SHIFT_INPUT effects sample00111101 into3D, atomic DATA writes at220; second partial sample occurs260. STOP vetoes attempted second DATA at280; RX_FULL instead rejects first availability261 before due280. Both preserve/drain exactly the earlier3D.

## Tested/untested matrix

| Obligation | Actual evidence | Limit / not established |
|---|---|---|
| Loaded controls/unchanged hardware |25 actual finite byte images, public preload/start/drain, no DUT-state/array writes or force; same frozen model | Not a framed G1 loader/generic held-out protocol result |
| Attached serial route/old state | PP and OD SET attachments persist; oldA6->Shift4D+Driven1 at40; later old4D->Driven0 at60 visibly changes actual pin. Constant-low detach61, explicit release80; real peer low after DUT release, subclock callback and unused X/Z retained | Not pad/electrical/CDC or complete asynchronous-callback truth certification; PP peer contention produces X, no X coercion |
| Memory/stalls | Cold action10 vs TX action12; request/registered-byte lanes/rows; TX old-valid consume once, empty/repeated consume, timed10 unready fault; final-fill/retirement18 promotes19/action20; due19 faults20; old-valid hit at row retirement60->61 | Not every stale-fill/last-response collision or arbitrary loader/address encoding; image bin/hex/rows/meta are individually hashed but checker does not independently cross-bind all generated forms |
| RX/prefix | Received3D atomic write/readback, STOP280 and RX_FULL261 canceled next publication; emptyRX0,16-slot full/overflow361 and drain-valid bounds | B lacks hardware ShiftValid/nbit/collect/partial flags. It does not enforce byte completeness; program provenance supplies it for first3D only |
| Control | Taken INPUT branch10 cancels false-row byte response; true20/false19 paths; LOOP0/1 two-count boundaries, CALL/RETURN and zero-loop/empty-return/nested-call faults; explicit old control-register update checks | Other BRANCH conditions/invert, DATA loop-load classes3–6, max CALL target/address corruption, arbitrary encodings and loop16 control variants are not exhaustively checked |
| WAIT/time | WAIT_ENTRY success15, false10ns pulse then uninterrupted high13..16, genuine stable_success=1/expired=1 tie15 with timeout winning; early due holds/deadline miss | WAIT_ORIGIN/RUN_ENTRY, max span/saturation, all source timing, clock tolerance and physical latency untested |
| Safety | Public STOP cancels actual RX write; forbiddenOE, OD-high, zero-loop+policy simultaneous fault chooses lower0x13; actual2M watchdog during waiting and against prefetched TERM. Pins release and checked ordinary writes vetoed. Terminal-tail state/output subset holds | Not exhaustive simultaneous reasons/global-veto paths. Veto/tail checks omit run_ticks hold and internal phase/wait/route/fetch hold. No async reset/selection, clock-loss path, framed host/recovery or independent physical watchdog |
| Costs | Frozen unchanged historical `cost.json`: all8 categories present, mapped area null; raw image256B+TX16+RX16=2304bits; historical267 declared execution+107 support=374bits with separate optimized262+107=369 | Counts are preserved historical source-bound background, not remeasured synthesis/area. Missing host/conditioning/safety/physical support stays unknown/null; no total/mapped/physical pass |
| Independent checks | Separate expected data/old-state, pin/time, and fault expectations in Python; native watchdog assertions; read-only timing/code review;11 corruption rejections | AI-authored checks/review are not human certification, exhaustive proof or parent independent review |

## Failures retained and disposition

Seven unique frozen native builds were made, **151 assemblies,7 compiles,62 native processes** in total. All native processes exit0. Five earlier attempts stopped on checker/harness disagreement; each failure and raw trace is retained with `disposition.json`. These are not DUT defects, not discarded or relabeled passes:

1. `B-extended-20261104T023924545789Z`: numeric `%0d` startupX emitted invalid JSON. Fix: quote hierarchy diagnostics, retaining raw X.
2. `B-extended-20261104T024026175762Z`: checker wrongly required settled unusedX/Z within clear timestamp delta. Fix excludes only initial/clear timestamp from that settled assertion; callbacks remain.
3. `B-extended-20261104T024057757745Z`: RX peer transition exactly on posedge produced mixed immediate pre peer/resolved observation. Move peer transition origin+7ns between edges; sampled bit sequence and expected action ticks unchanged.
4. `B-extended-20261104T024142354916Z`: chained STOP accidentally also shifted+7ns, so expected280 veto was absent and second RX write/TERM occurred. Subtract7ns from later STOP delay to retain original13999..14001ns pulse. This preserved native counterexample exposes the fixture error.
5. `B-extended-20261104T024220011653Z`: checker required image response-valid even for taken-branch canceled stale false-target byte. RTL correctly cancels at10, true target fires20, TERM29. Fix explicitly checks canceled response0; no expected timing retiming.
6. `B-extended-20261104T024239817279Z`:21-case native+checker pass; retained predecessor to final stronger25-case freeze.
7. `B-extended-20261104T024607025275Z`: final25-case native+checker pass;11 corruption rejections follow.

Pre-run independent timing review corrected the unexecuted initial route TERM expectation71->70. Before any native build, the route loaded program was extended with explicit later release80/TERM81. No timing expectation was silently retimed after native observation. No confirmed DUT defect appeared; no model patch was made.

## Identities, assumptions and preservation

- `examples/g2-connected-model/candidate-b/g2_b64.sv`: `fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`
- `examples/g2-connected-model/g2_serial_slice.sv`: `1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4`
- `examples/g2-connected-model/candidate-b/assemble.py`: `151a6d45003f6f9711778e8646a2391bfd9e6b6d4df5cf2ef99cf92834c20603`
- `examples/g2-evaluation-harness/b64-extended/tb.sv`: `73bb50c39b16178e032239c03329a7fba179d613ed1a685a03fd9f13ac0078cc`
- `examples/g2-evaluation-harness/b64-extended/check.py`: `6b7383984f97abe3ff0affe71b5fbe93008950fb35fb42c8fdb10943b8831e42`
- `examples/g2-evaluation-harness/b64-extended/run.py`: `42068ecc2d1cabd6aa923cdb7f7f9d8f9425cb563b9d2f0b2cbd94bbbdb59c30`
- `examples/g2-evaluation-harness/b64-extended/sensitivity.py`: `7bff57603a0525aae498f387e9a88ec63620d28d819787b5dcc14d7c2fb6b1c0`
- `examples/g2-evaluation-harness/b64-extended/cases.json`: `4879371a3427eb0feffa95e9e10aaf918d9d0c352e8a7e5ad71af258149efce1`
- `examples/g2-evaluation-harness/b64-extended/cost.json`: `f3720c37c94fe3e6e09043113804c059d6f7601614dd53b442028ee8491ece63`

Authority is the supplied fresh `notion-theses-after.json`, `notion-task-after.json`, linked requirement snapshots0–2, audit§2–5, AGENTS/G1/separation read before engineering; no independent live Notion fetch is claimed. No Notion, active ASIC/config, protected13, archive, reset implementation, old harness/evidence/model/assembler changes. `preservation-after.json` confirms all13 hashes and all old harness read-file bytes. No physical/Evolve/ChipSim, synthesis/route/formal, archive reuse, push or release.

Assumptions/constants: ideal already-conditioned observed pins and zero pad/front-end delay; nominal20MHz/50ns;256B image variant; finite TX16/RX16; TXA6, first received3D; P0..5 pullups/P6externalX/P7undrivenZ;1ps settled sample; fixed windows120/310/410/2,000,004 ticks; due18/19/20/30/40/60/80; WAIT5/6/20 and stable5/3; peer pulse10ns, peer origin+7ns adjustment solely to avoid sampling-race fixture; watchdog remains actual2,000,000. These are experimental fixture constants, **no G1/model constant changed**. Complete per-case configuration is frozen in `cases.json`.

Whole baseline UART/SPI/I2C mappings, all advertised operation/decoder legality, full memory/loader/fault matrices, held-out protocol, framed host, partial status/recovery, asynchronous safety, external timing/conditioning/CDC/pads/clock-corners and whole-system cost/physical feasibility remain unestablished. No coverage percentage or full .01 acceptance is asserted.
