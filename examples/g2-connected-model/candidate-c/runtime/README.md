# Experimental C128 v0 native consumer

`g2_c128.sv` implements all SCALAR opcodes00..17, two resident48-bit PHASEs
with1..16 finite pairs, and every legal BYTE fixed substep. This is not a final
ISA/member, G2 pass, full UART/SPI/I2C mapping, or silicon qualification.
Shared reviewed fetch/payload/pin/scalar-decode sources and offline assembler
are unchanged. The exact format and current owner decisions govern behavior.

## State and connections

One128/256-byte image is owned by `fetch_unit`; one held128-bit descriptor, no
lookahead/config copy, and one byte-wide synchronous read path. PC8 is a byte
address. Request at k activates no earlier than k+18; retirement p requests at
p+1 and the successor acts no earlier than p+19. Runtime decode reads only old
complete held-valid. Returning bytes and invalid/stale held bits are opaque.

`data_unit` owns TX16/RX16, Shift8/Driven/ShiftValid/nbit4/collect, one TX
request/response and one RX snapshot/commit slot. DRIVE+SHIFT reads the same
old Shift endpoint; no new-value bypass. Automatic response/commit at q+1 is
independent of action acceptance and fetch with no veto. `pin_unit` owns GPIO,
route/profile and policy; continuous routing uses stored Driven. `observed_pins`
is old registered actual resolved digital wire input, not peer intent/release.

The controller owns E/D/L21/valid, F/mask/loops, bounded WAIT state, B/O21,
remaining5/phase/gate_seen/started and BYTEstep3. Phase entry, equality-gate
recognition and phase-transition entry0 use explicit old-descriptor wires,
not new registered-state forwarding. No hidden phase_age or microcode exists.
BYTE fixed states wait only the specified finite latency: snapshot, commit,
continuation; request, response, load; optional next-edge drive; next-edge retire.

## Acceptance, hold and priority

Current RUN/old complete held-valid static KIND/header/padding/selector/target
errors reject immediately, even Now<D. WAIT+due is immediately illegal.
Dynamic lifetime/source/pin/loop guards are eligible-edge checks. Timer bypass
is only00F..013; WCFG17 is non-timer, and may update gate limit while Larmed
only with unchanged reason. Timer arithmetic is22-bit and Now<target<2,000,000.
WAIT first true starts count0, N later consecutive true edges complete, false
restarts only stability, STAMP records first match/retry, not completion.

Old guards/RHS precede atomic commit. STOP overrides simultaneous new faults;
minimum new reason10<11<12<13<14<15<16<17<18 wins. All known fault edges veto
ordinary and automatic writes, cancel validity and release actual outputs by
RUN0; earlier committed RXprefix/consumedTX remain. C ORIGIN0 missed enabled
event/end faults first strictly later edge, even gatefalse; no catchup. Equality
works only with no earlier miss; gate tests start B+1, so gated offset0 faultsB+1.
Normal END may STAMP E; it releases pins and cancels pending data, with no
successor effect. RUN elapsed records decisionNow on END/STOP/fault then freezes
RUN0. This independent safety bookkeeping is not an ordinary action write.
The first terminal status/reason remains latched across later offRUN STOP or
rejected commands, until an accepted lifecycle replacement.

## Public fixture lifecycle, not G1 host/reset

Synchronous clear_execution initializes control, not arrays/reset-release.
Accepted offRUN begin_load clears payload control/prefix validity and starts
ordered image writes, no array erase. Earlier RXprefix stays readable until
that acceptedbegin; conflicting/illegal commands cannot clear it. Preload TX
sequentially only while image loading, before seal. Seal requires whole records.
ARM checks sealed image, exact sole initializedTXextent and RXcapacity0..16;
only RXcapacity metadata is stored (and duplicated in payload on START).
START consumes arm, checks full entry and policy, initializes finite runtime,
preserves image/TXextent and does not assert fetch clear. No armedTXsubset.
Fault/STOP require newbegin; END may rearm. OffRUN rejected commands are visible
in rawhost/reject trace, not an extra hardware diagnostic. RXread valid only
for the complete committed prefix offRUN; invalid raw data may be x.

## Observation and cost

The TB is passive for internal state. It drives only public byte load/config,
clock/STOP and resolved peer pins, never force/private arrays. Full short
capture includes every clear/load/RUN/terminal-tail/drain edge, paired active
region prestate and +1ps settled poststate; callbacks are immediate four-state
value/OE/peer/raw/observed/RUN events. Emission sequence is not delta causality.
Field mapping is in `c128-execution/trace-field-map.json`; all trace strings are
width-exact binary x/z-preserving. PHASE `fire` means a legal resident decision
edge (may have no data event), not a count of externally changed pins.

`c128-execution/cost.json` inventories every declared stored DUT Q/array and
all eight common categories. This is declaration accounting, not synthesis.
Missing host/CRC/COMMIT/recovery, conditioning/CDC/pads, asyncreset/selection,
physical clocks/area/delay/power are unknown/null. No resource target changed.
C FastI2C descriptor boundary>=19ticks (950ns nominal) remains a known conflict
with the four-compute-cycle allocation, not a pass or whole-C-family rejection.

Native coverage is staged and attempt-specific. No execution result exists
until a frozen attempt manifest records its actual commands/exits/artifacts.
Initial suite is scalar smoke only, not all advertised coverage. The explicit
coverage ledger is `c128-execution/coverage.json`; no component/encoder test is
relabeled as loaded execution. Native simulation is not physical/formal proof.
