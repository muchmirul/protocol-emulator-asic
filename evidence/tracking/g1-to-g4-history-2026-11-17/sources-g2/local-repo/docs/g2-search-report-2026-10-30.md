# G2 architecture search report — 2026-10-30

## Decision and scope

**No architecture is selected or claimed to satisfy the complete baseline.**
This is the requested bounded G2 investigation report, not a claim that the
competition is solved. Owner clarification: “it doesnt not needed to be solved,
just do g2 and give me report on you search”. We stop this search after the
current checked experiments rather than expand the design until every case passes.
This report closes at the evidence cutoff below. The previously launched physical
run may finish later; its unfinished outcome is explicitly outside this report.
Existing G1 requirements and G2 task acceptance criteria remain unchanged.
Finishing this report does not mark the original G2 gate accepted.

The central finding is that the serial datapath is small and reusable; **control
delivery, program storage, input conditioning and total support cost are the
harder constraints**. A shared eight-bit register plus one held output bit works
for the bounded full-duplex cases. It does not by itself solve fetch latency,
I2C response timing, host control, reset or physical timing.

## What was actually built and checked

| Evidence | Actual result | What it does not establish |
|---|---|---|
|Existing connected feature, validated in newer checkout|Implemented checkout `35ba254382ed9fa579efc2ee11fe087fcfe8a8c9`; 20/20 focused tests with real Icarus/Yosys/Z3 passed, no skips.|Not a chip verifier or physical flow. PATH still points to the older checkout.|
|Shared serial state|Authoritative `g2_serial_slice.sv`: Shift8 + Driven1; 2,432 supplied original-HDL correspondence cases passed. Independent 557,056 one-edge cases + 4,352 sequences passed; two intentionally wrong new-state expectations failed.|Simulation correspondence and local rule coverage, not temporal/formal or physical proof.|
|Writable image → held record|Authoritative `g2_record_fetch.sv`: 128/256-byte images × 4/8/16-byte records. All six variants passed 24,126 edges / 847,062 comparisons, with 5,422 real byte writes. Six intentionally early-valid expectations failed.|No full host framing/CRC/COMMIT, reset release or complete consumer safety.|
|Native source/wave correspondence|Unchanged compact fetch checker: 31 public ports match original VCD at 101 timestamps, including X; source/RTL/wave portable session works.|Capture is PARTIAL for five checker string types. Elaborated RTL is not gates; source BROWSE is not executed-statement tracing.|
|Loaded Candidate B|Real byte-loaded 64-bit controls drive shared serial/GPIO paths and finite TX/RX stores. Measured programs and independent final-source results are listed below.|Only named digital fixtures; no complete UART/SPI/I2C baseline or host/reset implementation.|
|Official CMOS5L memory/fetch experiment|128B/256B FF image variants synthesized with all 1,024/2,048 image bits retained. At report cutoff, the 256B physical run has reached detailed routing but has no final result.|A bounded storage/fetch block and adapter, not a complete candidate or whole-system area pass.|

The connected view is derived from SystemVerilog/Yosys connectivity, not an
unrelated hand-written execution model. Connected-v1 supports initialized binary,
single-rising-clock blocks (512-bit domain / 192 lowered-cell import limits).
Memories, asynchronous controls, X/Z/resolved buses and uninitialized state are
excluded. Full memories remain native HDL; no fake initialization was added.

## Three fixed-network candidates

All use the same approved workload/clock/storage envelope. None imports the
archived CPU. The formats are experimental, not an adopted ISA.

