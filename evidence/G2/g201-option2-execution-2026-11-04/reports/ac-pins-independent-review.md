# Independent A/C persistent-pin component review

Date: 2026-11-04. **Read-only source review; no native run or implementation by
this reviewer.** This reviews only `ac-pins`, not executable A/C integration,
full G1 safety, or final architecture approval.

## Verdict

**No material binary-semantic flaw found in the inspected component.** Its
22-bit GPIO/route state plus16-bit committed policy, pin composition, source
projection, conflicts, startup checks, and reason ordering agree with exact
`candidate-ac-control-formats.md` §1 and C §3 and the applicable G1 policy.
No new owner decision is needed for this component review.

There are important **integration obligations**, not reasons to redefine this
component: connect it to stored Driven, project the same old Shift endpoint that
will actually be accepted, terminate `running` on the winning fault/STOP edge,
and do not use its raw guard behavior to decide the still-unanswered
illegal-before-due question. C ORIGIN0 timing is unrelated and remains unresolved.

This is static AI review under binary initialized-state assumptions. It is not
native verification, formal proof, physical/electrical qualification, human
certification, or loaded-candidate evidence.

## 1. Read sources and identities

Files reviewed, repo-relative:

- `examples/g2-connected-model/ac-pins/README.md`
  SHA-256 `5c5c89da42b677b0e052f527ed4751b6f2e6ffa506ee57373e1eb5cc966d1ef5`.
- `examples/g2-connected-model/ac-pins/g2_ac_pins.sv`
  SHA-256 `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4`.
- Exact A/C control format, SHA-256
  `016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`,
  especially §1 persistent composer and §3 phase commands/conflicts.
- `docs/interfaces.md` §4, especially policy paragraph beginning
  `open_drain_mask and initial_oe_mask must be subsets...` (line127 in inspected
  text); `docs/reset-recovery.md` §§3–5 for priority and reason13/15.
- Re-read `AGENTS.md`, G1 approval, workflow separation, and supplied current
  `notion-theses-after.json`/`notion-task-after.json` for this step. Current option2
  requires A/B/C execution/testing; this unit alone does not satisfy that decision.

No Notion edit, repository edit, project import, shell command, compile, simulator,
ChipSim, synthesis, physical/Evolve run, dependency installation or archive access
was performed. The only write is this new report in the requested artifact folder.

## 2. Exact source checks

