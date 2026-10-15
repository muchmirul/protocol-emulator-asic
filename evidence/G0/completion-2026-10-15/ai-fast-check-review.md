# G0 read-only check review — 2026-10-15

Reviewer: separate AI assistant, supporting explicitly permitted D07 self-review. This is not independent human approval or certification. Scope: G0.04 implementation/evidence and current G0.01/.02/.06 documentation. No physical run, test rerun, repository change, dependency installation, commit, remote operation or push was performed. Only this `/tmp` report was written. Current official counter physical run remains pending and is **not assessed as passed**.

## Conclusion

**Recorded G0.04 positive/negative acceptance evidence is supported by actual source, XML and native execution artifacts.** The command performs real Icarus syntax, container Verilator lint, and installed ChipSim/cocotb simulation. Failed assertions propagate nonzero through native make, ChipSim and the wrapper. No compile/missing-tool failure is being mislabeled mutation detection. G0.01/.02 docs now distinguish historical adder snapshots from the current counter. G0.06 freeze is consistent and suitably limited to 6x4. No physical or full G0 approval follows from these findings.

## Actual source-to-result checks

Reviewed `scripts/check.sh`, `scripts/check.py`, `scripts/run-tool.sh`, `docs/g004-local-check.md`, `/tmp/g004-result.md`, both `g004-{positive,negative}-2026-10-15` directories, mutant source, mutation/provenance records, and bundle records/objects.

| Evidence | Positive | Isolated +2 mutant |
| --- | --- | --- |
| Retained top-level exit file | 0 | 1 |
| Icarus / Verilator status | 0 / 0 | 0 / 0 |
| Native execution.json make code | 0 | 2 |
| ChipSim run/check command codes | 0 / 0 | 1 / 1 |
| Terminal job / readiness | completed / true | failed / false |
| Actual XML cases | 2, no failure/error/skip | Same 2, 2 AssertionErrors, no skip |
| Whole check duration | 3.150 s | 3.173 s |
| Export / verify command codes | 0 / 0 | 0 / 0 |

XML names are `test_count_and_wraparound` and `test_synchronous_reset_and_restart`. Both negative XML failures say `after rising edge: expected output 1, got 2`; their file paths point into the corresponding fresh job workspace. Read the actual workspace RTL/tb/test/Makefile and compared bytes against each captured project snapshot: all four match for each run. Recomputed all six snapshot hashes from bytes: all match summary records. Current normal RTL and all current test/config inputs match the positive snapshot. Current three check-wrapper hashes match both recorded runs.

A direct RTL diff has exactly one changed line:

```diff
-      count <= count + 8'd1;
+      count <= count + 8'd2;
```

Everything else among declared inputs, including tests, testbench, Makefile, manifest and lock, is byte-identical across runs. Tests use external wrapper pins and integer edge indices; they do not read internal counter state. Original normal RTL SHA-256 is `3be1b6e0dbebd27bb550249f50e9344d2b538f16de46737bb0d5f3861467a22e`; mutant is `fe325412e361e8b62a9cecf3b6960fa223366d068de8e8e59999f8ee52769584`.

Positive job `53036270-03f4-43a5-b6c1-1627518ecb10`, run `fea8fa02e12d9532073f09c8c2228fdc6bfc0b17aafd010ac5a3b0ec6cf28f1d`.
Negative job `3e709f05-ef5d-4f0d-aae7-e67bcbda8a67`, run `ce375c0b9a6425561f62c243df7e12d612ade524f05acaeb9b8463ad0dcbf895`.

Read both archived run records: target `simulation`, required tests/outputs checks resolved, positive tests pass and negative tests fail. Rehashed all 11 objects in each bundle: every filename equals its content SHA-256. Both actual VCD hashes exist as bundle objects. Exported waveforms therefore survive ignored `*.vcd` and hidden live-workspace exclusions. Existing `artifact verify` logs also report verified=true. This auditor did not rerun the verifier.

## Implementation and scope

Shell wrappers use `exec`, so Python nonzero is not swallowed. Python requires terminal completed/ready, zero run/check status, actual nonempty testcase set and no failure/error/skip. Syntax/lint/doctor/version/export/verify failures fail the command. Existing output directories are rejected, and `--no-reuse` plus isolated newly created snapshots avoids stale success. Timeout/accepted-but-nonterminal jobs fail and retain job identity. No physical task is invoked.

