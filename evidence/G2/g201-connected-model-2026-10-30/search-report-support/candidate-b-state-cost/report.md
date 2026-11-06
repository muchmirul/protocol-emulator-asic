# B64 independent stored-state resource review

Date:2026-10-30. **Research report only; no implementation change or repair.**

## Finding against the provisional 256-bit allowance

**The frozen B64 version exceeds the execution-state guardrail even under a
favorable support classification:267 declared execution bits,262 distinct
optimized execution bits. Minimum observed excess is6bits (2.34375%) after
Yosys's5-bit equivalent-state merge.** Both IMAGE_BYTES variants have the same
execution result. This is not a candidate winner/rejection decision, physical
area claim, or approval to raise the allowance.

Authority: `docs/resource-budgets.md`, read with `docs/g1-approval.md`. The initial
execution allowance is<=256bits and includes PC, execution state and datapath;
raw program/payload arrays, loader/CRC/status, GPIO/CDC and watchdog are separate
categories that must still be itemized. G1 approval makes numerical resource
limits provisional exploration guardrails: record mismatch and bring a concrete
change to review, rather than silently raise a limit or discard a useful design.

### Frozen identities

- B64:`fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`
- Serial slice:`1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4`
- Resource authority:`75a15cc8e125bddabddee423d338abd8f71210ce67dd0d5d6eddac192621a0bc`
- G1 approval:`8054f70f7799a8867d8dd47b8aecf2e6d77e4dfc2f104a07335d0c91b572076e`

Exact source snapshots and original paths are in `source-snapshots/` and
`source-identity.json`. B64 was active work, so every count/netlist uses the
snapshot, not a later read. At final report check both current design files
still matched these snapshots; `current-source-drift.json` records that. No
known source difference was hidden or incorporated after the run.

## Exact finite-state inventory

Widths in the register column are **bits**. This counts named stored state, not
all SystemVerilog `reg` variables: next-state variables in `always @*` are wires,
not additional registers. No latches were reported by this synthesis.

| Category | Exact stored names and widths | Declared bits | Optimized distinct bits |
| --- | --- | ---: | ---: |
| Execution: active/lookahead records | `active_row` 64, `look_row` 64, `active_valid` 1, `look_valid` 1, `active_pc` 5, `look_pc` 5 | 140 | 140 |
| Execution: image fetch/response/control | `fill_busy` 1, `fill_pc` 5, `fill_issued` 4, `image_response_data` 8, `image_response_pc` 5, `image_response_lane` 3, `image_response_valid` 1, `wanted_pc` 5 | 32 | 27 |
| Execution: loop and return control | `l0` 5, `l1` 5, `return_pc` 5, `return_valid` 1 | 16 | 16 |
| Execution: phase/wait scheduling | `phase_origin` 21, `wait_origin` 21, `wait_started` 1, `condition_run` 1, `stable_span` 16 | 60 | 60 |
| Execution: TX runtime delivery | `tx_requested` 1, `tx_pending` 1, `tx_response_valid` 1, `tx_response_data` 8 | 11 | 11 |
| Execution: serial shift datapath | `serial.shift_state` 8 | 8 | 8 |
| Separate loader/lifecycle/status/length | `loading` 1, `sealed` 1, `armed` 1, `image_count` 9, `tx_loaded` 5, `tx_limit` 5, `rx_limit` 5, `consumed_tx` 5, `rx_count` 5, `done` 1, `fault` 1, `reason` 8, `running` 1 | 48 | 48 |
| Separate GPIO/policy/route/drive | `allow_q` 8, `od_q` 8, `v_q` 8, `e_q` 8, `route_enable` 1, `route_od` 1, `route_pin` 3, `serial.driven_state` 1 | 38 | 38 |
| Separate watchdog/shared time base | `run_ticks` 21 | 21 | 21 |
| **Execution subtotal** | First six rows | **267** | **262** |
| **Separate support subtotal** | Last three rows | **107** | **107** |
| **Nonarray total** | Execution plus support | **374** | **369** |

Machine-readable form:`state-inventory.json`. Top module declares365nonarray
bits and serial slice9; Yosys retains360+9distinct Qbits after optimization.
The two64-bit row slots are **execution buffering**, not raw image storage.
All image-response data, lane/PC validity, fill control, and TX response buffering
are counted in execution. Calling them “memory controller” would not make the
active scheduling state disappear from this comparison.

### Classification assumptions and sensitivity

The262-bit result is a deliberately favorable **lower bound**, not a claim that
all separately listed state must be excluded in a stricter cost sheet:

- Both PC slots, wanted/fill/response PC metadata, loop counters and return slot
  belong to execution. `fill_pc` and `image_response_pc` are equivalent here and
  count only once after optimization, not twice under different names.
- `phase_origin`21 and `wait_origin`21 are execution schedule origins. ACT/DATA
  `due`16 is a combinational slice of active_row, **not** an extra register.
  `edge_time`22, `phase_age`22, `wait_base`22 and `wait_age`22 are combinational
  arithmetic, not free extra stored timers. `stable_span`16,
  `wait_started`1 and `condition_run`1 are execution WAIT state and counted.
