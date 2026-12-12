# G6.01 constraint inventory — D07-v2 delta (2026-12-12)

**Records only.** Delta of the [2026-12-03 G6.01 constraint draft](../../g601-constraint-inventory-draft-2026-12-03/draft.md)
(SHA-256 `8b24906020d5ee3d96411d02d9399daaf354b9376466914fc04f52da1ee035be`, unchanged) against the
D07-v2 candidate target, after the DISCOVER re-emit one-shot PASS (commit `62ccf8c`, 2026-12-12).
Not a G6.01 closure, not a review record, no gate/status change, no execution. G5.07 owner
acceptance still gates G6 start.

## 1. File-level delta: D07-v2 vs frozen B17 (`baseline-hw-v0.1` / `57c21a7`)

Reference B17 set = the G4.06 `phys-01` flow project source
(`/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/src/`), verified
byte-identical to the G4.07 freeze manifest `rtl_and_reviewed_semantics` set for all 7 files
(2026-12-12 read-only check).

| file | D07-v2 sha256 (first 16) | B17 frozen (first 16) | verdict |
|---|---|---|---|
| g2_ac_pins.sv | `00c2aee19a1d8e23` | `00c2aee19a1d8e23` | IDENTICAL |
| g2_ac_scalar_decode.sv | `a7c3c95166c83d1d` | `a7c3c95166c83d1d` | IDENTICAL |
| g2_ac_serial_payload.sv | `647f631c7a39e278` | `647f631c7a39e278` | IDENTICAL |
| g2_c128.sv | `c36a5bef01152c15` | `1ff81bd578b7334f` | **DIFFERS** |
| g2_record_fetch.sv | `b06f115ea22895b3` | `197b805d23d83472` | **DIFFERS** |
| g303_nibble_host.sv | `89adb9de0a4b0620` | `5d9b29037c153e71` | **DIFFERS** |
| tt_um_g3_c128_256.v | `d205a9e07bcdcb10` | `d205a9e07bcdcb10` | IDENTICAL |

## 2. What changed (unified-diff characterization, 2026-12-12)

**g2_c128.sv (core)** — the D07-v2 candidate core is NOT the frozen B17 core:
- New input `framed_stop`; added to `global_veto`, `terminal_cancel`, and the `fire` veto.
- New `new_fault = reject_now && (running || (!done && !fault && reason==0))`.
- Fetch unit rewiring: `clear_control` replaced by `invalidate_session(stop||framed_stop)`
  and `revoke_execution(new_fault)`.
- STOP path: "The final sampled RUN edge counts toward elapsed cycles, even on STOP"
  (run_ticks edge-counting change at the STOP boundary).

**g2_record_fetch.sv (core)**:
- New ports `invalidate_session`, `revoke_execution`.
- `clear_control || invalidate_session` now resets session state (loading, loaded_count,
  executable_valid, ...).
- On cancel/reject: `revoke_execution` drops `executable_valid` while retaining `loaded_count`
  for diagnosis; ordinary END keeps re-arm capability.

**g303_nibble_host.sv (host)** — the two D-20261210/20261211 fixes:
- LEN wire fix at `:410` (`{3'b0, d_len}` -> `{3'b0, d_len + 5'd1}`).
- DISCOVER `nominal_clock_hz` field fix at `:276` (`8'hD0` -> `8'h2D`), i.e. the runtime
  DISCOVER reply now reports 20,000,000 Hz (wire `00 2d 31 01`, body crc `00e0`) — verified at
  runtime by the 2026-12-12 re-emit one-shot (`runs/discover-reemit-2026-12-11/`, commit `62ccf8c`).

**tt_um_g3_c128_256.v (top wrapper): byte-identical** — the top port list
(ui_in, uo_out, uio_in, uio_out, uio_oe, ena, clk, rst_n), tile allocation (8x4), and every
constraint endpoint are unchanged. All D07-v2 changes are internal to the core/host.

## 3. Constraint-set impact (vs the 2026-12-03 draft)

| draft item | status for D07-v2 | note |
|---|---|---|
| clock port `clk` | **unchanged** | top wrapper identical; SDC default override `CLOCK_PORT=clk` still applies |
| period 49.9950005 ns (20,002,000 Hz) | **unchanged** | now consistent with the corrected DISCOVER `nominal_clock_hz=20,000,000` (screening period is a flow constant, not a device claim) |
| uncertainty 0.5 ns / transition 0.15 ns / derate 5% | **unchanged** | PDK `ihp-sg13cmos5l`, flow identity LibreLane `3.1.0.dev3` (`d109140b8f17…`) unchanged |
| I/O delays 5 ns max / 0 min, driving cell, 6fF load | **unchanged** | same top ports |
| three STA corners (fast 1.32V/-40C, typ 1.20V/25C, slow 1.08V/125C) | **unchanged** | flow config identical |
| base SDC exception list | **unchanged** | `screening.sdc` byte-identical to frozen `78ac1cd6…` (verified 2026-12-12); no false-path/multicycle entries in the base SDC |
| new internal paths (framed_stop, invalidate_session, revoke_execution, STOP run_ticks edge) | **NEW — flow will expose** | internal endpoints; no new constrained I/O; STA must re-verify (not a constraint edit) |
| STOP macro-boundary setup overrun (28/42; worst 36.19862 ns vs 10 ns offered) | **carried open** | G5.03->G6.01 handoff; D07-v2 host diff (LEN+clock constants) does not change the host input budget materially, but the flow run is the arbiter; D06 applies: no transplanted constraints, no hidden paths |
| G4.06 baseline checkpoint (B17) | **not reusable as D07-v2 evidence** | 3 RTL files differ; result sets cannot be combined (2026-12-03 audit §4). Baseline checkpoint satisfies G6 entry ("baseline physical checkpoint already exists") only; a full D07-v2 flow run is required |

## 4. Consequence for G6 execution

- The 2026-12-03 draft constraint inventory remains **structurally valid** for D07-v2
  (top + PDK + flow + corners identical). G6.01 review must re-verify it against the actual
  D07-v2 flow outputs (new internal paths, timing at corners, DRC/LVS/antenna, utilization).
- G6.01 "all intended paths constrained" is an output of the D07-v2 flow run, not of this
  delta. This delta only establishes that the constraint *inputs* are unchanged.
- Toolchain verified present on this host 2026-12-12 (read-only): Docker + pinned image
  `ghcr.io/librelane/librelane:3.1.0.dev3` (`d109140b8f17…`), PDK root `/home/dev/opt/asic-tools/pdk`,
  launcher `run-tool.sh` in the physical repo. Walltime reference: 11h45 (G4.06, single-core
  routing; `OPENROAD_THREADS` workaround noted in the G4.06 report).

## 5. Boundaries

- Read-only analysis; no Notion write, no gate/status change, no flow launch, no install,
  no re-freeze. D07-v2 remains uninstalled. Frozen B17 `57c21a7` unchanged.
- The D07-v2 core changes (framed_stop etc.) were semantically reviewed in G5 (PS/2 corrected
  static rework 21/21, independent review ACCEPT-WITH-NOTES, DISCOVER re-emit one-shot PASS);
  physical/timing verification of those paths is exactly what the G6 flow run provides.
