# G2.01 all-three executable acceptance audit

2026-11-04. Read-only AI audit; **not an execution result, architecture approval, task acceptance or human certification**.

## 1. Explicit answer and governing boundary

**Option 2 is resolved: G2.01 remains open until A, B and C each have an executable SystemVerilog candidate model integrated with the harness and actual independent tests. Definitions plus B64 alone do not suffice.** Retain A sequential, B concurrent-I/O and C generic configurable timers/shifters plus sequencer. No winner is selected. A32/B64/C128 are experimental first members, not approved final architectures; C128 does not define the entire C family.

The fresh task snapshot, fetched at 2026-11-04T02:16:20.420Z, still has these literal properties:

- **Output:** “Trace-capable evaluation harness and explicit parameter/operation definitions for three bounded candidates.”
- **Acceptance:** “Candidates share approved workload and environment assumptions; pin events, stalls, memory latency and total-cost metrics are observable.”
- **Status:** In progress.

The current all-three addendum requires real pin events, stalls, memory handoffs, old-state updates, conflicts/safety and itemized costs/unknowns for every model. This adds executable evidence to the unchanged properties; it does not turn .01 into all full baseline mappings, force every experimental candidate to meet G1, or close G2/REQ-023. A correctly observed timing/resource failure is a useful comparison result. A broken model/checker, hidden bypass, missing declared semantics or fabricated coverage is not.

Read the newest decision before older prose. The pending family/completion questions in retained task history, bounded-definitions-review.md, common-assumptions.json, COST.md and old evidence are superseded on those decisions. They are not grounds for asking the obsolete completion question again. Preserve those historical files. For future runs, use an explicit new authority/profile revision referencing the current decision, not a claim that old frozen assumptions knew the later answer. Member/semantic changes remain reviewable; option 2 is not blanket adoption of every old proposal.

### Linked task Requirements: read, not waived

The parent supplied all three linked requirement-page snapshots during this audit; I read them. Embedded page timestamps are older than the fresh decision snapshots; no independent live Notion fetch was made here.

| Linked requirement | Literal acceptance obligation | G2.01 contribution and retained boundary |
|---|---|---|
| REQ-023, `3f8c71b60183814d8475ddd2aa4518c2` | “Table includes actual mapping size, worst-case response, memory/I/O assumptions and implementation estimates; selection and rejected alternatives justified.” | Provide actual semantic-witness image sizes, measured latency/stall/cost fields, common assumptions and attributable failures for all three. Full baseline mappings, implementation estimates and justified selection still accumulate in .02–.07. Do not mark REQ-023 verified from three smoke traces. |
| REQ-016, `3f8c71b6018381a1a03df49cc025cda9` | “Approved table covers pulse, setup, hold and response bounds; includes synchronization, branches, memory and stalls; checks align with pin traces.” | Bind independent G1 timing tables and an explicit experimental fixture profile. Demonstrate trace/check capability for event-to-event intervals and input-dependent response including fetch/stalls. Ideal/no-conditioning traces do not satisfy the full external timing requirement. |
| REQ-002, `3f8c71b6018381b09fe7cb543ce35bb7` | Baseline and a previously unimplemented protocol distinct from UART/SPI/I2C must run on identical RTL, synthesis parameters and mapped hardware, using the same generic loader; held-out selection postdates freeze and independent data/pin-timing checks pass; baseline-only evidence cannot close it. | For each experimental branch, demonstrate that different loaded controls use the same frozen model without protocol IDs/fixture control injection. This contributes to programmability, not REQ-002 closure. No held-out protocol is selected now; no fabricated hardware or generic framed-loader claim follows. |

## 2. Minimal defensible coverage/acceptance matrix

