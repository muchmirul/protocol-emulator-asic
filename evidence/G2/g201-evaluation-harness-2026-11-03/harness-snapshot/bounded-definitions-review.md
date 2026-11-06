# G2.01 bounded definitions — review synthesis, not adoption

Date: 2026-11-03. **Definition preparation only. G2.01 remains In progress.**
A32, B64 and C128 below are existing experimental members/hypotheses, not approved
candidate identities, selected architectures, new candidate proposals or hardware
capability claims. In particular, C128 is one narrow interpretation of the original
configurable timer/shifter-sequencer family, not its definition by fiat. The owner
has not resolved family/count/member or the narrow G2.01 completion boundary.
No A/C executable model or reset implementation is supplied or authorized here.
Full baseline mappings belong to G2.02–.04; physical experiments, comparison and
architecture review remain G2.05–.07.

This file synthesizes existing authoritative definitions instead of copying their
encoding tables. References `[AC]`, `[B]`, etc. resolve to exact paths and SHA-256
identities in §8. Read the referenced operation/field tables with this state review;
this file does not create an alternative decoder specification. If a source changes,
review the new identity before applying these conclusions.

## 1. Authority, precedence and scope

Read `AGENTS.md`, G1 approval and workflow separation, the five current G1
contracts, current G2 evaluation plan/reset-bit proposal, the supplied fresh
`notion-{theses,task}-harness-start.json` snapshots, and both supplied gap audits.
These are parent-fetched authority snapshots, not a child live Notion fetch. The
G2.01 Output still says **three bounded candidates**, and Acceptance still requires
shared approved assumptions and observable **pin events, stalls, memory latency
and total-cost metrics**. No status/scope change is inferred from this work.
Notion remains the decision source; this review is not a competing rule list.

Precedence is explicit and limited to these existing experimental revisions:

1. **Requirements:** G1 approval supersedes historical pending-approval wording in
   the retained G1 contracts; it makes resource numbers provisional exploration
   targets, not measured capabilities or automatic rejection rules. Current G1
   workload/interface/safety requirements still bind all comparisons. Notion
   current decisions govern workflow/scope; no local proposal waives G1.
2. **A/C definition:** `[AC]` §§1–3,5–6 is the later exact packing, persistent-route,
   timer and finite-state hypothesis. It refines `[NET]`, not the reverse. `[FETCH]`
   and current `[FETCH-SV]` supply the one-held-record pipeline. For request `k`,
   first read is `k+1`, first assembly `k+2`, final assembly/valid `k+R+1`, earliest
   consumer `k+R+2`. Retirement `p` permits request `p+1`, hence next action
   **`p+R+3`: A 7 ticks, C 19 ticks**. The older `[NET]` §4 **6/18** action-gap
   estimates omit the revised request/retirement boundary and are not the current
   A/C contract. They remain unedited history. Request-to-consume 6/18 is still
   correct for R=4/16; it is not action-to-next-action latency.
3. **Fetch rejection:** `[FETCH-REVIEW]` contains superseded early recommendations
   to let old progress continue after a rejected request. Its final revised-contract
   review, `[FETCH]`, and `[FETCH-SV]` instead specify whole-transaction rejection
   plus runtime cancellation. A repeated busy request is not a retry/stall. A
   consume on final assembly is early and cancels that assembly.
4. **B composition:** `[BFMT]` supplies exact 64-bit layouts. Current `[B-README]`
   and `[B]` supersede its optional READY prefetch and any ambiguous final-fill,
   fixture-loader or RX-port behavior. RUN starts cold; first action is **tick10**.
   A cold successor selected at `p` first acts at `p+10`. B is a separately coded
   two-slot pipeline, **not** the R=8 one-held `[FETCH-SV]` variant (whose serial
   request spacing is 11). Promotion on retirement needs **old** matching
   `look_valid`; final-fill-on-retirement cannot bypass it. Current `[B]:318–323`
   retains that distinction. Old defective sources/results remain separate.
5. **Evidence:** `[BCOST]` is an existing generic stored-state measurement for its
   frozen B/serial identities, not mapped area or physical timing. A/C tallies and
   conflict traces in `[AC]` remain analytical, not native execution results.

Only read-only file inspection, hashing and this new document write were performed
for this review. **No shell/project commands, imports of project code, design runs,
Notion changes, dependency installation, physical runs or archive reuse.** Sources,
active ASIC/config, G1, evidence and histories were not edited. No constants changed.
SystemVerilog remains the behavior authority; Python here only reads/hashes text.
This is AI-assisted review, not owner adoption or independent human certification.

## 2. Shared required boundary and deliberately different members

All references are relative to `/home/dev/protocol-emulator-asic` unless absolute.
The common assumptions are requirements by reference, not assertions that these
three members already implement them:

- UART115200 separate TX/RX, SPI modes0–3 full duplex at1MHz within bytes with
  specified gaps, I2C7-bit Standard/Fast W/R/combined with actual-line feedback.
  Finite1–16 data bytes; combined I2C total≤16; one active protocol; no streaming.
- Preload/commit/arm/run/drain through dedicated host pins; all eight uio available
  to programs; no host payload service or runtime image rewrite. Valid initialized
  extents guard every access; stale array contents never grant permission.
