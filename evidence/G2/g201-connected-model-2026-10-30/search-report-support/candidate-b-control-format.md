# Candidate B: exact 64-bit control-format experiment

Date: 2026-10-30. **Proposed executable semantics for review, not a selected ISA, approved allocation or implemented model.** No requirement, RTL, reset-release implementation or Notion change. G1 host/reset contracts were reread. This proposal derives from the connection study and `control-delivery-next-review.md`; it does not import the CPU archive. All image-size estimates below are unassembled sketches, not fits or passes.

## 1. Fixed boundary and storage

- Two hardware variants: 128 or 256 image bytes, hence **16 or 32 eight-byte rows**. Bits7:0 of a word are its lowest-address byte. Row address is a 5-bit index; physical byte address is `row<<3`. Image length must be a nonzero multiple of8. Entry byte offset must be row-aligned and below length. The 128-byte variant rejects row≥16. Every field/literal/padding byte below occupies image storage; no protocol/configuration ROM.
- One 8-bit image-read port: request at edge k, registered byte response at k+1, record consumer no earlier than k+2. At most one request/tick; contiguous byte requests pipeline. One **active 64-bit row** and one **64-bit lookahead row**; validity/address/byte-fill metadata are additional state. No third row, loop cache, dual-target fetch or combinational whole-row read. Lookahead storage is itself the fill buffer. Image load/CRC/commit happens off RUN through the G1 host path; the host cannot write these slots during RUN.
- Separate TX16 read port and RX16 write port are proposed; this is a **costed port choice**, not a free property of combined RAM. TX request at k returns data+valid at k+1; a DATA action can load it at k+2. RX commits the old-Shift byte to its array at the accepted write edge; data and initialized count commit together. No delayed consumer reads Shift afterward. A physical option with later write completion needs an explicit pending-data/validity revision and rechecked timing, not an assumed free latch. No host payload access during RUN; STATUS reads independent snapshot state.
- Data state: `Shift[7:0]`, `Driven`, literal GPIO `V[7:0]`, `E[7:0]`; route `{enable,pin[2:0],open_drain}`; `L0,L1` each5 bits (0..16); one return row[4:0]+valid; active/lookahead and fetch state; condition/wait state; 21-bit phase origin and wait origin; 16-bit saturating stable-span count plus a condition-run-valid bit (first true sample has span0). RUN time/watchdog remains independent. Some clock/time comparisons below are extra combinational logic, not free ALU instructions.
- Deterministic RUN initialization: private state/flags/counters/route/slots cleared; V/E take committed initial masks; phase and wait origins set to RUN entry; return invalid. A validated first row can be prefetched during READY/START_PENDING with OEs disabled, but **only** final START-OK nibble acceptance starts execution. Initial GPIO values/OEs take effect atomically at that edge; the first record acts no earlier than the following edge. Cancellation invalidates all prefetched state. This explicitly costs off-RUN prefetch/control; it is not host-driven real-time scheduling.

The two row slots alone cost128 bits. Adding serial/GPIO/route/loop/return/phase/wait/fill state is likely to exceed the provisional ≤256-bit execution allowance; itemize the actual implementation and request review rather than hiding this mismatch. Loader, masks, CDC and watchdog remain separately costed per G1.

## 2. Declared serial-pin route, without new-state bypass

For unselected pins, raw output is `V` and raw OE is `E`. With route enabled for pin p:

- Push-pull route: raw value[p]=`Driven`, raw OE[p]=E[p].
- Open-drain route: raw value[p]=0, raw OE[p]=E[p] AND NOT `Driven`.

Thus Driven=1 releases a selected OD pin; E[p]=0 also unconditionally releases it. Policy checks act on the resulting raw outputs before pads; enabling an OD route on a pin not in committed open-drain mask is illegal in this experiment. All other G1 allow/OD rules still apply. Selecting/removing/changing the route can change a physical output and is a checked pin action, not invisible configuration. A newly produced Driven Q propagates through this *fixed composer* with the separately budgeted output delay. There is no copy into a redundant GPIO latch and **no new-Shift endpoint bypass**.

Example: sample row shifts input into Shift while Driven holds; later change row uses old Shift endpoint to update Driven and updates SCLK V together. Eight prior consumed TX positions can hold RX information. UART stop and I2C ACK test observations without shifting. Complete Shift must be stored before replacement.