The implementation is a small purpose-specific runner, not an excessive framework. Fixed regression/task/top/RTL assumptions are declared in docs and appropriate for this fixture. No need to generalize manifests, add polling machinery, broaden lint waivers, build 8x4, or add protocol/formal/GLS obligations to this local task. The 30,000 ms wait is an operational choice, not a hardware constant. Sole `DECLFILENAME` waiver is justified by Tiny Tapeout naming; other Verilator `--Wall` warnings remain fatal.

### Small findings / minimal disposition

1. **Low, fail-closed gap:** `scripts/check.py:130-138` exports/verifies only inside `if run_id:`. Documentation says missing evidence is failure, but a hypothetical completed/ready zero-exit payload without `job.run` would bypass that requirement. Actual installed-tool evidence has run IDs and both bundles, so this does not invalidate recorded acceptance. Smallest fix if code is touched: require a nonempty `job["run"]` before export/verify; no new abstraction needed. Any script edit changes its recorded hash and should receive fresh positive/negative evidence rather than relabeling old summaries.
2. **Editorial:** `docs/g004-local-check.md:86-87` says “ready for human review”; `/tmp/g004-result.md` similarly says not human approval. This is a valid limit, not a human-only blocker. Under supplied D07, explicitly labelled AI-assisted self-review is allowed. Final disposition should not incorrectly require outside human attendance. Current `g007-flow-review.md` correctly declares self-review and no outside approval.
3. **Freeze wording:** `docs/g006-allocation.md` says “with byte copies in frozen-inputs/.” The four actual frozen copies (info, generated/source config, dependency lock) match live files, while RTL and wrapper are hash-recorded rather than copied there. This is sufficient with physical run inputs, but “configuration byte copies” is more exact if polishing prose; do not duplicate another manifest system.

## Tools, versions and provenance

Both run version logs report Python 3.11.16, Icarus/vvp 12.0, cocotb 2.0.1, GNU Make 4.3, Docker 29.1.3 and Verilator 5.046. Exact tool paths/hashes and image inspection are retained. Verilator runs in existing digest-pinned image `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a`, with read-only snapshot, no network and no pull. The wrapper hashes alone are not confused with Icarus native binaries: separate native provenance records actual binaries/plugins; recomputed all 37 native-file hashes and all match. ChipSim identity here is its captured launcher hash and run/export records, not a claim that every transitive source/dependency is frozen. Cocotb's compile-time Python banner distinction is already explained in provenance docs.

## G0.01/.02/.06 documentation assessment

`build-baseline.md` separates original development-environment observations and NOT RUN physical scope from later current counter evidence. It retains official rule source/date, 20 h/week prior user confirmation and arithmetic-only capacity forecast. No new capacity confirmation, exact deadline time, or final submission form is fabricated. `scaffold-provenance.md` clearly labels original toolchain/scaffold hashes as historical adder snapshots, current RTL as locally authored counter, template license/attribution retained, PDK/dependencies separately licensed, local-only restriction and stale origin not authorization. Current chosen top/source paths are consistent. Final release identity and complete transitive CI pinning are later release work, not invented G0 blockers.

`g006-allocation.md` and `allocation-freeze.json` agree: official published 6x4 CMOS5L, no 8x4 permission/build claimed, Metal4 unchanged, 8 state bits/no SRAM, no future memory/protocol capacity qualified. Captured announcement indeed says 6x4 and only possible 8x4 expansion. Recomputed all six freeze hashes (RTL/config/generated config/info/requirements/wrapper): all match current files. Four frozen configuration copies are byte-identical. The physical 20 ns constraint is explicitly not the 10 us simulation clock or measured silicon speed. No hardware constant was changed by this review.

Current-counter physical acceptance requires parent's final matching-input full-flow/precheck report. Prior renamed-adder pass is correctly excluded. Final GDS must be compared against the primary streamout used by concurrently started precheck before claiming that precheck covers final output. Parent-provided post-route STA numbers are not audited here and do not establish full physical pass while MagicDRC/precheck remain running.

Assumptions: parent-provided task/D07 scope is authoritative; Notion updates and physical disposition belong to parent. This report is assistance to permitted self-review, not independent certification.

## Follow-up closure — reviewed script reruns

Parent implemented the minimal missing-run-ID fix. Read-only source diff confirms only `if run_id:` was replaced by explicit missing-ID RuntimeError and unconditional required export/verify. The RuntimeError is caught by the existing failure handler; missing run ID can no longer reach PASS.

