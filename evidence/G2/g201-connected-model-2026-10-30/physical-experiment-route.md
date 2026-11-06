# Future model-derived memory/control experiment: official CMOS5L route

Prepared 2026-10-30. **Read-only preparation, not G2.05 execution or acceptance.**
No model/RTL/configuration edit, simulation, synthesis, route, G0 rerun, precheck,
download or installation was performed. Only short version/status probes and
installed-file/GDS-view inspection ran. No design or budget constant changed.

## Decision and prerequisites

Use the pinned Tiny Tapeout CMOS5L-generated input configuration and pinned
LibreLane Classic flow, in a new directory outside the active repository.
First synthesize reviewed 128-byte and 256-byte **writable** store/control
variants. Physically test the riskiest useful variant, including its interface
and support costs. Do not start with a generic ORFS flow or the archived CPU.

The 2026-10-30 Notion snapshot (`notion-start.json`, theses, G2, G2.05) requires
review of the relevant connected hardware model before implementing this
experiment. G2.05 requires actual memory latency, mapped cost, and SRAM
power/geometry/timing evidence if used. Models/mappings and the memory/fetch
contract are not supplied by this preparation. The task is still Backlog in
that snapshot. No architecture, memory, ISA or clock capability is selected.

Minimum inputs before a useful build:

1. Versioned reviewed SystemVerilog block/path model and its control/load data;
   explicit widths/depths, ports, edge/latency/read-during-write behavior,
   write granularity, hold/validity, reset/STOP/fault priority, bandwidth/stalls.
2. Corresponding synthesizable RTL (or the same suitable artifact), exact source
   list, top wrapper and checked model-to-RTL identity/correspondence. The wrapper
   must exercise writable and observable storage so synthesis cannot collapse it
   into constants. No hardwired per-protocol ROM substituted for a loadable store.
3. Independent functional/negative checks for load, readback, fetch, conflicts,
   uninitialized/invalid image, interruption and overflow; required timing/path
   endpoints. A TT-pin experiment adapter is costed separately, not mistaken for
   a final host interface or a zero-cost external scheduler.
4. A manifest of model, RTL, data, checker, constraints, config, macro views and
   tool hashes; unit and composition cost boundaries. Preserve failed runs.
5. Reviewed initial timing constraints. G1 comparison is 20 MHz nominal +/-100
   ppm (50 ns nominal), while frozen G0 `CLOCK_PERIOD` is 20 ns. Record an
   experiment-only 20→50 ns override if selected; never silently reinterpret
   G0 or infer Fmax. Check the fast clock-period bound (49.9950005 ns), uncertainty,
   input/output delay, slew/load and real setup/hold endpoints explicitly.
   A bare 50 ns generic SDC is not the G1 external timing contract.

## Reproducible pinned base, verified available

| Input | Identity |
|---|---|
| Official template history | `b86a2a781484bcab7ba522dc5de540086695a430` |
| GDS action | `3412659307918422f3f0727917cf9b499aaca588` |
| `tt` support/precheck checkout | `d66cf179e7bc4d296362ab7e2e3b344dc3c4f665` |
| PDK | `ihp-sg13cmos5l`, `2bbec755dc67ca3db0261c3d6163e15735d66710` |
| PDK root | `/home/dev/opt/asic-tools/pdk` |
| LibreLane | `3.1.0.dev3` |
| Image | `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` |
| Runtime wrapper | `/home/dev/protocol-emulator-asic/scripts/run-tool.sh` |
| Wrapper SHA-256 | `ead345e548090d0d6df3460aabc2cc199b70cbbd6923fdcb941e112b1848c6db` |

Current PDK and `tt` tracked status were clean. Git HEADs, image digest and
container startup matched. Project-runtime probes found Python 3.11.16,
LibreLane 3.1.0.dev3; container Yosys 0.66, OpenROAD
`dcf36133a369abc8f3c5e5738cd4d82e4903c0e0`, Verilator 5.046, KLayout 0.30.9.
The port-check frontend is separately `yowasp-yosys` 0.55; do not confuse it with
the container synthesis Yosys. Host KLayout Python 0.29.12 read four macro GDS
layer inventories; that is neither DRC nor the pinned precheck CLI.

