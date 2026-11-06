# Independent whole-system cost observability review

2026-11-04. Read-only M10 review. **Not G2.01 acceptance, a resource/physical pass, or a winner decision.**

## Answer

**Yes: baseline cost observability for .01 is established at the declared/generic/explicit-unknown maturity.** The actual A/C storage totals are now reconcilable against RTL, rather than the proposed236/391 private tallies. All three cost sheets expose the eight required categories. Actual witness image bytes, raw arrays, stored copies/stages, diagnostics, ports and absent support can be identified. This report makes remaining category differences and unmeasured combinational/system costs explicit; unknown does not mean0.

This answer covers M10 only. It does not establish total required ASIC cost, provisional256-bit compliance, current A/C behavioral requalification, complete baseline mapping sizes, or overall .01 completion. No native/synthesis/physical command or project import was performed. No source, historical report, Notion or constants were changed. Only these requested new external MD/JSON files were written.

## 1. Exact corrected declared storage

| Logical storage | A32 | B64 | C128 |
|---|---:|---:|---:|
| Actual declared nonarray DUT Q | **358** | **374** | **515** |
| Historical generic-optimized nonarray Q | not measured | **369** | not measured |
| Image128B /256B |1024 /2048|1024 /2048|1024 /2048|
| TX16B + RX16B |256|256|256|
| Raw arrays at128B /256B |1280 /2304|1280 /2304|1280 /2304|
| Declared DUT stored total at128B /256B |**1638 /2662**|**1654 /2678**|**1795 /2819**|
| B historical generic-optimized total at128B /256B |—|1649 /2673|—|
| Complete required system/physical total |**unknown**|**unknown**|**unknown**|

These totals include actual model state and raw logical arrays, not absent host/conditioning/reset/clock/pad support. They are not technology area, physical RAM footprint, flip-flop cell area, routed utilization, timing or power.

### A358

`supervisor173 + fetch85 + payload62 + pins38 = 358`.

- Supervisor173 includes PC8, E/D/L63, due/limit-valid2, F1, CMask/CValue16, loops10, WCFG20, WAIT15, arm/RX-capacity6, running/done/fault/reason11, run_ticks21.
- Fetch85 includes one32-bit held record, base8, response8, issued/assembled3each, lane2, busy/valid/response-valid3, loader/executable/count11, and real diagnostic Q15.
- Payload62 = Shift/Driven/valid/nbit/collect15 + count/capacity20 + TX response/pending/address14 + RX snapshot/pending/address13.
- Pins38 = GPIO value/OE16 + committed allow/OD16 + route pin/mode/active6.

### C515

`controller226 + fetch_nonimage189 + payload_nonarray62 + pins38 = 515`.

The C sheet also proves this through both variants: `1795−1280=515` and `2819−2304=515`. Controller226 adds actual B/O origins42 and phase/repeat/BYTE11 to the A-type control allocation. Fetch189 includes one128-bit descriptor and real diagnostic Q17. Payload/pin storage is62/38 as in A. These are separate stored instances per candidate, not a claim that both implementations share physical cells.

### Proposed236/391 versus actual

The old proposal explicitly omitted implementation diagnostics and separate support. Exact reconciliation is:

- **A:** `236 proposed private +15 stored fetch diagnostics +107 other actual nonarray =358`.
- **C:** `391 proposed private +17 stored fetch diagnostics +107 other actual nonarray =515`.
- Diagnostic extras are `read_address8 + assemble_lane2/4 + five1-bit fetch_accepted, consume_accepted, read_issued, assemble_event, error`.
- The107 A/C other bits are loader/arm17 + initialized/consumed/RX-capacity/count20 + pins38 + terminal status11 + watchdog21. It is an accounting decomposition, not evidence that B's different107 support allocation is identical hardware.

No hidden second assembler/configuration record exists: A/C `record_data` is the held record, and supervisor `held_record` is its wire alias. C `selected_phase48`, origin/entry temporaries, timer targets and next-BYTE-step are fully assigned combinational variables, not another descriptor/origin bank. A/B combinational `reg`/`logic` variables likewise do not become Q merely because of declaration syntax. Real posedge diagnostics remain charged even when only used for debug; no speculative optimization is credited to A/C.

## 2. Eight categories and classification differences

Counts below are implemented declared nonarray Q except the explicit array entries. Blank missing support is never free.

