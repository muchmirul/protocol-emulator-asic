# C128 resident expectations and artifact checker

Status: preregistered specification-only sources, no native run or HDL result. No DUT/model/production assembler was imported by this author. Initial six-scalar evidence is a separate old hardware revision, not resident coverage. Root GO remains required for native execution.

`check_resident.py MANIFEST --case CASE.json --output RESULT.json` checks fixed finite edge ledgers. It is not a state-transition model: every accepted event is an exact preregistered edge set and every stored-state expectation is an immutable edge/change list. It reuses frozen `ac-execution-independent/check_trace.py` (590ef2675d6bd745d76d6f641c0c8ef70e2e31990f031af17287fefb7e81ff83) only for Checks, numeric/four-state parsing, paired-envelope/continuity and VCD joins. `broad/check_common.py` owns common manifest/provenance joins; its scalar semantic functions are not called. `fields.py` packs fields only, without behavior.

Required standard artifacts are the generic API's program/config/profile/expectations/schema/image_bin/image_hex/image_rows/image_metadata/trace/vcd/native_log/compile_log/cost/tool_identity. The complete selected case JSON may be shared as config/expectations/case. Program is separately frozen via case-relative path. Artifact schema is this frozen100-field trace schema; passive native102 fields gate_wait_limit19/wait_reason1 may be additionally recorded. The schema retains all common79 keys/widths, callbacks and continuity and adds only C fields. Source snapshots must bind own checker/tests/fields/schema/case/program, common checker/tests/helper, and adopted child ledger where named, plus native sources. Readiness requires immutable snapshots and recorded tool identity, commands/exits/logs before execution; mere preregistration is not readiness.

All cases use public preloads, two clear edges, ordered image/TX bytes, seal/ARM then START globaledge=committedbytes+TXextent+6. PC is a byte address. RUN decision tick1 follows START0; request1 -> sixteen reads2..17 -> assembly3..18 -> first OLD-held action19. Retire p -> request p+1 -> action p+19. Capture uses fixture.run_edges actual clock edges after START even if a terminal happens earlier, then4 terminal-tail edges and16 actual offRUN RX reads addresses0..15. run_ticks freezes on terminal, physical observation ordinal continues. Child terminal+32 is normalized by run_edges=terminal+12 plus20 tail/drain; it is not a hidden retiming. All terminal tails check no new accepted effects, pending cancellation, ordinary state hold, output release, committed prefix and VCD/callback completeness.

## Finite planned coverage

- `byte-nine-paths`: 240 committed bytes in256B, all nine legal BYTE structural paths including PUSH-only/no-drive/literal/TX/collect and DIR1; fixed automatic request/response/consume/snapshot/commit and offRUN five FF prefix bytes. Other resident cases use128B.
- `c_phase_old_a6_repeat2_old_f_tail`: old A6 endpoint DRIVE1 + Shift4D, immediate repeat from old4D -> Driven0/Shift9B, F captures and old-F tail, unconditional exit pin/detach, true ALT.
- `c_origin*`: delayed ORIGIN1 recognition/offset0/stamp once, ORIGIN0offset0 miss even false, earlier miss vetoes later equality, event/end equality success, false end faults strictly next edge. Disabled255 offsets have no deadlines.
- `gate-origin1-already-high`: gatedentry does not recognize untilB+1 even initiallytrue, recognition disables later expiry, only one E stamp.
- `gate-expiry-simultaneous-high`: high exactlyB+waitlimit loses to expiry11hex; no entry/capture/stamp acceptance on rejected edge.
- `phase-repeat16-capture`: all16 finite pairs with no ninth destructive shift, immediate phaseentry commands and final oldF tail; no final enter0.
- `phase-tail-observed-early/late`: fixed peer event one edge apart distinguishes old registered tail true/false, unconditional exit.
- `phase-route-conflict`: attach and nonhold command toRoutePin conflicts; old serial state/E/pin transaction vetoes atomically, reason13hex.
- `phase-od-old-source`: saved OD route, same-edge old endpoint DRIVE and oldObserved shift, peerheldlow prevents own-release==high assumption, route detach and actual peer release observed one edge later.
- `c_byte_tx_only*` / `c_byte_push_tx*`: independent nine-case child ledger adoption adds richer mixed-source 3D prefix with laterShift5A, full fixed public peer patterns.
- `rx-prefix-stop-commit`: one FF committed67, secondsnapshot115 cancelled bySTOP116.
- `rx-prefix-run-read-commit` and `rx-prefix-run-read-stop-priority`: RUNrx_re atpendingcommit116 is fault13hex/veto, keeps earlierFF prefix; physicalSTOP wins concurrentnewfault for terminal reason03, with rawhost rejection still visible. These were preregistered after root defect disposition and before corrected native execution.

Common scalar owner separately covers rawFAULT00/01/reserved bits, RUNrx_re ordinary/TXautomaticresponse, initial scalar rerun under corrected hardware, timers/static bounds and common faults. These are not inherited resident pass claims.

## Assumptions and remaining unknowns

Nominal20MHz/50000ps and settled1ps are public fixture assumptions. Actual resolved wires have ideal pullups, peer driven only by fixed absolute timestamps, one clocked Observed register, old consumer inputs. Unknown/X/Z retained; no physical pad/filter/CDC/threshold qualification. Numerical durations/repeat/wait values are loaded stimuli, not changed G1 constants. constants_changed=[]. Whole-system host/reset/conditioning/clock/mapped area/physical cost remain null. No full UART/SPI/I2C mapping, exhaustive cross-product, maximum durations/count timing, all gatecondition inversions, multi-RUN/reload recovery, watchdog2M resident interaction, full host protocol or human acceptance is established. Finite planned tests are not native passes.