Frozen config sources:
`evidence/G0/completion-2026-10-15/frozen-inputs/src/{config,user_config}.json`
and `.../frozen-inputs/info.yaml`.
Keep 6x4, die `0 0 1289.28 710.64`, template
`tt/tech/ihp-sg13cmos5l/def/tt_block_6x4_pgvdd.def`, `RT_MAX_LAYER=Metal4`,
`PL_TARGET_DENSITY_PCT=60`, `VDD_PIN=VPWR`, `GND_PIN=VGND`.
Do not copy the old run's fully resolved config: it embeds historical paths.
The 40% whole-system screening objective is separate from placement density.

Successful historical evidence is the **counter** input commit
`6f22d96445b39cd1219c078c23bcadcef41b12ae`, 80 stages and 9/9 prechecks,
not any proposed memory/controller. The current restored counter is not a
candidate. See `docs/g0-completion-report.md` and
`evidence/G0/completion-2026-10-15/counter-physical/`.

## Concrete isolated input and command plan — NOT RUN

Choose a fresh directory per implementation/size/revision, for example
`/home/dev/protocol-emulator-asic-g2-physical/<review-id>/ff128` and `ff256`.
The following is a **future setup recipe**, not an existing prepared RTL build.
Use Python file operations; never symlink a writable source/config/run directory
back to active `src`, `runs` or G0 evidence.

```python
from pathlib import Path
import json, shutil
R = Path('/home/dev/protocol-emulator-asic')
W = Path('/home/dev/protocol-emulator-asic-g2-physical/<review-id>/ff128')
W.mkdir(parents=True, exist_ok=False)  # refuse to reuse evidence
(W/'src').mkdir()
(W/'constraints').mkdir()
(W/'runs/synth').mkdir(parents=True)
(W/'runs/physical').mkdir(parents=True)
F = R/'evidence/G0/completion-2026-10-15/frozen-inputs'
shutil.copy2(F/'src/config.json', W/'src/config.json')
shutil.copy2(F/'info.yaml', W/'info.yaml')
shutil.copytree(R/'tt/tech/ihp-sg13cmos5l', W/'tt/tech/ihp-sg13cmos5l')
# Now stage ONLY the reviewed model-derived RTL and exact dependency files.
# Edit this NEW info.yaml: chosen experiment top, exact source files, 6x4,
# intended comparison clock metadata and truthful experimental pin roles.
# Stage the reviewed implementation/signoff SDCs under W/constraints.
```

`run-tool.sh` always changes to the active project root. Therefore `cd W` before
calling it is NOT sufficient. Use `env --chdir=W` after the wrapper. This also
avoids a real pinned-tool trap: `tt/project.py:create_merged_config()` uses
relative `src/config`/`src/user_config` paths even with `--project-dir` supplied.

Commands below use `W` as the chosen **absolute** directory and `R` as the active
repository path. Expand them as literal arguments from Python orchestration.

```sh
# Future only: generates user_config and config_merged in W, not active src.
R/scripts/run-tool.sh env --chdir=W python R/tt/tt_tool.py   --project-dir W --ihp --create-user-config
```

Inspect generated `DESIGN_NAME`, exact `VERILOG_FILES`, 6x4 DEF and Metal4. Add
only reviewed experiment changes in **W/src/config.json** (for example the
explicit clock constraint and `PNR_SDC_FILE`/`SIGNOFF_SDC_FILE`; synthesis SDC
support is `SYNTH_SDC_FILE`). For all `dir::` paths the design directory is
`W/src`; e.g. `dir::../constraints/pnr.sdc`. Re-run the same generation command
and hash the final `src/config_merged.json`. User config overrides base config;
do not hand-edit the generated merge then lose the edits on regeneration.

Run the same official backend as `tt --harden`, but stop at supported stage
boundaries and use separate immutable run directories:

```sh
# Synthesis plus netlist/SDC/macro checks and pre-placement STA.
/usr/bin/time -v R/scripts/run-tool.sh env --chdir=W python -m librelane   --docker-mount W --docker-no-tty --dockerized   --pdk-root /home/dev/opt/asic-tools/pdk   --pdk ihp-sg13cmos5l --manual-pdk   --run-tag g205-synth --force-run-dir W/runs/synth   --to OpenROAD.STAPrePNR W/src/config_merged.json

# Only after reviewing synthesis and independent checks: risky variant full flow.
/usr/bin/time -v R/scripts/run-tool.sh env --chdir=W python -m librelane   --docker-mount W --docker-no-tty --dockerized   --pdk-root /home/dev/opt/asic-tools/pdk   --pdk ihp-sg13cmos5l --manual-pdk   --run-tag g205-physical --force-run-dir W/runs/physical   W/src/config_merged.json
```