| Area | Source result / contract correspondence |
|---|---|
| State | `gvalue8+goe8+route_pin3+route_mode2+route_active1=22`; `drive_allow8+open_drain8=16`. Total38 actual stored bits. `next_*`, requested/proposed vectors and raw flags are completely assigned combinational values, not additional stored copies. No missing encoded pin/route bit found. Driven is external stored serial state and must be charged once elsewhere. |
| Initial state | Synchronous `clear` zeroes all38 bits; `run_start` loads checked initial literal state/policy and sets route profile/active0. Matches run-start private/default route semantics; not asynchronous reset-release implementation. |
| Literal path | Every off-route pin uses stored GValue and GOE. One `gpio_write` updates one literal lane's value/OE atomically. Unselected lanes hold. |
| Persistent route | Mode1 substitutes stored input `driven` for selected value and keeps literal OE; mode2 substitutes value0 and `GOE&&!driven`. Only one RoutePin lane is substituted. No Shift, payload or proposed/new-value bypass feeds actual output. |
| Proposed serial drive | `effective_driven=serial_drive?proposed_driven:driven` is used only to project effective next output and policy. Actual requested output still uses `driven`. This is the permitted legality connection, not another state/data path to pads. |
| Profile scalar | `profile_write` stores all six route bits, mode3 and active-mode0 reject13; mode1 requires non-OD pin and mode2 OD pin even if inactive. This is A/C profile policy, not B's weaker profile interface. Mode0 inactive is legal. |
| Phase attach/detach | route_cmd1 attaches old saved profile; saved mode0/3 rejects13. route_cmd2 detaches; route_cmd3 rejects13. No copied profile/lookup table or per-phase route pin appears. |
| GPIO detach | GPIO to old RoutePin clears active even when the old route was inactive; retaining an already-false active bit is harmless. Saved profile is preserved. GPIO to another lane does not detach. |
| Same-pin conflict | GPIO to old RoutePin plus route_cmd1 rejects13 before any action. This remains a conflict with old route inactive, matching the unconditional C rule. GPIO+detach/duplicate detach is legal; distinct-pin GPIO+attach remains legal. |
| Unsupported scalar combinations | profile_write with GPIO, route_cmd, or serial_drive rejects13. These cannot be one encoded A/C scalar. GPIO+serial_drive and GPIO+route_cmd+serial_drive remain available for legal C phase entry. The caller must still reject illegal scalar multi-primary controls before presenting them here. |
| Effective-output policy | Uses proposed literal/route state and proposed Driven when driving. Any resulting OE outside allow or enabled high on OD rejects15. It does not silently clamp, mask, detach, or select an assignment-order winner to rescue an illegal request. GPIO-to-route detach correctly restores literal intent before policy checking. |
| Startup policy | Combined `(start_od|start_oe|start_value)&~start_allow` rejects unsupported masks/values; `start_value&start_od` rejects every initial OD high value even with OE0. This matches G1 initialization's stricter rule. Runtime value1 with OE0 is not generically rejected: G1 only forbids enabled OD high at runtime. |
| Reason arbitration | `raw_illegal?13:raw_policy?15:00` gives lowest numeric local reason. Simultaneous illegal command and policy failure suppress effects and reports13. Parent must still arbitrate all global reasons (e.g. watchdog10 before13/15; physical STOP before all execution faults). |
| Acceptance / hold | action_fire requires running, a presented action, action_accept, !clear,!cancel,!global_veto,!raw_fault. State updates from precomputed old-state next values only on accepted fire. clear dominates; cancel/global veto/raw fault hold ordinary internal state. No delayed registered error is relied on to suppress the current edge. |
| Off RUN | requested value/OE are0 independently of retained literal/route state. Raw action controls off RUN reject13. run_start while running or with simultaneous actions rejects13. `run_start` is a separate lifecycle event and is not gated by ordinary action_accept. |

No extra action-stage register, route sampling latch, asynchronous circuit,
protocol identity, payload, timer, phase machine or hidden scheduler was added.
Combinational `proposed_*` outputs are previews, not additional pin ports.

## 3. Integration boundaries that must not be misused

### A. Fault/STOP release belongs to the parent supervisor

`cancel`/`global_veto` prevent ordinary state writes but **do not directly mask
requested outputs**. If running stays1, a previously enabled output remains
enabled from retained state. README explicitly discloses this.

The connected controller must take the winning fault/STOP transition on that
edge and make running0, canceling all other components as required. It must not
call `cancel=1` alone a complete STOP implementation. At the new edge, output
release follows running0; no assertion of a policy-bad proposed state can commit.
Asynchronous reset/selection output masking is still absent and separately gated.
There is no claim of a pad-level release latency here.

### B. The projected and accepted serial drive must be the same transaction

`driven` must be the Q output of the actual held Driven bit. `proposed_driven`
must equal the old Shift endpoint for the same decoded accepted serial-drive
intent, with direction/source validity checked by the serial controller. It
cannot be a new Shift/payload endpoint, peer value, arbitrary fixture value in
candidate execution, or a prediction of a later action.

Every component must accept or veto that transaction together. Otherwise a
controller could pass policy for projected0 but commit Driven1, or commit GPIO
while serial drive is vetoed, contradicting the policy projection. No new bypass
is needed: this is a correctness obligation for wiring/one global accept.

### C. Raw guard timing is not a resolution of pending candidate semantics

Raw flags intentionally depend on proposed controls and old resources, **not** on
action_accept/global_veto/cancel. That avoids an acceptance↔fault combinational
loop. Drive raw action inputs from the appropriate old decoded action intent;
use raw flags in one acyclic supervisor arbitration, then return accept/veto.

The source also computes raw policy of retained/proposed state while running
with no new action; after valid startup and legal updates, retained effective
outputs are legal. This check neither adds storage nor changes normal pin timing.

