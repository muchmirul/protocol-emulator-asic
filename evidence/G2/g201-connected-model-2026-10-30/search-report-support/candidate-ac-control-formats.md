# Experimental A/C finite control formats — implementation handoff v0

2026-10-30. **Proposals for the next connected-model experiment; not approved architecture/ISA, runnable baseline images, or timing/resource passes.** This file defines an encoding without widening A32 or C128. It deliberately records failures rather than adding a free scheduler, protocol ROM, lookahead, or hidden table.

Basis read: active `AGENTS.md`, `docs/{g1-approval,workflow-separation,workloads,interfaces,reset-recovery,resource-budgets}.md`; supplied `notion-start.json` (owner theses and G2/G2.01); `candidate-network-proposals.md`, `control-delivery-next-review.md`, `record-fetch-contract-review.md`, and `shared-serial-path-review.md`. No archive, RTL/reset implementation, Notion edit, or G1 numerical change. The next implementation remains SystemVerilog, after review of these semantics.

## 1. Fixed external boundary and common wires

- Hardware variants have **128 or 256 image bytes**, not a runtime-resizable store. A entries are aligned 4-byte records; C entries are aligned 16-byte records. Image length must be a nonzero multiple of the record width. All image bytes are executable record storage, including zeros/padding/literals. There is no separate operation table.
- Record bit `8*j +: 8` is image byte `entry_byte_offset+j`: little-endian packing. Host transports each byte low nibble first per G1. A targets are 6-bit record indices (0..63), C targets 4-bit indices (0..15). At 128 bytes the upper half is out of range. Entry and every taken successor require the entire record inside committed length; additions use at least 9 bits. Zero is a legal record address, not a sentinel. No implicit PC wrap/fall-through.
- One byte-wide image read port and one held record; no separate assembler copy or lookahead. Use the reviewed fetch primitive: request accepted at `k`; first byte read to response register `k+1`; lane 0 assembly `k+2`; final assembly and held-valid `k+R+1`; earliest consuming action `k+R+2`. No same-edge consume/replacement. Retire at `p` stores next PC; request at `p+1`; next first action at **`p+R+3`**, hence **7 ticks A / 19 ticks C**. C retains held-valid throughout autonomous execution and consumes only on descriptor retirement. Returning data never acts through a response bypass.
- Loaded image is immutable in RUN; host writes and control initialization are off RUN. Decoder is combinational from the old held record, not another uncharged configuration RAM. Illegal encoding/target/source, fetch rejection, pin policy, STOP and watchdog feed the **pre-edge global veto** of all same-edge writes, including RX commit. Registered error reports are not that veto. Cancellation kills pending valid bits. Exact G1 priority/reason ordering remains mandatory.
- `Now[20:0]` is a read-only decision-time wire from the independent RUN elapsed count: RUN entry is 0, the first subsequent edge is 1 (`old_elapsed+1`), and so on. All comparisons and timestamps use that same wire; it is not a future input observation. It never wraps during a legal RUN; expiry at 2,000,000 wins over completion. No second free timebase or asynchronous reset mechanism is specified here.
- At RUN entry all proposed private control/data/valid/counter state is deterministically zero, PC is the checked entry, and GPIO takes the committed initial values/OEs. RouteActive=0 initially; prior execution supplies no hidden operand. Image/TX bytes remain untouched; consumed/RX counts start at zero under G1. This is required run-start semantics, not a reset-release circuit proposal.
- `Observed[7:0]` comes from the eventual separately costed conditioning network. Every test/capture reads the **old registered observation**, never a peer testbench value or own release intent. A timestamp below dates the consuming observation edge, **not the unknown physical threshold crossing**. No maximum-delay subtraction is licensed by it.

### Persistent pin source, explicitly not another GPIO sampling latch

Use proposed state `GValue[7:0], GOE[7:0], RoutePin[2:0], RouteMode[1:0], RouteActive`. RouteMode: 0 disabled profile, 1 push-pull `Driven`, 2 open-drain bit representation, 3 reserved. Off-route pin `i`: requested value=`GValue[i]`, OE=`GOE[i]`. On active routed pin:

- mode 1: value=`Driven`, OE=`GOE[RoutePin]`;
- mode 2: value=0, OE=`GOE[RoutePin] && !Driven` (Driven=1 means release).

The mux is continuously connected to stored **Driven**, not to Shift and not to a new-Shift endpoint. It holds during fetch. A DRIVE updates Driven, so the selected output changes after that edge without a separate GPIO sampling action. This is an explicit **network alternative** to the earlier extra GPIO-latch path, not an assumed optimization of it. Count its selection/state and propagation. Mode 1 requires a non-OD pin; mode 2 requires an OD pin. An active route with mode 0/3, illegal GOE, or forbidden resulting effective output traps before update. The policy gate does not silently clamp a bad request.

A GPIO action updates one selected pin's value and OE atomically. If it addresses the active RoutePin it also detaches RouteActive, retaining the profile. Thus an explicit stop/start constant can take over the same pin. This is one pin-source-control action, not a serial shift. ROUTE can later reattach the saved profile. Pins other than the selected routed lane cannot receive Driven. Effective requested outputs, including the proposed next Driven on a DRIVE edge, are checked before enabling them; this is a legality wire, not a data bypass.

### Shared data/condition state and exact handoff

`Shift[7:0], Driven, ShiftValid, nbit[3:0] (0..8), collect`:

- LOAD sets Shift to a literal or an old valid TX response; ShiftValid=1, nbit=0, collect=loaded bit. Loading is illegal while an earlier `collect=1` byte/partial byte has not been published or explicitly dropped, or while an RX write is pending.
- DRIVE needs ShiftValid and writes the old selected endpoint (`dir=0`: bit7, `dir=1`: bit0).
- SHIFT needs ShiftValid and nbit<8; `dir=0`: `{old Shift[6:0], b}`; `dir=1`: `{b, old Shift[7:1]}`; increments nbit. A ninth shift traps. Direction and b selection come from the held control, not a host input.
- RX_PUSH requires collect=1, nbit=8, no pending write and free armed RX extent. It snapshots **old Shift** and the current RX index into one write slot. The next edge commits that old slot into RX16 and increments RX count, provided global veto is clear. Only that commit clears collect. Shift is not read again by the pending write. An abort on the commit edge does not publish the byte.
- TX_REQ checks `consumed < initialized_TX_count <=16`, captures the index and makes a one-cycle TX16 read. Response becomes valid at request+1; TX_LOAD can consume it at request+2 or later. A second request with pending/valid response traps. The consumed count increments only on TX_LOAD; cancellation discards the response without consumption. No TX read overwrites Shift.
- DROP discards partial/unpublished serial state (`ShiftValid=0,nbit=0,collect=0`), but is illegal with a pending RX write. It never deletes already committed RX bytes.
- `F` is one non-destructive condition latch. `CMask[7:0], CValue[7:0]` supply a mask comparison. Conditions `cond[4:0]`: 0=false; 1=true; 2..9=`Observed[cond-2]`; 10=F; 11=(L0==0); 12=(L1==0); 13=(TX consumed < initialized); 14=(RX count < capacity); 15=mask match; 16=(L0==1); 17=(L1==1); 18=(nbit==8 && collect); 19..31 reserved. Apply encoded inversion after selection. Mask comparison requires `CValue & ~CMask ==0`; an empty mask is legally true. Edge acquisition uses explicit level/continuous-match waits; there is no unmentioned edge-history register.
- Shift-source codes `src[3:0]`: 0=0, 1=1, 2..9=Observed[0..7], 10=F, 11..15 reserved. ACK and UART stop use condition/F, not a ninth data shift.

## 2. A32: exactly one primary action per accepted record

### Word layout

| Bits | Field |
|---|---|
|31:27|OP (5)|
|26:21|NEXT (6): explicit successor record index|
|20|STAMP: accepted action writes E=Now, except WAIT's first-match rule below|
|19:0|ARG (20), opcode-specific|

Unused ARG bits must be zero. NEXT must be in committed range even for END/FAULT (use the current entry); all branch operands are checked before an action. STAMP is zero for timer/WCFG operations. STAMP may accompany an action as timing bookkeeping; it cannot write Shift, Driven, another pin, or memory. No two primary action enables are encoded. Attempted multi-action controls at a later model interface must reject, not split.