The host CLI confirms `--to`; installed Classic contains
`Yosys.Synthesis`, synthesis checkers, `OpenROAD.CheckSDCFiles`,
`OpenROAD.CheckMacroInstances`, `OpenROAD.STAPrePNR`, and the full physical
sequence. `--force-run-dir` is a hidden official flag used by pinned `tt`;
its directory must already exist. No generic-flow substitution is proposed.
Capture command stdout/stderr, native exit, timing and container memory data
into W; run one physical job at a time until its demand is known. Do not use
`--overwrite` or delete a failed run. Repeated attempts get fresh directories.

Why not blindly `tt_tool.py --harden` in a scratch tree? The pinned method deletes
`runs/wokwi` before each run and expects a local Git repository, first remote,
and Git-aware `W/tt` for metadata. The direct pinned Classic command above uses
its actual generated configuration and backend while allowing bounded stages
and preserved failures. If exact `tt --harden` provenance packaging is wanted,
create a local-only versioned scratch repo and local pinned `tt` checkout first;
keep a local-path provenance remote only. No fetch/download or public remote is
needed. No original G0 run should be invoked.

## Installed storage alternatives, not selected hardware

The standard-cell path is immediately available for a future experiment:
`reg/logic` arrays with modeled write-enable and read mux/register behavior map
to CMOS5L cells. Installed LibreLane `scripts/pyosys/synthesize.py` performs
`memory -nomap`, then `memory_map` to standard cells: inferred RAM does **not**
automatically select an IHP SRAM. Compare exact writable 128x8 (1024 data bits)
and 256x8 (2048 data bits), with the actual fetch width/latency. Flop, mux,
write-decode, output-register, clock/reset and routing cost must be measured.
An extra read port or wider row is not free. Initial-array reset can change the
implementation greatly; validity masking versus bulk reset needs model review.
Latch stores are a separate timing/reset methodology, not a free substitute.

Actual SRAM views are also installed. CMOS5L
`libs.ref/sg13cmos5l_sram` is an official symlink to
`ihp-sg13g2/libs.ref/sg13g2_sram` in the **same pinned PDK checkout**. This is not
proof of unsupported 7-metal use: the following particular macros' docs say
M4 maximum; their inspected LEFs and GDS layer inventories are consistent with
M1–M4 and CMOS5L's layer map. It is still not integrated physical qualification.

| Installed macro | Logical option | LEF width x height (um); footprint only | Support implications |
|---|---|---|---|
| `RM_IHPSG13_1P_64x16_c2` | 128B, 64x16, 1 port | 236.8 x 64.36; 15,240.448 um² | Word writes, no bit mask. Byte-oriented loader needs packing or explicit RMW; byte read selection/response lane state. |
| Two instances of that 64x16 macro | 256B, banked 128x16 | 30,480.896 um² sum before halos | Bank select/latency/return mux and second power connection; not automatically two-port memory. |
| `RM_IHPSG13_1P_256x8_c3_bm_bist` | 256B, 256x8, 1 port; or 128B logical restriction | 236.8 x 74.1; 17,546.88 um² | Direct byte width, bit mask/BIST tie-offs. Using half still pays full macro area; remaining storage is not free capacity for other lifetimes. |
| `RM_IHPSG13_2P_256x8_c2_bm_bist` | 256B, two ports | 278.51 x 136.97; 38,147.5147 um² | Additional clocks, controls, collision rules/ownership; use only if reviewed concurrency needs it. |
| `RM_IHPSG13_2P_64x32_c2` | 256B, 64x32, two ports | 702.83 x 74.87; 52,620.8821 um² | Wide-word loader packing/RMW, lane selection and no internal conflict handling. |

All four distinct macros have nonempty `.lef`, `.gds`, `.cdl`, `.v`, `.txt`
and typ/slow/fast `.lib` views. These areas are **LEF arithmetic**, not mapped
controller/system costs, measured placement area or usable capacity proof.
No native 128x8 macro was found in this installed SRAM view set.

### Macro integration input checklist and remaining blockers

- Use an explicit instance in reviewed RTL plus `MACROS` entries (module name,
  `gds`, `lef`, `lib` corner patterns, and exact `instances` location/orientation)
  in the isolated base config. `EXTRA_LIBS` indiscriminately loads at all corners;
  do **not** put all three macro corners there. The installed `Macro` schema
  supports `vh`/`nl` and `spice`; a matching Liberty can supply synthesis
  blackboxing. Behavioral SRAM arrays must not accidentally be synthesized as
  flops as well. Verify retained macro instance and non-blackboxed timing arcs.