An exact due holding a descriptor raises the separate pending question of when
the candidate exposes invalid ordinary controls/targets/sources to its fault
logic. Do not route all future descriptor commands straight into these raw inputs
and then claim this component proves early static faulting is selected. Conversely,
do not gate a known safety violation by an after-the-fact registered accept. The
parent must resolve/pin action-eligibility semantics at the candidate boundary.
The pin component neither stores D nor decides when a descriptor is executable.

### D. Unit controls are not candidate control-delivery evidence

Public `gpio_write/profile_write/route_cmd/serial_drive` stimulus can independently
test this finite block. That is a component test only. A/C executable evidence
must derive them from real loaded old held records, with finite fetch/due/stalls,
serial source guards and old-state cancellation; no testbench injection may replace
that path. No full-host implementation or final START-response epoch follows from
run_start. Invalid off-RUN controls here are not G1 framed transport error handling.

### E. Four-state observations do not qualify arbitrary unknown controls

Initialized binary control/state is the functional scope reviewed. The component
contains ordinary Verilog comparisons/if statements, not an explicit fail-closed
X-control policy; unknown controls/policy could propagate X or be X-optimistic.
There is no mandate in the exact proposal to invent a new X-to-reason rule here.
Preserve x/z resolved pin observations in tests and disclose unsupported unknown
control cases; do not normalize them to0 or claim a formal four-state safety
proof. Physical metastability/conditioning remains unknown, not solved here.

## 4. Focused native unit cases recommended before integration

No test in this section has been run by this reviewer. Public-control unit tests
can check these without force/private writes or choosing pending C semantics:

1. Valid/invalid starts: mask subsets, initial value outside allow, OD high even
   OE0, start while running, start with each action, clear dominance. Verify all
   38 stored bits and released off-RUN values, without claiming chip reset.
2. Per-lane literal writes and holds; PP route on non-OD and OD route on OD;
   mode3/active0 profile rejection; inactive mode1/2 policy mismatch still rejects.
3. Saved-profile attach/detach/re-attach from both old active states. Same-pin
   GPIO+attach rejects atomically; GPIO+detach duplicate accepted; distinct-pin
   GPIO+attach accepted. Exit command is represented by the same GPIO path.
4. Actual output follows held Driven during no-action cycles, while changing
   proposed_driven alone never changes actual output. For serial-drive projection,
   policy checks the value that the external Driven register will accept on that
   edge; verify accepted old-endpoint update only after the edge.
5. A literal high hidden by an active OD route is not an effective drive-high;
   detach while its OE stays1 exposes that illegal high and must reject. OD
   Driven1 releases even with literal OE1, including peer actively holding low:
   actual wire remains low, not “high because released.”
6. Forbidden OE, enabled OD high, PP-on-OD and OD-on-non-OD reject15. Combined
   illegal command+policy reports13. Check raw flags stay visible with accept0,
   cancel1 or global veto1 while ordinary stored state holds; clear still wins.
7. Deliberately wrong expected direct proposed-Driven output or same-pin attach
   winner must fail. Keep the native failure separate from expected positive tests.
8. A small supervisor composition test must demonstrate running0 releases existing
   OEs on STOP/fault and that all serial/pin writes veto together. Merely observing
   no internal GPIO write while running remains1 is insufficient STOP coverage.

## 5. Cost and preservation

38 nonarray bits is the correct declared local state count; no arrays or copied
phase/descriptor state exist here. Driven is not included in38 because the source
is external serial state; charge it there. Combinational selects/decode/policy,
routing/fanout/propagation and supervisor cost are not inferred from38 bits.
Whole-chip host/reset/conditioning/clock/memory/physical costs remain unknown/null,
not0. No area/timing/power result or G1 numerical change follows.

The two source files are unchanged across this review; the13 protected files
still match the supplied snapshot at completion. This is a static preservation
check, not hardware verification. Existing B64/evidence was not edited or reused
as an A/C implementation. Exact experimental-member status, pending C ORIGIN0 and
early-illegal decisions, reset implementation gate and G2.01-open status remain.

**Disposition:** no source correction requested by this static review. Proceed to
independent public-control unit verification within the documented scope, then
separately review integrated candidate arbitration/eligibility/serial wiring.
This review does not authorize a full G1/reset implementation or claim it passes.
