# Limited corrected A/C tests — stopped on failures

2026-11-04. **G2.01 remains In progress; G2 is unpassed. Both branches are HOLD. No repair or retry is authorized.**

The owner approved only corrected scalar smoke plus five frozen narrow regressions per branch. Exact independently reviewed execution authority `9663fc3a67f326a4bf20401818d255191006ade051de8ba30a6b36130e55c794` was deliberately adopted, then withdrawn after failures. Current root SHA is `0787d635411c405107dfabd89fae16106ca1d61f405893ef769ed0cf5ff0ed25`, status `HOLD_AFTER_LIMITED_TEST_FAILURES`, with A/C allowed cases empty. All started commands ended.

## Actual outcomes

| Branch/case | Recorded outcome | Remaining scope |
|---|---|---|
| A corrected scalar smoke | Outer exit1 before permit/freeze/assembly; **zero producer/native/checker runs** | Five later cases not invoked; all six attempt/claim paths absent |
| C corrected scalar smoke | Six producer commands/native0; checker0, accepted=true, **54,767 checks**,237 paired edges/15 callbacks | Only six-row scalar loaded smoke, not broad coverage |
| C c128-fault00 | Seven producer commands/native0; checker1, accepted=false, **21,902 checks/four errors**;77 paired edges/12 callbacks | Series stopped; four remaining cases prepared-only/not executed |

Hardware identities: A `0e5a654427dc82fc7390c7a04f6fcd5dcf4f6cdc52e99a3184eff9fc870dea35`; C `1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253`. Older A/C smoke results remain separately attributed; never aggregate revisions as one tested image. B was not rerun.

## Read-only failure review

- **A runner defect:** unchanged `freeze.py`907a3893 adds an unfiltered ivl-directory glob, then requires every entry to be a file. Existing `ivl/include` is a directory. All53 published tool aliases and207 initial grant file joins still match; this is not a missing compiler. The source reviewer explicitly acknowledged missing this material reachability defect in the earlier review. Failed outer command/logs and absent attempt/receipt paths are preserved.
- **C checker expectations:** the RUN-window error comes from edge1 pre-state RUN=x before the first synchronous clear commits; post RUN=0. Three resolved-wire errors are immediate callbacks before net resolution; a later callback at the same timestamp resolves correctly. The frozen fixture/schema requires un-debounced callbacks and does not establish source/delta causality. Read-only source/trace/VCD evidence supports checker expectation defects, not demonstrated DUT overrun or steady-state wire faults. **The frozen result remains rejected; no capture filtering, repair, rerun or PASS conversion occurred.**
- Observed C fault00 tick19 has static-illegal1, bounds0, reason0x13, global-veto1/fire0; post fault1/RUN0/OE0. Four tail edges and16 drain addresses retain terminal status/empty RX. This is a bounded observation, not suite acceptance, RUN-read coverage or TX-cancel proof.

## Provenance limitation — not retrospectively repaired

C separate finished checker receipts bind exact completed-manifest path+SHA, but **omit the required prechecker byte length**. Checker-start receipts bind no consumed manifest SHA/length. No contemporaneous length receipt was found. Current lengths below are postrun observations, not consumption-time attestations. Functional checker PASS is therefore not unqualified evidence acceptance.

| Completed C producer manifest | Current bytes | SHA256 |
|---|---:|---|
| scalar-smoke |238719|`1bbd5c6c428a387c641c16143040966cb655005e07ce46ad6b3ff2db9bcfa9a4`|
| c128-fault00 |320311|`67d2d7957eeb616535473c5edd1a604cb940931f5297a1586a143dfd9564f6be`|

Manifests stayed unchanged through independent review. The scalar used ordinary official assembly and its preregistered96-byte oracle. Fault00 used explicit `raw_record_words_hex` with `official_assembler_accepted:false`; the producer's `assemble` label and image filenames do not imply official assembly acceptance. No checker command was appended to either producer manifest.

## Evidence and limits

Exact outer argv/cwd/start/end/exit/log bindings and independent reviews are copied under `execution-integration/limited-corrected/`; original attempts remain under `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z`. Root parent readback verifies786 artifact/source/produced-file joins with zero mismatch. Independent scalar review verifies736 hash references/401 unique paths,237 clock edges,3,318 public VCD endpoints and complete tails/drain. Fault00 review verifies its full frozen provenance and1,078 public VCD endpoints. These are read/hash-only reviews, not extra checker or DUT runs. Known tool files are frozen, not the whole OS/shared-library environment.

No source, hardware, architectural Q or numerical G1 constant changed. Protected13/counter/config/archive boundaries remain unchanged. Missing system/physical metrics remain null, not zero. No broad common/resident/residual/2M/timing/protocol/physical work, all-three acceptance, winner, reset implementation or G2 pass follows.

**Next decision:** minimal runner/checker/receipt repair and a new exact retest plan may be proposed, but no repair/retry is currently authorized. Preserve all failed evidence and prior reviews. Do not reuse failed attempts/claims or infer unused grants remain valid.