|OP hex|ARG exact fields (low bit first unless ranges given)|Accepted primary effect / successor|
|---|---|---|
|00 NOP|all zero|No datapath write; NEXT. STAMP=1 gives explicit mark.|
|01 GPIO|pin[2:0], value[3], oe[4]; [19:5]=0|One pin-source update as §1; NEXT.|
|02 ROUTE|pin[2:0], mode[4:3], active[5]; [19:6]=0|Write route profile/active; mode3 invalid, active with mode0 invalid; NEXT.|
|03 LIT_LOAD|literal[7:0], collect[8]; [19:9]=0|Load Shift; NEXT.|
|04 TX_REQ|all zero|Issue bounded read only; NEXT.|
|05 TX_LOAD|collect[0]; [19:1]=0|Old response -> Shift, consume response/count; NEXT. Missing response is illegal, not an implicit wait.|
|06 DRIVE|dir[0]; [19:1]=0|Old endpoint -> Driven; NEXT.|
|07 SHIFT|src[3:0], dir[4]; [19:5]=0|One shift/capture; NEXT.|
|08 RX_PUSH|all zero|Snapshot complete byte into RX write slot; NEXT.|
|09 DROP|all zero|Discard unpublished serial state; NEXT.|
|0A CMP|cond[4:0], invert[5]; [19:6]=0|F=selected old condition XOR invert; NEXT.|
|0B CMASK|mask[7:0], value[15:8]; [19:16]=0|Set mask/value; NEXT.|
|0C LSET|which[0], value[5:1]; [19:6]=0|Load L0/L1 (5 bits); value1..16 legal, others reserved.|
|0D LOOP|which[0], target[6:1]; [19:7]=0|old L>1: decrement and target; old L==1: clear and NEXT; old L==0: illegal. No stack/call/return.|
|0E BRANCH|cond[4:0], invert[5], target[11:6]; [19:12]=0|True -> target, false -> NEXT; no serial write.|
|0F TABS|unsigned tick[19:0]|Set exact due D=tick, due_valid=1; NEXT.|
|10 TEVT|offset[19:0]|Set exact due D=old E+offset; NEXT.|
|11 LIMITABS|unsigned tick[19:0]|Set persistent expiry L=tick, limit_valid=1; NEXT.|
|12 LIMITEVT|offset[19:0]|Set expiry L=old E+offset; NEXT.|
|13 TCLEAR|clear_due[0], clear_limit[1]; [19:2]=0; nonzero|Explicitly disarm selected comparison(s); NEXT.|
|14 WAIT|cond[4:0], invert[5], stable_ticks[19:6] (14)|Hold record until continuous match; NEXT only on success.|
|15 END|reason[7:0]; [19:8]=0|Only 01 COMPLETE or 02 PEER_NACK; retire to DONE after image's terminal waveform.|
|16 FAULT|reason[7:0]; [19:8]=0|Only 11 WAIT_TIMEOUT,12 BUS_BUSY,13 ILLEGAL_EXECUTION,18 UART_FRAMING; global fault, no ordinary effects.|
|17 WCFG|busy_reason[0], gate_wait_limit[19:1] (19)|Set wait reason (0->11,1->12) and C phase wait limit; limit1..524287; NEXT.|
|18..1F|—|Reserved, illegal execution.|

**Finite loops:** L0/L1 are independent 5-bit countdowns. Neither automatically aliases TX/RX indices. Suggested mapping: L0=data-bit loop (8), L1=payload-byte count (1..16); lengths are image literals and runtime buffer bounds still guard accesses. Combined I2C explicitly loads each nonzero phase length; assembler checks sum<=16. A count exhausted does not mean a payload was consumed or published.

