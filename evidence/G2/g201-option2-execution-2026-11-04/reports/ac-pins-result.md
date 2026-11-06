# A/C persistent pins: component result

Scope: isolated native public-control unit tests, not loaded A/C execution,
full G1 protocol, asynchronous safety or physical qualification. Owner pending
scalar early-static fault and C ORIGIN0 choices are not decided here.

The finite component implements exact AC1/C3 GPIO16+route6 plus committed policy16
= **38 declared nonarray stored bits**. Actual output continuously uses stored
Driven; proposed old endpoint enters only pre-edge legality. Source has no
protocol engine, fetch, Shift/payload, hidden clock or controller. Supervisor
must lower RUN on a fault/STOP edge; local cancel/veto holds old pin state and
is not itself output release. Native unit scope uses a disclosed50ns clock.
No G1 numerical constant or active ASIC/config file changed. Unknown mapped
area, timing and support costs remain unknown/null, not0.

## Native attempts

- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-pins-20261104T024137369075Z`: compile exit0; native exit1 before assertions because a128byte packed
  VCD filename truncated the long absolute path. Original command/log/source
  identity are retained; no DUT behavior claim. Only fixture filename changed
  to a SystemVerilog string.
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-pins-20261104T024236722757Z`: compile/native exit0, **41 explicit hand-derived assertions over26
  physical rising edges**, source/VCD retained. It covers PP attach/continuous
  old-Driven output; next-Driven projection without bypass; action_accept hold;
  same-pin GPIO detach/reattach and attach conflict; distinct-pin attach; OD
  release while peer holds low and later pullup; enabled high/forbidden OE/
  profile/start policy rejection; atomic local veto; cancel/global-veto hold;
  disabled/reserved profile/route commands; off-RUN masking. A public component
  fixture stores accepted Driven to model the upstream register, no DUT force
  or private writes. All current sources join frozen-before-compile identities.

Independent source audit: `ac-pins-independent-review.md`, SHA
`959d0d85cb948efacab0f01300c42968896e473c1f2a71ecbe6a38305a1d83ce`.
No binary-semantic defect found; source review is not independent native proof.
These tests do not exercise a real loaded A/C decoder/controller or qualified
conditioner/pad. Native four-state resolved pins/VCD retained; no ChipSim capture.

Exact evidence dirs:
- /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-pins-20261104T024137369075Z
- /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-pins-20261104T024236722757Z

See attempt2 `source-identity.json`, `summary.json`, compile/native command/log/
result files and `pins.vcd`. Toolversion log records the project wrapper tool.
The authoritative AC/G1 documents were read by parent/reviewer but were not
included in the four-record first/second build snapshots; no retroactive
before-build provenance is claimed for those documents.