This is a concrete recommended review checklist derived from the unchanged task and option-2 addendum, **not a newly approved test-count requirement**. Several cases can share one loaded image; counts are not a coverage percentage. Every row needs candidate-attributed evidence or an explicit failed/not-established result, never borrowed B evidence. The positive composition, delivery, old-state, conflict/veto and cost-observability rows cannot remain only A/C paper definitions while calling .01 complete. Shared comparison means the same required workload/environment and total-cost definitions, not the same binary, row count, internal path or loaded program. Use branch-specific mappings that expose each family honestly. A per-candidate index must make the exact source/member identity, loaded programs, native traces, checks, latency/stall summary and cost/unknown sheet discoverable together; a parent summary alone is insufficient.

| ID / task obligation | Minimum actual evidence for **each** A/B/C branch | Acceptance of the .01 evidence, not whole-G1 pass |
|---|---|---|
| M1 — explicit bounded definitions / fixed structure | Versioned SV plus state widths/depths/validity, source→selector→destination tables, complete advertised operation/field legality, hold/conflict and priority rules. Record finite image/TX/RX sizes and physical versus experimental assumptions. | Executed source identity matches the reviewed semantics. No unimplemented advertised OP/KIND is silently treated as NOP or omitted from the claimed member. A deliberately narrower member must be named/reviewed, not silently substituted. |
| M2 — loaded execution / unchanged hardware | Assemble/load at least one connected path using actual finite image bytes and public preload/run/drain controls: TX or literal→Shift→held Driven→actual value/OE/pin, plus input-dependent WAIT/gate/branch and RX publication/readout. Use a second loaded control choice on the same model to change behavior/decision; both paths of the selected input decision execute. | Controls derive from resident old records, not testbench action enables or Python state transitions. Native positive trace plus independently written expected data/events. Not necessarily a complete UART/SPI/I2C image. A literal GPIO-only pulse is insufficient to prove serial routing. |
| M3 — image/control delivery and stalls | Request, registered byte response, lane assembly, record-valid, old-valid consumption/retirement, next request and cancellation. Exercise cold start and a successor; also held timer/input and TX-response occupancy. B additionally old-valid hit, miss and final-fill/retirement tie. | Exact latency, occupancy and cause sets observable. Missing control/source cannot fire. Late/illegal operations are faults, not “stalls.” No inserted waits, new lookahead, extra memory ports or response bypass. |
| M4 — old-state / atomic commit | A separate LOAD, DRIVE, SHIFT sequence; B/C legal same-edge shift+drive; branch/tail uses old condition/counter. Include a source-changing edge whose new value would give a different endpoint/result. | Independent checks reject same-edge new-Shift/new-payload/F/counter forwarding. Check all affected writes and holds, not only final data. A cannot acquire B/C simultaneous primary effects through an adapter. |
| M5 — memory handoff / complete prefix | TX request→response→old-valid consume exactly once. RX successful write/readback; then a second pending/attempted publication canceled by STOP/fault while the earlier byte survives. Bounds at empty/full/initialized extents; stale contents never become valid. | A/C old snapshot/next-edge commit checked; B atomic old-Shift write/count checked as its actual different interface. Mark B's lack of hardware nbit/collect/partial lifecycle, rather than inventing A/C guards. Check byte provenance in the program/checker where B requires it. |
| M6 — pin fidelity / policy | Observe requested value/OE, peer intent, resolved wire and sampled observation separately. Test PP and OD low/release, peer-held low after DUT release, routing plus constant takeover, forbidden OE/OD-high rejection; preserve unused X/Z and a subclock event. | Pin callbacks cannot be only clock samples. No release=high shortcut, X/Z coercion, post-edge samples relabeled old inputs or cosmetic pin waveform generated by Python. Branch-specific route behavior checked, not normalized. |
| M7 — timing / causality / local timeout | Exact due on time; early hold; late fetch/source deadline rejection; false input pulse versus continuous stability; real success-versus-expiry tie; wait/gate expiry while input becomes true. Record target/reference/issue/effect and full bounds. | Expected values precede inspection of DUT outcomes. Expiry wins a simultaneously ready success. No “observed high at expiry” claim substitutes for a genuine stable-success tie. Show no silent catch-up/renewal. Characterized physical latency stays unknown. |
| M8 — safety/conflict/global veto | Public sampled STOP on an ordinary multi-effect edge and RX commit; illegal encoding/source/address/pin request coincident with an otherwise legal effect; lowest numeric simultaneous new execution reason; independent RUN watchdog through fetch/wait and against completion. Synchronous fixture clear/start validity checks are distinct from reset. | No ordinary pin/Shift/RX/count/control write survives a pre-edge veto. No runtime program/fixture can disable watchdog. Use the real 2,000,000-tick limit for an integration expiry witness, not a shortened parameter sold as G1 evidence or arbitrary state injection. Keep long safety regression separate from short visualization. |
| M9 — independent checking / trace sensitivity | Separate data, pin/timing and fault expectations for the exercised paths; raw JSONL/VCD/logs and full declared observation window including terminal tail. Deliberately corrupt old/new source, byte response/lane, pin callback, terminal tail, hash/native failure and missing-cost-null fields. | Correct native traces accepted; corruptions rejected for the intended reason. Checker-corruption cases are not additional hardware simulations. A DUT/checker disagreement is investigated, not relabeled a legitimate architecture failure. |
| M10 — total-cost observability | Actual assembled bytes, raw arrays, declared stored state and ownership, copies, ports, timers, diagnostics and combinational support; all eight common cost categories with missing items and unknown totals. Reconcile actual A/C RTL against proposed 236/391 tallies. | No omitted support=0, no generic bit count=technology area, no register-count normalization by hiding state. Keep measured/generic/analytical/physical maturity separate. A cost-guardrail mismatch is retained, not silently repaired. |
| M11 — provenance / reproducibility / scope | Before-build identities, exact commands/tool identities/environment/profile/checker versions, native exits and failed attempts; per-case verdict and a coverage ledger linking each advertised operation class to unit/composition checks. | Every named executable claim is reproducible from that branch's frozen build. Unsupported host/reset/conditioning/formal/physical claims remain explicit. No early architecture selection or task status update from this checklist. |

