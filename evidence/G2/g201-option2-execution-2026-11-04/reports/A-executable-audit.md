# A32 v0 executable audit — read-only implementation handoff

Date: 2026-11-04. Scope: **A sequential branch only**, exact experimental A32 v0. This is an AI-assisted document/source audit, not implementation, test evidence, owner adoption or human certification.

## 1. Answer and authority

**A32 is sufficiently finite to implement directly in native SystemVerilog. No new architecture, instruction, memory port, resource increase or G1 relaxation is needed to make it executable.** Its known SPI timing failure must remain a failed result. One small, externally observable edge-contract ambiguity should be resolved before claiming exact correspondence: when a resident but early illegal control faults. WCFG as non-timer is the literal supported interpretation, not a separate owner choice. Recommendations and a single narrow question are in §2. Other apparent gaps below are directly implied semantics or ordinary implementation choices, not grounds for another architecture vote.

The current owner decision is option 2: **G2.01 stays open until A, B and C are executable and tested.** A sequential / B concurrent-I/O / C configurable timer-shifter+sequencer remain distinct comparison branches; no winner or exact final member is approved. The old completion-boundary question in retained documents/cards is superseded, not pending. Full A baseline mapping acceptance remains G2.02; a bounded G2.01 witness does not complete it.

Read before this audit: `AGENTS.md`, G1 approval/workflow separation, current supplied `notion-theses-after.json` and `notion-task-after.json`, all three original branch-card snapshots, the bounded definitions/common assumptions/trace/cost documents, exact `[AC]`, network proposal, fetch contract/SV and serial SV. Relevant workload, interface, reset/recovery and resource/verification contracts were also read. This report uses the supplied authority snapshots, not a fresh Notion fetch.

Precedence: current owner addenda > stale scope prose; G1 remains requirements authority; `[AC]` exact packing/persistent route/timing refines the earlier network. Current fetch gives request→consumer **6 ticks** and retirement→successor action **7 ticks**, not the obsolete 6-tick action gap. `[AC]` is still an experimental proposal, not an approved final architecture.

## 2. Actual edge-contract gaps versus ordinary choices

### 2.1 Recommended explicit freeze — narrow semantic clarification

| Point | What is and is not fixed | Recommended exact interpretation |
|---|---|---|
| **WCFG versus exact due — directly supported, not a separate owner question** | `[AC]:84` says the next *non-timer* action is gated and separately says “Timer/WCFG operations” require STAMP=0. That wording distinguishes WCFG from the timer operations OP0F..13. WCFG changes wait reason and a C gate-limit register, not D/L directly. An interpretation letting WCFG bypass D would change its retirement edge/consumption and is not required for faithful implementation. | Record the literal bypass class as **OP0F..13 only** (TABS, TEVT, LIMITABS, LIMITEVT, TCLEAR). **WCFG OP17 is non-timer**: with D armed it waits for D, executes there if legal and consumes D. Its STAMP remains0. No new bit/path or owner choice is needed. A proposal to bypass D would be a separately reviewed semantic change, not an assembler default. |
| **Illegal resident row while Now<D** | `[AC]:12` requires a pre-edge global veto; `:52` requires all encoding/target operands checked before action; `:84` says source/encoding illegal “at that edge” faults. It does not uniquely specify whether a known invalid early resident row faults immediately or remains inert until D. Both prevent forbidden writes, but differ in release time and possible winning reason. | **Static row legality is checked as soon as old held-valid is1**, even before D: opcode/reserved/padding/STAMP/source-selector/condition-selector/target/range/immediate constraints. **Dynamic action guards** (actual source validity, byte state, TX/RX extent, effective proposed pin policy, loop old value) are checked on the action’s eligible edge; missing source faults, never waits. Independent D-miss/L/watchdog/STOP remain live each edge. WAIT+due is a static illegal combination; WAIT without L is illegal at attempted WAIT evaluation. No deferred registered error is allowed. |

