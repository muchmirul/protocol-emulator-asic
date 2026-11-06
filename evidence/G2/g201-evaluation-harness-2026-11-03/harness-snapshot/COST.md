# B64 cost and common assumptions

Date: 2026-11-03. **Draft for owner review; not G2.01 acceptance.**

Only `common-assumptions.json`, `cost-b64.json`, and this file are owned by this
task. The paused drafts are preserved in the parent audit workspace. After
resume, native repository Python validates documentary JSON, identities and
historical arithmetic only; no design simulation/synthesis/physical run is made
by this task. Source/configuration/G1 constants/evidence/history/Notion remain
unchanged; no archive was read/reused. Owner review remains pending.

## Authority and identity

`common-assumptions.json` pins the approved G1 package and correction matrix,
current parent-supplied Notion theses/task snapshots, existing model sources,
and actual manufacturing inputs by path + SHA-256. These are references, not a
competing rule list. G1 approval is provisional specification authority, not
hardware proof. The candidate set remains unresolved; B64 is an existing
experiment, not a winner/default. No A/C or reset implementation is authorized.

Original B64: `examples/g2-connected-model/candidate-b/g2_b64.sv`
`fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`.
Original serial: `examples/g2-connected-model/g2_serial_slice.sv`
`1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4`.
Both match the preserved independent inventory snapshots. That report's
resource/G1-approval snapshots also match current bytes. Other historical
reports keep their original identities; they do not automatically qualify a
later source or contract revision. Native SystemVerilog remains authoritative;
Python here only reads, hashes and accounts for evidence.

## Existing logical storage — not total required ASIC cost

| Item | Declared bits | Historical generic optimized bits |
|---|---:|---:|
| Execution: active/lookahead |140|140|
| Execution: image fetch/response/control |32|27|
| Execution: loop/return |16|16|
| Execution: phase/wait |60|60|
| Execution: TX delivery |11|11|
| Execution: Shift |8|8|
| **Execution subtotal** |**267**|**262**|
| Direct loader/lifecycle/status/length |48|48|
| GPIO/policy/route/Driven |38|38|
| Shared RUN/watchdog counter |21|21|
| **Existing support subtotal** |**107**|**107**|
| **Nonarray subtotal** |**374**|**369**|

| Image bytes | Image bits | TX+RX bits | Raw store bits | Plus369 optimized nonarray |
|---:|---:|---:|---:|---:|
|128|1024|256|1280|1649|
|256|2048|256|2304|2673|

The declared totals are1654/2678. These count implemented experimental storage
only. All widths/names are itemized in `cost-b64.json` from the independent
`candidate-b-state-cost/state-inventory.json` under retained G2 evidence.
The128-bit active/lookahead copies and response metadata are execution state,
not free copies of raw image storage. TX/RX ports and responses are explicit.
One image byte port, one held lookahead, and separate TX/RX access paths do not
establish a physical RAM implementation or a free extra host port.

The267/262 execution result exceeds provisional256 by11/6 bits. Classification
is favorable:21-bit shared timebase, running/status/length counters and Driven
are separate support. Charging shared timebase to execution gives283 optimized
bits. This is a reported mismatch, not a decision to reject B or raise a limit.

The generic synthesis is **existing2026-10-30 evidence, not rerun**. Yosys0.69+286
retained369 distinct nonarray Qbits after merging5 equivalent PC bits and
removing64 dead synthetic write-port intermediary bits from438 proc Qbits.
Three collected byte arrays retain their full sizes; `num_memory_bits:0` after
collection does not mean zero array cost. The failed PATH Yosys probe exit127
and successful explicit-tool runs remain preserved. No technology area,
physical timing or formal correspondence follows from generic structural counts.

## Whole-system omissions stay unknown

The machine sheet has exactly these root `categories` keys:
`execution`, `image`, `payload`, `loader_host`, `pin_policy`, `conditioning`,
`safety_reset`, `clock_physical`. Each lists present items and missing portions.
Absent host/parser/CRC/staging, asynchronous reset/selection isolation,
CDC/filter/front-end, qualified safety, clock tree and pad support are
**unknown/null, not0**. Up to24B request and24B reply storage is a G1 envelope,
not an implemented384-bit cost or permission for unproved sharing.

The107 support bits are only what exists. No whole-chip area/timing/power sum
or pass is given. Physical whole-system storage/area/timing/power remain null.
Combinational decode, compares, selectors, address/row assembly and output
composition exist but their mapped cost is not inferred from operation counts.