Minimal does not mean exhaustive enumeration of every bit pattern. Use focused unit tests for advertised operation/decoder classes and boundary values, then loaded composition cases to verify their integration. Merely compiling a module with most defined operations unreachable is not evidence that the exact advertised member is executable/tested. Prefer compact tests with several independently checked obligations over many near-duplicate traces.

### Branch-specific concrete cases

| Branch | Small loaded positive witnesses and indispensable distinguishing negatives |
|---|---|
| **A32** | One-held 4-byte record; request k→read k+1→assembly k+2..k+5→first action k+6; retirement p→request p+1→next action p+7. LOAD A6; DRIVE MSB=1; SHIFT_ONE gives4D while Driven holds; next DRIVE sees changed old Shift. Timed GPIO/WAIT/CMP/BRANCH with both input paths, loop exhaustion and bounds; eight captures→RX_PUSH snapshot→next-edge commit→readback. Reject ninth shift, LOAD over unpublished collect, duplicate TX request, missing TX_LOAD source, reserved OP/ARG, out-of-range NEXT including terminal/untaken targets, zero loop. No A drive+shift encoding or hidden second primary action. |
| **B64, unchanged** | Preserve the existing 32B witness and its independent results. Add **new** builds/adapters/cases for actual attached route, DATA RX and canceled atomic RX commit, taken branch/mispredicted stale response, CALL/RETURN/loop boundaries, old-valid hit versus final-fill/retirement and cold miss; successful WAIT/expiry tie, watchdog, source/encoding/policy bounds. First generic action cold10; the current TX witness acts12 because of separate TX latency. B has no ShiftValid/nbit/collect: do not insert those rules in its observer or reinterpret DATA as delayed RX. |
| **C128** | One-held 16-byte descriptor; first activation k+18, post-retirement gap≥19. SCALAR setup plus resident PHASE with finite pair repeat and actual old observed gate; ungated entry offset0; gated tests begin B+1; ORIGIN1 gate edge G offset0 through explicit old-condition enable. Verify drive+shift from old A6, SAMPLE_MODE3 F capture, old-tail branch, and explicit constant/route detach. BYTE TX: S request/S+1 response/S+2 load/S+3 drive/S+4 retire; PUSH+TX: snapshot S/commit S+1/request S+2/response S+3/load S+4/drive S+5/retire S+6. Cancel each pending stage. Reject reserved KIND/padding/route/GATE/source, offsets≥duration, gate0-origin1, bad NEXT/ALT, byte-field misuse, same-pin non-hold+attach. ORIGIN0 missed events/end fault, never catch up; PHASE cannot secretly LOAD/PUSH or run a scalar in parallel. |