| Category | A current sheet | B current/historical sheet | C current sheet |
|---|---|---|---|
| execution |262; includes terminal status11 |267 declared /262 historical generic optimized, favorable lower bound |408 |
| image |1024/2048 array; Q0 outside execution/loader |1024/2048 array |1024/2048 array |
| payload |256 arrays +20 count/capacityQ;42 serial/stageQ in execution |256 arrays; TXstage11 in execution, count/extent state in loader_host |256 arrays;42 serial/stageQ in execution,20 count/capacityQ in loader_host |
| loader_host |17=fetch metadata11+arm6; full host unknown |48 direct-loader/lifecycle/count/status; full host unknown |37=fetch11+arm6+counts20; full host unknown |
| pin_policy |38 |38, including Driven1 |38; Driven1 in execution |
| conditioning |implemented DUTQ0; missing cost null; fixture observation8 separate |not implemented; cost null |not implemented; cost null; fixture observation8 separate |
| safety_reset |watchdog21; missing async/reset/selection cost null |shared timing/watchdog21; missing safety/reset cost null |run_ticks/status32; missing async/reset/selection cost null |
| clock_physical |implemented clock-supportQ0; area/delay/power null |unimplemented/unqualified, null |unimplemented/unqualified, null |

The sheets are disjoint within their own implemented totals, but their category labels are not an apples-to-apples execution budget measure:

1. **A262 includes terminal status11; C408 excludes it.** A's proposal-like actual private subtotal is251, not262: `262−11=251=236+15`. C's is408=`391+17`. A loader17 versus C loader37 also places the same count20 in different categories. This report states the difference; it does not silently rewrite either sheet.
2. B's267/262 is deliberately favorable: Driven1 is in pin policy; shared run_ticks21 and consumed/RX count10 are outside execution even though execution uses them. Charging shared run_ticks to B execution gives288declared/283generic-optimized; charging Driven adds1 and both runtime counts adds10. These are alternative classifications, not new measurements.
3. The provisional256 allowance excludes loader/status/GPIO/CDC/watchdog categories, but includes PC/execution/datapath. Thus raw A262 alone does **not** prove a budget failure:11status bits sit in that label. A251 is5below under the proposal-like classification, but no A optimization/fit/area pass follows. C408 is152over; B267/262 is11/6over even under its favorable classification. These are retained comparison mismatches, not authority to raise a budget or choose a winner.
4. A0 implemented conditioning/clock Q means no such DUT register is implemented. Missing complete support still has null cost. It is not a free ideal conditioning/clock implementation.

The A/C cost files do not carry a quantitative mapped combinational field. That metric remains missing/null, not0. A separate common machine-readable port/logic-support inventory and category ownership would improve later comparison; this review supplies the explicit classification/unknown readback without modifying those sources.

## 3. Copies, duplicate storage and ports

- **Active records:** A pays32 held bits; C pays128; B pays128 row bits across active/lookahead plus both valid/PC sets. These copies count in addition to raw image capacity. B's row140 + fetch32 + loop/return16 + phase/wait60 + TXstage11 + Shift8 =267 executionQ.
- **A/C duplicated RX capacity:** supervisor `armed_rx_capacity5` persists while payload `rx_capacity5` is stored at START. Both5-bit instances are counted. A/C count initialized TX5, consumed5, capacity5 and published RX count5 exactly once; output aliases do not add another20.
- **B TX metadata:** `tx_loaded5` and armed `tx_limit5` are distinct declared storage; no lifetime-sharing credit is assumed. B `fill_pc5` and `image_response_pc5` are both declared. Only the retained generic synthesis result merges these equivalent5bits; declared374 is not silently replaced by369.
- **Image:** one byte-wide logical image array with off-RUN ordered byte writes and RUN registered reads. A/C instantiate the shared one-held-record fetch at R4/R16; B has its own two-slot delivery. A registered response, lane/control and held copies are charged. No extra runtime host/image port is inferred.
- **TX:** one16-byte array, off-RUN writes and a separate RUN request/registered-response path. A/C explicitly store pending address and old response; B has its own charged pending/response mechanism. Separate TX bandwidth is not a free reuse of the image port.
- **RX:** one16-byte array. A/C snapshot8+pending-valid1+pending-address4 then commit; B atomically writes old Shift/count on DATA. Each has a guarded off-RUN read mux. Do not insert A/C nbit/collect/pending-write storage into B, or delete A/C storage to normalize totals.
- **Diagnostics:** stored read address, assembly lane and event/error reports cost Q. Debug wire aliases/read-only hierarchy probes cost no extra Q, but real output mux/fanout/buffering/observability hardware is not physically priced. The broad public loader/debug interface is a fixture boundary, not a demonstrated platform pad allocation or framed host.
- **Memory maturity:** these source read/write paths are logical occupancy/access assumptions. There is no qualified CMOS5L SRAM port/latency/collision/macro-view/placement result. Raw bits and a generic memory cell count are not macro area or technology qualification.

## 4. Actual fixture costs stay separate

A and C TBs register the resolved observation into8bits each clock. Both also have peer value8+OE8 fixture registers. Those24bits are **outside the DUT358/515**. Their bench image/TX/stimulus arrays, loader orchestration, strings, trace counters and event scheduling are simulation support, not an uncharged second DUT image/controller. The A focused/independent and C expanded benches make these arrays explicit.