**Timing:** E,D,L are 21-bit registers, not 16-bit wrapping timers. Zero extension and E+ARG use 22-bit arithmetic; result must be <2,000,000 and strictly >Now when arming. A literal absolute field reaches 1,048,575; event-relative forms cover the remaining pre-watchdog range. Timer/WCFG operations require STAMP=0. Timing operations cannot overwrite an armed exact due, except explicit TCLEAR. With due_valid, the next non-timer action holds while Now<D, fires only at Now==D, then clears due_valid; if source/encoding is illegal at that edge it faults, and if delivery is late (Now>D) it faults rather than retimes. The Now>D check runs even during fetch; a missing action at D causes no effect and faults at D+1. Missed exact targets, illegal phase scheduling and unavailable sources use ILLEGAL_EXECUTION (13), not a new host reason. WAIT with due_valid is illegal. The persistent expiry runs even during fetch or exact waits; Now>=L faults (selected wait reason) before action. Reprogramming/disarming L is explicit, not an implicit new epoch.

**WAIT:** requires limit_valid; WCFG cannot change an already armed limit reason (TCLEAR first). It evaluates every old-observation edge while resident. False clears a 14-bit continuous-match count and match_seen; true on first edge starts count=0. `stable_ticks=0` completes there; otherwise completion is exactly N subsequent consecutive true edges later. False restarts only the stable interval, **not L**. If STAMP=1, first match writes E=Now, including a later retry after false; successful completion does not replace that first-match E. ACK tests are CMP/BRANCH with no waiting. Bus acquisition uses mask of both lines, LIMITABS=22000 from RUN and a continuous free interval; a high pulse cannot renew its acquisition deadline. SCL release uses GPIO STAMP, LIMITEVT=22000, then WAIT actual SCL high. The fetch latency is included in that release-based bound.

There is no edge-triggered capture while another A record is active. The compiler must place the WAIT/CMP/SHIFT before its input window or reject. UART first-start LIMITABS=202000 is representable. For the independent **12ms physical completion** requirement, a 240000-tick limit is too late at fmin=19,998,000Hz. The derived strict digital budget is **at most floor(0.012*fmin)=239976 ticks from RUN, less any required completion/output margin**, with completion before an armed expiry edge. This arithmetic is not a new approved G1 constant or a qualified margin. After first start, the image changes the limit explicitly without moving the RUN epoch. Generic wait reason is distinct from physical STOP and RUN_TIMEOUT.

## 3. C128: one typed descriptor, two resident phases

All C records remain **exactly 128 bits**. Header `[127:124] KIND`, `[123:120] NEXT`, `[119:116] ALT`; both target indices range-checked even when unused. KIND 0=SCALAR, 1=PHASE, 2=BYTE; 3..15 reserved. No protocol ID, implicit address-byte table, call stack or descriptor lookahead. Active bytes are never overwritten until retired.

### KIND 0 — SCALAR

`[115:111] OP`, `[110] STAMP`, `[109:90] ARG20`, `[89:0]=0`.

Execute the A operation above, with NEXT from the C header. For LOOP/BRANCH the A ARG target bits **must be zero**; ALT supplies the taken target. All other semantics/unused bits remain identical. This intentionally wastes descriptor payload rather than hiding a narrow second instruction store. It provides arbitrary setup, branching, timestamp/deadline, GPIO, STOP/NACK and UART framing paths. A single scalar effect retires at its accepted edge; the next descriptor is at least19 ticks away.

### KIND 1 — PHASE, exact packing

| Bits | Meaning |
|---|---|
|115:112|REPEAT_MINUS_ONE (0..15 => 1..16 complete phase pairs)|
|111|DIR for both serial shifts/drives|
|110:107|INPUT_SRC (same 4-bit source codes)|
|106:102|TAIL_COND (same 5-bit condition codes)|
|101|TAIL_INVERT|
|100:98|EXIT_PIN|
|97:96|EXIT_CMD (same pin command codes below)|
|95:48|phase 0 (48 bits)|
|47:0|phase 1 (48 bits)|

Each 48-bit phase has:

| Local bits | Field / legal values |
|---|---|
|47:32|DURATION,1..65535 ticks; zero reserved|
|31:24|DRIVE_AT,0..254;255 disables|
|23:16|SAMPLE_AT,0..254;255 disables|
|15:13|PIN (any P0..P7)|
|12:11|PIN_CMD:0 hold,1 value0/OE1,2 value1/OE1,3 value0/OE0; a non-hold command detaches a route to this pin|
|10:8|GATE:0 none,1 Observed[PIN]==0,2 Observed[PIN]==1,3 TAIL_COND XOR TAIL_INVERT,4 its inverse;5..7 reserved|
|7|ORIGIN:0 phase entry,1 recognized gate; GATE0 requires ORIGIN0|
|6:5|SAMPLE_MODE:0 shift INPUT_SRC,1 shift0,2 shift1,3 capture INPUT_SRC to F only|
|4|STAMP_GATE: write E at entry if GATE0, else at successful gate observation|
|3:2|ROUTE_CMD:0 hold,1 attach existing nonzero route profile,2 detach,3 reserved; occurs at phase entry|
|1:0|reserved zero|

All enabled event offsets must be <DURATION. SAMPLE_MODE must be zero when SAMPLE_AT=255. DRIVE uses old Shift endpoint; same-edge DRIVE+SHIFT is allowed in C and both read old Shift. It is **not** a next-endpoint bypass. Phase entry may commit its one PIN_CMD, route command, drive and sample together only if they do not conflict. A non-hold command to RoutePin plus route attach is an explicit conflict. Otherwise GPIO-to-RoutePin detaches; duplicate detach is harmless. Every source, counter and policy guard contributes to one global pre-edge acceptance predicate.

**Phase machine:** initialize pair countdown to REPEAT_MINUS_ONE+1 at the descriptor's first legal activation. Enter phase0 at B. For GATE0 set origin O=B and accept offset-0 events at B. A gated phase performs its PIN/ROUTE command at B, then tests the old observation beginning B+1. The first true test at G records gate_seen and, for ORIGIN1, O=G. Offset-0 actions may fire **on G** via the explicitly implemented old-condition-to-enable wire; this does not read newly stored gate_seen. With ORIGIN0, O remains B; if gate arrives after an enabled event's deadline or phase end, fault instead of catch-up. With ORIGIN1 no timed data event occurs before G.

Gated phase expiry is `Now >= B + gate_wait_limit` with a widened sum; zero/overflow configuration is illegal. Expiry wins simultaneous high. It runs during the gate wait regardless of the image port and uses the configured generic WCFG reason; baseline loads22000, not a protocol dispatch constant. The independent global L limit and RUN watchdog also continue. If the phase itself releases SCL at B, this is the release epoch. Gated phases entered while the pin was already released do not retroactively cover an earlier release; mappings must account for that interval separately.

At O+DRIVE_AT / O+SAMPLE_AT fire the named event exactly once. At O+DURATION (all own events strictly earlier), enter the other phase immediately using its resident settings. Phase1 completion decrements pair count; old count>1 re-enters phase0 on that edge. Old count=1 performs EXIT_CMD, evaluates old TAIL_COND XOR TAIL_INVERT and retires to ALT if true, NEXT if false. EXIT_CMD uses the same pin/route-detach semantics. It can therefore raise UART stop at the last-data boundary without fetching the stop command first. No extra exit literal table exists. Exit testing cannot consume a flag/sample created on that same edge; samples are required earlier than phase end.

The exact-due controller, if armed, gates **initial** PHASE activation only and is consumed there. Resident phases use O thereafter. No scalar actions execute in parallel with the resident pair. A phase can't change count to unbounded, load a byte, publish RX, or silently branch to phase-specific ROM. Byte boundaries that need such work incur real descriptor transitions.

### KIND 2 — BYTE, finite handoff sequence

`[115] PUSH_RX`, `[114:113] LOAD_KIND` (0 none,1 TX,2 literal,3 reserved), `[112] COLLECT`, `[111] DRIVE_AFTER`, `[110] DIR`, `[109:102] LITERAL8`, `[101:0]=0`. ALT must equal NEXT. Unused literal/collect/dir fields are zero; DRIVE_AFTER requires a load. PUSH_RX=0 with LOAD_KIND=0 is reserved.

This kind is a bounded generic data-lifetime operation, not a protocol subroutine. It invokes the same checked ports and old-state serial slice:

1. If PUSH_RX, snapshot old complete Shift at S; old pending slot commits at S+1. Continue at S+2 only after successful commit. The byte is now safe to overwrite.
2. If loading TX, issue read at that continuation edge (or S if no push); response appears one tick later; consume response into Shift two ticks after request. If loading literal, load at the continuation edge. COLLECT applies to that new byte.
3. If DRIVE_AFTER, drive the old loaded endpoint one further edge later. Never load and drive a new endpoint in the same edge.
4. Retire one edge after the final load/drive/commit. No-source guard becomes a fault, not an open-ended stall; declared read/commit latency is fixed here.

Examples: TX-only request S, response S+1, load S+2, drive S+3, retire S+4. PUSH+TX: snapshot S, commit S+1, request S+2, response S+3, load S+4, drive S+5, retire S+6. PUSH-only retires S+2. This uses a finite 3-bit substate, no microcode. BYTE does not automatically attach the pin source; a frame's constant stop can remain on the pin while the next payload is prepared. An armed exact due gates S, not subsequent fixed substeps; the independent limits remain active throughout.

## 4. Encoding paths for the required workloads (not assembled schedules)

These sketches specify which **loaded controls** cause behavior. Delays/conditions are not fixture calls. The image must also explicitly set pin policy through G1 metadata, WCFG/limits, counts, source profile, and terminal intervals. Literal address bytes live in LOAD fields; buffer counts do not supply free protocol parameters.

| Workload | A operation path | C descriptor path |
|---|---|---|
|UART TX|Load TX; GPIO start low with STAMP; TEVT to first data; DRIVE/ROUTE; 8 SHIFT/DRIVE steps with bit counter and explicit due increments/marks; GPIO stop high; wait full stop; byte LOOP; END.|BYTE prepares TX while source detached; SCALAR timed start low; PHASE repeat8, 2 phases summing an explicitly chosen bit period, DRIVE+shift0 at resident offset0 using old endpoint, route attach at entry; EXIT GPIO high/detach gives stop. BYTE prepares next data during held stop; SCALAR countdown/start due; final full stop before END.|
|UART RX|LIMITABS202000; WAIT low STAMP; TEVT half-bit; CMP low, false-start branch back without extending first-start bound; load0/collect; eight timed SHIFT from RX; timed CMP stop high; branch low->FAULT18; RX_PUSH only on good stop; next start wait; final END.|SCALAR WAIT/CMP/due setup and false-start branch; BYTE literal0/collect; PHASE repeat8 with sample events at explicit centers and no destructive stop capture; SCALAR timed CMP stop then branch FAULT18 or BYTE PUSH. Publish/fetch before adjacent start. Completion limit uses the derived <=239976-tick RUN-relative budget minus the required completion margin (not240000); never a renewed per-byte12ms.|
|SPI modes0..3|TX read/load collect1; drive initial endpoint and route; pin actions produce leading/trailing clocks; separately timed capture/shift and next drive; RX_PUSH before next load; explicit CS/gaps/count.|BYTE TX collect1 and initial DRIVE; PHASE repeat8 with opposite clock levels per mode. CPHA0 drive first bit before first leading edge, capture in valid window, next drive after shift. CPHA1 drive at leading phase, capture in trailing phase. Place last capture before final phase exit. BYTE PUSH+TX between bytes; explicit 10..11us gap, CS lead/lag/end. Four images change loaded levels/offsets, not silicon.|
|I2C W|Bus-free mask WAIT; START; literal address+W; 8 shifts with low/high actual-line waits; ninth phase releases SDA and CMP ACK non-destructively; conditional branch NACK->STOP; data loop; STOP/END.|Loaded scalar bus-free/START/address setup; PHASE repeat8 data bits: low phase drives old endpoint only after observed SCL-low, high phase releases SCL and waits actual high then shifts0. EXIT low. Separate ninth-bit PHASE repeat1 releases SDA, observes clock high, SAMPLE_MODE3 captures ACK into F, tail branches to NACK STOP or byte loop.|
|I2C R|Address+R and target ACK as above; load0/collect; 8 input shifts; controller low ACK except last-byte high/release NACK; RX_PUSH before load; STOP.|BYTE literal0/collect, data PHASE leaves SDA released and captures8 bits; separate ninth-bit descriptor/scalars choose ACK/NACK using L1==1 before decrement, not overwritten Shift. BYTE PUSH; loop or STOP.|
|I2C combined|W phase then repeated START, address+R, R phase; never early STOP. Each length literal1..15 and total<=16; any address/data NACK branches to bounded legal STOP.|Same loaded W/R blocks and explicit repeated-START scalar/phase sequence. No protocol dispatch. Shared STOP code can set normal/NACK result using F/branch only if its condition lifetime is preserved; otherwise duplicate terminal records and count them.|

