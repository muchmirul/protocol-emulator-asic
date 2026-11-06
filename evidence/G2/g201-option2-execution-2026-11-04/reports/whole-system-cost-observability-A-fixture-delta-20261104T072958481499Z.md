# Independent A fixture cost delta — 20261104T072958481499Z

**Finding: the A observation8 + peer16 fixture cost statements still apply. No cost conclusion changes.** This is a separate bounded read-only delta, not an old-report edit/refreeze, behavior requalification, resource/physical pass or G2.01 acceptance.

## Exact source delta

Current `examples/g2-evaluation-harness/a32-execution/tb_execution.sv`:
- SHA256 `078b937f5cd473c741d203c39c7b09764344fb7264ad93dc24820fea863cbd9a`, 2200 bytes.
- Original cost read-cut SHA256 `3b08148cf15a685945881d159fb1e2a4fdd72db51944f846e82ac605afa84a14`, 2190 bytes.
- A matching old file was recovered from `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/A/A-smoke-20261104T060657988500Z/sources/examples/g2-evaluation-harness/a32-execution/tb_execution.sv`.

The **only changed line is 28**:

```diff
- `include "observer.svh"
+ `include "observer_initial79.svh"
```

Every other top-level TB byte is unchanged. Declarations, DUT instance, resolved pins/pullups, clocked observation assignment, peer drivers, image array, loading schedule and native selfcheck text are unchanged. No simulation or compilation was performed.

## Cost/fixture consequences

- `reg [7:0] observed_pins` and `always @(posedge clk) observed_pins<=raw_pins` remain unchanged: **8 fixture observation Q bits** with the same clocked source assignment.
- `reg [7:0] peer_value=0,peer_oe=0` remains unchanged: **16 fixture peer-intent Q bits**. These 24 bits remain outside A's **358 declared nonarray DUT bits**.
- The TB image array and observer bookkeeping remain simulation support, not uncharged second DUT image/controller storage. No changed DUT, loader/host, memory port, conditioning, reset or physical support implementation is introduced by this include choice.
- Thus A declared storage remains358 nonarray,1638 with128B image+TX/RX16B each, or2662 with256B image+TX/RX16B each. All original classification and unknown-cost caveats remain. These are not physical area or complete required system cost.

## Observer selection is not extra hardware

Selected `observer_initial79.svh` SHA256 `f2006f5461c4b995722f135359178c3b257098b46c4f391abfd51ce864f2045b` has79 `state_json` fields. It is **byte-identical** to the archived initial-smoke observer at `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/A/A-smoke-20261104T060657988500Z/sources/examples/g2-evaluation-harness/a32-execution/observer.svh`.

Current general `observer.svh` SHA256 `58f607a8421b37d1d75b9d6da4863f740942c3fb4f0709cf6d4d08cd526e8388` has81 fields. Compared with current general81, selected79 removes only `gate_wait_limit` and `wait_reason` from the JSON format and their two hierarchical read arguments. The observer counter/string declarations, pre/post edge capture, +1ps settle, pin callback sensitivity and file I/O are identical. Both observers only read DUT/pin/peer state; neither drives it. The two omitted trace readbacks are not deleted DUT state and do not save hardware Q. This comparison does **not** qualify trace completeness or run correctness.

The original40-input cost report did not hash `observer.svh`; its contents at that report read-cut are not inferred from current general81. The archived initial79 byte match is a separate explicit witness.

## Preservation and limits

The original40 inputs were rehashed: **39 match; only this A TB differs**. Original reports remain unchanged as historical read-cut artifacts:
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/whole-system-cost-observability-review.md` — SHA256 `257a93f861be9ad9c2470deb0669a01e91aeb8f8f1ad8347f9d780bdef4d02c2`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/whole-system-cost-observability-review.json` — SHA256 `183d482e22d9a916ef887a1ea6c538f06dc1d4becf24449d826525446b03a735`

Only Python file/JSON reading, hashing and text comparison were used. No project imports, shell/tool/project/DUT execution, source/Notion changes, refreeze or old-report edits. Constants/HOLD remain unchanged per parent; no wider authority audit was added. Complete mapped/combinational/system/conditioning/physical costs remain unknown. No acceptance, winner or physical pass is claimed.

JSON readback: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/whole-system-cost-observability-A-fixture-delta-20261104T072958481499Z.json` — SHA256 `026ed59aae9009409293fb346625028de0d5bed508e1c6043ab712e83712e582`.