| Candidate | Fixed control organization | Result of this search |
|---|---|---|
|A: serialized actions|32-bit records, one held record, no lookahead, one primary data action per record.|**Analytical SPI conflict.** A new action takes at least 7 ticks with this fetch boundary. Two clock actions + capture/shift + next-output drive require at least 28 ticks per sustained bit before loop/timer overhead; 1MHz allows 20 nominal ticks. A is not implemented or independently simulated as a full candidate.|
|B: compound actions|64-bit records, active + one lookahead slot, shared shift/drive and GPIO updates; finite loops, conditional waits and byte ports.|**Strongest executable evidence in this search**, not a winner. One-byte SPI images are 88B for modes0/2 and72B for modes1/3. Real input-dependent data and finite fetching work in nominal fixtures. It also exceeds the256-bit execution-state guardrail: favorable optimized count262bits. Whole-baseline fit, conditioned I/O timing and total area remain open.|
|C: resident two-phase sequencer|128-bit typed descriptors; one held descriptor, two timed/gated phases and finite repeat, no lookahead/protocol ROM.|**Analytical cost/timing conflicts in v0.** Proposed private execution/fetch allocation is391bits versus256-bit guardrail. A separate ACK/ownership descriptor takes at least19ticks after retirement; the specified Fast-I2C transition is too late in that mapping. No executable full mapping exists.|

A/C are field-complete design proposals with explicit failure reasoning, **not
measured full-candidate implementations**. Their tentative image-size ranges
are not assembled sizes or impossibility proofs. A different reviewed network
could change the result; this report does not silently add it.

### Candidate B measured programs and review findings

The final B source resource snapshot is
`fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`.
A deliberately favorable classification still counts **267 declared execution
bits /262 after generic Yosys optimization**, above the256-bit guardrail. It
already excludes107bits as GPIO/policy/lifecycle/status/watchdog support. Raw
image/TX/RX arrays add1280 or2304bits; optimized total stored state is1649 or2673bits.
No full host/CRC/filter/reset implementation is included. The generic count is
not mapped CMOS5L area; five equivalent fetch-tag bits merged, not a free new
port or buffer. B therefore also has a declared resource mismatch, not merely
an unresolved estimate.

Final-source independent checks passed **20 positive runs /28,892 comparisons**:
SPI modes0–3 ×four payload pairs, plus UART TX ×four byte patterns. Three
intentionally wrong byte/timing requirements failed at their named checks.

| Loaded image | Bytes | Bounded measured result |
|---|---:|---|
|SPI modes0/2, one byte|88 each|16clock edges/8captures,1MHz,500ns halves,550ns CS lead/lag; causal65ns MISO peer; exact transmitted and received bytes.|
|SPI modes1/3, one byte|72 each|Same independently checked nominal waveform bounds.|
|UART TX, one byte|64|8N1 decoded for A6/00/FF/55;8700ns bit interval (114,942.529baud,−0.2235% versus115200).|
|SPI finite multi-byte images|136 (modes0/2),128 (modes1/3)|Assembled only in this report; not independently qualified for1–16bytes/gaps.|

These tests use20MHz nominal, already-observed digital inputs and zero output-pad
delay. They do not cover clock/CDC/pad corners, UART RX, any loaded I2C image,
inter-byte/inter-transaction timing or full host/reset safety. Constant-data
setup/hold sentinels mean no observed transition, not a measured million-ns margin.

The initial B implementation let a final fetched byte promote on the same
retirement edge despite a contract requiring old lookahead-valid. Parent review
caught this; the original source/results are retained, the bypass is removed,
and the final-source independent rerun passed separately from earlier checks.
A loaded late-fill test now faults before the missed pin action, whereas the
retained old source incorrectly executes it. Runtime
validation of unused conditional flow targets was also reviewed: an assembler
check is not a substitute for hardware rejection of an invalid loaded record.
A raw invalid LOOP target now faults even when the last iteration takes valid
fallthrough; the retained old source completed incorrectly. These two directed
regressions were authored by the implementer, separate from independent pin checks.

The exact loaded CPHA0 path retains the eighth received bit, generates the final
trailing return without a ninth capture/drive, deasserts CS after the loaded lag,
then stores the complete byte before DONE. The pin route is a declared fixed mux
from Driven, not a hidden new-Shift bypass. No host supplies action controls
while RUN is active.

## Why control delivery matters

