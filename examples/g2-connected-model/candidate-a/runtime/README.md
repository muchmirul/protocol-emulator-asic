# Experimental A32 v0 runtime

This finite SystemVerilog consumer implements all OP00..17 in the exact A32
proposal, with the current owner static-invalid timing decision. It is not an
approved ISA, full protocol mapping, G1 framed host, reset design or G2 pass.
No G1 constant changes. Nominal fixture clock is20MHz; physical timing is unknown.

## Ownership and controls

`g2_record_fetch` owns the only IMAGE_BYTES128/256 array, held32, synchronous
response and lane assembly. PC8 requests4-byte rows. Request k gives first old
held-valid eligible action k+6. Retirement p gives next request p+1/action p+7.
No lookahead or response bypass. Start never clears committed fetch control.
`g2_ac_serial_payload` owns TX16/RX16, Shift/Driven/valid/nbit/collect and the
request/response/write-slot state. `g2_ac_pins` owns GPIO, continuous saved-Driven
route and policy. All shared components and the offline encoder are unchanged.

The supervisor owns E/D/L21/valid, F/mask, two5-bit loops, WCFG19+reason,
WAIT14+seen, PC8, elapsed21, arm/RXcapacity and terminal status. Decode and all
selectors are derived from OLD complete held record. Raw invalid held data and
RAM are opaque until valid. Inputs/outputs follow public-fixture-interface.md.

All24 primary operations are implemented: NOP; GPIO; ROUTE; literal/TX load,
TX request, old-endpoint DRIVE, selected-source SHIFT, RX snapshot and DROP;
CMP/CMASK; LSET/LOOP/BRANCH; TABS/TEVT/LIMITABS/LIMITEVT/TCLEAR; WAIT; END/FAULT;
WCFG. Reserved encodings and every explicit target reject. No A simultaneous
primary DRIVE+SHIFT exists. WCFG17 is non-timer; only0F..13 bypass armed D.

## Edge acceptance and holds

Static encoding/bounds checks are active immediately at RUN/OLD held-valid,
even before D. Dynamic loop/timer/source/byte/pin guards are eligible-edge.
STOP outranks simultaneous new faults. New faults choose lowest hex reason
10<11<12<13<14<15<16<17<18. Global veto suppresses ordinary and automatic
stages; END cancels pending work and releases pins. Fetch cancel excludes its
own reject, preventing self-dependence. TX response/RX commit run at q+1 without
requiring a new action/fire. Ordinary state holds through fetch/due waits.

Now22=zeroextend(old elapsed)+1; RUN starts0 and firstrequest is tick1. Elapsed
counts every old-RUN edge, including the terminal decision edge; it retains that
tick afterward. This independent safety bookkeeping is not an ordinary write.
First terminal status/reason holds against later offRUN STOP/errors. Simultaneous
RUN STOP still wins. Fixture clear/accepted begin and valid start after DONE are
explicit replacement boundaries. No asynchronous response or clockloss support.

WAIT first true gives count0; N subsequent true edges complete; false resets
only count/seen, not L. First-match STAMP dates consumed old observation and
retries restamp. Successful retirement resets WAIT residency. Limits/watchdog
continue through fetch/wait. Due miss faults strictly after D, no catch-up.

## Fixture lifecycle, not G1 recovery

Synchronous clear initializes controls, not arrays. Accepted offRUN begin_load
clears payload CONTROL including old RXprefix validity and TXextent, not arrays.
An illegal/colliding host edge cannot cause that clear. Prior prefix is readable
until accepted begin. Ordered image/TX writes occur in LOAD, followed by seal,
arm (exact initialized TXextent equality), then start. Start preserves TXextent
and uses its sole bound. Arm stores RXcapacity5; payload stores another5 at start;
both are charged. Fault/STOP block restart until begin; END permits rearm. These
are isolated fixture restrictions, not approved framed RECOVER/COMMIT behavior.
OffRUN RX read returns only complete committed prefix. Invalid reads are X/valid0.

## Stored inventory and missing support

Actual declared DUT nonarray storage: supervisor173 + fetch85 + payload62 +
pins38 =358bits. Image and TX/RX arrays add1280bits at128B,2304bits at256B.
The historical236 private subtotal is not the complete implemented storage.
All declared Q, including fetch diagnostics and duplicated RXcapacity, are counted.
Combinational decoder outputs, observer strings and width-extension aliases add no
DUT Q. The fixture observation register8 is support outside the DUT and is separate.
These are not optimized/synthesized bits or technology area. One image-byte read
port; finite TX request/response and RX snapshot/next-edge commit; no hidden table.

Eight cost categories now have disjoint membership in cost.json: execution262,
payload counts20, loader/arm17, pin policy38 and safety elapsed21 total358 Q bits.
Image0 controlQ, conditioning0 implementedQ and physical0 implementedQ mean only
that no such Q is present; missing full support costs remain null, never free.
The execution262 includes supervisor146, runtime/data/diagnostic fetch74 and
payload serial/stage42. Payload counts20 includes both capacity/count pairs.
Loader17 includes fetch loading/extent/executable11 and arm/RXcapacity6. Full
per-register names and all public port widths are in cost.json/port-inventory.json.
This classification must not be compared to differently grouped B/C subtotals.

Full host/parser/CRC/atomic COMMIT/recovery, partial flags, conditioning/CDC/filter/
pads, async reset/selection and physical clock/area/delay/power are missing and
null, not free. The ideal fixture registers actual resolved wires; consumer reads
OLD register, never own release/peer intent.

## Evidence

Harness `examples/g2-evaluation-harness/a32-execution/` emits whole-window paired
pre/post native JSONL plus immediate four-state resolved pin callbacks and VCD.
Observer aliases are read-only. A row is zero-extended32->128 only for common
trace transport; no extra hardware register. PC is byte PC8; counts/lane extension
is passive. All named OP implementation is not the same as executed coverage.
Initial smoke is only six loaded operations, not all24 or independent validation
until an identified independent checker accepts the frozen attempt.

Known A SPI lowerbound remains >=28ticks/bit for four separately fetched actions,
not nominal20; no free clock engine is added. Full UART/SPI/I2C mappings, external
reaction/tolerance qualification, held-out protocol and G2 completion remain open.