The current B class supplement uses a **direct resolved observation wire**, not an8-bit registered front end. Its peer value/OE16 are also fixture-only. Earlier B fixtures retain their own observation conventions; no extra registered latency/cost is retroactively attributed. Pullups/resolution model the ideal fixture, not free pad/board/CDC/filter hardware. No hardware-equivalent framed adapter, peer, synchronizer or physical-support cost can be inferred from excluding the TB.

## 5. Actual assembled bytes, not full baseline mappings

Actual stored witness artifacts make image-size observation possible:

| Witness | Actual body bytes / rows | Capacity and revision limit |
|---|---:|---|
| A initial scalar smoke |24 /6 |128B; historical A`8cd22775…` only |
| C initial scalar smoke |96 /6 |128B; historical C`a7ddf3e3…` only |
| B current status supplement |240 /30 |256B, unchanged current`fc9e90…` |
| B current time-origin image |72 /9 |same image used by success/expiry/STOP cases |
| B current representative raw images |24 /3; rawTERM16 /2 |patched offline from official assembly; current256B hardware |

Small image bodies do not resize implemented arrays. C96B is not96bits or a96B hardware capacity; its held descriptor128bits also remains separate. All13 B loaded image hashes/sizes and the cited A/C bin/metadata/manifests are in the JSON. These examples are actual semantic-witness costs, **not** complete UART/SPI/I2C mapping sizes or post-repair A/C native results. Current A/C cost declarations bind the newer source hashes below; no historical native result is promoted to that new revision by this cost review.

## 6. Present combinational support and missing metrics

Reading the current source establishes real logic that a bit total alone misses:

- A: operation/source/condition/next-row decode; target/length and legality checks; widened E+ARG/due/expiry/watchdog arithmetic; minimum-reason/global-veto and cancellation; byte-lane assembly/address/counters; TX/RX staging/bounds/muxes; GPIO/route composer and allow/OD policy.
- C: all corresponding scalar/memory/pin/safety support plus128-bit kind/field decode, selected48-bit phase mux, duration/offset/gate/end compares, B/O origin/repeat/transition logic, old-condition selection and BYTE substep/intents.
- B: row/successor/prediction/branch/loop/return selectors, target/field/policy legality, byte response/assembly, due/WAIT/stability arithmetic, memory/source/prefix bounds, route/serial selection and global priority/veto.

**Unknown/not established for all three:** numeric gate/cell/combinational area; fanout/buffer/mux critical path; whole-system mapped non-filler area; physical RAM/port/macro footprint/halo and integration; routed all-corner delay, power, clock/reset distribution, pad/electrical qualification; complete framed host/parser/CRC/atomic COMMIT/staging/coherent snapshot/recovery/service-bound state; input synchronization/filter/CDC; asynchronous reset/reselection/clock-loss isolation and physically qualified independent watchdog. Complete protocol mapping sizes and worst-case physical path budgets remain later work.

Host request24B+reply24B could add384raw bits **if separately implemented**. That is a requirement-derived storage bound, not an implemented384-bit allocation or permission to assume sharing. run_ticks21 is charged once when shared with model execution timing; that sharing is not a qualification of program-independent physical watchdog hardware. No generic bit count is converted to area; no unrelated optimized blocks are summed into a whole-chip physical result.

These known missing metrics are exactly why the conclusion is **cost observable with explicit unknowns**, not “total cost measured” or physical pass. M10 permits such missing-item/unknown maturity for the .01 evidence boundary. Later measured implementation/selection obligations remain open.

## 7. Exact current identities and preservation

| Input | SHA256 |
|---|---|
| Current A runtime |`0e5a654427dc82fc7390c7a04f6fcd5dcf4f6cdc52e99a3184eff9fc870dea35`|
| Current C runtime |`1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253`|
| Current B runtime |`fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`|
| Shared fetch |`197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150`|
| A/C serial payload |`647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84`|
| A/C pins |`00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4`|
| A/C scalar decode |`a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4`|
| B serial slice |`1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4`|
| A current cost.json |`e892a66958c0674f94b6b48f4793611d4bf98042345c5cddfffee8fc8cad67fb`|
| C current cost.json |`b23f5c5d8d9be3d343e1c5a94fd8db8de6a0b719c1df2dc9c458ebf3efb9cb75`|
| B current cost.json |`32538614fc471bac4cb6713cb523ecbb5648017d7508c8a4e25b83d9139bf0ac`|

A/C source review is at this read cutoff while their separate guards/repair qualification proceed. This cost report does not execute or certify those semantics. Their initial frozen source/cost artifacts remain untouched. The corrected current A358 and C515 arithmetic is source-backed; no historical repair is fabricated. B's369 is retained historical generic readback at exact current RTL/serial hashes, not a new synthesis result.

JSON readback: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/whole-system-cost-observability-review.json`; SHA256 `183d482e22d9a916ef887a1ea6c538f06dc1d4becf24449d826525446b03a735`. It records all40 input identities, exact component/category arithmetic, variants, actual image artifacts, fixtures, ports, classifications and unknowns. No assumptions or G1 constants were changed. Parent/owner acceptance and winner decisions remain separate.