- Provisional20MHz±100ppm, image128/256B, TX16/RX16, execution≤256bits and40%
  whole-system stdcell objective are unchanged. For physical paths retain
  `Lin,max + Cpath,max/fmin + Lout,max <= Dmin`, pulse-specific min/max endpoints,
  clock/path correlations and the separate rate bands. An ideal fixture is not
  the approved pad/conditioning envelope.
- Required priority: asynchronous reset/selection masking; sampled physical STOP;
  new execution fault/watchdog; framed STOP; completion; host bookkeeping;
  ordinary execution. Lowest numeric simultaneous new execution reason wins.
  Timeout wins success on its expiry edge. Ordinary pin/data/RX/count effects
  must be vetoed before that edge commits; a registered error is too late.
- Independent RUN expiry is2,000,000ticks and continues through every fetch/wait;
  relevant I2C acquisition/release bound is22,000ticks. Host no-progress65,536 and
  service16/256/512 remain requirements, not fixture capabilities. Clock loss
  needs the required asynchronous reset/selection path, not a synchronous timer.

| Parameter / structure | A32 experimental member | B64 experimental member | C128 experimental member |
|---|---|---|---|
| Control organization | One primary action per accepted record | ACT compound GPIO/shift/drive; DATA one selected data operation; finite flow | Typed scalar/phase/byte sequencer; two resident generic phases |
| Image / packing |128 or256B;4B aligned; little-endian lanes |128 or256B;8B aligned; little-endian lanes |128 or256B;16B aligned; little-endian lanes |
| Row target / slots |6bit index;32/64 rows |5bit index;16/32 rows |4bit index;8/16 descriptors |
| Active control storage |32bits, one held-valid slot |64bit active +64bit lookahead, each tagged/valid |128bits, held throughout phase/byte residency |
| Runtime memory |One image byte port; separately declared TX response and RX pending-write slots |One image byte port; separate TX byte response port and atomic RX write/count port |A's memory boundary; descriptor remains held during autonomous substeps |
| First consumption / transitions |Accepted request→action≥6ticks; retire→next≥7 |RUN/cold select→action10; old-valid hit→next edge |Accepted request→activation≥18; retire→next≥19; no per-bit fetch inside resident phase |
| Conditions |Old Observed/F/loops/counts/mask; condition latch F |Old public `observed_pins`, loops/counts/time; no F latch |A conditions plus phase gate/tail selects |
| Executable status |Paper exact-format/state hypothesis; no A consumer/assembler |Existing loaded SV/assembler; limited mappings and checks only |Paper exact-format/state hypothesis; no C sequencer/assembler |

No same-edge new-Shift/payload endpoint bypass is present in any member.
The fixed serial slice `[SERIAL]` itself permits load+drive and shift+drive from
old Shift, rejects load+shift by holding **both** local registers, and clears them
synchronously. A disallows two primary actions; C phase explicitly permits
shift+drive; B ACT permits shift+drive but not load. These are not interchangeable
control interfaces. The slice alone has no byte-valid/count, policy, host or
asynchronous safety machinery.

### Pin-route differences must not disappear in a “common” adapter

For either persistent composer, unselected pins use stored literal value/OE;
selected push-pull uses `Driven` with literal OE, and selected OD requests value0
and OE=`literal_OE && !Driven`. Driven1 means **release**, not actual wire-high.
The route continuously sees held Driven Q; Shift never directly feeds the pin.
This later composer refines `[NET]`'s older extra GPIO-sampling-latch path.

**A/C:** `GValue8+GOE8+RoutePin3+RouteMode2+RouteActive1` =22 separately costed
bits. GPIO changes exactly one pin and **detaches RouteActive when that pin is
RoutePin**, retaining its saved profile. ROUTE can reattach it. Mode0 disabled,
1 PP,2 OD,3 reserved; active0/3 is illegal. PP profile requires non-OD pin; OD
requires OD pin. C non-hold phase/exit PIN_CMD similarly detaches; same-pin
non-hold command plus route attach conflicts. Resulting next effective pin intent
is checked before committing, including next Driven on a drive edge.

**B:** `v_q8/e_q8`, route enable/OD/pin (5bits), policy masks and Driven are actual
source state. ACT/SET use masked **multi-pin** literal updates. ACT GPIO **does not
automatically detach** a route, even on its selected pin; only SET route_write
changes it. A literal value can therefore be hidden by the still-attached composer
while a literal OE write affects it. SET route change sees old held Driven. B
checks effective enabled OD drive-high and OD-route-on-non-OD at `[B]:179–197`;
it does not impose A/C's unconditional PP-profile/non-OD restriction. Do not add
A/C route-detach, profile checks or a GPIO copy latch in observation/analysis.
These differences are existing hypotheses, not an endorsement of either network.

## 3. A32/C128 connected state review

The allocation is `[AC]` §6's deliberately unoptimized **proposed** state, not an
implemented register inventory. RUN-start semantics zero private state/valids,
set checked entry PC and committed initial GPIO; image/TX arrays retain contents.
This is an abstract lifecycle requirement, not a silicon reset circuit. In the
following table “accept” means resident old valid control, legal sources/encoding/
policy/target, timing eligibility, and no higher safety veto. All guards/RHS read
old state; accepted writes commit atomically; unselected state holds. Cancel kills
pending validity, not already published bytes. Detailed physical safety/lifecycle
implementation is absent.