Inspected `g004-reviewed-positive-2026-10-15` and `g004-reviewed-negative-2026-10-15`: current three script hashes match each summary, all six snapshot hashes match actual bytes, and actual job workspace RTL/tb/test/Makefile match their snapshots. Sole cross-run input difference remains +1 to +2 RTL; normal RTL remains unchanged. Actual XML positive has two clean cases; negative has same two real `expected output 1, got 2` AssertionErrors. Native make codes are 0/2, ChipSim run/check codes 0/1, top-level retained exit files 0/1; jobs completed/ready and failed/not-ready respectively. Both export and verification commands exit zero, verify logs say true, and every exported object rehashes correctly. Positive run `0e888794433c54709e65472e418e705830695071ce9e33c93dde9e284383688f`; negative run `f879f33fea47b195f8e564c6e692aab1696c538774d03aa1344cea320e958117`.

**Recommendation 1 closed.** New rerun evidence qualifies the updated script; original evidence remains historical. No new RTL/physical-input change and no physical/full-G0 verdict from this closure. Auditor ran no jobs and changed only this /tmp report.

## Counter precheck-only audit — 2026-10-15 (full hardening pending)

Read `counter-physical/precheck-result.json`, `precheck-inputs.json`, actual `precheck-reports/results.xml`, three raw KLayout XML reports, results.md and precheck.log. XML contains exactly **9 testcases, zero failure/error/skip nodes**: pin-label overlap, CMOS5L DRC, zero area, KLayout checks, pin, boundary, layer, cell name and analog pin checks. Each raw KLayout XML has zero item entries. Log names the current counter GDS/LEF, 6x4 DEF, `ihp-sg13cmos5l`, and chosen top; ends `Precheck passed` and timed command exit status **0**. Wall time 12:03.09 agrees with recorded 723.102 s. This is actual completed precheck evidence, not acceptance-only status.

Rehashed layout bytes: GDS `12904522aabd6253bf0b357dca7cde43c2a65419c72679da7ded5b00c702ecc4`; LEF `c9ec8e4ff1cd3f482c0c3bb45c41fb904bffa6e76c5f1295d38dfdc6db359530`. Both match precheck-inputs and precheck-result. Existing split-runtime wrapper executes official Python checks in isolated precheck venv, with Nix-pinned CLIs in Docker; not native CI nix-shell. Reused reference-work directory lies under a historical date, but current log GDS path, current copied reports and explicit current hashes distinguish this new run from historical adder evidence.

**Supported conclusion: pinned precheck passed on the archived current counter primary KLayout streamout plus matching LEF.** Full hardening/MagicDRC remains running. Do not call G0.05/full physical/G0 passed. Parent must compare final primary GDS **and LEF** to these exact hashes before reusing this precheck result; if bytes differ, rerun affected checks or establish explicit equivalence evidence rather than assume identity. No XOR-equivalence claim exists.

### Warning draft scope

`warning-dispositions-draft.md` appropriately remains provisional, distinguishes generic 20 ns SDC from protocol/silicon timing, defers actual routing/Magic/antenna/disconnected-pin verdicts, states unsupported LEF attributes are not waived violations, and excludes external electrical/IR and two-stream XOR qualification. Its three-corner setup/hold figures match archived post-route summary and metrics: zero reported violations; worst overall setup 14.558859 ns and hold 0.221757 ns. Reg-to-reg setup is N/A (Infinity sentinel in metrics), so do not relabel the finite overall setup slack as a finite reg-to-reg result or characterized Fmax. Preserve these limits.

Small finalization edits recommended, not new flow changes: mark standalone precheck complete for the exact hashes while full flow remains pending; disposition existing deprecation warnings (`FP_PDN_*`, `FP_IO_*`) as retained upstream config requiring no guessed rename mid-run; mention DEF-template power/ground Bterms ignored by that application step and Magic CIF factor-5 unit conversion messages with final connectivity/geometry checks still required. Neither warning alone establishes an error, but they should not disappear from the final warning account. No tooling/constants changed and no jobs run by this auditor.

## STA N/A/clock-header diagnosis — read-only follow-up

Concrete reporting causes were inferable. Read current `runs/wokwi/55-openroad-stapostpnr` reports/env/COMMANDS, routed netlist/SDC in `52-openroad-fillinsertion`, actual selected typical PDK Liberty, and local LibreLane Tcl. One short no-network/no-pull Docker **cat-only inspection** retrieved the exact `corner.tcl` path named by COMMANDS from the pinned existing image; it byte-matches local Tcl after whitespace trimming. No EDA/test/physical job or source change ran.

