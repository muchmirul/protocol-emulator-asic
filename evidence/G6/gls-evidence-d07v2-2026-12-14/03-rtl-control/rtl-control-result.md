# RTL control result — 6/6 PASS (same acceptance tb, D07-v2 RTL)

Verdict (from `verdicts.json`, `acceptance_tb_rtl_control`): PASS —
"6/6 cases PASS at D07-v2 RTL, 50 ns clock (tb+expectations valid)".

Purpose: validates the testbench and its expectations, so the gate-level T1 FAIL
is an RTL/gate divergence, not a tb defect.

Evidence (all copied into this directory, byte-identical to the run dir):

| file | content |
|---|---|
| `rtl_accept-run.log` (274 B, full) | six `CASE-END <case> errs=0` lines + `ACCEPTANCE COMPLETE` + `$finish` at 13,101,475,000 ps (13.1 ms sim time) |
| `results.xml` | 6 testcases, zero `<failure>` elements |
| `manifest.json` | sha256 pins of the 7 RTL files + tb |

Independent re-verification performed 2026-12-15 while curating this directory
(read-only): all 7 RTL file hashes and the tb hash in `manifest.json` recompute
MATCH against the files in `runs/gls-d07v2-20261214/attempt1/rtl_control/`; the
tb hash `a8ffa3ccb8508c376aba0318eeeef8a99b4659dd997e263f2ae2bb94ac6e935a` also
matches the pristine source
`/home/dev/chipsim-projects/js-challenge-d07v2/test/tb.sv` (the RTL control used
the UNEDITED tb; the gate-level run used `tb_gls.sv` = source + disclosed
xmon instantiation edit).

RTL file pins (from `manifest.json`, re-verified 2026-12-15):

- `g2_ac_pins.sv` `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4`
- `g2_ac_scalar_decode.sv` `a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4`
- `g2_ac_serial_payload.sv` `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84`
- `g2_c128.sv` `c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79`
- `g2_record_fetch.sv` `b06f115ea22895b3866c1ac9104e7158f7fcb5a288d924b05df04a94c5512cc7`
- `g303_nibble_host.sv` `89adb9de0a4b06205a419a6d18447e4efdb6a177172aeb5e2734e851bc2335cf`
- `tt_um_g3_c128_256.v` `d205a9e07bcdcb10cbcb5b8ca8a1858bf57e0c98105be934d1c06a2e6b26a751`

Note: an RTL-level PASS is not a gate-level pass. This control says nothing
about gate-level CASE-3 or any gate-level criterion (see `09-decision-context.md`).
