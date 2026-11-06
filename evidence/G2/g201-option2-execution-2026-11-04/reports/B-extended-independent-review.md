# B64 extended independent read-only review

2026-11-04. Independent AI review of `examples/g2-evaluation-harness/b64-extended` and the completed frozen build `B-extended-20261104T024607025275Z`. This is not a native rerun, human certification, architecture selection or G1 acceptance.

## Verdict and material blockers

**No material blocker was found to retaining the 25 named cases as scoped experimental B64 executable evidence.** All 25 generated image sets and commands cross-bind. All 23 short VCDs independently corroborate the public byte preload, every nominal clock edge, JSON post-state, terminal edge and RX drain. The final worker report accurately limits its claims. No confirmed DUT defect or source correction is requested.

**G2.01 remains open.** This does not accept the whole unchanged B64 operation space, complete G1 protocols or all-three completion. Material limits for any broader claim are still: B has no hardware byte-completeness/partial lifecycle; long runs lack full independent edge/callback capture; several advertised DATA/BRANCH/encoding/control classes are unexercised; framed host, conditioning, asynchronous safety and physical support are absent/unqualified; whole-system cost is unknown and the historical execution-state lower bound exceeds the provisional 256-bit guardrail. A/C owner questions (early-static-illegal timing and C ORIGIN0 missed deadline) remain unsettled. B's existing early rejection behavior does not decide A/C semantics.

### Review method and authority

I read the supplied option-2 authority/task snapshots, all-three audit §2–5, AGENTS/G1/workflow boundaries, package README/config/programs/TB/checker/orchestrator/sensitivity/cost, frozen B64/serial/assembler, manifests, commands, native/checker results, prior failure dispositions and raw trace/VCD evidence. I used Python only to read/parse/hash/re-encode stored artifacts. I did not execute project modules, assembler, checker, simulation, native tools, synthesis/physical/Evolve/ChipSim, or alter repository/Notion/worker-owned files. Only this review and its JSON/hash readback are new. No archive result is promoted or rerun.

My timing derivations and cross-bindings below are **post-run independent review**, not retroactive preregistration. The worker's existing pre-run expected config and prior timing-review record are separate evidence. I did not independently fetch live Notion or authenticate historical command timestamps.

## 1. Frozen inputs, commands and preserved failures

- Final worker report SHA256: `ccd81bbe09b530189d153d674e6755fb8b36e359fab0959d01a5c96c58ad351c`.
- `source-identity.json` SHA256: `d5b1b289e9232ca976ff4c95d6621b94426e8f13c1692309468262acc7b98d1a`. All **46 frozen source/authority files + 40 native-tool/activation snapshots** match their recorded bytes/hash and their presently accessible original files. The frozen source manifest records creation before the first command; `run.py` writes it before any version/assembly/compile command. This is internally consistent recorded provenance, not trusted timestamp attestation.
- All 25 assembly argv use the frozen original assembler and corresponding frozen program, `--capacity 256`, distinct output prefix. Compile argv uses only the frozen serial slice, B64 model and TB with `iverilog -g2012 -Wall -s tb`; no parameter override. `simulation.vvp` source-file table also names those three frozen paths. All 25 native argv use that VVP and the corresponding `.hex`, scenario/config, trace and VCD paths. All 25 checker argv use the frozen checker/config/build, not live sources. All recorded commands have project cwd and exit0.
- Tool version logs report Icarus/vvp 12.0 and project Python 3.11.16. The project wrapper and underlying Icarus installation files are copied/hashed before commands. The wrapper still executes installed tool paths, and its frozen-root `.venv` is a recorded symlink to the project environment; the Python environment/shared libraries are not a hermetic build. No hermetic/authenticated claim is warranted. The compile log retains the serial-slice missing-timescale warning; that primitive has no delays, and observed fixture clocks are 50ns.
- Both existing inventories verify without mismatch: `artifact-hashes.json` **391** entries; `final-artifact-hashes.json` **1,852** entries. All per-case `result-index.json` artifact bytes/hashes verify. All **13 protected paths** still match `protected-before.json`.
- All seven retained attempts use identical B64, serial and assembler identities. Every common expected case schedule/status is unchanged across them. Earlier failed attempts/dispositions remain: startup-X JSON; clear-delta settled-pin assertion; peer/posedge race; accidentally shifted STOP; stale-branch-response checker assumption. The STOP miss is an actual retained fixture counterexample, not a discarded DUT pass. The final 25-case build is complete and later than the retained 21-case pass. No DUT patch was made.

Principal hardware identity: B64 `fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`; serial `1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4`; assembler `151a6d45003f6f9711778e8646a2391bfd9e6b6d4df5cf2ef99cf92834c20603`.

## 2. Actual loaded controls, not imposed firing

