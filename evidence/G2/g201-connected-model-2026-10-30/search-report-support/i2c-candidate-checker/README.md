# Independent I2C checker and causal peer — research harness component

2026-10-30. **Checker/fixture self-tests only. No loaded candidate pass, full G2 acceptance, analog qualification or circuit implementation claim.** Current authority: sibling `notion-start.json`; G1 approval/workloads/reset-recovery unchanged. No archived controller, DUT code, reset implementation or Notion was changed. The tiny controller tasks in the peer self-test are stimulus for testing the peer, not candidate evidence.

## Files and executed evidence

- `source/i2c_trace_checker.py`: independent integer-picosecond threshold-event checker.
- `source/check_json_trace.py`: runnable JSON CLI; exit0 means performed checks passed, exit1 means a recorded violation. Always inspect `not_established` and coverage.
- `source/i2c_threshold_recorder.sv`: observation-only native SV recorder; configurable two distinct pins among eight. Consumes physical-model `below30`/`above70` flags, not DUT state or expected schedules. It does not generate an analog waveform.
- `tests/test_trace_checker.py`: **18 passed** through project `.venv/bin/python`; both modes, all period references, full16-byte write, combined/final NACK, valid address/data NACK, negative timing/size/address/order cases, explicit stretch ownership, exact timeout edges. Log: `checker-tests-01.log`.
- `fixtures/synthetic-*.json`: hand-authored checker fixtures, not DUT traces. Saved CLI results: valid Fast write passes performed checks; 2800ns no-stretch period rejects `PERIOD_MAX`.
- `tests/threshold_recorder_tb.sv`: recorder-only native-SV smoke test on SCLpin6/SDApin2. Six expected timestamped crossings matched; `recorder-check-result.json` and compile/run logs. No protocol/DUT claim.
- `peer/`: independent causal open-drain peer, native self-test, README and logs. **Seven native SV cases passed:** write ACK/capture, read ACK/final NACK, combined repeated START/read with causal stretch, address mismatch NACK, configured address NACK, write-byte NACK, and fixture reset canceling stretch. Its self-tests are separate from threshold waveform checking; the complete peer→candidate→threshold model→checker chain has **not** run.

## Actual threshold API

```
Crossing(time_ps:int, line="scl"|"sda", direction="rise"|"fall", threshold=30|70)
Trace(crossings:tuple, start_ps:int, end_ps:int, initial_scl=1, initial_sda=1)
Profile(mode="fast"|"standard", period_reference="F30"|"F70"|"R70")
check_trace(trace, profile=Profile(), stretches=None, timers=None,
            expected=None, require_terminal_stop=True) -> Result
```

Events must be timestamp-ordered complete monotonic transitions. Rise is30→70; fall is70→30. Initial levels must be stable known levels. Indeterminate-band reversals/incomplete pulses are rejected as unsupported trace format rather than guessed. Capture must cover initial/terminal bus-free time. Times use integerps; rate-floor comparison uses integer cross multiplication, avoiding rounded2631.579ns acceptance. The default F30 reference is a **checker convention**, not a new G1 decision. Select/document the reference explicitly; run all relevant references when their waveform shape varies.

Checks use `LOW=R30−precedingF30`, `HIGH=nextF70−R70`, data setup before R30, START hold SDAfall30→SCLfall70, repeated-START setup SCLrise70→SDAfall70, STOP setup SCLrise70→SDArise30, busfree STOP-SDArise70→START-SDAfall70. Data changes must be wholly inside confirmed SCL-low. Full wire bytes/ACKs are decoded from completed SCL clocks; an uncompleted special-phase rise before STOP/reSTART is not a data clock. Expected data/ACKs come from the workload, never a DUT-generated schedule. Independent shape checks still reject reserved addresses, oversize transfers, continued-after-NACK and missing final-read NACK even if expectations mistakenly request them.

The pulse/edge/setup limits are approved G1 selected values, including rise20..200ns/fall15..150ns. No numerical contract changed. The per-period counterexample test expands one fall25→150ns: F70 timing alone still fits while F30 produces2725/2475ns and rejects. Thus this harness does **not** quietly turn the conditional52/32-tick construction into a universal pass for independently varying output/edge delays.

## Stretch and timeout evidence are separate

`stretches=None` means ownership is unknown: the checker does not infer target stretching from a long SCL-low interval. It leaves the no-stretch rate floor/data-valid exemptions unestablished. `stretches=()` is an explicit fixture/driver-monitor assertion of no target-added stretching. `stretches_from_drivers(DriveSample(...), end_ps)` derives target-added time only when target pulls low and controller releases; concurrent controller-low time is excluded. Sources should observe external OE/driver behavior, not internal scheduling intentions. Explicit intervals permit ≤1ms per event and ≤50ms total. Only intersecting periods receive the rate-floor exemption; minimum period, pulse minima and setup remain checked.

`TimerWindow(kind,start_tick,end_tick,result)` optionally consumes independent monitor observations for `scl_wait`, `bus_acquisition` (22000ticks) and `run` (2000000ticks). Timeout must occur exactly at the limit; normal completion at expiry rejects. These monitor assertions do not prove watchdog hardware independence, STOP/reset priority, output cancellation, release-to-observation latency, or acquisition within1ms. Those cannot be reconstructed from threshold crossings alone and require later independent integration checks. Physical source frequency/ppm evidence is external to tick counting.

## Run in the project environment

```sh
cd /home/dev/protocol-emulator-asic
.venv/bin/python -m unittest discover -s /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/i2c-candidate-checker/tests -v
.venv/bin/python /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/i2c-candidate-checker/source/check_json_trace.py /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/i2c-candidate-checker/fixtures/synthetic-valid-fast-write.json
.venv/bin/python /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/i2c-candidate-checker/source/check_json_trace.py /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/i2c-candidate-checker/fixtures/synthetic-invalid-slow-period.json
```

The last command is expected to exit1. JSON schema is the dataclass fields above plus optional `profile`, `expected` (segments of `values` and wire `ack_bits`,0=ACK1=NACK), `stretches`, `timers`, and `require_terminal_stop`. Recorder JSONL crossings can be placed in that envelope with independently declared initial/end time and expected bytes. A monitor must not fabricate missing30/70 crossings from one ideal Boolean edge; use a disclosed conditional threshold model or measurement. Native SV compilation uses project `scripts/run-tool.sh iverilog -g2012`; see peer README for its exact command.

## Explicit limits / next use

The nominal digital peer has no analog voltage, hysteresis, metastability or ≤50ns filtering proof. The threshold recorder observes supplied flags, not actual silicon. No automatic threshold-delay model or unconstrained output-delay universal claim is included. The earlier `fast-i2c-observation-feasibility.md` remains the timing feasibility authority for this research: conditional delay/correlation assumptions must be qualified, not relabeled requirements.

This first checker validates complete finite successful or NACK-terminated traces. It is not an arbitrary malformed-bus decoder; short analog spikes that reverse within the indeterminate band need a richer analog trace/filter test. Missing clock/data phases, expected contents, timer evidence and coverage must be inspected rather than treating `ok=True` alone as acceptance. Completion deadline, all lifecycle faults, frontend spike immunity, target Standard-mode stretching-release1250ns obligation, and full independent physical qualification remain unestablished. No further implementation is implied by this research component.