Only early fault-detection timing is an actual A-specific material ambiguity here. WCFG classification is the directly supported literal reading and should be written into the implementation/check contract without another vote. Neither point requires changing packing, finite state or connections. Recommended minimal question:

> For the experimental A32 edge contract, reject invalid static resident encodings/targets immediately even while Now<D, and test dynamic action guards at their eligible edge, with all independent safety/timer vetoes always active?

This question does not reopen A/B/C retention or G2.01 completion, select final hardware, approve reset implementation, or relax safety. A reviewer can continue defining the unchanged blocks while awaiting this narrow freeze; do not claim verified exact timing for these cases until disposition.

### 2.2 Directly implied; not additional owner decisions

- **WAIT re-entry must be fresh.** `[AC]:86` defines a continuous match for the resident WAIT, not historical time spent in a prior WAIT or image fetch. Reset `wait_count/match_seen` on successful WAIT retirement (and RUN initialization/cancellation). This uses the existing15bits, needs no `wait_started` register, and ensures self-loop, two adjacent WAITs and branch-back all start with first true count0. Outside WAIT the reset state can hold. Clearing at entry is an equivalent internal choice if it does not add a visible edge. Carrying a prior successful interval into a new WAIT would violate first-match semantics.
- **Reason priority is already selected by G1.** Physical STOP beats all new faults. Simultaneous new execution faults choose the lowest numeric reason, not `if` source order: watchdog10 < WAIT_TIMEOUT11 < BUS_BUSY12 < ILLEGAL13 < ADDRESS14 < PIN15 < TX16 < RX17 < FRAMING18. Timeout always suppresses simultaneous successful WAIT/completion. A valid programmed FAULT is a new execution fault with its specified reason, not ordinary completion. The first latched execution reason then holds until allowed lifecycle replacement.
- **L reprogramming is explicit.** LIMITABS/LIMITEVT explicitly set L; no new epoch or implicit renewal. TCLEAR explicitly disarms. D may not be overwritten while armed except by an explicit preceding clear. WCFG cannot change the reason of an armed L; at minimum a reason-changing WCFG is illegal until TCLEAR. Writing the same reason is not a hidden deadline renewal; L does not change.
- **E initially0 is a valid RUN-relative base.** No unlisted E-valid bit is required; STAMP changes it only on accepted actions/WAIT first match. TEVT/LIMITEVT read old E, never the E being stamped on the same edge. E dates observation consumption, not a physical threshold crossing.
- **Raw invalid fetch bits need not be zero.** `[AC]` proposes deterministic private start state, while the reviewed primitive intentionally does not clear record/response data. The bounded review explicitly makes those bits opaque until valid. Invalidate them; never decode them as real controls. Do not reset RAM or add a free initialized mirror to satisfy a visualization expectation. Document the validity-qualified state correspondence.
- **GPIO detachment and continuous routing are fixed.** No extra GPIO sampling action, direct Shift→pin bypass, or B-style non-detaching GPIO behavior is permitted. No host/control pin supplies primary action enables during RUN.
- Binary legal input semantics are finite. Preserve X/Z observations in traces; unknown/nonbinary inputs are outside initialized-binary correctness claims unless separately specified and checked. Do not coerce them into a proved physical pass.

## 3. Finite module boundary and state

This is a proposed implementation decomposition of existing semantics, not a new public host interface. Names can differ, but widths/ownership/latency must not.

### Causal interfaces

