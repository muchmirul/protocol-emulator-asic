# G2.01 B64 native debug attempt — invalid capture, VCD correspondence passes

Date: 2026-11-03. Private evidence only. **The attempted synchronized source/RTL/wave event capture is INVALID, not a valid PARTIAL recording.** No old-shift combined portable event session is available. Native HDL simulation completed and the mapped native VCD agrees with the parent's fresh stock run. No architecture/candidate choice, G2.01 acceptance, human certification, protocol qualification, formal or physical result follows.

## Actual outcome

| Action | Native exit | Result |
|---|---:|---|
| Existing assembler through project `.venv/bin/python` | 0 | Actual32-byte/4-row image, entry0, binary SHA256 `4e6d10751044b9e7eb05a8ae0e4f16fc9ed90ad769478423fbfbc60ce4e7324c`, CRC9053. |
| Existing instrumented Icarus compile through `scripts/run-tool.sh` | 0 | Unchanged four SV snapshots; warning: `g2_serial_slice` lacks explicit time unit/precision. No source fix. |
| Existing instrumented vvp with actual image and plusargs | 0 | RUN entry1925ns; finite fixture finish6927ns; done1/fault0/reason01,49run ticks, TX1/RX0. |
| Unchanged existing ChipSim collector API | 1 | Rejected: `HDL debug: process event lacks an elaborated process.` No `debug.json` or successful `result.json` was emitted by this attempt. |
| Existing failed-recording API | 0 | Valid **diagnostic/source-only** fallback;0validated events,0elaborated objects. Not a successful capture. |
| Failed-source combined-layout snapshot | 0 | `failed-source-wave-120x40.txt`: BROWSE source plus empty RTL/signal panes, explicitly no simulation events. |
| Existing ChipSim VCD comparator | 0 | All47public DUT ports,421timestamp samples,0–6927ns;0input/output differences or unavailable values; matching coverage. |
| First waveform-only snapshot | 1 | Unsupported `--view signals`; error retained in `waveform-only-120x40.txt`. No HDL recapture. |
| Corrected waveform-only snapshot | 0 | Supported `--view wave`; `waveform-only-wave-120x40.txt`, waveform only. |

One compile/simulation/collection attempt only. Failed outputs were retained; no repeated capture, signal removal, fabricated process, event filtering/relabeling, simulator/ChipSim/core/testbench patch, installation, or limit change. Commands and combined stdout/stderr logs are saved. `diagnostics.json` states that Bash provides combined streams, not independently attributed stdout/stderr.

## Why collection is invalid

`events.jsonl` contains4220event records and501observe declarations; `design.jsonl` has1251raw objects/2435raw static edges. Both raw streams have their normal end records. Twelve process events name `p:`, which has **no matching elaborated process**. They occur at raw seq112/113 (0ps),232/233 (75000ps),1952/1953 (2375000ps),2303/2304 (2825000ps),2798/2799 (3425000ps),3367/3368 (4325000ps). `raw-stream-audit.json` preserves the exact records and original indices. The collector's validation failure is evidence of unsupported capture, not a DUT failure. The raw data was not repaired to pass validation.

The documented fixed bounds remain512observed digital signals and100000events (plus width/byte/design bounds in `capture-limits.json`). This attempt is below those two counts and emits no raw limit records. It still is not complete. Five runtime strings (`image_file`, `scenario`, `vcd_file`, `observer.pre_snapshot`, `observer.trace_path`) are unobserved. Several function-local values and integer objects (`observer.edge_id`, `observer.seq`, `observer.time_in_ps.time_in_ps`) are unobserved. The backend emitted no `unsupported` records for these; absence of such diagnostics is **not** support. Do not remove them or suppress capture to obtain a pass. No validated observer VCD projection was possible.

Source browsing is not statement execution. Raw/static objects are elaborated RTL, not synthesized gates or physical circuits. Timestamp-final VCD comparison drops intermediate same-time ordering, process locations, delta/scheduler information and unmapped signals. Matching47ports is bounded correspondence only, not whole-design equivalence.

## Exact source and tool identities

| Snapshot | SHA256 |
|---|---|
| `g2_serial_slice.sv` | `1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4` |
| `g2_b64.sv` | `fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af` |
| `b64_observer.sv` | `746ceb64150dcedf7199604866851352f3ad869c1b6a42724dc525fc4b1cf1aa` |
| `b64_harness_tb.sv` | `1af220656c0c047e5ffed7fd6d39a19c3cbc420601f7a3d878f904a20b27d2f2` |