For A/C WAIT reuse, due-vs-WCFG/TCLEAR classification, unavailable-source timing, C ORIGIN0 gate-deadline behavior, simultaneous faults and inactive-route policy, first resolve the exact semantics identified in `implementation-choice-classification.json` against the exact proposal/G1. Do not let expected values silently settle an ambiguous design choice. This audit does not select new values. The parent coverage draft is a useful start; add linked REQ-016 timing capability, actual attached-route pin evidence, full advertised-operation coverage ledger, real watchdog integration and the explicit provenance/unknown rows above.

## 3. Existing B64 harness: what is reusable and what is not

### Actual demonstrated scope

The existing 2026-11-03 evidence records three nominal-20MHz native runs with a 32B four-row image. Happy has DATA12, ACT30, WAIT48, TERM49; timeout faults11 at80; STOP vetoes ACT30. Final checker counts are 11,920/11,929/11,660, with 139 paired edges per trace; 14 unit methods and 12 rejected corruptions are retained historical results, not rerun here.

The witness proves useful B-specific image/TX plumbing, old Shift A6→4D and Driven1, exact due hold, a sampled stable input wait, synchronous STOP veto/release, timestamped subclock peer changes and preservation of unused X/Z. It does **not** prove that Driven reaches a serial pin: its ACT drives **literal P0 value1/OE1**, and no SET attaches the persistent route. The serial endpoint and visible P0 happen to agree; that is not route correspondence evidence.

RX count remains0; no RX write/readback, complete-prefix/partial path, successful-WAIT/expiry tie, taken branch/call/loop cancellation, watchdog expiry, framed host/CRC/COMMIT/final START-response epoch, asynchronous reset/selection, conditioning, clock-corner or physical evidence is supplied by this witness. Timeout input is high on expiry, but stability has not reached success. The earlier one-byte SPI/UART-TX evidence is a distinct historical fixture, not coverage of this witness or A/C. Assembled multibyte images alone are not multibyte pin passes.

The ChipSim instrumented simulation/public-port VCD comparison is separate from source-event validity: collector exit1 with unelaborated `p:` process references is **invalid capture, not valid PARTIAL**. Do not filter/invent process IDs or call the source-only fallback a combined source/RTL/wave success. Native JSONL/VCD remain useful within their own scope. No new capture is authorized by this audit.

### Code-level reuse decision