- `clk`; synchronous **fixture/control initialization**, public physical STOP sample, and an internally authorized RUN-entry pulse. Fixture clear/start is **not** an asynchronous reset-release implementation or the G1 START-final-response transport.
- Off-RUN image load: existing fetch primitive `begin_load`, one ordered byte write with address8/data8, separate `seal`; immutable128 or256byte elaborated capacity. Four-byte aligned nonzero initialized extent; full entry checked using ≥9bit arithmetic. One byte image-read port during RUN; no loading or readback that steals its cycles.
- Off-RUN TX16 preload and ARM metadata: initialized TX count5, RX capacity5 (each0..16); checked entry byte8 and committed policy/initial pin metadata. TX16 immutable in RUN. A direct fixture preload is an explicitly incomplete host surrogate, not CRC/COMMIT compliance.
- `Observed[7:0]` is the output of a separately costed registered conditioning boundary. All A captures/tests consume **old observation**. If ideal resolved wires feed it in a bounded fixture, label that simplification; do not count a free qualified front end. A peer sees drive/OE/raw pins, not internal PC/fire/state.
- Requested pin value8/OE8 and public running/done/fault/reason/counts; separate resolved actual pin level and observation in the harness. Off RUN outputs value0/OE0. Off-RUN RX drain permits only initialized complete prefix; no RUN host payload service.
- Read-only observation signals for requests/responses/assembly, held record/valid, candidate PC and accepted action, D/E/L/Now, WAIT predicate/count, TX lifecycle, RX snapshot/commit, route source, proposed/effective output, faults and cancellation. These are not injection ports.

### Stored state and connections

| Group | Finite state / sources and guards |
|---|---|
| Image delivery | Existing `g2_record_fetch` with RECORD_BYTES=4. Held32+valid, base8, issue3/assembly3, response8/lane2/valid, busy; candidate next byte PC8. Request k→reads k+1..4→assembly k+2..5→old-valid consumer ≥k+6. Retirement p stores next PC; next request p+1, next action ≥p+7. No lookahead or consume/refill bypass. |
| Serial | Shift8, Driven1, ShiftValid1, nbit4, collect1. LOAD literal/old TX response sets valid,nbit0,collect. DRIVE old endpoint bit7/bit0. SHIFT old Shift and selected0/1/Observed/F; nbit<8. A never requests two primary controls. LOAD cannot overwrite unpublished collect/pending RX; DROP cannot cancel a pending write. |
| TX | Response8, valid1,pending1,address4. Bounded TX_REQ at q; actual response postq+1, earliest old-valid TX_LOAD q+2 (actual A delivery may be later). No repeated request while pending/valid; missing response faults. Increment consumed once on accepted TX_LOAD only. Cancel invalidates response/pending without consuming. |
| RX | Write byte8,valid1,address4. RX_PUSH at s requires old collect,nbit8,free capacity and no pending. Snapshot old Shift and index. At s+1 old slot commits to RX16 and count atomically if no global veto; clear collect only on that commit. Cancellation on s+1 suppresses both store and count; prior complete prefix survives. No reread of Shift by delayed commit. |
| Time | E21,D21/valid1,L21/valid1; gate_wait_limit19 and wait_reason1 remain in this exact v0 even though gate limit is C-only behavior. External independent RUN elapsed21 produces widened Now=old+1; RUN entry0. Zero-extended22bit additions; armed results >Now and <2,000,000. D late test live through fetch; L expiry live through fetch/wait; no wrap. |
| Conditions / loops | F1, CMask8,CValue8; L0/L1 each5 loaded1..16. Exactly `[AC]` condition/source codes; reserved rejects. CValue outside mask illegal; mask0 true. LOOP old>1 decrement/take, old1 clear/NEXT, old0 fault. Both explicit targets checked, not only chosen target; no call stack or buffer-index alias. |
| WAIT | stable_count14,match_seen1. Requires L and no D. First true edge count0 (STAMP E=Now); N subsequent consecutive true edges succeed; false resets match only, not L. Fresh residency as §2.2. STAMP on success never overwrites the first-match E. |
| Pin state | GValue8,GOE8,RoutePin3,RouteMode2,RouteActive1=22bits, separate from proposed236bit private subtotal. Literal pin otherwise; selected PP value=Driven/OE=GOE; selected OD value0/OE=GOE&&!Driven. GPIO updates one lane and detaches route on that lane; ROUTE stores/attaches profile. Profile PP requires non-OD and OD requires OD. Proposed **next** effective intent, including next Driven, is checked before committing. |
| Support | Image/load validity/length9; TX initialized/consumed5; RX capacity/count5; lifecycle/status/partial flags, reason8, policy masks, independent elapsed21, off-RUN load ownership, host/CRC/staging, conditioning, reset/isolation, clock/physical support. Do not use the236 private subtotal to imply these vanish. Missing full implementation/cost remains unknown/null. |