The TB drives only declared public clear/load/image/TX/seal/arm/start/STOP/drain and external peer ports. Its `dut.*` accesses are read-only observations/assertions. There is no force/release, DUT array/state assignment, action-enable injection, direct PC/Shift assignment, reduced watchdog or behavior implemented in Python. DUT `fire` comes from old active-record validity, readiness, STOP and reject guards. Native SV owns fetch, decode, old-state serial/loop updates, RX publication, pin routing and terminal status.

I independently cross-bound **all 25** `.bin`, byte `.hex`, big-word `.rows.hex`, metadata and listings. The files contain **22 distinct byte images**: some named cases deliberately share an image while changing public RX capacity or peer input. Each bin equals parsed hex and little-endian packed row words. Separately re-encoding the explicit frozen source rows using the documented bit fields/enums reproduces every word, including reserved-zero bits. Metadata row fields/index/byte offset/kind/label/word/bytes, overall size/count/capacity/entry/source path/SHA256/CRC and listing words/physical bytes all agree. Sizes are **16–64 bytes**, not full workload mappings.

For all **23 short cases**, VCD records every public image write in address order and exactly the bin's bytes; public TX writes match configured count and A6 data; single clear→seal→arm→start ordering and public start configuration match. This independently closes the worker checker's image-form binding gap for these frozen outputs, without changing that checker or claiming a new pre-build check. The two long cases bind by frozen source/command/image provenance and startup landmarks, not a missing preload VCD.

Different loaded controls on the same hardware really produce different resident behavior: persistent PP/OD route attachment, combined shift+drive, detach/constant/release, input-dependent taken/not-taken branch, counted loops/call/return, WAIT and DATA RX/TX. Fixed TB delays supply inputs/STOP and a terminal-tail observation window; they do not instruct DUT firing.

## 3. Independent latency and semantic boundaries

All edge numbers are relative to the public start edge0. JSON `time_ps` is **posedge+1ps** settled observation; immediate pin callbacks occur at the actual event timestamp. Synchronous reject/STOP stores terminal `run_ticks=E−1`; accepted TERM stores E.

| Boundary | Hand derivation and observed frozen witness |
|---|---|
| Cold byte assembly | Request lane0 at1; old responses consumed2..9, lane7 makes active post9; earliest ordinary action10. Source requests/registered responses and active row words match the physical bytes. |
| TX delivery | Cold TX row first issues its request10, pending response becomes old-valid after11, consume12. `tx_due_unready` due10 rejects ILLEGAL at10, no consume or inserted wait. Empty0 and repeated second consumption reject, not zero-fill. |
| Successor miss/hit | Matching successor requested at retirement p can act no earlier than p+9 when it was not already valid. Route DATA12→SET19 reflects prefetch begun10. Old-valid successor at route ACT60 gives SET61, without a new fetch gap. |
| Final-fill/retire tie | At18 old response lane7 and retirement coincide, but old look_valid=0: post18 active0/look_valid1, promotion19, earliest effect20. Due20 succeeds; due19 cannot act at promotion19 and faults20. TERM after effect20 cold-refills and acts29. No same-edge last-byte forwarding. |
| Taken branch | At10 taken branch selects row3 while simultaneous false-row request is canceled (`response_valid=0`). Taken path acts20, TERM29. False path keeps matching row1 fill and acts19, TERM28. |
| Resident due/old state | Route old A6 supplies Driven1 while simultaneous SHIFT_ONE makes Shift4D at40. Later old4D supplies Driven0 at60; attached actual pin changes. SET61 detaches to constant low; ACT80 explicitly releases. Early due does not fire. |
| WAIT | First true at10 has span0. Stability5 reaches span5 at15. Timeout5 also expires15, so real success/expiry tie loses to WAIT_TIMEOUT. Timeout6 succeeds15. The 10ns pulse557..567ns after entry lies between samples; resumed high647ns is sampled13..16, giving span3 and success16. |
| RX first-byte provenance | At60/80/100/120/140/160/180/200 sampled input bits are **00111101**; separate old-Shift evolution reaches3D. Only accepted RX write/count change is220. STOP280 vetoes next due publication; RX_FULL rejects261 immediately when next row becomes eligible, even though its due is280. Both retain/drain only first3D. |
| Full RX | `rx_full16` publishes16 copies of loaded literal3D, reaches count16, rejects next publication361, and drains addresses0..15 as valid3D. It proves extent/address/count behavior, **not sixteen independently received complete bytes**. |
| Global watchdog | First real reject at edge2,000,000 with pre ticks1,999,999. Waiting local timeout would expire later. In TERM tie, peer goes high1ns before edge1,999,999; WAIT succeeds into old-valid TERM, but watchdog wins next edge. No timer parameter or state injection. |

**Unit correction:** 2,000,000 × 50ns is **100ms of simulated RUN time**, not two minutes. Each final long native process took about25 seconds of wall time. "Real watchdog" here means all nominal edges were executed at the unshortened limit, not real-time wall duration or independently qualified physical clock/watchdog.

## 4. Capture, terminal time and checker scope

