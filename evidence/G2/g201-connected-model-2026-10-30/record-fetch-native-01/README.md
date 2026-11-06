# Record-fetch native source/RTL/wave review

Open the portable review:

```sh
node /home/dev/chipsim-sync-20261027/scripts/chipsim.mjs --hdl-debug /home/dev/protocol-emulator-asic/evidence/G2/g201-connected-model-2026-10-30/record-fetch-native-01/record-fetch.session.json
```

`source-wave-120x40.txt` is the actual CLI combined terminal render at the first
complete record (event2433,50ns). Source pane is **BROWSE**, not a statement
execution claim. The upper-right graph is **elaborated RTL**, not synthesized
gates or a physical circuit. The portable session embeds both exact sources.
`C` advances to the next falling clock edge, after that cycle's registered
updates/checks; arrow keys inspect individual observer events.

## Actual result and honest limitation

- Original independent checker and DUT unchanged. Compact simulation passed
  33 rising edges /1117 comparisons, STORE_BYTES=128, RECORD_BYTES=4.
- Recording has4752 ordered events,638 elaborated objects,872 static links and
  380 observed digital objects. Every one of31 public input/output ports is
  observed; all128 DUT memory words are observed, retaining unknown values.
- **Capture remains PARTIAL**, exactly as the native collector reports. The
  checker has unsupported non-digital strings: `negative_mode`, `suite`,
  `trace_file`, `compare_state.phase`, `require.name`. There are no capture
  event/count limits. Source locations for processes are complete; a backend
  synthetic `-` source is additionally unmapped. Do not call this full capture.
- Instrumented native VCD matches original independent stock compact VCD on all
  31 public ports,101 timestamp samples,0–100ns. Separately, the exported debug
  observer timestamp projection matches the same original on all31 ports.
  Unknowns compare literally; zero unavailable/different samples. This checks
  mapped timestamp values, **not same-time event equivalence or whole-design
  equivalence**. Neither comparator derives expected data/timing from the DUT.
- The collector process exits1 because capture is partial; compile/simulation,
  both mapped comparisons and portable-session/snapshot validation exit0.
  The partial `result.json` and all diagnostics are retained.

No connected binary circuit import was attempted: memory and uninitialized X
are unsupported there. No initialization, blackbox, alternate fixture, DUT
change or tool patch was used to force an import. This native review does not
establish formal/physical qualification, full candidate behavior or G2 approval.

## Source identity

| Snapshot | SHA-256 |
| --- | --- |
| g2_record_fetch.sv | 197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150 |
| record_fetch_checker.sv | 7bd0845d839dc1fa8e65706863c837cb1d78299f8c5ca9be4634b15646abb59b |

`source-identity.json` records original paths and snapshot hashes. The same
hashes are embedded in `debug.json` and `record-fetch.session.json`. The source
was not adapted from implementation checks. Independent broad acceptance stays
in the separate record-fetch-checker evidence; this is only its compact review.
No parameter/constant was changed; R4/store128 is one existing contract variant.

## Why the explicit native capture path

The new CLI's `hdl run` manifest has no runtime plusarg field and invokes vvp
with only `-n binary`; the unchanged checker needs `+compact` and `+vcd=...`.
At parent direction, the project-native `scripts/run-tool.sh` invokes the
installed instrumented Icarus/vvp directly with those exact arguments. The
existing `collectDebugRecording` API then collects the untouched snapshots and
native observer artifacts. No ChipSim code was changed. `project.json` records
normal HDL inputs/parameters but is **not a standalone compact-run command**;
use the saved compile/simulation commands, which supply those missing arguments.
No misleading example manifest with unsupported fields was created.

`design.jsonl` is25,798,382bytes: the ordinary runner has a16MiB raw static-read
cap, another reason not to claim an ordinary `hdl run` completion. The exported
collector accepts the native raw stream (below its96MiB observer-file bound),
then validates the normalized638-object/872-link graph under its fixed bounds.
No limit constant was changed. Portable debug/session files are about1MiB.

## Reproducible commands and artifacts

- `compile-command.txt`, `compile.log`, `compile-result.json`
- `simulation-command.txt`, `simulation.log`, `simulation-result.json`
- `collect-command.txt`, `collect-native-debug.mjs`, `collect.log`
- `debug-doctor.json`, `design.jsonl`, `events.jsonl`, `debug.json`
- `result.json`, `diagnostics.json`, `artifacts.json`
- `comparison-command.txt`, `public-port-map.json`,
  `stock-vs-instrumented/comparison.json`
- `projection-command.txt`, `validate-session-export.mjs`,
  `observer-projection.vcd`, `observer-comparison-command.txt`,
  `stock-vs-observer-projection/comparison.json`
- `snapshot-command.txt`, `source-wave-120x40.txt`,
  `record-fetch.session.json`, `review-markers.json`, `review-summary.json`

Native runtime command (exact path form retained in command file):

```sh
CHIPSIM_DEBUG_DESIGN=/home/dev/protocol-emulator-asic/evidence/G2/g201-connected-model-2026-10-30/record-fetch-native-01/design.jsonl CHIPSIM_DEBUG_STREAM=/home/dev/protocol-emulator-asic/evidence/G2/g201-connected-model-2026-10-30/record-fetch-native-01/events.jsonl /home/dev/protocol-emulator-asic/scripts/run-tool.sh /home/dev/.local/share/chipsim-debug-tools/iverilog/bin/vvp -n /home/dev/protocol-emulator-asic/evidence/G2/g201-connected-model-2026-10-30/record-fetch-native-01/simulation.vvp +compact +vcd=/home/dev/protocol-emulator-asic/evidence/G2/g201-connected-model-2026-10-30/record-fetch-native-01/trace.vcd
```

## Review landmarks (R=4)

| Edge | Time | Settled event | Meaning |
| --- | --- | --- | --- |
| 12 |35ns|1618|accept first fetch; raw record still X|
| 13 |38ns|1753|first synchronous read response; no assembly|
| 14 |41ns|1914|lane0=B7 assembled, remaining lanes X|
| 15 |44ns|2089|lane1=00 assembled|
| 16 |47ns|2264|lane2=49 assembled; final read response pending|
| 17 |50ns|2433|lane3=92 assembled; record924900B7 valid|
| 20 |59ns|2815|consume accepted after explicit held interval|
| 21 |62ns|2966|second fetch accepted|
| 26 |77ns|3787|second recordB66D24DB valid|
| 27 |80ns|3942|consume+fetch conflict: error, held validity canceled|

This fixture deliberately holds the first record; its9-cycle acceptance spacing
is not the7-cycle minimum derived for R4. Memory/record data remain real loaded
bytes, not action enables or reset-initialized placeholders.