Exact word: OP[31:27], NEXT[26:21], STAMP[20], ARG[19:0]. OP00..17 as `[AC]` table;18..1F reject. Unused ARG zero, required STAMP0 for timing/WCFG, all explicit NEXT and branch/loop targets checked even if unused, including END/FAULT NEXT. Little-endian image lanes. Row indices convert to byte addresses without truncating range checks.

## 4. Global acceptance and composition hazards

All guards/RHS read old Q and current declared inputs. Decode/proposed updates/legality are combinational. Accepted writes commit together. There must be **one pre-edge veto covering pin, serial, flag/timestamp, loop, RX memory/count and TX-consume writes**, not independent local `error` pulses arriving afterward. Ordinary held/fetch/WAIT states do not stop independent elapsed or STOP.

1. Form independently detected new faults with reason codes. Check active record only with old held-valid. Include fetch `reject_now`, invalid control/targets/sources, policy, bounds, D miss, L expiry and watchdog.
2. Select priority per G1. STOP cancels everything; otherwise min numeric simultaneous new fault wins. Completion is lower than new faults. On any veto, release outputs and invalidate pending runtime state before an old pending RX slot can publish.
3. Without veto, allow one eligible A primary action, its defined STAMP/flow bookkeeping, independent previously requested TX response/RX commit and image progress only on their **separately charged paths**. A serial primary cannot be hidden in bookkeeping. RX commit is a prior accepted transaction, not a second newly issued primary action.
4. A due-gated legal action holds without retiring before D; at D it acts exactly once and consumes D; if no suitable action was delivered, no action is invented, and D+1 faults even during fetch. Timer-bypass detail follows §2.1. No automatic catch-up, reordering or requested target shifting.

**Do not create a combinational cycle around the existing fetch primitive.** Its `reject_now` and `request_ready` are suppressed by `cancel`; therefore `cancel = global_veto` with `global_veto` including its own `reject_now`, or `consume = ...&&!fetch.reject_now` while rejection depends on consume, can produce self-dependence. Keep independent STOP/other-fault cancellation separate from the primitive's self-rejection; let its own reject path perform its local cancellation. Generate request/consume candidate intent from old state/independent legality, not from their own acceptance outputs. Use the primitive's pre-edge reject to gate external ordinary writes. A pure shared legality function or acyclic candidate wiring is sufficient; no new buffer/retry queue is needed.

Do not apply fetch `clear_control` at every RUN start: it destroys committed image permission/length. RUN start needs runtime invalidate/cancel plus candidate-private initialization; actual fixture cold clear still establishes primitive control validity before loading. This supports first request on the subsequent edge, not an undocumented same-edge fetch at RUN entry.

G1 full host fault-versus-transport distinctions remain requirements. A direct illegal fixture write during RUN must not be advertised as a model of CRC-valid framed BUSY_RUN rejection. Full framed host/COMMIT/service/snapshot and asynchronous reset/selection are missing support boundaries, not ISA ambiguity or permission to implement reset now.

## 5. Highest-value executable tests — planned, not run

All composed paths use **real loaded bytes** and public lifecycle/I/O; do not inject Shift, PC, row, arrays or action enables into primary candidate evidence. Component-only arbitrary-state tests can have separate scope. Python may assemble bytes, parse traces and check independent expectations; it is not the hardware behavior model.