| Existing code / anchors | Reuse judgement |
|---|---|
| `b64_observer.sv` lines4–19 and50+: direct hierarchy macros, B kind/data_op/fire/lookahead promotion | B-only observer, not a generic candidate interface. A/C need separate read-only adapters naming their actual request/held/phase/time/commit state. Never synthesize absent `look_valid`, B `phase_age` or B RX events from fiction. Keep old B adapter/evidence unchanged. |
| `trace-contract.json` `g201-trace-v1` | Explicitly “B64 observer demonstration only”; fixed 64-bit row, PC5, lane3, B promotion and atomic RX fields. Reuse event-envelope concepts, not this field set as all-three semantics. New per-branch versions can share pin/time/provenance conventions and document actual widths/extensions. Absence is unsupported/not-applicable with a reason, not a fabricated0. |
| `check_trace.py` `value`28, `check_envelope`55, `check_output_callbacks`250 | Useful patterns: four-state parsing, contiguous seq/edges, monotonic ps, source identity, pin/edge joins, null costs. Generalization still needs tests for branch widths/clocks/capture windows. Callback join assumes exactly1ps settled edge delay; retain/document or explicitly version it. Same-time emission order is not delta/source causality. |
| `check_edges`104 | **B semantics**, not generic: bytes/row8, kind labels, active/lookahead, lane7, response at post(request edge), TX consume exactly next edge after response, predicted cancellation heuristic; comment admits matching linear successors only. It cannot validate arbitrary B flow, A/C one-slot fetch or delayed RX. Add actual branch-specific checks rather than applying it unchanged. |
| `check_capture_window`270, `check_witness`281, `check_manifest`383 | Fixed 139 edges, fixed RUN epoch, period50000ps, image32B, three scenario names, TX A6, due30 and timeout80. These are independent hand expectations for **this** witness, not project-wide limits or an all-candidate parser. Do not make A/C imitate them or edit old manifests to pass. |
| `freeze_build.py`9; `make_manifest.py`35–76 | Sound before-build snapshot pattern and source/hash/role joins. Hard-coded B file list/two model minimum, cost-b64, v1 schema/fixture fields need a new branch-aware manifest/freezer. No need to build a general plugin framework: explicit branch inventories and small shared validation functions suffice. |

Reuse actual `g2_serial_slice` only if its source identity and control semantics agree; it rejects load+shift locally and holds both registers, but candidate-level global rejection must suppress **all** other effects. Shared `g2_record_fetch` is a useful A/C opaque-record component with R=4/16. Its registered diagnostics and lifecycle storage count. It is not B's separately coded two-slot pipeline. Propagate its combinational reject/cancel into the consumer before commit; a registered `error` is too late. Final assembly is not old valid. No duplicate uncharged control/assembler RAM.

## 4. Timing, safety and cost limits that remain visible

**Same G1 requirement does not mean identical internal hardware.** Shared assumptions are UART115200 TX/RX separately, SPI modes0–3 1MHz within bytes, I2C7-bit Standard/Fast W/R/combined, finite1–16 data bytes/combined≤16, one active protocol/no streaming, dedicated host pins and all8 uio available. Comparison20MHz±100ppm, image128/256B, TX16/RX16, execution256bits and40% stdcell usable-area objective retain their approved provisional-target meaning.

Each branch must expose `Lin,max + Cpath,max/fmin + Lout,max <= Dmin`, pulse/setup/hold min/max endpoints, clock/path correlation, real input origin, and delivery/branch/stall occupancy. An ideal fixture may demonstrate cycle semantics with zero simulated front-end delay **only as a declared fixture simplification**, never as a replacement for the required environment. For each named protocol claim, missing min/max latency or corner evidence is not-established, not pass. A separate analytic bound from a trace is useful but must retain unknown physical terms.

Keep the known negatives, with maturity labeled: A32 serialization/delivery needs≥28ticks/bit for the four internal SPI actions before other work; C128 separate data/ninth-bit descriptors create≥19tick ACK/ownership gap, outside the four-compute-cycle Fast-I2C allocation. These are existing analytical conflicts to expose in executable tests/mappings, not fresh results of this audit or rejection of entire families. Do not “repair” them with free timers/lookahead/ninth destructive shift. UART12ms completion is physical; the existing≤239976tick fmin arithmetic minus margin is derived analysis, not a changed G1 timeout.

Safety remains mandatory. For the executable boundary, test modeled synchronous clear/start, STOP, fault/global veto, validity, byte prefix and watchdog behavior. Explicitly report absent full host partial flags/recovery, framed STOP, asynchronous reset assertion/release/reselection lockout, clock-loss mask, front-end/CDC/pads and physical watchdog independence. B's direct loader failure and synchronous clear are not the G1 framed state machine or reset. Do **not** implement the pending reset-release proposal merely to satisfy a .01 checklist; reset implementation review is separately gated. Missing physical/reset support is a retained G1 obligation, not a free common wire or a successful test. Failure of a promised modeled veto cannot be hidden under that unsupported boundary.