Independent JSON parsing verifies **4,372 paired edge records** and **115 immediate pin callbacks**, exact sequence/time order, case firing/terminal schedules, recorded-edge clock spacing, entry-relative host ticks, terminal status, output release, actual run_ticks progression at recorded RUN edges and terminal/tail run_ticks hold. All23 short VCDs contain every rising/falling edge at nominal50ns, match every JSON settled post-state for public pins/status/Shift/Driven/counts/RX, and continue through the fixed configured window. Their16-address post-terminal RX sweep and public validity/data bounds agree. No clock samples are relabeled immediate callbacks.

Examples of actual physical timestamps (not run_ticks labels):

| Case | Public start | Terminal edge / time | Stored terminal ticks |
|---|---:|---:|---:|
| route_pp | 3,125ns | 81 / 7,175ns |81|
| rx_stop | 3,525ns |280 /17,525ns |279|
| rx_full |3,525ns |261 /16,575ns |260|
| rx_full16 |2,325ns |361 /20,375ns |360|
| watchdog_wait/term |1,125ns |2,000,000 /100,001,125ns |1,999,999|

The two long runs each contain **47 paired landmarks, zero pin callbacks and no VCD**, ending at host tick2,000,004. Native `always @(posedge clk)` assertions check no early stop/reject on every RUN edge and watchdog kind/reason/fire-veto at2M. These are meaningful native safety assertions plus bounded observational evidence, **not independent checking of every unlogged state/pin/clock edge**. Their RX count is0; the fixed drain mostly precedes termination, and a full post-terminal16-address sweep is neither captured nor claimed for them.

For all23 short VCDs, independent readback also finds a JSON callback timestamp at every settled VCD change of DUT intent/peer/raw/observed signals. The last callback at each timestamp matches VCD settled values, and fixture resolution is correct at every change timestamp after clear. PP contention remains X; OD release with peer low remains0; P6 X/P7 Z remain visible. At shared timestamps some earlier callbacks intentionally pair new intent with not-yet-settled raw values. Neither VCD nor callback ordering certifies internal delta causality; the worker checker does not fully validate every intermediate callback. This is a disclosed limit, not an X-to-zero shortcut.

The checker independently asserts expected fire/status, old-data/control writes, response data/lane, attached route and resolved pins, selected veto/tail holds and RX readback. It hardcodes fixture TX A6 deliberately and does not constitute a general B simulator. Existing11 corruption artifacts/results reject their named faults for the intended reason; these are checker sensitivity tests, not11 more HDL runs. I inspected them and their retained command/result records, but did not rerun them.

My readback adds run_ticks and generated-file/23-short-VCD consistency to these frozen results only. It does not upgrade the frozen checker's future coverage. Internal phase/wait/route/fetch hold and every possible ordinary simultaneous veto are still not exhaustively checked. Expected illegal cases prove selected fault/veto behavior, not whole-decoder legality.

## 5. Costs, untested classes and continuing boundaries

`cost.json` exactly preserves the existing `cost-b64.json` bytes. All8 categories are present; each missing-bits field is null, and whole-system storage/area/timing/power/pass are null. The raw256B image + TX16B + RX16B is2,304bits. Historical declared execution267 + support107 =374 nonarray bits; historical optimized262 +107 =369. These remain source-bound historical counts, not new synthesis or technology area. Execution alone exceeds the provisional256 by11 declared /6 optimized under the favorable classification. No limit increase, state hiding or new physical verification is implied. Separate old record-fetch component area is not B64/whole-chip area and cannot fill missing support with zero.

The scoped25 establish useful positive composition and retained negative behavior. They do **not** exhaust DATA loop-load3–6; other BRANCH conditions/invert; arbitrary reserved/field/address legality; all fetch cancellations; CALL/return/address corners; WAIT_ORIGIN/RUN_ENTRY/saturation; every STOP/multieffect/cancel stage; full host/RX-partial/recovery lifecycle; asynchronous selection/reset; clock loss; physical timing/CDC/pads/electrical/watchdog independence; full UART/SPI/I2C/held-out mappings; or total required cost. No coverage percentage is justified. These omissions are honestly listed; no exhaustive rerun or new hardware case is required to retain the narrower experimental result.

Assumptions/constants are unchanged: experimental256B/16TX/16RX, ideal conditioned wires, 20MHz/50ns, 1ps settled sample, TXA6, first RX3D, P0..5 pullups/P6 X/P7 Z, fixed windows120/310/410/2,000,004, loaded due/wait values and fixed peer/STOP delays. The fixture's retained +7ns peer adjustment and compensated STOP delay remove a sampling race without changing model/G1 constants or preregistered case schedules. **I changed no constants.**

## Final disposition

Retain the final25 native/check results, prior failures, new independent cross-binding and all stated unknowns as B-only evidence. No source changes or new native cases are requested by this review. Continue A/B/C separately, resolve pending A/C semantic choices with the owner, and leave G2.01/requirements/G1 status open. No winner is selected.