| Test | Required independent expectation |
|---|---|
| Fetch and cold entry | Both128/256 variants; accepted request→read1→assembly2→last5→action6. Retirement at p→request p+1→next≥p+7. Branch target first action pays full gap. Raw invalid data never fires. Validate terminal/untaken targets. |
| Fetch stalls/cancel | Hold a WAIT/due row with no lookahead; no concurrent successor fill. STOP/fault on first/middle/final image responses cancels future valid/action. Repeated busy request and early consume (especially final-assembly edge) reject/cancel rather than retry; no stale response after restart. These are subsystem negatives, not legal program controls. |
| Old serial lifetime | Loaded A6, MSB DRIVE→1; SHIFT_ONE→4D while Driven holds1; next separately fetched DRIVE uses old4D endpoint0. LSB variant too. A load+shift or shift+drive is not encodable; primitive conflict negative stays separately scoped. No new-payload endpoint bypass. |
| Pins / route / actual-line feedback | Route attach sees held Driven; fetch holds drive. GPIO same route lane detaches, other lane does not; explicit reattach restores source. PP and OD profile legality; OD Driven1 releases while external peer still holds raw low. CMP/WAIT must see old observed low, not release intent. Failed policy update changes no output/serial/RX count. |
| TX handoff | Request→response q+1→old-valid load≥q+2, actual separate-record gap. Consumed increments only on TX_LOAD once. Repeated request, TX underflow, TX_LOAD without old response fault. STOP after response before load discards response with no count advance. |
| Eighth shift / RX commit | Complete byte only after eighth shift; RX_PUSH later snapshots that old completed byte. Reproduce `[AC]` worked edges: SHIFT6, PUSH13, commit14, TX_REQ≥20,response21,TX_LOAD≥27. Preserve snapshot even if later serial operations occur; no ninth capture, no overwrite before publish/drop. RX limit0/16 endpoints and overflow retain prefix. |
| Commit veto | Preload/publish one good byte, prepare second pending byte, assert STOP or independent fault exactly on its commit edge. Second byte/count absent; first byte intact, partial result marked. Also veto snapshot edge; no later leaked commit. Simultaneous memory/pin fault wins before RX update. |
| WAIT interval | N=0,1,max; first true count0 and first-match E; false resets stable interval only; true retry restamps E once. Two consecutive WAITs, WAIT self-loop and branch-back must each start fresh, including continuously true input across fetch. Test false bus-free pulses and old-observation changes at clock boundaries. |
| Exact due | Early hold; exact action; missing delivery at D then fault D+1 during fetch; target already late when active; no catch-up. TABS/TEVT overflow/Now equality/2,000,000 rejection; D rearm without TCLEAR rejects. Narrow edge tests explicitly exercise the §2 freeze: WCFG while D armed; early reserved row; early missing dynamic source then eligible edge. |
| Expiry/priority | Successful WAIT on L edge still faults selected11/12 and has no stamp/retirement; END on watchdog2,000,000 faults10. L expiry with illegal row chooses min reason. STOP coincident with any of these yields HOST_STOP03. Clear fixture priority is separately labeled, not asynchronous reset proof. |
| Fault / normal END | All permitted FAULT reasons and END01/02; reserved reason/NEXT reject. New fault invalidates permission/arm, freezes consumed and prior prefix, releases value/OE. No successor action after terminal, even if pending response exists. Normal END is not proof of correct final waveform: loaded program/checker must establish that separately. |
| Negative encodings/control | OP18..1F, nonzero unused bits, invalid condition/source/mask/LSET/loop0/route profile, out-of-range targets including untaken operand, forbidden OE/OD-high, attempt to overwrite collect, pending-RX DROP. No side effects on rejected edge. Check declared reason; no fabricated zero data for unavailable source. |
| Retained timing failure | A loaded schedule/trace should expose ≥7tick action gaps and reject 1MHz SPI under this member. The original ≥28ticks/bit argument is analytical until executed; do not relabel it as a simulated fail. Slow functional serial exchange is allowed only as an explicitly non-G1 timing witness. |

Keep native pre/post edge observations plus pin-intent/raw/peer/old-observation events, preserving X/Z. Include complete fixed post-terminal window and callback joins so truncation/missing events fail independent checkers. B64’s `look_valid/promote/phase_age` fields must be **not applicable**, not invented A registers; use an A-specific trace schema/adapter identity under common event conventions. Include E/D/L, WAIT residency/first-match and RX request-versus-commit fields absent from B’s schema.