## 3. Exact bit layouts

Every row has `kind[63:61]`. Reserved fields must be zero. Unsupported kinds/field values, bad targets, overflows, conflicting resources or policy violations fault **before every same-edge side effect**. Checks below are an experimental encoding definition, not a static proof of complete protocols.

### Common timing and flow

ACT/DATA carry `due[15:0]` and `phase_reset`:

- `due=0`: explicitly untimed/immediate record, eligible at its earliest legal active edge; inherent declared memory waits remain visible.
- `due>0`: exact issue edge `old(RUN_time)-old(phase_origin)==due`. Early holds; late faults with ILLEGAL_EXECUTION, cancels effects; unavailable required source at the due edge faults, not slips. No modular arithmetic: phase age is a widened subtraction, valid only while RUN time≥origin and before watchdog. `phase_reset=1` writes phase_origin to this accepted issue edge. Otherwise hold. Minimum-vs-maximum pin timing is independently checked; a loaded due cannot weaken those limits.

Use edge labels t=0 at RUN entry, t=1 at the first subsequent edge. The independent counter represents completed ticks; the combinational edge-time used for equality/expiry is its old value+1 at subsequent RUN edges. Store exactly that edge-time on accepted events. At t=2,000,000 timeout wins. Trace both counter Q and edge-time to avoid an off-by-one convention.

`flow[2:0]`, `target[4:0]` used by ACT/DATA:

| flow | Exact accepted-edge successor/loop update |
|---:|---|
|0 NEXT|row+1; target must0; falling off initialized image is ADDRESS_BOUNDS|
|1 JUMP|target|
|2 LOOP0|Require old L0>0; L0←L0−1; next=target if old L0>1 else row+1|
|3 LOOP1|Same for L1|
|4 CALL|Require return invalid; return←row+1, valid←1; next=target|
|5 RETURN|Require return valid and target=0; next=old return; valid←0|
|6–7|Illegal|

One return slot is explicit finite storage; nested CALL is illegal, not a hidden stack. Loop decision uses old loop state, not a same-edge loop load.

### `000 ACT` — compound serial and GPIO action

| Bits | Field |
|---|---|
|63:61|kind=000|
|60:45|due16|
|44|phase_reset|
|43:41|flow3|
|40:36|target5|
|35:28|GPIO write mask W8|
|27:20|GPIO literal value D8|
|19:12|GPIO literal enable O8|
|11:9|input_pin3|
|8|lsb_first|
|7:6|serial mode:0 hold,1 shift selected old Observed bit,2 shift constant0,3 shift constant1|
|5|drive old Shift endpoint into Driven|
|4:0|reserved0|

Accepted updates: `V'=(V&~W)|(D&W)`, `E'=(E&~W)|(O&W)` plus optional shift and endpoint drive. Require D/O outside W to be0. Shift+drive is legal, both read old Shift. No byte load in this format, hence no hidden load+shift. GPIO and serial updates may coincide only after checking composed new raw output policy. Immediate ACT with no actions is a NOP/flow row, not a protocol opcode.

### `001 DATA` — finite byte movement/loop setup

| Bits | Field |
|---|---|
|63:61|kind=001|
|60:45|due16|
|44|phase_reset|
|43:41|flow3|
|40:36|target5|
|35:33|operation3:0 load immediate,1 TX read→Shift,2 Shift→RX,3 load L0 immediate,4 load L1 immediate,5 load L0 from TX-remaining,6 load L1 from RX-remaining;7 illegal|
|32:25|immediate8|
|24:0|reserved0|

Immediate is0 unless operation0/3/4. Loop immediates≤16; operation3 with LOOP0 and operation4 with LOOP1 conflict; likewise operation5+LOOP0 or operation6+LOOP1. Remaining counts are checked 0..16 values from initialized TX minus consumed, or armed RX capacity minus initialized RX; the meaning is not protocol-byte-location status. No immediate consumed count changes.

TX request is issued as soon as the validated DATA row is active and no old pending request exists; it captures checked index and eventually fills one response latch. Shift and consumed count update **only at accepted DATA issue**, using old valid response; consumed increments once. `due=0` explicitly waits for that response; a timed DATA must have it by due or fault. No direct response/new-byte-to-Driven path. Bounds failure at request blocks all mutation. Stop/fault discards pending response. The RX operation writes old complete Shift and increments initialized RX on the same accepted write edge; for timed DATA this atomic memory/count event is the due event. This proposed RX port has no separate completion stall. An RX overflow suppresses all effects. Publication is a program action; UART stop validation must precede it. No ACT effects occur during memory stalls.