- `run_ticks`21 is provisionally listed under watchdog/shared time base, even
  though execution uses it for due/branch/wait timing too. If that shared counter
  is charged to execution, optimized execution becomes283bits (+27over256).
  No claim is made that source sharing establishes an independent G1 watchdog.
- `running`1 is grouped with lifecycle/status for the lower bound. Counting it
  as execution gives263bits before the shared timer or length counters.
- `consumed_tx`5, `rx_count`5 and arm-time limits are generously grouped with
  status/length support. They also control execution and branches. Charging the
  consumed/RX counters to execution would add10bits, not reduce the mismatch.
- `serial.shift_state`8 is datapath execution. `serial.driven_state`1 is listed
  with GPIO output state; charging it to execution adds1bit.
- `route_enable/route_od/route_pin`, pin value/OE, allow/open-drain policy are
  separately itemized GPIO/selection state, not uncounted resources.

Thus reasonable stricter treatment only increases the mismatch; no favorable
relabeling of fetch metadata or live record slots is needed to establish it.

## Raw arrays, kept separate and counted once

| IMAGE_BYTES | image | TX payload | RX payload | Raw array total | Plus369 optimized nonarray | Total logical stored bits |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
|128|1024|128|128|1280|369|1649|
|256|2048|128|128|2304|369|2673|

With all declared rather than optimized nonarray state, totals are1654/2678bits.
`memory_collect` represents exactly three `$mem_v2` cells, each8bits wide, with
sizes IMAGE_BYTES,16,16. Each has one read and one write port. It is not a CMOS5L
RAM macro or physical port/area qualification. Explicit source response registers
remain counted outside the arrays; this script does not use `memory_dff` to hide
them inside a memory abstraction.

`stat -json` reports `num_memory_bits:0` after collection because the arrays are
cells at that stage. **That does not mean zero memory cost.** The counts above
come from each `$mem_v2` WIDTH×SIZE parameter. No array was removed, zero-filled,
blackboxed or replaced by a presumed macro.

## Native generic structural evidence

Project `scripts/run-tool.sh yosys -V` failed with exit127 because yosys is not
on its PATH; that probe is retained in `yosys-project-probe.log`. The explicit
existing OSS-CAD executable worked through the same project environment:

```
/home/dev/chipsim-research/tools/oss-cad-suite/bin/yosys
Yosys 0.69+286 (git sha1 37f25dae9, Release, Clang /usr/bin/clang++ 21.1.8)
```

For each128/256variant, the saved `state-count.ys` runs:

```text
read_verilog -sv <frozen serial> <frozen B64>
hierarchy -check -top g2_b64 -chparam IMAGE_BYTES <128 or256>
proc
memory_collect
stat -json; write_json <proc netlist>
opt
check
stat -json; write_json <optimized netlist>
```

Commands actually use `tee -o ... stat -json`, so the JSON stats and full logs
are preserved separately. Both scripts completed successfully; `check` reported
zero problems and there were no Yosys warnings. These are **generic structural
synthesis counts**, not CMOS technology mapping, timing, area or correspondence
proof. No test or physical flow was added to this task.

| Stage, both image variants | Sequential vector cells | Total Qbits outside arrays |
| --- | ---: | ---: |
| proc+memory_collect |59|438|
| after opt |49|369|

`proc` creates nine temporary memory-write-address/data/enable registers totaling
64bits (image8+8+8,TX4+8+8,RX4+8+8). Those synthetic intermediary Qbits are dead
once the memory write ports are represented and `opt` removes them. They are not
64additional intended architectural registers. Separately, `opt` merges the
5equivalent bits `fill_pc`/`image_response_pc`, whose source updates/clear agree.
438−64−5=369. No declared counter disappears, no source register is dead, and all
other declared sequential bit positions remain. See
`optimization-disposition.json` and the exact `proc/opt-netlist.json` files.

Observed optimized primitive sequential types across the hierarchy are
44`$sdffe`,4`$dffe` and1`$sdff` (vector cells, not49one-bit physical flops).
The model outputs expose active/lookahead state and counters; the synthesis keeps
that interface, including debug visibility. These outputs alias internal state,
not separate debug copies. No hypothetical top-level pruning is assumed; a
later wrapper/interface change would need a new source identity and count.

## Missing support and report boundary

This source has an experimental direct loader and policy/status registers. It
does not implement the complete G1 framed host parser/CRC/atomic commit/replies,
host staging, protocol/host CDC, reset-release and asynchronous selection/safety
path, qualified input front-end, clock/reset tree, or a physically qualified
independent watchdog. Their absent storage/logic is **not zero system cost**.
The listed107support bits cover only what exists in this snapshot.

No source/constant/active ASIC configuration was changed, no archived CPU source
was used, and no architecture winner or G2 acceptance is claimed. User scope is
research findings: this report records the B64 guardrail mismatch and stops;
it does not redesign B64, weaken the budget, or attempt to solve the rest of G2.