Bind source snapshots, actual compiled SV, image bytes, assembler/checker, fixture, schema, cost and assumptions **before compilation**, retain all failures, and run checker-corruption sensitivity tests. Existing invalid ChipSim combined capture is not current A evidence; try supported combined source/waveform review only after native evidence exists, and report tool limitations without filtering failures.

## 6. Permitted reuse and honest cost

- **Unchanged fetch primitive** RECORD_BYTES=4 is semantically aligned. It owns the sole image array/assembler. Its record is opaque until valid; cancellation/rejection semantics must be connected as §4.
- **Unchanged serial primitive** supplies actual Shift/Driven old-state behavior. A adds its ShiftValid/nbit/collect guards and global-veto gating. Sharing it does not import B ACT concurrency or remove A byte-lifetime checks.
- Reuse trace emit/parse infrastructure, public pin resolver/peers and independent requirement checks only where meaning/latency matches. Reuse a scalar decoder/helper with C only after proving the same field interpretation, connection guards, timing class, state ownership and counted costs; C ALT/header and residency remain distinct. No need to force one architectural module.
- Do not import B64 lookahead, return register, no-detach route, immediate RX write/count or missing complete-byte guards. Do not edit B64 sources/evidence. No archived CPU code/ISA/state/reset assumptions.

**236bits is proposed, not a measured implemented A total.** The exact unchanged R=4 fetch primitive declares **85 nonarray stored bits**, plus image array: held32; valid1; busy1; issued3; assembled3; response8/lane2/valid1; base8 =59 runtime bits; loading1/executable_valid1/loaded_count9 =11 loader bits; and **15 actual stored diagnostic/event bits**: `fetch_accepted1, consume_accepted1, error1, read_issued1, read_address8, assemble_event1, assemble_lane2`. `request_ready/reject_now` are derived, not extra state. Candidate PC8 brings the proposed basic delivery subtotal to67 before its15 diagnostics and11 loader support. Probes that merely alias Q are not extra bits; these event registers really are stored state and cannot be omitted from declared-state cost. Generic optimization may merge/remove state only in separately measured evidence.

Thus unchanged primitive reuse alone does not justify quoting236 as actual nonarray cost. Categorize diagnostics explicitly, inventory the composed source, include fixture-only state separately, and show how the provisional execution-state comparison changes. Do not silently omit WCFG’s19bit stored field because A does not autonomously use it. Whole-system cost has the common eight categories: execution, image, payload, loader_host, pin_policy, conditioning, safety_reset, clock_physical. Missing modules or qualified technology/area/timing/power stay **unknown/null**, not0. Raw image+TX+RX remain1280/2304bits at128/256byte image, not physical area. Host staging/CRC/control/reset/conditioning/pads are not free.

## 7. Retained G1 failures and limits

- **Known A32 SPI timing conflict**: two clock actions + capture/shift + next DRIVE at≥7ticks/action imply≥28ticks/bit before loop/timer work, versus nominal20. Persistent route already avoids a fifth GPIO action. No free timer-driven SCLK, compound action or lookahead may rescue this exact member. This rejects the member/schedule, not all A architectures.
- A128/256 image fit is not established by sketch counts. UART timing/adjacent frames, RX false-start/framing/prefix, I2C Standard/Fast/repeated START/NACK/legal STOP/stretches and worst input-reaction paths need actual mappings/checks. The tentative A combined64..92records is a warning, not a proof no compact graph exists.
- UART RX physical12ms is not240000slow-clock ticks. Existing derivation is≤239976ticks from RUN **less completion/output margin**, with completion before expiry. This is arithmetic under G1, not a changed numerical contract.
- Full host framing/CRC/atomic COMMIT/final START response epoch, service/coherent snapshots, full safety priority integration, asynchronous reset/selection/stopped-clock behavior, qualified conditioning/filter/CDC/pad/board/clock and all-corner physical cost remain unestablished. Bounded fixture successes cannot close them. Reset implementation remains separately unapproved.

