# Residual short finite cases — authoring only

Eight fresh finite cases cover one static-encoding witness, one separate address-bounds witness, and both fixed-capacity highest-entry cold loads per branch. No assembler, project import, checker test, compile, native run, or DUT-outcome read was performed. This is not execution evidence or a GO.

## Finite expectations

| Branch | Case | Public legal source | Declared public byte change | Expected first/terminal ticks |
|---|---|---|---|---|
| A32 | static13-before-due | TABS64 NEXT1; NOP NEXT0 | absolute offset7:00→c0; row1 00000000→c0000000 (reserved OP18) | TABS7, static13/fault14 |
| C128 | static13-before-due | SCALAR TABS160 NEXT/ALT1; NOP NEXT/ALT0 | offset30:00→0c; row1 00000000000000000000000000000000→000c0000000000000000000000000000 | TABS19, static13/fault38 |
| A32 | bounds14-next-outside-image | END01 NEXT0, one loaded row | offset2:00→20; a8000001→a8200001 | pure bounds14/fault7; no action |
| C128 | bounds14-untaken-alt | false BRANCH NEXT0 ALT0, one loaded row | offset14:07→17; 00070000000000000000000000000000→00170000000000000000000000000000 | pure bounds14/fault19; no action |
| A32 | cold capacity128 /256 | all32 /64 legal rows; final END01 NEXT31 /63 | none | END7 at bytePC124 /252 |
| C128 | cold capacity128 /256 | all8 /16 legal rows; final END01 NEXT=ALT7 /15 | none | END19 at bytePC112 /240 |

Reasons are hexadecimal13 /14 (decimal19 /20). The reserved OP18 case is **not programmed FAULT**. Targets remain legal in static13 cases. At its first OLD complete-held decision row1 faults with `Now<D`, pre `due_valid=1`, `fire=0`, `reject_now=1`, and global veto. Numeric D remains64 /160 at terminal. Post-terminal comparison-valid bits are intentionally unspecified. No unavailable-source early fault is claimed.

Pure bounds cases keep every encoding/unused field legal and change one target outside **committed length**, not outside physical capacity. A END still checks NEXT. C false BRANCH would choose NEXT0, but its untaken ALT1 still requires a complete in-image row. Neither case accepts an action.

Cold filler is explicit legal NOP records targeting the final END row. C filler has NEXT=ALT=last. This is a freshly chosen graph, not the advisory self-NOP graph. The last row self-targets legally. All capacity bytes must be publicly loaded; nothing is omitted, padded by an adapter, privately written, or array-reset. A256 row63/NEXT63 is valid. Only one highest-entry END executes. This is not an array-alias/isolation proof or an all-row execution claim.

## Derivation and fixture

Record width R is4 /16 bytes. START records elapsed0. Request at RUN1 reads lanes at2..R+1 and assembles at3..R+2. Full held-valid appears post R+2. The first decision on an OLD complete held row is g=R+3=7 /19. Retire at g requests the next row at g+1; its OLD complete-held decision is2g=14 /38. `expected.fetch_arrivals` means this first OLD-held decision (accepted action or static fault), **not** the final-fill post-edge.

The fixture uses existing common field names:50,000ps period,1ps settled observation, two prior clear edges, initial value0/OE1, drive_allow1/open_drain0, disconnected peer value0/OE0, no TX, RXcapacity0, no peer/host events. Public preload/seal/ARM/START is followed by every scheduled RUN clock through terminal, four extra offRUN clocks, and fixed RX addresses0..15. Stimulus never depends on PC, fire, done, or actual fault. Terminal fault/END records decisionNow in run_ticks, releases actual value/OE0, and run_ticks freezes offRUN. Empty-prefix read data is unconstrained when read_valid0; arrays are not reset. Weak pullups resolve lanes7..1 high and initially driven lane0 low, then all high after terminal release; old registered observation must still be used.

## Producer boundary and missing adapter

Every program is ordinary **legal public rows JSON**, selected before assembly. `producer_manual_record_words_hex` is the independently packed original oracle. `manual_record_words_hex` is the final oracle. The oracle JSON is never fed to an assembler or loader as a source. Negative cases require successful strict assembly into preserved original bin/hex/rows/metadata, then explicit `producer_patches:[{byte_offset,value}]`, then ordinary public loading. Final negative images are **not strict-assembler-accepted legal encodings**.

The approved A patch CLI and exact singular `producer_patch` metadata/receipt contract are recorded in `adapter-contract.json`. Do not require the obsolete draft `raw_patch` metadata key. Exact source SHA, original legal words/fields, declared absolute deltas, final words, preserved original outputs, and before/after image hashes must all join.

**C128 negative-image production is BLOCKED.** The existing approved patcher explicitly supports A32 only. No C counterpart or C patch-receipt schema was selected. Root raw-source permission is restricted to `ac-defect-regressions` and does not cover residual. Do not invent an assembler negative-source interface, raw emitter, autodetection, or fallback. The two C negative cases remain authored expectations until an explicit C public patch adapter is approved and frozen (or a new root disposition authorizes a separately frozen different producer).

All eight still lack actual producer artifacts, parent checker checks, native attempts, and independent native joins. Root per-attempt GO is required before project commands. G2.01/G2 acceptance, protocol mapping, physical/clock/reset/host qualification, and whole-system cost remain unclaimed. No approved numerical constant changed.

## Read/reuse disclosure

The full residual brief, narrow raw-source disposition, candidate A/C format, common preimplementation profile, public fixture, lifecycle, superseding/elapsed/TX-count/byte-PC clarifications, G1/workflow rules, and parent-supplied before-step Notion captures were read. Planned corrected A/C source hashes were supplied by the parent for scope provenance only; the short author did not read/execute those DUT sources.

For field/schema compatibility, common raw13 cases, A256 cold case, A/C timing-control and input-prefix programs, A/C cold128 programs, staging contract, and trace schema were read. The cancelled A reserved-FAULT case/program was read only to identify patch-shaped fields; the parent corrected its obsolete `raw_patch` contract. The approved A public patcher was then read passively for its actual API. These reads are individually hashed in `authoring-ledger.json`. No worker ledger or DUT outcome was read. No advisory graph/word list was copied. Common fixture/schema names are intentionally reused; fresh simple graphs and manual packing are disclosed above.

`authoring-ledger.json` binds exact case/source/expected hashes and explicit covered/missing classes. `adapter-contract.json` defines public production and trace obligations. Parent owns residual checker/tests; this child authored no checker/test code. The evidence `readiness.json` and immutable snapshot index bind this authoring package only, not a native authorization.