Use eight cost categories: execution, image, payload, loader_host, pin_policy, conditioning, safety_reset, clock_physical. Report actual arrays/ports/validity/response and pending slots; active/lookahead/descriptor copies; decode/mux/compare/fanout; CRC/parser/staging/status; synchronization/filter; timers/watchdog; reset/isolation; clocks/physical support. Sharing needs explicit ownership/lifetime proof. Include stored diagnostic registers where present; aliases/derived wires are not additional Q bits. No technology area from operation count and no sum of unrelated optimized physical blocks.

Existing B historical cost is267 declared/262 generic-optimized execution plus107 support =374/369 nonarray bits. Raw image+TX+RX is1280/2304bits at128/256B, before missing host/conditioning/safety/physical support. A236/C391 are proposed tallies, not measured RTL. Do not harmonize classification by omitting Driven/timebase or charge absent support0. Future actual state inventory may differ from the proposal and must say why. Whole-system mapped area/routed timing/power, macro integration, conditioning/CDC, pad/electrical and async qualification remain **null/not-established**. No physical/Evolve run is requested here.

## 5. Before-build provenance and evidence checklist

1. Use a new immutable attempt directory per branch/build and keep old B64 plus failed captures untouched. Record current authority snapshot/G1 reference identities and13 protected hashes before work. No archive reuse.
2. Freeze **before assembly/compile** every actual DUT/transitive SV include, shared primitive, adapter, bench/peer, program/config, assembler and tool-wrapper input. Freeze/checker requirements/profile/cost/schema versions before interpretation as well; later checker revisions need a new identified check result, not silent replacement. Preserve source paths, SHA-256, byte counts, branch/member/version, capacities and compile defines/parameters.
3. Assemble and compile from those snapshots; retain listing/encoded bytes, actual argv/cwd/environment/tool executable/version/wrapper, chronological command records and actual exits, logs and native executable identity. Snapshotting a wrapper is not proof of the underlying Icarus/vvp binary identity. The existing command records use live `scripts/run-tool.sh`; this is a reproducibility limitation to disclose/strengthen for new evidence, not a reason to rewrite old results.
4. Bind native JSONL/VCD, native log, image, compile/assembly logs, command records and exact source inventory in the run manifest; then bind independent checker source/expectation/schema/profile/cost and output. A hash taken after compilation is not before-build provenance; self-reported command records are not signed attestation.
5. Check complete declared window/terminal tail, source/hash/role identity, output callback joins, memory lanes/cancellation, unknown values and null costs. Capture expectation windows per scenario before running; do not shrink them after early completion or stretch/retime them to fit the DUT. Keep full regression evidence apart from focused ChipSim review captures; do not compress clock cycles or omit critical edges for viewer limits.
6. Preserve failed assemblies, compile/native/checker runs and rejected schedules with their actual stage/status. Native exit0, model semantic assertion pass, checker pass and G1 contract pass/fail/not-established are separate fields. A checker deliberately rejects corrupted evidence with exit1; an expected DUT fault can be correct semantic behavior with native exit0. Neither is a full protocol pass.

Current freezer protects the actual B simulation/assembly inputs. Current manifest also hashes documentary/checker artifacts at manifest time, not necessarily before native compilation; that distinction must stay explicit. Its checker verifies snapshot/hash/role joins but cannot prove the command really compiled those bytes or authenticate command chronology. Prospective command/provenance records should close that reproducibility gap without claiming cryptographic attestation.

## 6. G2.01 versus full mappings and later acceptance