- Functional simulation must compile the macro's `.v` plus the matching common
  `RM_IHPSG13_1P_core_behavioral.v` or
  `RM_IHPSG13_1P_core_behavioral_bm_bist.v` (or corresponding 2P ideal core), with
  `FUNCTIONAL`. Without that define the model
  uses timing-check delayed signals; placeholders are not characterized timing.
  Validate model old-state semantics against the chosen wrapper/checker.
- Docs describe one-cycle synchronous access. Inputs are sampled on positive
  edge, output appears after clock-to-output, not before the request edge.
  MEN=0 holds/no operation; MEN=1, REN/WEN=11 is write-through. Explicitly reject
  unsupported overlaps. There is no bulk-reset input; external image validity
  and safe reload are mandatory. `A_DLY` (and B_DLY) must be tied to 1.
- Bit-mask core says BM bit=1 writes that bit. Tie BIST disabled and all unused
  BIST inputs deterministically if unused. If BIST mode changes, docs prohibit
  read/write for one cycle before and after. Do not count BIST mux inputs as a
  second independent operational port.
- Timing views are typ 1.20V/25C, slow 1.08V/125C, **fast 1.32V/-55C**. Official
  stdcell fast corner is **-40C**. No matching macro -40C Liberty was found.
  Typ and slow can be keyed to matching official corner IDs; a fast mixed-
  temperature screening run must be labeled as such and justified, not silently
  relabeled as a uniform -40C signoff. Qualified corner policy is unresolved.
- Datasheets' representative worst-corner rising clock-to-output is 5.05 ns
  (64x16), 5.03 ns (1P 256x8), 5.05 ns (2P 256x8), 5.28 ns (2P 64x32).
  These are supplied table values, **not** this design's STA, full memory latency
  or Fmax. Use actual Liberty setup/hold, minimum pulse, slew/load and routed
  address/data/return paths. No 20 MHz guarantee follows from those numbers.
- Power is not one pin: LEF has `VDD!`, `VDDARRAY!`, `VSS!`; Liberty pg pins omit
  `!`; the supplied functional Verilog omits power ports. Resolve name mapping,
  powered netlist and extracted/CDL agreement explicitly. Connect both support
  and array supply to the intended qualified domain, not just one. Official
  `PDN_MACRO_CONNECTIONS` takes instance regex, VDD/GND nets, VDD/GND pin names;
  inspect resulting global connections and power-grid violations, including
  both supply pins. Mere file presence does not establish correct power.
- Account for macro placement, halo, obstructions and access under fixed 6x4,
  Metal4 signal routing and inherited PDN. Macro power pins occupy Metal4; the
  baseline PDK allows TopMetal1 PDN, while project `FP_PDN_MULTILAYER=0` remains
  inherited. A connected legal macro PDN has not been demonstrated. Do not
  raise signal routing layers or change PDN/footprint silently to force a fit.
- Provide CDL/SPICE through the supported extra-model path and test the actual
  Magic extraction/Netgen LVS route. PDK SRAM-aware support exists, but no SRAM
  LVS or whole-macro DRC/precheck was run here. Confirm each view corresponds to
  the same macro, instance/bit names and revision before reliance.

This makes SRAM a **real available experiment option, still unqualified**, not
an absent technology and not an approved capacity shortcut.

## Whole-system costs and timing evidence to collect

Raw G1 storage remains 1280/2304 bits for program128/256 + TX16 + RX16;
with up to 48B host staging it is 1664/2688 bits before other state. Include
loader/parser/CRC, validity/length/status, fetch address and return staging,
row/bank/byte muxes, control decode/dispatch, timing comparisons, watchdog,
STOP/reset release, output/OE policy and CDC. Count the modeled sharing proof,
not presumed reused bytes. Separate fixture-adapter and production support.
Macro footprint/halo/reservations subtract once from usable core, then compare
all non-filler standard-cell area with `0.40*(Acore-Amacro-Areserved)`.