| Stored group / width / validity | Real sources → destinations; old guard and next rule | Hold / conflict / safety boundary |
|---|---|---|
| Held record32(A)/128(C), valid1; next byte PC8, fetch base8; busy1 |Checked entry/successor→PC; accepted request captures base; immutable image bytes→held lanes through response below. Only old valid record decodes. C keeps held-valid through resident phase/BYTE and consumes only on retirement. |No lookahead or same-edge consume/refill. Data bits are opaque while invalid. `[FETCH-SV]` does not reset record/response data; start-zero paper semantics cannot be used to read those bits before valid. Global reject/cancel must veto external consumers too. |
| Issued/assembled counts each3(A)/5(C); response byte8+lane2(A)/4(C)+valid1 |Old base+issued→single read address; request `k`, reads `k+1..k+R`; old response→lane at `k+2..k+R+1`; final assembly raises held-valid; consume earliest `k+R+2`. Count ranges0..R, widened address extent≥9bits. |Only off-RUN ordered byte writes, fresh begin then separate aligned nonzero seal; reads immutable in RUN. Request needs idle/no response/no held record; consume needs old valid. Five-command mutual exclusion; illegal control cancels runtime counts/validity with no read/assembly/write/consume. Synchronous clear dominates cancel, then rejection; cancel retains image permission/loading/count. Actual debug/event state in fetch is extra to this proposed minimal allocation (§6). |
| Shift8+Driven1+ShiftValid1+nbit4+collect1 =15 |Literal or old valid TX response→LOAD: Shift=data, valid=1,nbit=0,collect=control. DRIVE: old bit7(dir0)/bit0(dir1)→Driven if valid. SHIFT: old Shift and selected0/1/Observed/F→new Shift if valid and nbit<8; nbit++. |No ninth data shift. LOAD illegal with unpublished collect or pending RX write. A only one primary effect; C phase may DRIVE+SHIFT from old Shift. DROP clears valid/nbit/collect, never committed RX; illegal pending RX. Global veto cancels ordinary serial writes. ACK/stop use condition/F, not a ninth destructive capture. |
| TX response8+valid1+pending1+address4 =14 |TX_REQ requires consumed<initialized≤16 and no pending/valid response; checked index→read; response request+1; TX_LOAD uses old valid at request+2 or later, loads serial state and increments consumed once. |Response holds until explicit consume; second request traps. Missing response on TX_LOAD faults, not implicit indefinite wait. Cancellation discards pending/valid without consumption. TX read itself never overwrites Shift. |
| RX write byte8+valid1+address4 =13 |RX_PUSH requires collect,nbit8,no pending write, free armed RX extent; snapshot **old Shift/index** into slot. Next edge commits old slot to RX16/count; only successful commit clears collect. |Shift cannot be overwritten while pending/unpublished. STOP/fault on commit edge cancels byte and count; previous complete prefix survives. Delayed write never rereads Shift. No physical SRAM write-latency qualification follows. |
| E21 + D21/valid1 + L21/valid1 =65 |Read-only external Now=`old elapsed+1` after RUN-entry0. STAMP accepted event→E, except WAIT first-match rule. TABS/TEVT arm exact D from literal/old E+offset; LIMITABS/LIMITEVT similarly L; zero-extend/add22bits and require result<2,000,000 and >Now. TCLEAR explicitly disarms. |Timer/WCFG STAMP=0; cannot overwrite armed D without clear. Next non-timer action holds before D, acts only at D and disarms; late faults even during fetch (missing action at D has no effect, faults D+1). WAIT+due illegal. L expiry at Now≥L wins over action and continues through fetch/holds; no implicit deadline renewal. E is observation-consumption time, not a physical threshold timestamp. |
| F1+CMask8+CValue8 =17 |CMP old selected condition XOR invert→F. CMASK literal mask/value→registers; require value outside mask0; empty mask legally true. Condition selector uses Observed[0..7], F, L0/L1 zero/one, finite TX/RX availability, mask match, complete-collected-byte; false/true explicit. |Reserved condition/source codes reject. Tests are non-destructive; no implicit edge-history latch. Later tail/branch sees old F, never a same-edge sample. Neither F nor raw release intent substitutes for actual line observation. |
| L0/L1 each5 =10 |LSET loads1..16; LOOP old>1 decrements/takes target, old1 clears/falls to NEXT; old0 illegal. Both operands/targets checked even when not selected. |No stack/return or alias to buffer indices. Counters hold except named writes. A primary LOOP is not a simultaneous serial action; C pair repetition uses distinct state below. |
| gate_wait_limit19 + wait_reason1 =20 |WCFG loads limit1..524287 and reason WAIT_TIMEOUT/BUS_BUSY. C gate expiry uses widened B+limit; baseline22000 is loaded, not a protocol dispatch constant. |Cannot change reason of already armed L without clearing it. Gate timeout and global limits/watchdog remain active through all phase/input holds. Exact G1 global reason ordering still required in future composition. |
| WAIT stable count14 + match_seen1 =15 |WAIT requires L armed and no due. False old observation clears count/seen; first true sets seen/count0; N subsequent consecutive true edges reach stable_ticks and retire. With STAMP, first true writes E (including retry after false); success does not replace first-match E. |False renews stable interval only, **not expiry L**. Counter state holds outside WAIT except defined init; continuous-level acquisition is not a physical bus-free proof without conditioning bounds. No fixture control may complete the wait. |
| C only phase entry B21+origin O21+remaining5+phase1+gate_seen1+started1 + BYTE substate3 =53 |Resident PHASE initializes1..16 pair countdown and phase0; entry commands then timed drive/sample/phase transition from old control. Gated origin/event rules and finite BYTE transitions below. |No scalar parallel executor, unbounded repeat, hidden microcode or descriptor prefetch. Entry/started/gate validity gates timestamps; no use of zero-init timestamps as a recognized event. Safety cancels all phase/substep effects, including pending byte commit. |
| Separate GPIO/route22; Observed/front-end; image length9, TX/RX counts/capacity; RUN time/watchdog≥21; host/lifecycle/policy |Committed metadata→initial pin state/bounds; actual pads→separately conditioned Observed; independent elapsed→Now/expiry; host only off RUN, safety→pre-edge veto/output release. |Not part of the236/391 private subtotal. Exact full host/reset/conditioning storage and integration are **not implemented / cost unknown**, not zero or free common wires. |