**ACK/STOP details:** For target ACK, SAMPLE_MODE3 or CMP records SDA while SCL is observed high; high= NACK. Branches select a loaded STOP path, not emergency release. That path asserts/holds SDA low only after confirmed SCL-low, releases SCL with a release-based22000 bound, waits actual high, waits the required setup interval, releases SDA, checks/holds bus-free, then END reason02. Failure to raise SCL faults. Normal completion uses reason01. Repeated START instead releases SDA during confirmed low, raises/observes SCL, observes SDA high, meets setup, then pulls SDA low and meets hold before clock-low. Read final NACK deliberately releases SDA on the ninth clock. All time requirements remain independent wire constraints.

**No rate claim from these paths.** An integer174-tick UART hypothesis has nominal114942.53 baud (about-0.224%), but frame placement, adjacent-frame boundaries and fetch remain to prove; no fractional divider is presumed. SPI phase lengths near10 ticks and I2C fields can be represented; representability is not validity of the complete wire schedule or observation compensation.

## 5. Worked finite traces and concrete conflicts

### A eighth capture -> byte publication -> next payload

Request SHIFT record at k=0: byte reads1..4, assemblies2..5, valid after5. At6 SHIFT accepts old nbit7/collect1, writes eighth received bit, nbit8 and consumes record. At7 request RX_PUSH. Its valid appears12; at13 RX_PUSH snapshots **complete old Shift** and current RX index. At14 RX commit increments count, clears collect, while next image request may start independently. TX_REQ can act no earlier20; TX response21; a separately fetched TX_LOAD acts no earlier27. No same-edge post-shift snapshot or unpublished-byte overwrite is assumed. A fault at13 suppresses the snapshot; a fault at14 suppresses commit and count. This is an edge derivation to implement/check, **not a simulated or independently reviewed pass**.

### C gated phase and descriptor branch

Descriptor request0 -> reads1..16 -> assemblies2..17 -> first activation18. Low phase commands clock-low at18; old Observed low first accepted21 gives O=21. DRIVE_AT=1 acts22 from old Shift. On phase transition H, the high phase releases clock. If actual high becomes an old observable input at H+5, gate accepts at H+5, records O/E, and a SAMPLE_AT=1 acts H+6. At a ninth-bit sample SAMPLE_MODE3 writes F without changing nbit8/Shift. Tail test at later phase end sees that F; NACK takes ALT. Retirement p -> request p+1 -> STOP descriptor earliest action **p+19**. This gap must be inside the explicit low/special-phase budget; it is not removed by the causal branch. Expiry on the high-arrival edge wins.

### Retained failures / limits, not width rescue

1. **A SPI is a timing conflict for this delivery/serialization rule.** A sustained bit needs two separate clock actions, one capture/shift and one next-endpoint DRIVE. At >=7 ticks per new action that is >=28 ticks/bit before LOOP/timer work, versus nominal20; moving the first preload outside the byte cannot repair the seven internal bit transitions. Persistent routing already avoids charging a fifth GPIO sample. Do not claim compliant SPI by driving clock from a free timer outside this format. A new route/autonomous effect would be a reviewed architecture revision.
2. **C descriptor boundaries are a serious Fast-I2C conflict.** This v0 intentionally uses separate data and ninth-bit descriptors. The final data high ends with clock-low; next ownership/ACK setup cannot act until at least19 ticks later (950ns nominal), already longer than the four-compute-cycle fast data/ACK response allocation, before conditioning/output/transition. A preloaded within-descriptor last-iteration override is **not** present. Retaining a baseline functional path is not a 400kHz pass. A complete mapping may reject this v0; do not add a ninth destructive shift or uncharged lookahead.
3. Gated high timing uses the observed epoch, not a qualified physical timestamp. With only a maximum observation bound, satisfying both Fast-I2C minimum high and380..400kHz remains unestablished. A late gate never authorizes shifting an absolute action deadline.
4. UART adjacent-frame and SPI final-edge/first-bit schedules still require assembly and independent edge checks. A control record arriving after its intended due edge faults; fetching “during a wait” is not permitted because the single held slot is occupied.