Collect synthesis `stat`/post-DFF reports, memory mapping and cell classes,
unmapped/latch/driver checks, actual endpoint latency, and pre/post-route
memory-address→capture/control paths plus input-observe→decision→effect paths.
Retain `resolved.json`, step configs/states, final netlist/SDCs/SPEFs, all corner
STA reports (not only typical checkers), unconstrained paths, setup/hold,
clock pulse/transition/load, routing/antenna/power/disconnection checks,
Magic DRC/LVS and separately prechecked matching GDS/LEF hashes. Defaults have
some checks disabled; name skipped XOR/equivalence/in-flow KLayout checks.
No pad/board electrical qualification or protocol timing is established by an
internal memory microbenchmark. Independent protocol/model checks remain needed.

## Separate precheck route: current isolation blocker

Do not run the preserved `run-precheck-reference.sh` as-is. It writes reports
and temporaries under G0 evidence. Its exact Nix CLI container
`tt-precheck-protocol-emulator-asic-20261014` is currently **stopped**, exit137,
`OOMKilled=false`. Its mounts allow writes only inside the old setup evidence.
The stopped state is not a new precheck failure and not proof its binaries are
unavailable. Dedicated host precheck Python 3.11.16 still starts.

For a future precheck, preserve the old runtime and create a new isolated one:

1. Copy pinned `tt/precheck` source and required sibling `tt/tech` tree into a
   scratch location in W; preserve source hashes. Reports are relative to the
   copied Python script's directory, not only cwd. Copy tool-path text files and
   wrapper templates; update **copies only** to a new container name/W paths.
2. Locally snapshot the stopped container's existing Nix filesystem (no network
   or install) if authorized, then launch a new container with `/home/dev` read-
   only and W read-write. Example future commands:

```sh
R/scripts/run-tool.sh docker commit tt-precheck-protocol-emulator-asic-20261014   g205-precheck-local:<review-id>
R/scripts/run-tool.sh docker run -d --pull=never --network=none   --name g205-precheck-<review-id> -v /home/dev:/home/dev:ro -v W:W:rw   --entrypoint tail g205-precheck-local:<review-id> -f /dev/null
```

3. Preserve new image/container identity. Run copied wrappers' version probes;
   they must yield official Nix KLayout **0.30.4** and Magic **8.3.568**, not the
   base-image 0.30.9/8.3.674. Keep the historical wrapper's container-internal
   UID/GID drop so host reports remain owned by dev. This relocation is not yet
   validated. If binaries/mounts fail, stop and record the blocker; do not install
   replacements or claim equivalence.
4. Put GDS and same-stem LEF under W with W/info.yaml as ancestor. Set PDK/root,
   copied-wrapper PATH, `TMPDIR=W/tmp`, and `PYTHONDONTWRITEBYTECODE=1`; run the
   host pinned Python from W's copied `tt/precheck` cwd:

```sh
/home/dev/opt/asic-tools/precheck-protocol-emulator-asic-venv/bin/python   precheck.py --gds W/runs/physical/final/gds/<top>.gds --tech ihp-sg13cmos5l
```

Supply these environment variables through `run-tool.sh env --chdir=...` or a
new isolated wrapper, not by editing G0. Check XML, named checks and hashes, not
only process exit. This is the preserved split host/Nix-container method, not
an assertion that hosted CI has run.

## Time, machine and evidence limits

Historical tiny-counter flow: 1631.4 s hardening; 723.1 s precheck. Highest
sampled container memory peak 2,025,123,840 bytes with the original final-seconds
sampling caveat. These are not forecasts for 1024–2688 storage bits/control.
No memory synthesis/route time, area, power, slack or Fmax measured here.
Current short host probes: 15 GiB total RAM, 8.3 GiB available, 4 GiB unused swap;
122 GiB filesystem available. Shared desktop load can change these values.
Do not treat these as a scheduling or memory guarantee. G2.05's Notion estimate
is 6 hands-on hours; it is not measured effort or approval of a longer run.

Sources: AGENTS.md; docs/g1-approval.md, workflow-separation.md,
resource-budgets.md, g006-allocation.md, g0-completion-report.md;
current authority snapshot; pinned tt/project.py, tt/tt_tool.py and
LibreLane installed CLI/config/Classic/synthesis code; installed macro views.
Exact local readiness outputs: `physical-route-probes.json`.
Selected input/macro-view SHA-256 inventory: `physical-route-input-hashes.json`.

**Open before launch:** reviewed block/model and correspondence; frozen experiment
inputs/constraints; explicit cost boundary. **Additional before SRAM reliance:**
corner policy, power/name/PDN integration, macro placement and full checks.
**Additional before precheck:** isolated pinned-runtime relocation validation.
No G0/G1 or active RTL/configuration was modified; all stated setup/build commands
above remain a plan.