### A32 operation boundary (exact packing remains `[AC]` §2)

OP5/NEXT6/STAMP1/ARG20 is32bits. Every record has exactly one primary action;
unused ARG bits zero, all explicit NEXT/branch operands range-checked (including
terminal NEXT), no wrap/fallthrough. Operations are GPIO/ROUTE; literal/TX request/
load; DRIVE/SHIFT; RX_PUSH/DROP; CMP/CMASK; LSET/LOOP/BRANCH; exact/event due and
persistent limits/clear; WAIT; END/FAULT; WCFG. Reserved OP18..1F is illegal.
STAMP is only timing bookkeeping, not another serial/pin/memory writer. Exact
reason-code and per-field legality tables are `[AC]` §2, not a new table here.

### C128 operation boundary (exact packing remains `[AC]` §3)

KIND4/NEXT4/ALT4 header; KIND0 SCALAR,1 PHASE,2 BYTE only. Both targets checked
even if unused. SCALAR uses A semantics with zero padding; LOOP/BRANCH ARG target
bits must zero because ALT supplies taken target. Scalar retirement pays19ticks.

PHASE has two resident48bit settings, pair count1..16, direction/input/tail/exit
fields in the same128bits. Each duration1..65535; enabled drive/sample offsets
0..254 must be <duration;255 disables. Phase entry at B performs PIN_CMD and
route command. With no gate, O=B and offset0 events may accept at B. With a gate,
old observation testing starts B+1; first true at G recognizes gate. ORIGIN1 sets
O=G; its offset0 events can accept at G via a declared old-condition-to-enable
wire, **not** new gate_seen. ORIGIN0 retains B and faults rather than catches up
if an event/end deadline has passed before gate arrival. At Now≥B+gate_wait_limit,
timeout wins high; no timed event precedes gate for ORIGIN1. STAMP_GATE writes E
at ungated entry or recognized gate. Selected sample either shifts input/constant
or non-destructively writes F. Entry PIN/route/drive/sample effects may coincide
only when all guards pass and no same-pin attach/non-hold conflict exists.

At O+duration transition immediately to resident other phase; after phase1,
old remaining>1 decrements/re-enters0, old1 commits exit command, tests old tail
condition and retires to ALT/NEXT. All own samples precede phase end, so the tail
cannot consume a flag just produced at that edge. Exact due gates initial
activation only and is consumed there; global limits continue. Neither phase
can load/publish a byte. Byte boundaries cost descriptor fetch; no ninth-bit
special-case ROM/last-iteration override exists.

BYTE uses PUSH_RX, none/TX/literal load, collect and optional drive-after, a
3bit finite substate, zero reserved fields and ALT=NEXT. PUSH-only: snapshot S,
commit S+1, retire S+2. TX+drive: request S,response S+1,load S+2,drive S+3,retire
S+4. PUSH+TX+drive: snapshot S,commit S+1,request S+2,response S+3,load S+4,drive
S+5,retire S+6. Literal load uses the continuation edge. Retirement is one edge
after final substep. No missing-source wait or load→new-endpoint same-edge bypass;
byte setup does not silently attach the route. An armed due gates S only.

## 4. B64 actual stored-state and update review

This table follows `[B]` (line numbers are for the hashed source in §8) and
`[BCOST]`'s exact state classification. Combinational `edge_time`, `phase_age`,
`due`, decode, next-state variables and predicates are **not** extra registers.
All accepted effects use old state. `fire=running && active_valid && action_ready
&& !clear_execution && !stop && !reject_now` (`[B]:203–213`).