For the single-record primitive, accepted fetch at edge k yields valid at
k+R+1; earliest consuming action is k+R+2 and next request acceptance k+R+3.
The last response is not visible to an old-state consumer on its assembly edge.
B separately implements two slots; a cold successor needs ten ticks, while a
completed matching lookahead can be promoted. Wrong-target prefetch is discarded.

A combinational rejection predicate must suppress **all same-edge effects**.
A registered error pulse or clearing valid after the edge cannot stop a consumer
that already used old valid. This was made explicit in the fetch contract and
local checker. Whole-chip STOP/fault/watchdog/host composition remains separate.

## Physical cost: actual experiment, not extrapolated silicon

The same reviewed R8 fetch source is used with one byte-wide writable FF store.
The TT-pin adapter adds eight held-address flops and a data/status mux; its
combinational area is folded into the reported total, not freely subtracted.
It is not a G1 host or reset interface. `ena` is intentionally unused there.

| Synthesis/pre-placement measurement | 128B | 256B |
|---|---:|---:|
|Mapped cell area, µm²|101,398.4622|192,704.3622|
|Mapped FF cells including adapter|1,139|2,164|
|Retained image bits|1,024|2,048|
|Slow-corner setup slack, ns|+16.032889|−15.456334|
|Worst hold slack, ns|−0.440382|−0.456194|

Both runs exit0 but have hold/slew/capacitance violations. The 256B critical
pre-placement select net drives512 loads; its very large unbuffered gate delay
motivates the routed experiment. **Exit0 is not timing closure.**

At the completed post-global-route checkpoint, the standard-cell area is
about276,143µm², including5,225 timing-repair buffers (78,218.8µm²),199 clock
buffers and68 clock inverters. This is **intermediate**, not final routed area
or signoff. It demonstrates that support cost cannot be inferred from storage
bits alone. Accumulated stage metrics still carry older slow/fast-corner values;
only fresh final corner reports may be cited as final timing.

**Physical outcome at report cutoff (2026-10-30T12:45:40.049114+00:00): incomplete.**
The run reached detailed routing and was still running. The last completed
routing optimization iteration reported 694 intermediate violations; this is
neither a final DRC failure count nor a clean result. Final routed timing,
DRC/LVS and precheck are **not established**. The report does not wait for or
predict closure. The unchanged run remains authorized to finish; any later
result is a separately dated supplement, not evidence available at this cutoff.
No input/clock/density/RTL relaxation is authorized. Pre-placement negatives
and the exact cutoff log are retained in `search-report-support/physical/`.

The block alone consumes about28.1% /53.4% of the no-macro whole-system40%
area-screening allowance, respectively; this is budget usage, **not die
utilization or a whole-system pass**. TX/RX, host buffers/CRC, execution, safety,
conditioning, clock/reset and routing support still cost area. The SRAM route
was inspected but not used: real128B/256B views exist, yet fast-corner temperature
and power-pin naming/integration remain unqualified.

### Experiment-only assumptions

- Official pinned CMOS5L6x4 / LibreLane Classic route, not generic ORFS.
- Clock constraint20ns (G0) →49.9950005ns in isolated experiment only, matching
  the provisional20.002MHz fast bound; uncertainty0.25→0.5ns.
- I/O max5ns/min0ns, inherited buf4 driver,6fF load,0.15ns transition,5% derate;
  these are internal screening assumptions, not G1 pad/board qualification.
- Synthesis receives the clock/ABC target. The installed `SYNTH_SDC_FILE` path
  is commented out; actual custom SDC applies to pre-placement and physical STA.
- The13 protected files in `protected-start.json` still match their starting
  hashes, including active counter/config and approved G1 documents. Historical
  G0/G1 evidence was not an experiment output target; no exhaustive new hash audit
  of every historical evidence file is claimed. Approved constants are unchanged. No SRAM, clock-phase filter or reset-release architecture is adopted.

## Fast-I2C: what the search established

The400kHz-class no-stretch period band is2500..2631.579ns. With independent
future command-to-threshold delays0..100ns, some legal previous delays leave
no20MHz rising edge that guarantees the next period. At falling30% or rising70%
thresholds, independent transition variation makes the uncertainty wider still.
A maximum observation delay cannot predict the next output's delay.