1. **Clock header is an upstream display bug, confirmed in actual pinned-container Tcl.** `scripts/openroad/sta/corner.tcl:364-385` initializes `is_propagated` to “no” but, when `[get_property $clock is_propagated]` is true, incorrectly assigns `is_virtual` “yes” instead. This exactly explains `Virtual: yes / Propagated: no`. Sources still name the real `clk` input. Written SDC has `create_clock ... [get_ports {clk}]` and `set_propagated_clock [get_clocks {clk}]`. Nonzero clock-tree latency and detailed capture/launch buffer paths corroborate actual propagated analysis; empty unpropagated.rpt also agrees. Do not infer ideal/virtual-clock analysis from this buggy header.

2. **Setup reg-to-reg N/A is consistent with endpoint-unique summary selection, not absent registers or missing setup arcs.** Tcl:327-340 initializes `worst_r2r_setup_slack` to `1e30`, obtains `find_timing_paths -unique_paths_to_endpoint -path_delay max ...`, then filters those returned paths by `get_path_kind == reg-reg`. In all three actual `max.rpt` files there are 16 selected paths: all eight DFF-D endpoints have worst setup from `rst_n`, and the other eight paths are DFF→`uo_out`. Therefore no reg→reg path survives the endpoint-unique set even though those paths exist. The r2r-specific accumulator stays at its sentinel and is emitted/displayed as inf/N/A. At typical corner the worst reset-input→DFF setup slack is 15.003651 ns; reset gets the generic 4 ns external delay. The hold query does select reg→reg paths, which is why that summary is finite.

3. **Structural/library checks do not show missing timing coverage.** Routed netlist has eight `sg13cmos5l_dfrbpq_1` instances `_54_` through `_61_` with D/Q feedback logic and CTS CLK nets. Selected actual `sg13cmos5l_stdcell_typ_1p20V_25C.lib` contains rising-edge CLK→Q timing and D `setup_rising`/`hold_rising` constraints related to CLK. Detailed hold paths show the feedback; setup report contains library setup times. `checks.rpt` check_setup section reports no no-clock/unconstrained-endpoint issue. No missing-library/physical-clock failure is indicated by the N/A.

**Final wording:** zero reported setup/hold violations across the three available corners under the retained generic 20 ns SDC; overall worst slacks as previously stated. Reg-to-reg setup summary is N/A because endpoint-unique path selection is dominated by reset-input paths, not proof of absent sequential paths. Exact finite reg-to-reg setup slack was not separately extracted. The two misleading clock-header fields are a confirmed upstream reporting typo. No flow patch/rebuild is needed solely to fix display for G0 fixture scope, and no protocol external-timing or characterized Fmax claim is made. If later architecture timing depends on finite r2r slack, query reg→reg endpoints directly in that later timing task. This diagnosis does not approve currently pending full hardening.

### Exact pinned Tcl citation

Source file used by all three STA COMMANDS entries, inspected read-only inside pinned image `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a`:

`/nix/store/6a08ghhhzl5a07nr0ly762yh1ah6m5bj-python3-3.13.13-env/lib/python3.13/site-packages/librelane/scripts/openroad/sta/corner.tcl`

Clock-header defect (lines 375–385):

```tcl
    if { [get_property $clock is_virtual] } {
        set is_virtual "yes"
    }
    if { [get_property $clock is_propagated] } {
        set is_virtual "yes"
    }
    puts "Clock: [get_property $clock name]"
    puts "Sources: $source_names"
    puts "Generated: $is_generated"
    puts "Virtual: $is_virtual"
    puts "Propagated: $is_propagated"
```

Reg-to-reg setup accumulator (lines 327–340):

```tcl
set worst_r2r_setup_slack 1e30
set setup_paths [find_timing_paths -unique_paths_to_endpoint -path_delay max -sort_by_slack -group_path_count $max_violator_count -slack_max $worst_r2r_setup_slack]
foreach path $setup_paths {
    set start_pin [get_property $path startpoint]
    set end_pin [get_property $path endpoint]
    set kind "[get_path_kind $start_pin $end_pin]"
    set slack [get_property $path slack]

    if { "$kind" == "reg-reg" } {
        set slack [get_property $path slack]
        if { $slack < $worst_r2r_setup_slack } {
            set worst_r2r_setup_slack $slack
        }
    }
}
```

