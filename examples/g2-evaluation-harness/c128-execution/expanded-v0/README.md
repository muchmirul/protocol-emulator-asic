# Expanded C128 authoring drafts

**AUTHORING ONLY. No expanded assembly, compile or native DUT run is authorized.**
The corrected runtime is `1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253`.
The initial accepted six-SCALAR smoke applies only to historical `a7ddf3` hardware.
No corrected-image initial or expanded native result exists.

- `stimulus-contract.json`: public fixed-time 288-bit stimulus packing proposal.
- `fixture-config.json`, `case-ledger.json`, `programs/`: first compact case proposals.
- `byte-nine-paths-config.json`, `programs/byte-nine-paths.json`: one15-record256-byte
  variant composition covering all9 BYTE finite paths (draft spec-derived scheduling only).
- `programs/phase-repeat16-capture.json`:16 finite pairs without a ninth shift.
- `raw-cases.json`: annotated illegal-byte/public loader fault proposals.
- `subclock-case.json`: fixed public 6ns low/X pulses while OD output released.
- `passive-trace-api.json`: meaning of existing passive trace intent/effect wires.

Common SCALAR inputs are being replaced by the independent worker's fresh
`ac-execution-independent/broad/` inputs. C PHASE/BYTE final programs,
expectations and checker belong to `c128-resident-independent/`. Files here are
proposals, not frozen native inputs, independent expectations or measured outcomes.
No DUT state/array writes, force, changed constants, native observations or hidden
hardware behavior exist in these authoring files.

Next: reconcile independent input/case ledgers, root review, immutable checker/input
freeze, then separate root GO before any expanded compile/native execution.

## Passive adapter authoring

`../tb-expanded.sv` adds only passive `gate_wait_limit[18:0]` and `wait_reason`
to the existing 100-field capture. `../trace-field-map-expanded.json` maps all102.
The old `tb.sv` and historical captures remain unchanged.

`../expanded_fixture.py` packs fixed public events into `stimulus.mem` using
288 binary characters per row. `readmemb` preserves individual x/z bits.
Public host events may use `before_tick`, `after_run_tick` or an absolute ps
stamp; none depends on a DUT PC/fire/terminal observation. Fixtures use the
independent case's exact `run_edges`, four tail clocks and 16 public reads.
The frozen schedule contains public write addresses, not oracle byte data.
After official assembly, the finite materializer binds actual producer bin/hex
and fixture-only inputs. The TB loads that actual hex through `image_we`.
Manual expected words are reference artifacts, never ordinary producer input.

`../run-expanded.py` separates preparation from execution. HOLD denies even
attempt-directory creation. Root must first grant exact `GO_PREPARE_ONLY` for
case/readiness/current runner SHA, then separately grant the unique prepared
attempt path/full inventory with `GO_SCOPED_DUT_EXECUTION`. The old nine-key
`run.py` is retired and always rejects. The new `--legacy-smoke` route preserves
the unchanged original TB, 237-edge fixture and independent590ef checker. It copies full
source hierarchy and authority paths without basename flattening. Its inventory
binds shared RTL, candidate, assembler, wrappers, active checker/helpers/tests,
case/program/schema/expectations, generated public byte/stimulus files, known
tool files and exact command plan. GO must bind readiness and inventory SHA,
not a short nine-key list. `--authorization` must resolve to the exact designated
current root path. It rechecks both original live and frozen source/authority
hashes, active readiness role paths, actual launch/post-activation PATH resolutions
and executable/activation/wrapper/backend identities before each command.
An exclusive x-mode/fsync execution claim prevents concurrent reuse, including
a partially started command. Case authors supply explicit fixed-time host
assert/deassert pairs; general persistent event semantics are unchanged. Completed producer manifests exclude checker commands;
checker invocation has a separate receipt with its consumed-manifest hash.

The root/readiness document contract is in
`expanded-authorization-contract.json`. Root review and any exact grants remain
pending. The runner has NOT been executed. AST parsing alone is not a runtime
test, compile or independent result. Long-watchdog
recording is an authoring draft only; the runner rejects it until a separate
independent bounded-window checker and root permission exist.