| Work package / requirement | Literal retained output/acceptance and boundary |
|---|---|
| **G2.01** | Three explicit bounded definitions **plus executable SV paths and actual independent tests for all three**, shared required assumptions, observable events/stalls/memory/cost. The matrix above is useful evidence for review. It does not approve a final member, guarantee a G1 pass, authorize reset implementation or close the stage. |
| **G2.02 A** | Output: runnable baseline mappings, event traces, memory counts and critical-path cycle analysis. Acceptance: “Each workload mapping executes in the model; pass/fail and assumptions are recorded for each contract; failed mappings are retained as evidence.” Small .01 witnesses do not complete this. A missing mapping remains unresolved, not proof of impossibility. |
| **G2.03 B** | Output: exact compound-operation semantics and runnable baseline mappings. Acceptance: “Pin-event cycle, simultaneous effects and stall behavior are explicit; mappings meet or fail the same contracts used for candidate A.” Current observer witness is not the full baseline matrix; historical one-byte results remain scoped. |
| **G2.04 C** | Output: configuration semantics, sequencer model and actual baseline protocol configurations. Acceptance: “Conditional responses, repeated start, stretching and runtime input dependencies are evaluated; configuration storage and control overhead are included.” Resident phase/BYTE unit checks alone do not complete this. |
| **G2.05–.07 / REQ-023 / G2** | Candidate-attributed critical implementation/storage feasibility, full measured comparison and reviewed choice remain separate. G2 exit still requires≥3 candidates compared, chosen candidate supporting baseline in the model and critical implementation evidence. No winner, physical pass or G2 closure follows from three executable experiments. |
| **REQ-002 / REQ-024** | Same frozen hardware/generic loader baseline plus genuinely new post-freeze protocol and independent checks remain later obligations. Do not select/implement the held-out case now or claim universality from baseline variations. |

**Present disposition:** A/C are still analytical definitions in the audited artifacts; B is executable but the current harness is a narrow B fixture. G2.01 is correctly open. Continue the already answered all-three scope after the planned semantics review; no new completion-scope owner question is needed. Material unresolved member/semantic changes require their own precise disposition, not recycling the rejected B64-only closure choice.

## 7. Audit method, preservation and identities

Only Python text/JSON reading, searching, SHA-256 hashing and creation of this requested report were performed. No project imports, shell/project/tool commands, design/test/physical/Evolve runs, Notion changes, dependency installation, archive access, repo edits, status updates or memory edits. No constants changed; fixture constants described above are existing values. Assumption: parent-supplied current snapshots are the governing decision captures, read with the G1 approval; no independent live-fetch certification is claimed.

The13 paths in supplied `protected-before.json` currently match all13 supplied SHA-256 values. This is a read-only preservation check, not design verification. Existing B64 model/serial/fetch and evidence were not edited. The report is new external session evidence, not a competing local requirements source. Source file hashes below bind this audit's read versions; historical result claims are readback only, not recomputation by native tools.

### Selected exact identities

- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/notion-theses-after.json`
  - SHA-256 `8fd23bd282deff31e33ae7c1c6777d795115624843332f7e03e17fef4e9dba8f`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/notion-task-after.json`
  - SHA-256 `680e0ed8d8fb432e28f2ef43e5f0c4129b6baf78470298bce05f935c91964cae`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/notion-A-before.json`
  - SHA-256 `0b3d8d105247dc86b1048a436030568adce654b4219f28d6069a23eac7e8e4db`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/notion-B-before.json`
  - SHA-256 `eb1061f7bb7c97c59bcdc61a0a55f12fd5694937703be7778ae2df84533c598c`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/notion-C-before.json`
  - SHA-256 `a5ea91cc063ba275e4e520e595cf7ddd117cbeae7baf79770c9f61fd29bd76e8`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/notion-requirement-0-before.json`
  - SHA-256 `1295b564d5fbfeef50c106bb1246b332e17c79a82497486952f508d083e831f6`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/notion-requirement-1-before.json`
  - SHA-256 `b5a9cfdf46d7b541471c8a5bde730cd3303ed19600d65efb565c26e15d15e8ad`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/notion-requirement-2-before.json`
  - SHA-256 `d377c0c2831c19bf5f27149cd738ba26711b59112f01acbcc6363acdc91492e4`
