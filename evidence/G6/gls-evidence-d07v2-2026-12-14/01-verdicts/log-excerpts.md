# GLS verdict log excerpts — verbatim, clearly marked

Source of all excerpts: `/home/dev/protocol-emulator-asic-qwen/runs/gls-d07v2-20261214/attempt1/`
(gitignored local run dir). The FULL `out/gls_accept-run.log` (1,904 bytes, 27 lines) is copied
verbatim into this directory as `01-verdicts/gls_accept-run.log`; the excerpts below are quoted
from it. Nothing is paraphrased inside the quoted blocks.

Time-unit note: the harness uses `timescale 1ns/1ps`, so `$time` prints in ps.
`t=1550000` = 1.55 µs. Clock period 50 ns (tb `always #25 clk = ~clk`).

## 1. T1 `reset_idle_contract` FAIL + X-monitor auto-abort (gate-level GLS)

Verbatim excerpt from `out/gls_accept-run.log` (lines 9–27, end of file):

```
TB-FAIL: reset: RUNNING low
TB-FAIL: reset: ALERT low
CASE-END reset_idle_contract errs=2
XMON-FAIL t=950000 uo=xx010000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1000000 uo=xx010000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1050000 uo=xx010000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1100000 uo=xx010000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1150000 uo=xx010000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1200000 uo=xx010000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1250000 uo=xx010000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1300000 uo=1x100000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1350000 uo=1x101000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1400000 uo=1x100001 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1450000 uo=1x100000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1500000 uo=1x100011 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1550000 uo=1x100000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL: aborting after >20 X events
FATAL: /home/dev/protocol-emulator-asic-qwen/runs/gls-d07v2-20261214/attempt1/harness/xmon_gls.sv:24: xmon
       Time: 1550000  Scope: tb.xmon_i
```

Reading of the excerpt (analysis, not log text):
- `TB-FAIL: reset: RUNNING low` / `TB-FAIL: reset: ALERT low`, `CASE-END reset_idle_contract errs=2`
  = T1 verdict FAIL (RUNNING/ALERT pins X instead of 0 after reset release).
- `XMON-FAIL: aborting after >20 X events` + `FATAL: .../xmon_gls.sv:24: xmon` at
  `Time: 1550000` = the pin-level X-escape monitor auto-aborted the run at t=1.55 µs per the
  plan's evidence contract; the remaining acceptance cases never ran (see `02-not-run-cases.md`).
- The log has NO header/preamble: its first line is `XMON-FAIL t=550000 ...` (the monitor only
  prints on X detection; first pin X at t=550 ns). The runner script's `time` output was not
  captured into this log. Recorded as-is.

Machine-readable verdict of the same run: `out/results.xml` (copied here as
`01-verdicts/gls-results.xml`), verbatim:

```xml
<testsuite name='acceptance'>
<testcase name='reset_idle_contract'><failure message='acceptance check failed; see simulation log'/></testcase>
```

Only `reset_idle_contract` appears — consistent with the abort after case 1.

## 2. Verdict record (verbatim copy of `verdicts.json`)

`01-verdicts/verdicts.json` is a byte-identical copy of the run's `verdicts.json`
(sha256 `8ba61cb1b8bce7c6...` — full hash in MANIFEST.sha256). Key verdict fields, verbatim:

- `reset_idle_probe_gate`: FAIL — "after reset release uo_out[7:6] (ALERT/RUNNING) X; uio_oe X by t~1.2us"
- `T1_reset_idle_contract_gls`: FAIL — "RUNNING/ALERT pins X instead of 0 (2 check errors)"
- `T2_T3_T4_remaining_gls`: NOT-RUN — "run auto-aborted by X-escape monitor at t=1.55us per plan evidence contract"
- `T6_family_gls`: NOT-RUN — "blocked by the same X determinism failure"
- `SDF_subset`: NOT-RUN — "iverilog v12 cannot annotate SDF; timing closure separately covered by STA at 3 corners (G6.03)"
- `acceptance_tb_rtl_control`: PASS — "6/6 cases PASS at D07-v2 RTL, 50 ns clock (tb+expectations valid)"

## 3. Gate-level reset/idle probe (secondary, pre-acceptance)

Verbatim FULL `out/probe-run.log` (343 bytes; copied here as `01-verdicts/probe-run.log`):

```
PROBE-FAIL: H_READY low after reset
PROBE-FAIL: R_VALID high after reset
PROBE-FAIL: RUNNING high after reset
PROBE-FAIL: ALERT high after reset
PROBE-FAIL: uio_oe nonzero after reset
PROBE-DONE errs=5 simtime=900000
/home/dev/protocol-emulator-asic-qwen/runs/gls-d07v2-20261214/attempt1/harness/tb_probe.sv:29: $finish called at 900000 (1ps)
```

## 4. RTL control (contrast; full log in `03-rtl-control/`)

Verbatim FULL `rtl_control/rtl_accept-run.log` (274 bytes):

```
CASE-END reset_idle_contract errs=0
CASE-END framed_crc_reject errs=0
CASE-END load_arm_run_tx errs=0
CASE-END stop_returns_ready errs=0
CASE-END limit_expiry_fault errs=0
CASE-END reinit_after_reset errs=0
ACCEPTANCE COMPLETE
tb.sv:681: $finish called at 13101475000 (1ps)
```

## 5. Partial-function witness (from the same gate-level log)

Verbatim excerpt from `out/gls_accept-run.log` (lines 19–23): during the abort window the
`uo` value changes (`1x100000` -> `1x101000` -> `1x100001` -> `1x100000` -> `1x100011`),
i.e. host response nibbles moved on `uo_out[3:0]` while other pins were X:

```
XMON-FAIL t=1300000 uo=1x100000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1350000 uo=1x101000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1400000 uo=1x100001 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1450000 uo=1x100000 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
XMON-FAIL t=1500000 uo=1x100011 uio_out=xxxxxxxx uio_oe=xxxxxxxx pad=xxxxxxxx
```

The run report interprets this as: the host protocol logic is partially functional at gate
level; the failure is X determinism at the pins, not total functional failure.