Cross-check citations: `runs/wokwi/55-openroad-stapostpnr/COMMANDS`; each corner's `max.rpt`, `min.rpt`, `clock.rpt`, `checks.rpt`, `violator_list.rpt`, and empty `unpropagated.rpt`; `runs/wokwi/52-openroad-fillinsertion/tt_um_muchmirul_js_challenge.{sdc,nl.v}`; actual `/home/dev/opt/asic-tools/pdk/ihp-sg13cmos5l/libs.ref/sg13cmos5l_stdcell/lib/sg13cmos5l_stdcell_typ_1p20V_25C.lib`, cell `sg13cmos5l_dfrbpq_1`, pin D setup/hold constraints. Parent owns archival `timing-interpretation.md`; this audit recommends no tool patch for G0.

## FINAL counter physical audit — completed 2026-10-15 10:00:07 UTC

This dated final section **supersedes earlier pending physical statements**, which were accurate at those earlier observations. Read-only inspection only for this follow-up; no extra jobs, EDA commands, edits to project, installation, remote operations or push.

### G0.05 acceptance recommendation: PASS, fixture-flow scope

Actual harden.log ends `Flow complete`, `Classic - Stage 80 ... 80/80`, finish 10:00:07 UTC and `/usr/bin/time` **Exit status: 0**. Wall time **27:11.40** agrees to displayed precision with build-result **1631.413 s**. Flow log independently reaches final save/manufacturability. This is a completed official Tiny Tapeout/LibreLane CMOS5L flow, not launch acceptance. Final resolved config retains process `ihp-sg13cmos5l`, 6x4 DIE_AREA `[0,0,1289.28,710.64]`, Metal4 maximum, primary streamout KLayout and 20 ns clock constraint. Final commit metadata identifies support-tools d66cf179 and design input commit `6f22d96445b39cd1219c078c23bcadcef41b12ae`. Rehashed all six declared physical input files: still match run-inputs. Current counter, not previous adder, is the qualified fixture.

Actual archived `final/metrics.json` equals live final metrics byte-for-byte. Its values are Magic DRC **0**, LVS errors/device/net/property/unmatched counts **0**, route DRC **0**, antenna violating nets/pins **0**, critical disconnected pins **0**, ordinary disconnected pins **17**, supply-grid violations **0**. Magic DRC raw log says full DRC, “No errors found,” COUNT 0; raw drc.magic.rpt also COUNT 0. Netgen raw report ends “Cell pin lists are equivalent,” device classes equivalent, “Final result: Circuits match uniquely.” Stage checker logs and final harden log corroborate DRC/LVS/timing acceptance. The 17 ordinary disconnected inputs are the fixture's ignored ena/ui_in/uio_in (also listed explicitly as unannotated in timing reports); they are not hidden critical-pin errors. Counter has eight sequential cells, three clock buffers and repaired hold paths, not a protocol implementation.

### Final artifact ↔ precheck identity closed

Direct byte comparison of live `runs/wokwi/final/gds/tt_um_muchmirul_js_challenge.gds` and archived `layout/...gds` is equal; SHA-256 **12904522aabd6253bf0b357dca7cde43c2a65419c72679da7ded5b00c702ecc4**, 4,191,270 bytes. Live final LEF and archive also byte-equal; SHA-256 **c9ec8e4ff1cd3f482c0c3bb45c41fb904bffa6e76c5f1295d38dfdc6db359530**. These match both original precheck input/result hashes, so completed 9/9 pinned precheck covers exact final primary GDS+LEF despite starting before full flow finished. Previously inspected raw precheck XML/log evidence remains valid. Every archived file under `final/` (metrics JSON/CSV, commit metadata, netlist, SDC, render) also byte-matches corresponding live final artifact. No unproven XOR equivalence is needed or claimed: in-flow KLayout DRC/XOR and EQY are explicitly upstream-disabled; standalone pinned CMOS5L KLayout checks supply the required precheck, while no formal equivalence claim is made.

### Runtime and memory evidence

`container-memory.json` has **318** samples. Recomputed maximum kernel_peak_bytes is **2,025,123,840 bytes** (~**1.886 GiB**), matching its peak and build-result. Last sample is **10:00:03.885618 UTC**, about 3.1 seconds before 10:00:07 finish. Kernel cgroup-v2 memory.peak captures all earlier interval peaks rather than merely sampled instantaneous RSS, but final unsampled seconds after last read could exceed the highest captured value. Thus say **highest captured kernel peak**, not guaranteed absolute final peak. It includes container processes/cache and excludes host wrapper, desktop, and separate precheck container. Timed wrapper RSS **124,544 KiB** is independently confirmed in harden.log and must not be reported as EDA peak. Reported caveat is honest and adequate for recording this local fixture run; no overall machine/protocol-design memory guarantee follows.