### `010 WAIT` — observed condition, duration and bounded termination

| Bits | Field |
|---|---|
|63:61|kind=010|
|60:59|reference:0 WAIT-entry,1 current wait-origin,2 RUN-entry;3 illegal|
|58:38|timeout21 (nonzero, <2,000,000)|
|37:22|stable_ticks16|
|21:14|observed mask M8 (nonzero)|
|13:6|required value X8 (X outside M must0)|
|5:1|success target5|
|0|expiry reason:0 WAIT_TIMEOUT,1 BUS_BUSY|

Predicate is `(old Observed & M)==X`. WAIT has no pin/shift/store effects. On first active edge, reference0 latches that edge into wait-origin; stable count starts0. At the first true active edge, condition-run-valid becomes1 and stable span becomes0; subsequent consecutive true edges saturating-increment span. Mismatch clears both. Success compares the proposed new span for this edge, expressed combinationally from old span/run-valid and old observation; this explicit increment/compare path is not a new-state register read. Success requires a continuous sequence whose first true observation precedes the success edge by `stable_ticks`; for stable_ticks=0 the first true edge can succeed. Implement counter with this precise elapsed-edge convention (N+1 true observations span N ticks), not N samples mislabeled N ticks. On success set phase_origin to the success edge and jump to success target. At or after origin+timeout, expiry wins even if predicate qualifies. First active edge itself is checked against expiry for reference1/2.

SET below can arm wait-origin **at the same edge as a pin-release/drive action**, so a 22,000-tick wait deadline includes later fetch latency. Loaded WAIT uses22000 for G1 bus-acquisition/release waits, rather than starting a fresh timeout after control fetch. RUN-origin WAIT can represent the G1 UART202000-tick first-start timeout and a separately derived total-completion deadline. Do not use240000 ticks as an unconditional12ms bound: clock tolerance makes that longer than12ms at fmin. Derive the successful-completion budget from12ms and fmin, including remaining terminal/control latency, and encode/check it explicitly. Stable qualification is based on observed levels, not proof of physical bus-high duration; conditioning min/max still applies.

### `011 BRANCH` — input/status decision without destructive shift

| Bits | Field |
|---|---|
|63:61|kind=011|
|60:57|condition4|
|56:54|input_pin3|
|53|invert|
|52:48|true target5|
|47:43|false target5|
|42:22|immediate21|
|21:0|reserved0|

Conditions:0 true;1 old Observed[selected];2 L0==0;3 L1==0;4 TX remaining>0;5 RX remaining>0;6 RUN edge-time≥immediate;7 phase age≥immediate;8 wait age≥immediate;9..15 illegal. Pin field=0 except condition1; immediate=0 except6..8. `invert` complements the Boolean. BRANCH decides at its earliest active edge, with no waits, timer changes, GPIO or serial mutation. It always retires to one named target. ACK/NACK and UART valid stop use condition1; wrong-stop target is a TERM fault, not an automatic protocol engine.

### `100 SET` — finite setup, including exact wait-origin event

| Bits | Field |
|---|---|
|63:61|kind=100|
|60:56|target5 (unconditional successor)|
|55:48|GPIO W8|
|47:40|GPIO D8|
|39:32|GPIO O8|
|31|route_write|
|30|route_enable|
|29:27|route_pin3|
|26|route_open_drain|
|25|L0_write|
|24:20|L0_value5≤16|
|19|L1_write|
|18:14|L1_value5≤16|
|13|phase_reset|
|12|wait_origin_reset|
|11:0|reserved0|

Immediate at earliest active edge. All enabled writes commit together after policy checks. Unwritten-value fields must0; route fields zero when route_write=0, and pin/OD zero when writing route disabled. GPIO semantics match ACT. SET can reset both origins, alter direction route, and initialize loop count without acting as a protocol dispatch. It does not load Shift or drive Driven. Route changes see held old Driven; do not assume reset/setup removes that lifetime.

### `101 TERM` — explicit normal result or requested fault

| Bits | Field |
|---|---|
|63:61|kind=101|
|60|fault (0 DONE,1 FAULT)|
|59:52|execution reason8|
|51:0|reserved0|