No native design/tool run, simulation, formal, synthesis, physical/Evolve run, dependency install, Notion modification, repo edit or archive reuse was performed in this audit. **No constants changed.** Only this new report was written. Initial/final read hashes of the13 protected files match the supplied `protected-before.json`; source/reference rehash preservation is documentary evidence only, not hardware verification.

## 8. Identity record

All repo paths relative to `/home/dev/protocol-emulator-asic`. Authority artifact paths relative to this report’s directory. Exact SHA-256 identities follow; current after-snapshots supersede old completion prose in the other references.

- `AGENTS.md` — `1865fa53680697f15c0679f973d7c8ff8f738dcb74aa41e84f37cd27f3759bdc`
- `docs/g1-approval.md` — `8054f70f7799a8867d8dd47b8aecf2e6d77e4dfc2f104a07335d0c91b572076e`
- `docs/workflow-separation.md` — `1812b4d29f2c9da37d5898284d1408c72c460b31034afe122fa66b5d922467bc`
- `examples/g2-evaluation-harness/bounded-definitions-review.md` — `0b10fd654da1c59110bbdd447e23d362d2d6d585e44a0e8583ec4d5df74820db`
- `examples/g2-evaluation-harness/common-assumptions.json` — `93f99da08be95a45d96d5abb92a11f25a2203084ef4fae1f51b8b70893f6f5f8`
- `examples/g2-evaluation-harness/trace-contract.json` — `fc635f6fa277a40d4b335a082daa2e581537c83674ce3226913239cd4584a64e`
- `examples/g2-evaluation-harness/COST.md` — `d6e17ed956e1385aacc9eeb1f69b8fd039740e10c0aae6226d5b0d9f189921e1`
- `evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-ac-control-formats.md` — `016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`
- `evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-network-proposals.md` — `70431cfe7ed267d7c9ed973041ae5c1c314e2664713a3b96e1439abb4041d9e9`
- `evidence/G2/g201-connected-model-2026-10-30/record-fetch-contract.md` — `9ccf38678eae7c4a06a26c54b97942f1fabb20ef033e85dc921c1ca832194884`
- `examples/g2-connected-model/g2_record_fetch.sv` — `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150`
- `examples/g2-connected-model/g2_serial_slice.sv` — `1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4`
- `docs/workloads.md` — `45220bddf2d949ed1eaac000e1bfce1bf7d0593091138d0b400ae893fc6660fa`
- `docs/interfaces.md` — `fce995ade0b95fd6f4be451c90ac5a6d2fa5d7d698165d4e3f5af46393976ad3`
- `docs/reset-recovery.md` — `c7787d4eefb8b62fc6786a72f6babcd9143ccf8d18dd7c2d9f4ab41380f571ad`
- `docs/resource-budgets.md` — `75a15cc8e125bddabddee423d338abd8f71210ce67dd0d5d6eddac192621a0bc`
- `docs/verification-plan.md` — `bfb90de8eb429a3cb6034e72d4618daf3041c28bfa43e915fcea1926a317f2b7`
- Artifact `notion-theses-after.json` — `8fd23bd282deff31e33ae7c1c6777d795115624843332f7e03e17fef4e9dba8f`
- Artifact `notion-task-after.json` — `680e0ed8d8fb432e28f2ef43e5f0c4129b6baf78470298bce05f935c91964cae`
- Artifact `notion-A-before.json` — `0b3d8d105247dc86b1048a436030568adce654b4219f28d6069a23eac7e8e4db`
- Artifact `notion-B-before.json` — `eb1061f7bb7c97c59bcdc61a0a55f12fd5694937703be7778ae2df84533c598c`
- Artifact `notion-C-before.json` — `a5ea91cc063ba275e4e520e595cf7ddd117cbeae7baf79770c9f61fd29bd76e8`
- Artifact `protected-before.json` — `3ac457c4f23bae5b11cb8a42078593432125e218b20d2a86c2f0ae32ac9a6b37`
