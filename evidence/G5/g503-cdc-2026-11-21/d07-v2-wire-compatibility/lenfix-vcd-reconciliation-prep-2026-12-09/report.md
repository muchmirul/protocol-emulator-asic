# G5.03 Option B — independent waveform reconciliation preparation (2026-12-09)

**Offline preparation and read-only MCP evidence recovery.** The candidate-only run at `83c29e6` is still authorization-held. No candidate RTL or pinned run input changed. No compile, simulation, job mutation, installation or gate action.

## Independent waveform check

[`reconcile.py`](reconcile.py) reads the future bounded run's pin-only VCD and stdout. It starts from the actual VCD clock transitions at a 1 ps timescale; reads pin values **before** each rising edge's updates; accounts for six reset and five warmup edges; and independently reconstructs the three exact request byte streams, response nibble transfers and idle windows. It checks the final falling transition of `R_READY` 6 ns after the last rise, not just the existence of a last log line or timestamp. It compares derived cycle counts, order and nibble values to stdout; the pinned ledger checker separately rebuilds the reply bytes and checks §4. The tool prints both input hashes. It is intentionally scoped to this bench's pin dump, not a general VCD parser.

[`qualification.log`](qualification.log): eight synthetic test methods passed (rc=0). Positive control reconciled 120 edge records (3 request ends, 108 transfers and 9 idle samples); the response bytes are reused from the archived reply rows, but none of the synthetic edge timing is DUT evidence. Independent static review (`g503-vcd-review`, `sub-b29e3782`) caught the Icarus pre-`#0` parameter prologue, the need to check the last `R_READY` deassertion, and the reset-release warmup. The offline verifier and controls were updated accordingly. This checks no pad timing and does not establish successful compilation, simulation, provenance or supervisor acceptance. Its first use on the pinned bench's real output remains pending.

After a separately authorized attempt, run the following **offline** from the ASIC repo root against the retained artifacts. Archive the output with the trace and receipts. Do not change the pinned native runner or submit a second run just to reconcile artifacts.

```sh
python3 -B evidence/G5/g503-cdc-2026-11-21/d07-v2-wire-compatibility/lenfix-vcd-reconciliation-prep-2026-12-09/reconcile.py runs/g503-lenfix-wire-boundary-2026-12-09/pins.vcd runs/g503-lenfix-wire-boundary-2026-12-09/simulation.stdout
```

An unsupported, incomplete or inconsistent record returns nonzero and is not a verdict by itself. With complete evidence, adjudicate a definite wire mismatch as FAIL; if essential evidence is missing or ambiguous, keep NOT ADJUDICATED. The [run card](../lenfix-wire-boundary-proposal-2026-12-09/run-card.md) still requires simulator and independent supervisor exit receipts; this tool does not replace them.

## Existing job and tool route — read-only correction

[`mcp-readback.json`](mcp-readback.json) records the later status for job `9f187c30-00fb-42f2-88bf-a98dd339c63f` and exact observed simulator tool-call reference. Revision **1554 is blocked**, round 3, correction limit exhausted. Three worker attempts reached their 900 s deadlines; another encountered a provider 400. This supersedes the prior `working` revision 1212 snapshot. `work-1` tool call 2 (`mUWQd4Gw1Wxg2TRjtGrsf7u0bhjIc2Hh`) shows the `vvp` command printed immediate `rc=0`; its stdout and stderr segments match the original retained artifacts exactly. That is **worker-side simulator exit evidence** recovered after the earlier checkpoint. It is not a structured supervisor receipt, not proof of a verified job and not a wire-frame boundary observation. The wrapper did not propagate the simulator exit to its own exit status. The original checker failure is unchanged, and the three retained byte sequences still pass only the separate offline check at `00f6eac`.

Current chipsim server still resolves to the unrelated `mcp-workbench` fixture. Do not use it for ASIC evidence. The owner-report attempts addressed the requested chipsim and pi-durateam sessions, resolved to their listed sibling names, and failed with `No sibling matches` for each; no delivery receipt. No duplicate job, job control or alternative notification route was used. A fresh authorized ASIC-root route or explicitly authorized regular pi-durateam one-shot attempt is still needed to observe the directed wire boundaries. D07-v2 remains uninstalled; B17, C3, the combined attempt and all gate dispositions are unchanged.