### Tentative image planning counts — **not assembled sizes or lower bounds**

Counts include initialization, loop/branch/time controls, address literals and terminal/fault paths; no side tables. These are conservative block-partition estimates for the sketches above. Sharing, timing expansion, and duplicated normal/NACK STOP may move them. They must not be cited as measured fit.

| Image | A tentative records / bytes | C tentative descriptors / bytes |
|---|---:|---:|
|UART TX|18..26 /72..104|10..15 /160..240|
|UART RX|26..38 /104..152|15..23 /240..368|
|SPI each mode0/1/2/3|24..36 /96..144|12..18 /192..288|
|I2C W each speed|44..64 /176..256|24..36 /384..576|
|I2C R each speed|48..70 /192..280|27..40 /432..640|
|I2C combined each speed|64..92 /256..368|36..54 /576..864|

A128 has32 slots; A25664. C128 has8; C25616. Therefore the planning partition flags likely capacity conflicts, especially C I2C and A combined. **It is not proof no more compact encoding graph exists**, and no overflowing image is runnable on these variants. The formats themselves have no bit-packing overflow; baseline full-image fit and timing have not been established. Do not enlarge targets/width or change G1 to make these estimates fit.

## 6. Explicit finite state/cost and next review

The following is a deliberately unoptimized register allocation for implementing this v0. A synthesis-driven sharing proposal requires a lifetime proof and revised table, not silent omission.

| Private execution/fetch state | A bits | C bits |
|---|---:|---:|
|held record|32|128|
|next byte PC8 + fetch base8|16|16|
|issued/assembled counts (0..R), each|6|10|
|response byte8 + lane + valid|11|13|
|fetch busy + held valid|2|2|
|Shift8+Driven+ShiftValid+nbit4+collect|15|15|
|TX response8+valid+pending+address4|14|14|
|RX write byte8+valid+address4|13|13|
|E21 + D21/valid + L21/valid|65|65|
|F + CMask8+CValue8|17|17|
|L0/L1 five bits each|10|10|
|gate_wait_limit19 + wait_reason1|20|20|
|WAIT stable count14 + match_seen|15|15|
|C phase entry21+origin21+remaining5+phase1+gate_seen1+started1; BYTE substate3|0|53|
|**Total proposed private execution/fetch**|**236**|**391**|

C exceeds the provisional256-bit execution allowance by135 bits **before** any further added execution registers. A leaves20 bits under that accounting, not a total-system area pass. The C count is not “just128 descriptor bits.” Both also pay for GPIO16+route6, Observed/CDC/filter state, TX/RX initialized/consumed/capacity counts, image/load length9 and lifecycle metadata, host staging/parser/CRC/snapshot, policy masks, independent RUN count/watchdog21, host timeout, global veto/reason logic and reset/selection isolation. Those categories are separately allowed/excluded by the provisional execution allowance, **not excluded from total cost**. Image+TX+RX raw stores remain1280/2304 bits, before staging/support. Current fetch implementation's actual stored diagnostics/control must be reconciled with this proposed minimal tally before a measured resource claim.

**Research/report handoff; no A/C implementation authorized by this artifact:** first review the new persistent pin route and its detach/old-Driven semantics. A future separately authorized model experiment could implement one A timed GPIO/WAIT/SHIFT/RX_PUSH path and one C resident gated phase + BYTE path using only loaded image bytes and public causal I/O. Trace request/response/lane/valid, opcode/phase, Now/E/D/L, condition, due/miss, action acceptance, old/source byte, serial writes, pin source/value/OE, byte-write request/commit and fault reason. Independent checks should reproduce both traces above, reject reserved encodings, test late exact targets, timeout/high coincidence, false bus-free pulses, eighth-byte protection, NACK branch fetch and STOP dominance. Keep the demonstrated A SPI / C Fast-I2C conflicts visible. Full assembly, timing sweeps, physical qualification and architectural review follow; this file authorizes no result or resource expansion.
