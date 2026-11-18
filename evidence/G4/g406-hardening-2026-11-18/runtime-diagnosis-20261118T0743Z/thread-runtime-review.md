# G4.06 versus G3.06 thread/runtime review

Read-only investigation at 2026-11-18T07:48:02.565233+00:00. No git, process signals, job launches, configuration changes, or writes outside this report were performed. Scope: the two named `c128/runs/phys-01` runs, live PID 679060, and the owner repository's installed LibreLane CLI/source.

## Conclusion

**The current router is working, not proven stuck. Both runs have the same invalid `-threads None` behavior and are effectively single-core. This is not evidence of newly lost G4.06 parallelism.** G4.06 takes about 2.6 times as long in several comparable stages. The live host is running near **900 MHz** with energy preference `power`, which is a strong explanation to investigate; reference CPU frequency was not recorded, so causation is not proven. The current netlist also differs from reference.

## Exact runtime evidence

Paths:
- Current: `/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/runs/phys-01`
- Reference: `/home/dev/protocol-emulator-asic-g3-physical/g306-integrated-20261115/c128/runs/phys-01`

Both `44-openroad-detailedrouting/COMMANDS` contain `openroad -exit -threads None -no_splash -metrics ...` and the same script store path `/nix/store/6a08ghhhzl5a07nr0ly762yh1ah6m5bj-python3-3.13.13-env/lib/python3.13/site-packages/librelane/scripts/openroad/drt.tcl`.
Both routing logs begin `[WARNING ORD-0032] Invalid thread number specification: None.` Both flow logs say `OpenROAD will use None threads`.

From `44-openroad-detailedrouting/openroad-detailedrouting.log`, initial route before any antenna reroute:

| Stage | G3.06 CPU / elapsed | G4.06 CPU / elapsed | Elapsed ratio |
|---|---|---|---|
| Pin access | 00:10:27 / 00:10:27 | 00:27:14 / 00:27:16 | 2.61 |
| Guide processing | 00:00:01 / 00:00:01 | 00:00:03 / 00:00:03 | small stage |
| Track assignment | 00:00:28 / 00:00:28 | 00:01:14 / 00:01:14 | 2.64 |
| Optimization iteration 0 | 00:39:35 / 00:39:36 | latest progress elapsed 01:43:06 | 2.60 |

G4.06 latest routing log at inspection: `Completing 100% with 16650 violations`, `elapsed time = 01:43:06`, then `[INFO DRT-0199] Number of violations = 22069.` It has not yet emitted the iteration's final CPU/elapsed line or `Start 1st optimization iteration` in this file. Thus “at iteration 1” is a human count or different observation, not that exact log marker. G3.06 iteration 0 finished with 22430 violations; subsequent iterations took 34:42, 33:15, 12:06, then short cleanup iterations. G3.06 initial complete detail-route total was CPU 02:01:40 / elapsed 02:01:43; the full step including two antenna reroutes took `runtime.txt` 03:08:09.378.

Reference `openroad-detailedrouting.process_stats.json`:
- CPU user 03:07:54.590; system 00:00:09.839; elapsed 03:08:09.184.
- Average CPU 99.96115585645487%; average OS threads 1.9999111016286182; peak threads 2.
- A transient peak CPU value of 199.3% does not overturn the full-step average of one CPU core.

Current `/proc/679060`:
- Executable command `/nix/store/ipzwvbwjwa2vwf80pwdvdv8pvvhf410d-openroad-2026-02-17/bin/openroad -exit -threads None ... drt.tcl`.
- State `R (running)`; two OS threads: main 679060 running, 679062 sleeping; allowed CPUs `0-7`; RSS 1891192 kB at first sample.
- User CPU ticks increased from 836813 to 841525 between samples (~47 CPU seconds); system ticks 599 to 600. This is real computation despite sparse log output.
- Container cgroup `cpu.max = max 100000`; `nr_throttled = 0`, `throttled_usec = 0`; effective cpuset `0-7`; CPU pressure avg10/60/300 all 0.00; OOM counters zero. No container quota throttle was observed.
- `/proc/cpuinfo` sampled all eight logical CPUs at about 900 MHz, model Intel Core i5-10300H @ 2.50GHz. CPU0 cpufreq: current 900024 kHz, min 800000, max 4500000; governor `powersave`, energy-performance preference `power`. Intel pstate active, max_perf_pct 100, no_turbo 0. This is a live snapshot, not proof of the entire job's frequency or thermal history.

## Thread setting and installed CLI

Dependency checks used the actual owner repository `/home/dev/protocol-emulator-asic/scripts/run-tool.sh`, which activates its `.venv`. The qwen worktree has no `.venv/bin/activate`; attempting its wrapper failed immediately and ran no flow.

Owner command `scripts/run-tool.sh python -m librelane --help` succeeded. Thread/process option is **`-j, --jobs INTEGER`**, help: “The maximum number of threads or processes that can be used by LibreLane.” Default reported 8. No `--max-threads` option appeared.

