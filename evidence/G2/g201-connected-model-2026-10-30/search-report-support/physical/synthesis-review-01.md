# R8 FF storage/fetch synthesis review — 2026-10-30

Scope: same model `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150`,
TT observable experiment adapter, 128/256-byte flop stores. **Not a complete
candidate, host/reset/safety circuit, 40% closure, G2.05 completion or 20MHz
capability pass.** Both commands exited0 through OpenROAD.STAPrePNR; no
floorplan/place/CTS/route/DRC/LVS/precheck or formal-equivalence step ran.
The final CLI progress says80/80 while listing later stages skipped; this is
not an80-stage physical pass. Native runtimes:12814.54s,25624.96s (concurrent).

| Measured | 128B | 256B |
|---|---:|---:|
| Total mapped cells including tie cells |4623|8187|
| Mapped Liberty cell area, um² |101398.4622|192704.3622|
| Sequential area, um² |55798.2432|106011.7632|
| Physical FF cells |1139|2164|
| Exact byte-store bits retained as unique FF Q outputs |1024|2048|
| Adapter held-address FFs |8|8|
| Other primitive FFs, excluding store and adapter |107|108|
| Held record FFs included above |64|64|
| 2:1 mux cells |922|2180|
| 4:1 mux cells |288|576|
| Tie-high / tie-low cells |1139/16|2164/16|
| PrePnR slow setup worst slack ns |+16.032889|-15.456334|
| PrePnR fast setup worst slack ns |+35.885926|+23.190101|
| PrePnR typical setup worst slack ns |+28.408084|+8.671215|
| Setup violating endpoints slow/typ/fast |0/0/0|8/0/0|
| Overall worst hold slack ns |-0.440382|-0.456194|
| Hold violations fast/slow/typ |1147/1137/1147|2172/2162/2172|
| Max slew violation count across corners |702|1497|
| Max capacitance violations across corners |3|5|
| Max fanout violations across corners |88|75|

Both have0 synthesis check errors,0 unmapped cells,0 inferred latches and0 lint
errors/timing constructs. Actual timing violations above must not be hidden by
exit0: prePnR is reporting, not the later timing violation gate. No default
power estimate is used as measured energy. Area is the entire mapped experiment,
not only RAM; no filler has been inserted. Adapter combinational logic is folded
into synthesis and has no independently measured subtractable area.8address FFs
are identified exactly. Dead debug ports (read_issued/read_address/assemble-event)
are removed.128B base-address top bit is removed, accounting for one fewer
nonstore FF than256B. Source-level state count is not the mapped state count.

## Storage correspondence audit

Read final `.nl.v.json` netnames/cells: every `store_fetch.byte_store[word][bit]`
(1024or2048 distinct integer nets) is driven by a unique
`sg13cmos5l_dfrbpq_1` Q. All those reset pins are driven by tie-high cells, not
rst_n: physical cell availability has not introduced semantic array reset.
64record-data FFs and8response-data FFs survive.8held-address FFs survive.
No SRAM macros/blackboxes are used (`CheckMacroInstances`: none).
Source input hashes still match the reviewed manifest.

Native adapter causal tests passed full-capacity load and every byte read,
R8request+9-edge completion, old-address write when address load is simultaneous,
cancel suppression, synchronous-clear-only behavior and invalid startup unknowns.
This is self-authored adapter simulation, separate from the six-variant
independent primitive checker; no formal equivalence or netlist simulation yet.

## Critical path and why routing is still the useful risky experiment

Both slow-corner worst paths are `issued_count[0]` through address calculation /
read selection into `store_fetch.response_data` FFs (128bit0;256bit5 in first
reported paths).256B path's select XOR/XNOR drives512 loads at5.482930pF:
52.273407ns gate delay and68.402847ns slew. Arrival64.749313ns versus
required49.292984ns creates -15.456333ns slack.128B analogous fanout256 has
26.173702ns gate delay,33.251122ns arrival and +16.032888ns slack.
These unbuffered pre-placement nets are high-fanout; physical buffering and CTS
may change their behavior. That is a reason to measure the256B physical option,
not a prediction that it will pass or permission to relax the model or clock.

Hold failures and slew/cap/fanout violations also remain at this stage. SDC uses
0.5ns uncertainty for setup and hold, so hold repair is a real physical burden
of this declared screening constraint. Check all corners after placement/CTS
and route; do not rely on typical-only default final checker policy. SDC
`check_setup` produces no named unconstrained/missing-clock/no-input-delay loop
violations after its report header in the inspected slow reports. This does not
make pre-placement interconnect delay a routed result.

## Constraints, synthesis distinction and warnings

Only scratch config changed from G0: period20→49.9950005ns, uncertainty
0.25→0.5ns, custom PNR/signoff SDC with input max5/min0ns and output max5/min0ns.
Inherited PDK driverbuf4/X,6fFoutput load,0.15nsclock transition,5%derate,
allocation6x4/density60/Metal4 and pinned tool/PDK remain unchanged. These are
assumed internal screening conditions, not G1 pad/board qualification.

`CLOCK_PERIOD` informs synthesis ABC target49995.0005ps (`AREA_0.abc`). Generated
`synthesis.abc.sdc` has only driving-cell and output-load constraints; it does
not carry the complete input/output/uncertainty SDC. The pinned pyosys
`SYNTH_SDC_FILE` declaration is commented out, so none is configured. Actual
PNR/signoff SDC is read for prePnR analysis, where report period49.994999ns is
floating-point printing of the declared bound. No inferred timing pass from
ABC's clock target. No requirements/constants changed in the active repository.

Warnings retained, no waiver added:
- Both:107TIMESCALEMOD warnings from PDK black-box modules plus adapter without
  timescale alongside model timescale. Not synthesizable delay constructs;
  source remained unchanged. Verilator native error count0.
- Both:3WIDTHTRUNC warnings for integer parameters to9/9/4-bit constants. Exact
  128/256 and8 values fit the declared widths. Parameter checks are elaboration
  guardrails, not synthesized run-time safety.
-128B:2additional index-width warnings (8-bit index into128locations). Model
  write guard/address-range and fetch-end checks bound legal accesses; actual
 128-bit-high addresses are not silently permitted. Six-variant functional
  checker and full adapter load/read remain the dynamic scope, not formal proof.
- Both:1unused issue_address[8]; model fetch-end/range contract bounds accepted
  sequences. Remains an explicit source warning, not a change to source.

## Recommendation / authorization boundary

Request parent ACK for **one256B full official Classic physical experiment**
using unchanged reviewed scratch sources/constraints and fresh `runs/physical-01`.
No128B physical run needed yet. Preserve all prePnR negative evidence. Inspect
buffer/CTS/support area, all corners and actual critical paths, not just CLI
exit. Stop/report on failure; no automatic density/clock/RTL relaxation.
Full run does not by itself qualify board timing or the later isolated precheck
runtime, and all whole-system support costs remain additional work.

Files: `synthesis-results-01.json`, `input-manifest.json`,
`adapter-sanity-results.json`, `synthesis-launch-01.json`, and each variant's
`runs/synth-01/{resolved.json,06-yosys-synthesis,12-openroad-staprepnr}`.
