# Frozen v2 checker helper API (read-only reuse)

File: ../check_trace.py (SHA256 590ef2675d6bd745d76d6f641c0c8ef70e2e31990f031af17287fefb7e81ff83)

Import by importlib.util.spec_from_file_location; no project module import needed.
- Checks(): .need(condition, message), .count, .errors.
- digest(path), number(bitstring)->int or None, binary(value,width).
- bound_file(item, base, checks, label)->Path or None; item requires path/SHA256;
  resolves relative paths from manifest folder, verifies existence/hash.
- envelope(records, schema, checks)->(edges,pins): validates pre/post pairs,
  continuity, field-key/width/fourstate shape and immediate public callbacks.
- parse_vcd(path), check_vcd(path,mapping,edges,pins,schema,checks): exact public
  end-of-timestamp waveform/JSON callback and settled edge joins. Full capture,
  real initial time0 sample, immediate x/z callbacks required.
- check_loader(edges,image,config,checks): only basic loader sequence; inspect
  before reuse because smoke uses fixed one TX and old config shape.

Do NOT call check_attempt/check_manifest/check_images/check_smoke unchanged:
those intentionally enforce frozen six-row smoke scope/config. New case checker
must own its own supported-case/word/action/schedule validation; don't edit v2.

Manifest schema g201-ac-execution-attempt-v1: branch, case, frozen_utc,
native_exit_code, commands[] exact command/start/finish/exit/stdout_log/stderr_log;
all commands start after complete freeze and exit0. Sources list of bound paths
and hashes with roles candidate,testbench,checker,fetch,payload,pin_policy. New
checker must find its exact code SHA plus frozen old-helper SHA in sources.
Artifacts roles program/config/profile/expectations/schema/image_bin/image_hex/
image_rows/image_metadata/trace/vcd/native_log/compile_log/cost/tool_identity.
vcd_signals map includes all public wires; capture edgecount/first/last/tail.
Bind entire frozen case ledger and public fixture/stimulus, not just expected
terminal. Profile actual watchdog=2,000,000, current owner origin0 semantics;
all8costcategories, physical/support unknowns null, no mapped area claim.
Completed native manifest must exclude running checker self-record; external
checker receipt binds observed manifest SHA/exact command/exit/result/log.
Freeze hierarchy must preserve authority paths, no same-basename overwrite.

## New generic broad validator (separate code; v2 remains unchanged)

`broad/check_common.py` exposes:
- `validate_manifest(manifest_path,case_path,checks,*,checker_path=__file__,tests_path=None,schema_path=ROOT/"trace-schema.json") -> (manifest,paths,case)`
- `validate_provenance(manifest_path,case_path,program_path,checks,*,checker_path,tests_path,schema_path=...) -> (manifest,paths,case)`
- `load_evidence(paths,checks) -> (schema,edges,pins)`

These validate artifacts/commands/source hashes, not case semantics. Only the
finite input-prefix CLI invokes input-prefix authority. Callers pass own checker,
tests and exact schema. Frozen sources match SHA, not live pathname, because
native bundles copy sources into immutable hierarchies. Standard expectations
role binds selected fullcase exactly; config is fullcase or exactfixture with
knowncase/capacity/entry metadata. All8costcategories/profile/tools mandatory.
Caller-specific schema may extend v2 but must preserve79fields/widths/continuity
and timing. Fresh common suite selects strict81schema adding passive19+1 timer
controls. C resident may bind own102schema additionally. Initial v2 stays79.

Actual API/code/tests identities are not frozen by this document. Read the final
combined immutable source-identity and pretest receipt before any root GO.