## Required envelope versus actual ideal fixture

The common manifest references the full approved workloads, host pin/handshake,
reset/recovery/resource/verification contracts. It does not replace their exact
bounds. The provisional comparison is20MHz±100ppm, image128/256B, TX16/RX16,
finite1–16-byte operations, combined I2C total≤16, one protocol and no streaming.

The current observer witness supplies nominal20MHz, already observed ideal
resolved inputs and ideal digital output/resolve. Its32B image uses TX A6,
SHIFT_ONE at due30 (A6→4D; Driven uses old endpoint1), then stable P2 WAIT with
absolute timeout80. External stimulus is fixed from public START, not DUT state:
10ns subclock pulse, success/1ps-before-expiry release, and due-edge STOP. TX1,
RXcapacity1,100-tick window and1ps post-edge observation delay are **fixture
constants only**. Pin callbacks emit immediately without#0/timestamp merging;
seq is emission order, not delta-complete/source-statement causality.

The older one-byte SPI/UART-TX evidence has a separate historical profile; its
65ns causal SPI peer delay and10/11-tick image constants do **not** describe the
current observer witness. Both profiles are explicitly separate from G1.
Zero pad/frontend latency is **only an ideal stimulus simplification**, never
physical capability. Direct loader/start/synchronous clear are not framed
host/START final-response handshake/asynchronous reset. UART-RX/I2C/full safety,
clock corners and electrical coverage cannot be normalized to pass.

## Manufacturing inputs remain visible at every stage

Exact pinned6x4 DEF gives1289.28×710.64um outer geometry,916213.9392um²,
not usable logic area. Metal4, VPWR/VGND, density60 and pinned template/action/
support/PDK/LibreLane/container identities are recorded from actual files.
The fresh public-source review confirms broad official constraints; approximate
per-tile size/cell figures are not a precise floorplan. No8x4 dependency is used.
Frozen counter20ns physical constraint and100kHz fixture metadata prove neither
50MHz silicon capability nor the provisional protocol clock.

Actual stdcell corners are typ1.20V/25C, slow1.08V/125C and fast1.32V/−40C;
default violation filtering is typical-only. Exit0 is not all-corner closure.
SRAM views exist through a CMOS5L symlink to `ihp-sg13g2/libs.ref/sg13g2_sram`;
exact view bytes are hashed, but underlying library revision/CMOS5L manufacturing
compatibility is not qualified. No macro is selected or qualified. LEF footprints64×16 1P15240.448um²,256×8 1P17546.88um² and256×8 2P
38147.5147um² exclude halo/PDN/routing/controllers. Clipping capacity does not
shrink a macro; width/ports cost real logic. A_DLY=1, access/BIST rules, functional
core, power naming and mixed fast-corner temperature (SRAM−55C versus stdcell−40C)
need reviewed integration. Metal≤M4 in macro documentation is not routed proof.

Existing record-fetch+adapter synthesis101398.4622/192704.3622um² is a different
component boundary, source197b805…; its prePnR slow setup+16.032889/−15.456334ns
and hold/slew/fanout/cap failures are retained. This is not B64 area or20MHz
qualification. No invented adapter subtraction or additive block-area sum is
allowed. Default-activity power prints are not measured energy. No final
physical-run result is adjudicated here.

Carry unknown pad/board/translator, clock, conditioning/CDC/filter, analog
threshold/VOL/rise/fall and asynchronous safety through every stage. Keep
`Lin,max + Cpath,max/fmin + Lout,max <= Dmin`, pulse min/max and correlated paths
visible. A maximum observation latency alone cannot prove minimum high-time.

## Documentary validation and remaining scope

Validation artifacts are in the parent audit workspace under
`cost-common-document-validation-01/`. The repository-native Python check reads
JSON, verifies every referenced path/SHA/byte count, recomputes declared/support/
raw-store arithmetic and checks the preserved generic netlist counts. It does
not execute hardware, rerun synthesis or validate protocols. See `result.json`
and native logs for the exact outcome; deliberate missing-category/hash/count
mutations must reject. The root independently owns native harness runs/checks
and ChipSim review, which need their own manifests and limitations.

Owner review and per-run binding to model/image/adapter/peer/environment/cost
remain required. Candidate-scope and reset decisions stay open. Full baseline
mappings, physical qualification and gate acceptance are separate work. No
numerical constant is changed.