DONE permits COMPLETE(01) or PEER_NACK(02). FAULT permits existing execution codes10..1A except LOAD_INVALID(19), which belongs to COMMIT; do not invent codes. This is a programmable request, not proof that the named protocol event occurred. New hardware faults and G1 priorities dominate it. DONE must follow final RX publication and complete terminal waveform; it clears OEs and output value with no extra byte operation. A false DONE in a wrong program is a protocol-check failure, not a compiler pass.

Kinds110/111 illegal. All branches/flow targets and fallthrough/return addresses checked against initialized row extent before actions. Fixed-width alignment makes entry validation simple, not full control-flow/program correctness proof.

## 4. Fetch, replacement, branches and deadlines

On installation of an active row, a single finite prefetch selector names its predicted successor:

- ACT/DATA NEXT/JUMP/CALL/RETURN: use their defined old-state successor. LOOP uses current old loop count (it cannot change while that row waits except by its own retirement). Invalid state traps; it does not speculate a valid return.
- SET/WAIT: use encoded target.
- BRANCH: prefetch false target only. This is prediction, not knowledge of future input. If true and false match, it is naturally a hit.
- TERM: no successor.

This permits known backward loop targets; it does **not** add a third cached row. At accepted retirement, if lookahead is complete with matching row address, promote it atomically and invalidate lookahead. Promoted controls are usable at the following edge, never on the retirement edge. If row-in-flight matches, finish it. Otherwise cancel/ignore old outstanding response using address/tag metadata, fetch the actual successor, and leave active invalid until complete. An obsolete byte can never become part of the new row.

If successor address is established at k with empty lookahead, requests occur k+1..k+8, bytes arrive k+2..k+9, earliest successor action k+10. That **10-edge cold path** includes no extra decode pipeline; if synthesis requires one, the model/encoding experiment must be revised and rechecked. The final fill edge can install a new active row only into a vacant slot; an ordinary active→lookahead handoff requires old lookahead-valid, not a same-edge last-byte bypass. Strict due misses reject; untimed rows expose these waits in traces.

For SPI alternating capture/change rows at10-tick spacing, one active row may prefetch its known successor while waiting. A loop-back can be known from L0 and fit the same single lookahead rule. This is a hypothesis to trace at first byte, last iteration, branch and final edge—not a guaranteed throughput result. Two actions10ticks apart are not automatically ten **physical** pin cycles apart; output path and clock bounds remain separate.

WAIT success can promote its already fetched target. If this target is an ACT with `due=1` and phase-reset origin set by WAIT, it may act at the very next edge using the **old sampled observation at that next edge**. It does not capture the observation that caused WAIT success unless a real sampled-bit latch is added. There is no assumed future data or retained condition. A target that first branches introduces another edge and possible cold fetch; timing analysis must include it.

I2C critical concern: after observing low, a cold SET/SDA-update path of10ticks exceeds the illustrative ≤4 compute-cycle response allocation. Preload that update while waiting for low, or declare the mapping failure. Likewise WAIT-high→timed high-completion plus fetch must meet both high minimum and period ceiling; merely waiting a full high duration after observation is not a solution. Exact common delays/profile qualification remain open.

## 5. Baseline mapping sketches and image accounting

Each row below is8 bytes; constants are fields in those rows, not ROM. The estimates count plausible distinct rows, not dynamic iterations. These are **planning ranges**, not assembled images, upper bounds or evidence of successful timing. Many reused routines require the one-level CALL slot; nested calls must be inlined/restructured and counted. 128/256 B gives only16/32 rows. Separate images may be loaded off RUN for different protocol/mode/length cases; no hardware mode dispatcher exists.