| Actual stored group / bits / validity | Real sources → destinations; old guard and next rule | Hold / conflict / safety boundary |
|---|---|---|
| `active_row64,look_row64,active_valid1,look_valid1,active_pc5,look_pc5` =140 |Loaded image response lanes→look_row; final assembly into vacant active slot or lookahead. At fire, old matching look_valid promotes atomically; next edge earliest execution. Old BRANCH chooses target; prediction is false target only. |No third slot/cache. Invalid raw rows may retain X/stale data; clear/start invalidate rather than reset128row bits. Miss leaves active invalid/wanted target; stale response canceled. Final-fill retirement tie creates look-valid, then later promotion, then action. Never identify retirement from post-edge PC/fire alone. |
| `fill_busy1,fill_pc5,fill_issued4,image_response_data8,image_response_pc5,image_response_lane3,image_response_valid1,wanted_pc5` =32 declared |Single image port issues byte when running, not stop/reject, no complete lookahead, and fill has lanes left or vacancy/predictable successor. Request captures array byte/tag/lane at that edge; next edge consumes old response into lane. Issued ranges0..8. `wanted_pc` holds cold target; old known NEXT/JUMP/LOOP/CALL/RETURN/SET/WAIT target predicts one successor. |Busy/valid/issued cancel on relevant lifecycle/miss; matching in-flight successor may finish. Untagged/stale final response may not become actual successor. Arrays/response data not reset.32 declared becomes27 in historical generic optimization by equal `fill_pc/image_response_pc` merge, not removed functionality. This is not the one-slot fetch primitive. |
| `l0,l1,return_pc` each5 +`return_valid1` =16 |SET/DATA load loops0..16 or finite remaining counts. ACT/DATA LOOP old>0 decrements; target if old>1 else fallthrough. CALL requires invalid return and valid pc+1, saves one return; RETURN requires old valid and clears it. |Same-loop DATA load+LOOP conflicts; no nested stack. Both encoded target and selected successor checked even final LOOP fallthrough. Clear/start zero loops/return validity; unselected state holds. Bounds/encoding veto all coincident writes. |
| `phase_origin21,wait_origin21,wait_started1,condition_run1,stable_span16` =60 |`edge_time=old run_ticks+1`; ACT/DATA due0 immediate, due>0 exact `edge_time-phase_origin`; phase_reset→origin. WAIT entry/reference/RUN chooses base; mask predicate from old observed; first true span0, subsequent consecutive true increment/saturate; success when proposed span≥stable_ticks. WAIT success→phase_origin and successor. SET can reset either origin with GPIO. |Early due holds; late active row or TX-unready-at-due faults, never retimes. Unlike A/C independent D, B due exists only in active row: a row missing during fetch is rejected as late when it becomes active, not claimed to fault at D+1. WAIT expiry≥timeout wins success; false clears span/run-valid without renewing an already chosen base. No F/event-history latch. Fetch/input waits do not stop RUN ticks. |
| `tx_requested1,tx_pending1,tx_response_valid1,tx_response_data8` =11 |Active DATA TX row with no request reads checked `tx[consumed_tx]`, stores data/pending. Next edge pending→valid; following edge earliest old-valid DATA fire loads Shift/increments consumed. Untimed DATA waits; timed due without old response rejects. |Only one pending/held response. Request cannot steal image port (separate charged TX port). Fire clears request/pending/valid, cancellation discards without consumption. DATA has no GPIO/drive/shift companion. TX array contents retained. |
| `serial.shift_state8` =8 execution; `serial.driven_state1` separately below |DATA literal/TX fire loads Shift; ACT serial mode shifts old Observed[selected]/0/1, optional drive stores old endpoint; direction from row. Slice clears on fixture clear or successful start. |ACT shift+drive legal; DATA load distinct. Slice load+shift conflicts locally, but B encoding never intentionally enables it. **B has no ShiftValid/nbit/collect/complete-byte guard or pending RX snapshot.** Do not import A/C guards. After STOP/reject serial Q may hold; output release comes from top running/OE, not erasing Shift. |
| `loading1,sealed1,armed1,image_count9,tx_loaded5,tx_limit5,rx_limit5,consumed_tx5,rx_count5,done1,fault1,reason8,running1` =48 support |Off-RUN public begin/load/seal/TX/arm/start commands; one command per edge. Image writes contiguous, bounded; seal nonzero8B aligned; TX indices ordered; arm extents bounded; start checked entry/policy initializes execution and consumes arm. DATA TX increments consumed; DATA RX atomically writes **old Shift** and increments rx_count at fire (no later consumer). TERM sets result/releases pins. |Clear zeroes listed control/counts. STOP/reject cancels runtime, clears sealed/arm, releases; preserves previous RX prefix/counts. Begin/arm/start clear documented counts; no full G1 FAULT/RECOVER/partial flag is implemented. RX off-RUN read valid iff address<rx_count; invalid read returns0. B bounds RX writes, but complete-byte/framing provenance is a program/check obligation, not hardware nbit validation. |
| `allow_q8,od_q8,v_q8,e_q8,route_enable1,route_od1,route_pin3,serial.driven_state1` =38 support |Start masks→policy/initial literal state; ACT/SET mask update `V'=(V&~W)|(D&W)`, `E'=(E&~W)|(O&W)`; SET route fields change composer; ACT drive changes held Driven from old Shift. Continuous raw composer→pin_value/OE only while running. |No GPIO auto-detach. Policy examines proposed effective output before ACT/SET effects; route OD requires committed OD bit; all forbidden enabled drive-high suppressed. Pin outputs0/OE0 off RUN even if internal raw values retained. Clear resets GPIO/route/Driven; stop/reject/TERM release outputs, not G1 asynchronous mask implementation. |
| `run_ticks21` =21 support |Start=0; every running edge stores widened old+1; edge_time≥2,000,000 rejects before ordinary effects. Also feeds phase/wait/branch comparisons. |Ticks continue through image/TX/input/due holds. This shared model counter is not physically qualified watchdog independence; strict timeout wins completion. Clear zeroes; off-RUN holds. |
| `image[IMAGE_BYTES]`, `tx[16]`, `rx[16]`, each byte |Actual public byte writes initialize logical extents; immutable image/TX during RUN; response registers above charge read latency; RX write old Shift/count atomic. |Array contents not reset; initialized metadata gates uses/readout. Source generic read/write ports are not qualified physical SRAM ports, collision behavior or macro integration. No host runtime payload port exists. |

