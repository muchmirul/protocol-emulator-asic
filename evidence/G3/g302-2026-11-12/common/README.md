# G3.01 common test harness

Generic C128 operation-test harness for the G3.01 suite. DUT is
`g2_c128 #(.IMAGE_BYTES(256))` with the G2.04 candidate-C RTL (frozen copies in
`dut/`, provenance: work repo `examples/g2-connected-model/`, commit 33d7a99).
Host drives the DUT through the external interface only — **no backdoor
memory initialization** (G3.05 constraint applied to the whole suite).

## Flow (one case = one JSON file)

`run_case.py CASE.json [OUTDIR]` does: assemble (or raw image) -> generate
TB -> `iverilog -g2012` -> `vvp +IMAGE=image.hex` -> independent check of the
TERMINAL line (and CAP/RXREAD/PEER lines when used) -> `verdict.json`.
Exit 0 = pass. `run_dir.py CASEDIR` runs every `*.json` in a directory and
writes `summary.json` / `summary.md`.

## Case spec (see gen_tb.py docstring for the full list)

- `rows`: assemble.py row list (kinds SCALAR/PHASE/BYTE; every row needs
  `kind`, `next`, `alt`; SCALAR needs `op`, `stamp` plus operands) —
  OR `image_bytes`: raw little-endian image bytes (bypasses the assembler;
  use for decode-level illegal rows the assembler cannot express).
- `tx_count`, `tx_pattern`, `rx_capacity`, `entry_row`
- `initial_value` / `initial_oe` / `drive_allow` / `open_drain` ("0x.." or int)
- `host_script`: list of steps (default: clear -> begin_load -> image_we ->
  [tx_we] -> seal -> arm -> start). Extra ops: `dual_image_tx` (one cycle),
  `stop`, `begin_abort`, `clear_abort`.
- `host_events`: during-run host actions: {"at": tick, "action":
  "stop"|"begin_load"|"clear"}.
- `tb_events`: TB-side raw-pin forcing for WAIT/observed tests: {"at": tick,
  "pin": 0-7, "value": 0/1, "oe": 0/1, "until": tick|0}. Only force pins the
  DUT does not drive.
- `peer`: "i2c100" enables the behavioral I2C slave (SCL=pin0, SDA=pin1,
  ACK, CAP/START/STOP prints) for wire checks.
- `rx_read`: N -> read back N RX bytes after terminal (RXREAD prints).
- `ticks_bound`: wait-loop bound (default 20000).
- `assembler_reject`: true -> the case passes iff assemble.py raises
  (assembler-level legality points).

## expect fields (checker)

`done`, `fault`, `reason` ("0xNN" or list of allowed), `tx`, `rx`,
`ticks` (exact), `ticks_max`, `caps` (peer CAP bytes in order), `caps_count`,
`rxdata` (RXREAD bytes in order), `peer_starts`, `peer_stops`.

## Timing model (verified: 19 ticks per row fetch)

- DUT samples host commands on posedge; TB pulses one negedge-to-negedge
  (G2.04 pattern). `t` in host_events/tb_events counts running ticks and
  tracks the DUT `run_ticks` within +/-1; calibrate with a dry run for
  exact-tick tests (WAIT N>0, TABS).
- TERMINAL is always printed (never fatal); the checker judges.
- Fault reason = minimum hex code among active conditions (see
  docs/architecture-spec-v1.0-draft.md section 7).

## Environment notes

- `iverilog -g2012`; iverilog has no `break` in while loops.
- Re-runs are safe: stale `image.*` are removed before assembly.
- VCD per case: `trace.vcd` in the case dir (git-ignored; SHA-256 recorded in
  verdict.json).