| Mapping | Proposed structure | Sketch rows / bytes; status |
|---|---|---|
|UART TX|Route/byte-count setup; TX read; start level; bit-count setup; alternating timed drive/shift rows; stop-level/time; byte-loop; terminal|11–16 /88–128; counts fit only as a sketch. Initial-bit load→drive and stop→next-start timing still needs trace.|
|UART RX|RUN-relative first-start wait; falling/low qualification; half-bit validation branch; timed8-bit capture loop; non-destructive stop branch; RX store; next-frame/count flow; framing/timeout terminals|15–22 /120–176. False-start return and adjacent-frame fetch timing unassembled;12ms total deadline requires explicit checks, not reset-on-frame WAIT.|
|SPI mode0|SET route/CS/CPOL + lead; TX load+first-bit drive; alternating timed capture/change rows; eighth capture/store; final return-edge/lag; inter-byte reload/gap; final CS/end|18–24 /144–192; CPHA0 preload path and full duplex source lifetime explicit.|
|SPI mode1|Same generic actions, first change then trailing capture; final trailing capture and store before end|18–24 /144–192; no assumed mode0 reuse unless byte counts show it.|
|SPI mode2|Mode0 structure with opposite SCLK literals/initial CPOL|18–24 /144–192.|
|SPI mode3|Mode1 structure with opposite SCLK literals/initial CPOL|18–24 /144–192.|
|I2C Standard W|Bus-free WAIT; START; address literal; bit loop with actual-low/data/update and release/actual-high/high-time; ninth ACK branch; payload loop; STOP/bus-free; NACK STOP route|30–42 /240–336; likely256B pressure; legal NACK/STOP and byte-loop CALL pressure must be assembled.|
|I2C Fast W|Same rows with faster due constants; must meet observed-low→SDA and high/period bounds|30–42 /240–336; capacity **and** critical timing unresolved.|
|I2C Standard R|Address/ACK transmit; SDA ownership switch; receive-bit loop; intermediate ACK/final NACK from remaining count; RX publication; STOP|34–48 /272–384; sketch exceeds256B, not a claim of impossibility.|
|I2C Fast R|Same semantic structure; tighter feedback and data-response paths|34–48 /272–384; sketch exceeds envelope and timing unproved.|
|I2C Standard combined|Write/address/ACK and read structures plus repeated START, second address and no intervening STOP; total data≤16|46–64 /368–512; clear candidate-format pressure to resolve, not authorize larger image.|
|I2C Fast combined|Same generic control; all actual-line waits, repeated START, ACK/final NACK and special phases remain|46–64 /368–512; capacity/timing not established.|

Mode rate constants remain existing G1 targets; illustrative interval choices are **not** selected here. For UART a fixed174-tick bit is an available experiment, not proof of full baud/start-phase envelope. I2C100/400kHz are ceiling/rate-band requirements, not row constants picked without min/max input/output evidence.

These sketches intentionally do not promise that this format supports every baseline within256B. Exact semantics allow a useful rejection: assemble first, count bytes and causal paths. If baseline images cannot fit, test a specifically reviewed denser format/control reuse option or take a budget mismatch to the owner; no uncounted macro instruction may execute a protocol algorithm from hidden ROM.

## 6. Experiments and G1 safeguards

First bounded loaded-image trace: SET route/time/count → DATA TX with real registered response → ACT first drive → WAIT selected observed pin → prefetched timed ACT capture/shift → DATA RX publication. Trace byte requests/responses, slot validity, predictor addresses, all old-state data, accepted effects and pins. Then exercise an input-dependent misprediction causing a10-tick miss and a missed exact due fault; retain it. Include source-invalid-at-due, last-byte publication before overwrite, old endpoint on drive+shift, return overflow, bounds, policy and STOP during pending fetch/data.

A second trace should implement two-row SPI-like capture/change repetition with one lookahead, not testbench-supplied action wires. Third: I2C-like release→actual-low/high WAIT→prefetched input-dependent action with exact22,000 origin/expiry and timeout-wins. Independent checks use physical event endpoints and G1 inequalities, not program due values as requirements.

All formats are subordinate to exact G1 priority: async reset/selection masking; sampled physical STOP; new fault/watchdog; framed STOP; completion; host bookkeeping; ordinary execution. All OEs zero outside RUN, pending actions canceled on terminal safety transitions, no RAM reset requirement, only complete RX prefix retained after interruption. Host65,536 no-progress and16/256/512 service bounds, image CRC/commit, one-shot arm and final START response epoch remain unchanged. A model of these control rows alone does **not** implement/qualify the full host/reset/filter/safety system.

**Experimental implementation boundary:** current user goal authorizes bounded model/assembler experiments; these do not wait for architecture adoption. Resource selection, hardware/interface freeze and the reset-release proposal retain their separate owner approval gates. Synthesis-realizable memory timing, exact state-bit count, concrete independently checked baseline sizes, all pin path min/max timing, input filtering and physical qualification remain unresolved. No pass or architecture selection follows from defining or executing these bits.