### B operation boundary (exact layouts remain `[BFMT]` §3 and `[B]`)

Kinds ACT000/DATA001/WAIT010/BRANCH011/SET100/TERM101;110/111 illegal. ACT can
commit masked GPIO, shift, old endpoint drive, phase mark and finite flow together.
DATA chooses literal/TX load, atomic RX publish or loop setup; it cannot also act
as ACT. Flow NEXT/JUMP/LOOP0/LOOP1/CALL/RETURN is finite;6/7 illegal. WAIT mask
must be nonzero (unlike A/C empty-mask-true comparison); timeout nonzero<2,000,000,
reference0 entry/1 saved wait-origin/2 RUN. BRANCH tests old observed pin, loops,
TX/RX availability or time and has no data effects. SET can combine pin/route/
loop/origin writes but not Shift load/drive. TERM requests result, not proof of
protocol completion. Reserved bits/targets are checked before side effects.

B's source-level priority is synchronous clear → STOP/reject → legal off-RUN
commands or running progress. Its actual combinational rejection/arbitration is
`[B]:185–203`; it must not be advertised as the entire G1 priority controller.
For example direct illegal loader activity during RUN is an experimental fatal
`host_bad`, not the G1 framed BUSY_RUN/sticky-host-error path. Full asynchronous
reset/ena, framed STOP, complete-prefix/partial lifecycle and coherent host
snapshot are absent. The source's synchronous STOP/fault veto is useful bounded
evidence, not a replacement for those required boundaries.

## 5. Observable delivery, stalls and retained negative conclusions

The common observer must distinguish **pre-edge intent/eligibility/retirement**
from settled post-edge state; B fire/image_request are pre-edge combinational
signals. Requested value/OE, actual resolved wire and old conditioned observation
are separate. OEs released while a peer holds low do not mean wire-high. Preserve
X/Z; do not inject candidate action controls, rewrite arrays, repair missed due,
insert new waits or normalize route/port differences. Read-only probes may explain
state; causal peers see external pins/drivers only. Existing HDL executes behavior;
analysis may categorize observed stalls but cannot create missing behavior.

Expose image request→registered byte→assembly→valid→earliest consumption; TX
request→pending→old-valid load; B RX atomic commit versus A/C snapshot→next-edge
commit; predicted/missing successor and canceled response. Keep stalls as sets:
no active control/image fill, exact-due early hold, input/stability WAIT, TX response,
lookahead promotion/miss and terminal/idle. An illegal or late timed operation is a
fault, not an ordinary stall. A/C raw fetch component traces prove delivery only,
not their unimplemented decoders/timers/global-veto composition.

Retain, without “rescuing” the definitions:

- **A32 SPI analytical conflict:** two clock actions +capture/shift +next-endpoint
  DRIVE at≥7ticks/action imply **≥28ticks/bit** before LOOP/timer work, versus
  nominal20. Persistent routing already removes an extra GPIO sampling action.
  Moving preload outside the byte does not fix seven internal transitions. This
  rejects this serialized no-lookahead member/schedule, **not every A family**.
- **C128 Fast-I2C analytical conflict:** separate data/ninth-bit descriptors and
  no lookahead create **≥19ticks** ownership/ACK action gap (950ns nominal),
  exceeding the four-compute-cycle response allocation before conditioning/output/
  transition. No hidden last-iteration override or ninth destructive shift exists.
  This is not a rejection of all configurable timer/shifter sequencers.
- C gate/WAIT epochs are observation edges, not qualified physical crossing times.
  Maximum delay alone does not prove Fast high-time minimum **and**380..400kHz.
  B ideal already-observed input/zero pad-delay fixtures likewise do not qualify G1.
- UART adjacent-frame, false-start/stop, full image fit and source-dependent timing
  are not proven by field representability. The12ms RX bound is physical: using
  240000ticks is too late at fmin. Existing formats derive≤239976ticks from RUN,
  less required completion margin, and require completion before armed expiry;
  this is analytical budget arithmetic, **not a changed G1 constant**.
- Existing B full-source independent positives are limited one-byte SPI0–3 and
  UART TX evidence. Multibyte assembled images are not multibyte pin passes;
  UART RX/I2C remain absent. Existing late-fill/retirement and unused-loop-target
  counterexamples, wrong expectations and failed attempts remain retained.

No new waveform/data/timing pass or fail was generated in this review. These
negative conclusions cite existing analysis/reports, not new design execution.

## 6. State and total-cost reconciliation

| Item | A32 | B64 | C128 |
|---|---:|---:|---:|
| Private execution/fetch subtotal |236 proposed bits |267 declared execution;262 distinct generic optimized |391 proposed bits |
| Status of tally |Analytical allocation `[AC]` §6, not actual A RTL |Existing frozen-source generic count `[BCOST]`, not physical area |Analytical allocation `[AC]` §6, not actual C RTL |
| Against provisional256 |20 below, not total-system fit |11 over declared /6 over favorable optimized |135 over before more registers |
| Separately itemized actual B support |Not yet complete |107bits (48+38+21) |Not yet complete |
| Total actual B nonarray state |Not established |374declared /369optimized |Not established |
| Raw image+TX+RX at128/256B |1280/2304bits |1280/2304bits |1280/2304bits |