Installed owner source `/home/dev/protocol-emulator-asic/.venv/lib/python3.11/site-packages/librelane/steps/openroad.py`:
- Lines 295–299 define `OPENROAD_THREADS` as optional int, default None; deprecated names `DRT_THREADS`, `ROUTING_CORES`.
- Line 519 is exactly `threads = str(self.config["OPENROAD_THREADS"]) or str(_get_process_limit())`.
- Because `str(None)` is the nonempty string `"None"`, the intended process-limit fallback never executes for an unset value. This explains the generated invalid argument.
- `flows/cli.py:136–144` jobs callback sets `ThreadPoolExecutor(max_workers=value)`; lines 473–479 register `-j/--jobs`. It does not repair the OpenROAD stringification bug.
- `common/misc.py:425–426` reads `_OPENLANE_MAX_CORES` or CPU count, not `MAX_THREADS`.

Both `resolved.json` and DRT `config.json` have `OPENROAD_THREADS: null`; resolved other thread variables `STA_THREADS`, `KLAYOUT_XOR_THREADS`, `KLAYOUT_DRC_THREADS` are also null. **Neither resolved object contains a `MAX_THREADS` key**; neither contains one in meta. Live router environment has no THREAD/MAX_ variable in the inspected filter. Do not call `dict.get("MAX_THREADS") == None` a resolved explicit null: the key is absent.

**Is it a one-thread fallback?** Observationally yes: invalid input leaves effective routing at approximately one CPU core in both runs, with a second sleeping/support OS thread. We did not inspect OpenROAD's C++ parser/default implementation or query the live Tcl interpreter, so the precise internal fallback assignment is not independently proven. Host-installed LibreLane code explains argument construction; direct container package reads through `/proc/.../root` were unavailable at the store path. Matching generated commands and warning lines prove the actual container behavior.

## Were the launch/flow identities identical?

At the evidence level inspected, the **flow and thread identities match**:
- Both launch logs explicitly say `Starting a new run of the 'Classic' flow`.
- Both resolved meta objects exactly match: `{"version": 1, "flow": null, "substituting_steps": null, "step": null, "librelane_version": "3.1.0.dev3"}`. `flow: null` alone is not proof of no flow or of an alternative flow: the launch logs identify Classic.
- The resolved configuration differs only in `DESIGN_DIR`, `FP_DEF_TEMPLATE`, `PNR_SDC_FILE`, `SIGNOFF_SDC_FILE`, `VERILOG_FILES`, all run-location paths. Input `config.json` and `user_config.json` text match exactly.
- DRT script store path matches; both launch warnings point to the same LibreLane source line 520.
- Current live parent argv is `python3 -m librelane --manual-pdk -p ihp-sg13cmos5l --run-tag phys-01 --overwrite <current/config.json> <current/user_config.json>`; there is no explicit `-j`/OpenROAD thread override. Full original reference launch argv/container digest was not recovered, so byte-identical outer shell launch cannot be claimed. Reference log paths are relative `runs/phys-01`, current paths are relative to a different launch working directory.

**The physical inputs are not identical.** Of the seven matching named RTL files, only `g303_nibble_host.sv` differs by SHA-256: B17 changes STATUS from selected run_ticks slices to full contiguous run_ticks; B16 changes rejection CRC handling for READ_RX. The route logs show 69 vs 79 unique instance patterns, 376 vs 425 pins, 390211 vs 391574 guides. Therefore runtime cannot be attributed solely to environment by an exact-workload comparison. Nonetheless the consistent ~2.6x timing factor across several stages and live low frequency are stronger clues than a new thread regression.

## Safe recommendations

**Current job:** leave PID 679060 and its container alone. There is active CPU progress, no reported fatal error, and no observed cgroup throttle. Do not edit config, attempt to change in-process thread count, kill/restart, or launch a competitor. Monitor CPU-time deltas plus routing percentage/violation and stage markers; quiet intervals alone are not a hang criterion. There is no reliable finish-time estimate from this sample. If performance needs attention now, ask the host owner to review power/thermal policy first; any power-policy change requires explicit approval and recording because it changes the runtime conditions.

**Later jobs:** explicitly set a validated positive integer `OPENROAD_THREADS` rather than relying on unset fallback in this installed version; set `-j/--jobs` for flow concurrency as appropriate, but do not assume jobs alone fixes OpenROAD threads. Select a modest value after checking available physical cores, memory, and deterministic-result requirements; no numeric setting was changed or recommended as universally correct here. Alternatively fix/upgrade the None handling in a controlled tool version, then validate the generated command and absence of ORD-0032 in a separate test. Record launch argv, tool/image identities, effective thread settings, CPU frequency/power state, and process stats. Treat any rethreaded run as a new experiment, not a silent continuation or a like-for-like runtime comparison.

Limitations: no reference CPU-frequency history, no direct OpenROAD parser/default-source verification, no full original reference launch argv/image recovery, and no claim of final routing closure from an in-flight observation. No assumptions or constants were silently changed.