- `AGENTS.md`
  - SHA-256 `1865fa53680697f15c0679f973d7c8ff8f738dcb74aa41e84f37cd27f3759bdc`
- `docs/g1-approval.md`
  - SHA-256 `8054f70f7799a8867d8dd47b8aecf2e6d77e4dfc2f104a07335d0c91b572076e`
- `docs/workflow-separation.md`
  - SHA-256 `1812b4d29f2c9da37d5898284d1408c72c460b31034afe122fa66b5d922467bc`
- `examples/g2-evaluation-harness/bounded-definitions-review.md`
  - SHA-256 `0b10fd654da1c59110bbdd447e23d362d2d6d585e44a0e8583ec4d5df74820db`
- `examples/g2-evaluation-harness/common-assumptions.json`
  - SHA-256 `93f99da08be95a45d96d5abb92a11f25a2203084ef4fae1f51b8b70893f6f5f8`
- `examples/g2-evaluation-harness/trace-contract.json`
  - SHA-256 `fc635f6fa277a40d4b335a082daa2e581537c83674ce3226913239cd4584a64e`
- `examples/g2-evaluation-harness/COST.md`
  - SHA-256 `d6e17ed956e1385aacc9eeb1f69b8fd039740e10c0aae6226d5b0d9f189921e1`
- `evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-ac-control-formats.md`
  - SHA-256 `016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`
- `evidence/G2/g201-connected-model-2026-10-30/candidate-network-proposals.md`
  - SHA-256 `70431cfe7ed267d7c9ed973041ae5c1c314e2664713a3b96e1439abb4041d9e9`
- `examples/g2-connected-model/candidate-b/g2_b64.sv`
  - SHA-256 `fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`
- `examples/g2-connected-model/g2_record_fetch.sv`
  - SHA-256 `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150`
- `examples/g2-connected-model/g2_serial_slice.sv`
  - SHA-256 `1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4`
- `examples/g2-evaluation-harness/check_trace.py`
  - SHA-256 `f37324c4bad43bb1bb32c8f0d55a7770db8fe0b5761b8bb7dbe7db4b66ce7f00`
- `examples/g2-evaluation-harness/b64_observer.sv`
  - SHA-256 `746ceb64150dcedf7199604866851352f3ad869c1b6a42724dc525fc4b1cf1aa`
- `examples/g2-evaluation-harness/b64_harness_tb.sv`
  - SHA-256 `1af220656c0c047e5ffed7fd6d39a19c3cbc420601f7a3d878f904a20b27d2f2`
- `examples/g2-evaluation-harness/freeze_build.py`
  - SHA-256 `746b99b664509dba6b8f1e924c67cbb33d0ab46f55ae6de5b38be7b3291ee09d`
- `examples/g2-evaluation-harness/make_manifest.py`
  - SHA-256 `2a685ffff9c4acca330384ac0b66e751d503df5ee184e075c2c17a1ed1cd8830`
- `examples/g2-evaluation-harness/programs/observer-witness.json`
  - SHA-256 `63dd7b1b59fbabf760b46b18d459a81e66f469ccabcc378f2563302f1e50c73f`
- `evidence/G2/g201-evaluation-harness-2026-11-03/summary.json`
  - SHA-256 `bebbbcc77d7da4c7764b4391422840245e633910b819705a7c80688bd5854cdd`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/implementation-choice-classification.json`
  - SHA-256 `d48a2c47227c862a75f277298d53baa468c9b43d77b4a7ec9abaad7383fd1e65`

Additional files read: G1 workload/interface/reset/resource/verification contracts; current evaluation plan and reset-bit proposal; B README, harness README/OBSERVER/checker tests/cost sheet; G2 snapshot, parent independent coverage draft and existing three native command records. No recorded result was promoted beyond its actual scope.