This is **not proof that every implementation is impossible**. Fixed or
correlated delays can cancel between edges. A conditional52-tick period /
32-tick release split works only with tighter characterized threshold-delay
variation, valid observation timestamps and qualified conditioning. For52ticks,
a symmetric consecutive same-threshold delay difference must be at most about
31.319ns for the period band; no such physical characterization is claimed.

Three ideal equal samples reject a≤50ns pulse under the stated digital sampling
assumptions; two samples do not, because clock tolerance permits two samples in
50ns. A conventional registered chain can exceed the250ns observation budget.
A half-cycle qualification path is only a proposed alternative with duty-cycle,
setup/hold, analog threshold and metastability obligations—not selected hardware.
The threshold checker/peer artifacts are separately labeled checker tests, not
proof that any candidate meets full Fast-I2C. Eighteen threshold-checker tests,
a six-crossing native recorder check and seven causal peer self-test cases passed;
the loaded candidate → peer → threshold-model chain has not run.

## G2 evidence disposition

| Work package | Disposition after this bounded search |
|---|---|
|G2.01 common model/harness|Concrete serial/fetch semantics, independent checks and linked views exist. Complete common whole-chip evaluator remains incomplete.|
|G2.02 A mapping|Exact format and analytical SPI rejection; no complete executable mapping.|
|G2.03 B mapping|Real loaded limited mappings and independent evidence; full baseline/host/conditioning coverage incomplete.|
|G2.04 C mapping|Exact format, state allocation and boundary conflicts; no complete executable mapping.|
|G2.05 implementation experiments|Actual critical FF storage/fetch synthesis plus placement/CTS/global-route evidence; detailed routing incomplete at cutoff. No SRAM integration, final physical or whole-candidate closure.|
|G2.06 comparison|Bounded comparison recorded. B is the best-evidenced continuation, not a verified architecture winner.|
|G2.07 review|Evidence/limits review only; no owner architecture approval or original gate acceptance.|

No held-out protocol was selected before freeze. No full temporal formal,
analog/CDC/PVT/silicon or final external-interface qualification is claimed.

## Recommendation

Do not select a final architecture from this evidence. If work resumes, use B's
loaded path as a measured starting hypothesis and investigate **control density,
input-dependent deadlines and memory/read-selection cost together**. Keep A/C
failures as constraints; do not fix them by hidden timing engines or wider images.
First resolve the actual missing baseline mappings and conditioning envelope,
then compare whole-system costs. No further redesign is required to finish this
requested report.

## Evidence and reproduction

- Models/programs: `examples/g2-connected-model/` (separate from active `src`).
- Main evidence: `evidence/G2/g201-connected-model-2026-10-30/`.
- Physical inputs/logs: `/home/dev/protocol-emulator-asic-g2-physical/record-fetch-20261030/`.
- Search authority/contracts/reviews: session artifact `g2-execution-2026-10-30/`;
  the final evidence index identifies exact paths and hashes.
- New tool command: `node /home/dev/chipsim-sync-20261027/scripts/chipsim.mjs`.
  Shared connected circuit: `--circuit` with `serial-import-02/connected/circuit.json`.
  Native fetch review: `--hdl-debug` with `record-fetch-native-01/record-fetch.session.json`.

Exact source identities:

- Serial: `1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4`.
- Fetch: `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150`.
- B final: `fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`.

Copied reports/checkers/manifests are indexed in
[`search-report-support/README.md`](../evidence/G2/g201-connected-model-2026-10-30/search-report-support/README.md),
with `evidence-index.json` holding paths and hashes. Authoritative final B pin
results are `candidate-b-independent-check/results-final-pin-checks.json`, not
the older revision summaries. Independent report review verified the completed
claims and their scope; its original snapshot and final disposition are retained.
The physical run is explicitly incomplete at this report cutoff. The requested
bounded search report is delivered; the original G2 gate remains unaccepted.
See `report-close-audit.json` for the deliverable, identity and preservation audit.