`source-identity.json` binds originals to compile snapshots; `final-source-identity.json` confirms all four originals still match. `input-identity.json` includes actual program/assembler/assumptions/trace contract/observer documentation/checked-tool wrapper bytes. `image-identity.json` records each actual assembled output. Hex file SHA256 is `f8bf7e8905e770a541f36e94818f7e00be64a179cf40a104054008dfd1e88a85`; this matches the parent's image bytes.

Explicit ChipSim checkout: `/home/dev/chipsim-sync-20261027`, revision `35ba254382ed9fa579efc2ee11fe087fcfe8a8c9`, Node22.23.2. Debug doctor exit0 identifies protocol `chipsim-1`, Icarus v12_0 at `/home/dev/.local/share/chipsim-debug-tools/iverilog/bin/`. `tool-identity.json` binds exact CLI/collector/validator and compiler/runtime/tool bytes. No PATH substitution, tool/config/registration change or package install. Doctor availability is not correctness certification.

## Review and reproducibility

Every command has a `*-command.txt`, log, and exit/result JSON. `project.json` is a descriptive standard HDL source manifest, **not** a complete `hdl run` recipe: ordinary `hdl run` lacks image/length/scenario/trace/vcd runtime plusargs. Manual native `scripts/run-tool.sh` commands supply those args without changing source or tools. `collect-native-debug.mjs` uses the existing exported collector API; its failed log is untouched.

- `design.jsonl`, `events.jsonl`, `trace.vcd`, `trace.jsonl`: exact fresh native evidence.
- `stock-vs-instrumented/comparison.json`: successful47-port timestamp comparison.
- `stock-identity.json`: binds the parent's stock VCD, frozen source hashes and exact identical image bytes.
- `failed-debug.json`, `failed-source-only.session.json`: existing source/diagnostic fallback, no event/RTL/value recording.
- `failed-source-wave-120x40.txt`: actual source-only failure layout, not a claimed synchronized review.
- `waveform-only-120x40.txt`: initial display-command error; retained, not overwritten.
- `waveform-only-wave-120x40.txt`: corrected supported `--view wave` render, no source/RTL execution.
- `review-markers.json`: native SV JSONL landmark, **not** a valid ChipSim event cursor.
- `review-summary.json` and `review-summary-02.json`, `capture-limits.json`, `raw-stream-audit.json`: machine-readable honest outcome and display-correction addendum.
- `review-sha256.json`: final artifact hash inventory (does not hash itself).

The SV trace landmark is edge69, rising at3425ns, sampled3425.001ns. Pre-PC1/fire1/phase-age30 reads ShiftA6; post Shift4D/Driven1/P0value1/OE1. This is actual fixture observer/VCD evidence, not statement stepping. A portable combined event session **at this action is unsupported** because collection failed.

Open the preserved waveform (no source execution/RTL):

```sh
node /home/dev/chipsim-sync-20261027/scripts/chipsim.mjs --vcd /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-completion-20261103T082820Z/b64-chipsim-native-20261103T085709788148Z/trace.vcd
```

Inspect the failure and exact embedded source in the combined **layout**, with no execution/RTL/wave values:

```sh
node /home/dev/chipsim-sync-20261027/scripts/chipsim.mjs --hdl-debug /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-completion-20261103T082820Z/b64-chipsim-native-20261103T085709788148Z/failed-source-only.session.json
```

## Scope, assumptions and unchanged authority

Read root `AGENTS.md`, G1 approval/workflow, fresh supplied `notion-{theses,task}-harness-start.json`, both parent gap audits, ChipSim `AGENTS.md`/`AGENT_CONTROL.md`/`HDL_DEBUG.md` and retained record-fetch native recipe before this work. The supplied Notion files are authority snapshots, not a child live fetch. No Notion change, owner disposition or status change was made.

This is the existing **experimental happy witness only**, not G1 numerical change: nominal20MHz clock;256-byte B64 variant;32-byte image; due30; wait timeout80; TX1/RXcapacity1;1ps settled edge sample;10ns between-clock pulse;100tick observation window. Existing ideal observed wires/zero output delay and synchronous fixture clear/STOP are not qualified pin conditioning, physical timing, framed host or asynchronous reset/selection. No constants changed. All writes by this child are under this new private capture directory. Repository source, active ASIC/config/G1/evidence/history remain untouched. No A/C/reset implementation, archive reuse, physical/full-suite/Evolve run, or architecture selection occurred.