A/C subtotal rows are record/fetch(67/169),serial15,TX14,RX13,timing65,condition17,
loops10,WCFG20,WAIT15,plus C phase/BYTE53 =236/391. These are not a claim that
instantiating the actual fetch primitive yields that exact count: its stored
accepted/error/read/assembly diagnostic events, address/lane reports, lifecycle
metadata and actual implementation allocation must be reconciled. A raw record
or a debug output alias is not automatically another copy; a stored event is real
state even if only diagnostic. No invisible assembler/config copy may be omitted.

Classification differs: A/C include Driven in proposed private state; B's favorable
execution lower bound lists Driven with GPIO and run_ticks with support even though
execution uses them. B's optimized262 already exceeds256 under that favorable
classification; counting shared time as execution gives283, not a smaller design.
Do not silently harmonize counts by deleting bits. A measured apples-to-apples
classification/lifetime review is still needed; no winner follows from these sums.

Raw stores do not include host24B request +24B reply staging (up to384more bits)
or any absent support. Whole-system cost must include image/active/lookahead/
configuration copies; payload/response/pending-write storage and ports/controllers;
loader/CRC/metadata/arm/status snapshot; policy/drive/OE; Observed synchronizers,
filters and CDC; timers/watchdog; reset/selection/isolation/lockout; clock/reset
support; decode/mux/fanout; physical macro footprint/halo/routing. Sharing needs a
lifetime/ownership proof and charging once, not assumed overlap. Present omitted
modules as **not implemented; cost unknown**, not zero. Existing component generic/
physical reports remain scoped to their sources/top/constraints; whole-chip mapped
area, all-corner timing, power, SRAM/clock/pad/reset qualification remain **not
established**. No physical tool run is requested by this definition synthesis.

## 7. Review questions and mandatory unknowns

Owner dispositions still needed, not answered by this document:

1. Retain three comparisons under the original sequential / concurrent-I/O /
   configurable timer-shifter-sequencer families, or explicitly change tracked
   count/families? If retained, are these A32/B64/C128 bounded members acceptable
   **including their known failures**, especially C128's narrower C interpretation?
2. For G2.01, what exact completion boundary is intended: precise definitions plus
   the reusable native trace-capable harness and limited existing semantic witnesses,
   or three executable bounded semantic paths? Current A/C are definitions only;
   do not imply all three execute. No new A/C implementation before disposition.
3. If safety remains abstract at this stage, may the harness explicitly expose that
   unsupported boundary while G2.01 is reviewed, or must it remain open on safety
   composition? This is **not a safety waiver**. The pending reset_release_s1 table
   and destination need separate approval before isolated realization; first bit
   alone cannot implement later stages, lockout, isolation or full reset safety.

Still mandatory and unresolved: full host CRC/atomic COMMIT/final-nibble RUN epoch,
coherent status/partial-prefix recovery and service limits; qualified conditioning,
filtering, actual-line feedback and input/output min/max; independent complete
safety priority including stopped-clock reset/selection behavior; actual A/C
consumer/assembler composition and all workload mappings; finite128/256B image
fit; reconciled total state/logic/ports; whole-chip physical/corner/clock/memory/
pad/electrical cost and timing. B fixture clear/start and ideal wires cannot close
these unknowns. Do not ask owner to reapprove G1 merely to report a mismatch; ask
before adopting a material capacity/latency/network/interface/safety change.

**Review disposition:** usable identity-bound synthesis of existing experimental
members and unresolved semantics boundaries, ready for review; not implementation
authorization, G2.01 acceptance, G2.02–.04 mapping completion, G2.05 physical result,
G2.06 architecture choice, G2.07 freeze or human technical certification.

## 8. Exact references and static readback result

Paths are repo-relative except `[BFMT]` and private audit/snapshot entries.
SHA-256 values bind the files read; section/line pointers above are within them.
Existing histories/sources remain authoritative and unedited.

- **[AC]** `evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-ac-control-formats.md`
  - SHA-256 `016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`
  - §§1–3 exact format/network/update rules; §5 analytical conflicts; §6 proposed state.
- **[NET]** `evidence/G2/g201-connected-model-2026-10-30/candidate-network-proposals.md`
  - SHA-256 `70431cfe7ed267d7c9ed973041ae5c1c314e2664713a3b96e1439abb4041d9e9`
  - Earlier network and latency hypotheses; §4 estimates superseded as described in §1.
- **[FETCH]** `evidence/G2/g201-connected-model-2026-10-30/record-fetch-contract.md`
  - SHA-256 `9ccf38678eae7c4a06a26c54b97942f1fabb20ef033e85dc921c1ca832194884`
  - Revised single-held-record loader/fetch/cancellation/observation contract.
- **[FETCH-REVIEW]** `evidence/G2/g201-connected-model-2026-10-30/record-fetch-contract-review.md`
  - SHA-256 `31bc720ecddf4f7efb43f06f9228b9846274d10cd2b2ffb4c2300e6cca8fe581`
  - Early recommendations retained; final revised-contract review is the applicable disposition.