### Timing/warnings scope and small editorial cleanup

Final metrics preserve overall setup **14.558859419 ns** and hold **0.221756592 ns**, zero reported setup/hold violations in the three available corners under generic SDC. Earlier detailed diagnosis of clock-header typo and endpoint-unique r2r N/A remains controlling: no invented finite r2r setup slack, complete sequential timing signoff, Fmax, protocol/electrical/IR or silicon claim. Standard-cell/setup model and propagated CTS path evidence were inspected above.

Final warning dispositions cover generic SDC, thread-default warning, unsupported LEF enclosure attributes, skipped wire-length threshold check, IR source-location limit, ordinary unused inputs, upstream-disabled KLayout/XOR/EQY, deprecated names, ignored template power Bterms and Magic unit conversion. Required checks were not waived and final raw results settle DRC/LVS. Minor prose only: old bullets still say “Final success still must be checked” and “final ... must be checked,” despite final results below; replace those stale future-tense clauses with recorded final zero-error checks. `precheck-result.json.scope` and `run-inputs.json.runtime_status` retain launch-time pending/running wording; treat as historical stage records, explicitly superseded by build-result rather than silently mistaking them for current state. They do not contradict actual completed evidence when dated scope is clear. No engineering/physical blocker found.

**Disposition:** G0.05 current counter CMOS5L 6x4 physical-build/precheck task acceptance is supported. G0 gate decision remains parent's explicitly labelled D07 self-review and final artifact/criteria report; this assistant's read-only audit is AI assistance, not independent human certification. No protocols, memory architecture, GLS, formal equivalence, electrical characterization or silicon release is qualified.

## Final report/review content acceptance — follow-up

Read `docs/g0-completion-report.md`, `docs/g007-flow-review.md`, README and docs/info, task-acceptance JSON, current physical README and warning dispositions. The physical numbers, raw results, identity chain, scoped timing and measured-memory caveats agree with reviewed evidence. No unsupported physical/timing claim found. Warning future-tense cleanup and immutable launch-record explanation now resolve earlier small editorial issues.

Capacity correction: parent's fetched task estimates sum G0 **13h**, not earlier stated 15h. Parent updated both final documents to remaining **204−13=191h**, ~**251h** gross and ~**60h** nominal margin. Reviewer independently verifies October15→January11 is **88days**, 20h/week→**251.4286h**, minus191→**60.4286h**; reviewer does not have archived individual task-estimate pages in this local evidence and therefore accepts 13h sum only subject to parent's fetched-page verification. Earlier 189h/62h message is superseded. Estimates are not a levelled schedule or fresh capacity confirmation. Task acceptance text in archive matches scoped final claims. D07 self-review and separate AI role are explicit; no independent human certification is implied.

Completion manifest was still being generated at this inspection; its hash bindings and final Notion state/readback are pending final parent reconciliation before gate/goal closure. No engineering blocker in final content. Wording polish only: table's “independent AI audits” can use “separate AI audits” to match front-matter terminology.

## Terminal manifest audit — 212/212 PASS

Reread stable on-disk `completion-manifest.json` after parent regenerated it. Rehashed **all 212** declared `source_and_artifact_sha256` entries directly; every file exists and **all 212 match**, with no mismatches. The earlier report-only mismatch is closed. Current final report hash is **6e49118a22d11690928ac4a6e3b95ecbf142517d9f3b48648111322862d7b9a4**; latest report uses “separate AI audits.” Manifest snapshot SHA-256 is **fcde8997768e6084509d6320ee575bf2a98172097d1b5918c9ec8e9084f74ecb**. Full physical/source evidence remains unchanged and bound. Raw metrics.csv contains182CRLF lines; preserving exact tool-generated evidence bytes is appropriate rather than normalizing to satisfy whitespace checks.

New manifest-bound capacity-calibration.json archives per-task estimates **2+2+2+2+3+1+1=13h**, attributed to fetched Notion task Estimate fields. Independent arithmetic verifies13h G0,204−13=191remaining,251.4286gross−191=60.4286nominal margin. This closes local estimate-data omission; original fetched-page source remains parent's responsibility. No engineering or evidence-integrity blocker remains in reviewed content/manifest. Final Notion readback and gate/goal state transition remain parent's separate terminal step. Scope remains counter-fixture CMOS5L6x4 flow only, with explicit self-review and no independent human certification.