- **[FETCH-SV]** `examples/g2-connected-model/g2_record_fetch.sv`
  - SHA-256 `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150`
  - Actual opaque fetch component; not A/C consumer or B lookahead.
- **[B-README]** `examples/g2-connected-model/candidate-b/README.md`
  - SHA-256 `fbc4e6caa7ee3f576249579860cdb598c898b807c36284ac366726afda8247be`
  - Current composed experimental behavior, loader/cold/final-fill/RX semantics and limits.
- **[B]** `examples/g2-connected-model/candidate-b/g2_b64.sv`
  - SHA-256 `fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`
  - Current executable B64 authority; line pointers above.
- **[SERIAL]** `examples/g2-connected-model/g2_serial_slice.sv`
  - SHA-256 `1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4`
  - Actual shared old-state Shift/Driven primitive.
- **[BFMT]** `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/candidate-b-control-format.md`
  - SHA-256 `87a098f0a32ea6f960e6c61f80457b941e1ea1c63cb1b27d3d5c43969aff2fed`
  - Exact B bit layout; later README/source composition takes precedence.
- **[BCOST]** `evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-b-state-cost/report.md`
  - SHA-256 `c1284a5324cf9175d48df20d53fd245f2d6f31c0663e4774bd52fff6a681f778`
  - Existing generic state inventory and classification/synthesis boundary.
- **[DELIVERY]** `evidence/G2/g201-connected-model-2026-10-30/control-delivery-next-review.md`
  - SHA-256 `fc6a65703a35a2ddd82abf14188a001960f65ca60dcb5c0c275c33426717e8b5`
  - Finite accepted-action and candidate-distinction review basis.
- **[SERIAL-PROPOSAL]** `evidence/G2/g201-connected-model-2026-10-30/shared-serial-path-proposal.md`
  - SHA-256 `f2f8e25bc0af9e9475d68d52dc0977f7efb7c0f9753dbd568a54a95de20b3fb3`
  - Shared-byte lifetime hypothesis.
- **[SERIAL-REVIEW]** `evidence/G2/g201-connected-model-2026-10-30/shared-serial-path-review.md`
  - SHA-256 `a5b903dc149ef2040a45e513d6031e961b99400a5ffdd1cac7a44f0e2c867c78`
  - Old-state/lifetime review, not whole-candidate evidence.

### Authority files and supplied review snapshots

- `AGENTS.md`
  - SHA-256 `1865fa53680697f15c0679f973d7c8ff8f738dcb74aa41e84f37cd27f3759bdc`
- `docs/g1-approval.md`
  - SHA-256 `8054f70f7799a8867d8dd47b8aecf2e6d77e4dfc2f104a07335d0c91b572076e`
- `docs/workflow-separation.md`
  - SHA-256 `1812b4d29f2c9da37d5898284d1408c72c460b31034afe122fa66b5d922467bc`
- `docs/workloads.md`
  - SHA-256 `45220bddf2d949ed1eaac000e1bfce1bf7d0593091138d0b400ae893fc6660fa`
- `docs/interfaces.md`
  - SHA-256 `fce995ade0b95fd6f4be451c90ac5a6d2fa5d7d698165d4e3f5af46393976ad3`
- `docs/reset-recovery.md`
  - SHA-256 `c7787d4eefb8b62fc6786a72f6babcd9143ccf8d18dd7c2d9f4ab41380f571ad`
- `docs/resource-budgets.md`
  - SHA-256 `75a15cc8e125bddabddee423d338abd8f71210ce67dd0d5d6eddac192621a0bc`
- `docs/verification-plan.md`
  - SHA-256 `bfb90de8eb429a3cb6034e72d4618daf3041c28bfa43e915fcea1926a317f2b7`
- `docs/g2-evaluation-plan.md`
  - SHA-256 `393bd67f621e8983f1ba603e1129786961582707e727142dd9265237c61d5410`
- `docs/g2-hardware-state-01.md`
  - SHA-256 `beab70f7e285041a2db08f31b338ac13f6d4b1c2303150afb4e98b6d4629b294`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-completion-20261103T082820Z/acceptance-gap-audit.md`
  - SHA-256 `ea1be3a7d9f2303c3e3adbb239f552e5e21bd1ed79f80d626faf09d725bdf1cc`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-completion-20261103T082820Z/harness-gap-review.md`
  - SHA-256 `3c6ac50b510aa517b8a219b2f981b57cb0e2cd01c778668d05d6ab5b1198c343`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-completion-20261103T082820Z/notion-theses-harness-start.json`
  - SHA-256 `f3b0d5110d3ac1db48130aab37785c75c4fdb217dd6015a73cee47742fae818f`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-completion-20261103T082820Z/notion-task-harness-start.json`
  - SHA-256 `5ae0ee503ef34e600968198410f209373d8b16ca1ffa660d3c0af19585437c7e`

### Static result and limitations

- Read/hash review only; no native attempted runs or native failures were created
  by this document-only task. Existing failed attempts/histories were untouched.
- All27 reference/authority files above were rehashed after drafting and matched
  their initially read bytes (static preservation check, not design verification).
- Only this new file was written by this reviewer; no source, constant or existing
  file was edited. File identity is reported to the parent separately to avoid a
  self-referential embedded digest.
