# G5.03 DISCOVER re-emit one-shot (post clock fix) — 2026-12-11

**Authorization: D-20261211** (owner, in-channel 2026-12-11): "DISCOVER re-emit (post clock fix): granted — bounded one-shot, 83c29e6 pattern." One candidate-only attempt in `/home/dev/protocol-emulator-asic-qwen` on the clock-corrected D07-v2 host SHA-256 `89adb9de0a4b06205a419a6d18447e4efdb6a177172aeb5e2734e851bc2335cf`. This grant is independent of G5.07 acceptance (which gates the D07-v2 install, the full G6 execution and G7). Do not test B17, touch hardware, use Glasgow C3 or the combined attempt, edit repository files outside the reserved attempt directory, install, push or move a gate. No automatic retry on an interruption or failure.

## Purpose

The frozen `83c29e6` boundary attempt (pi-durateam job `78399d2f-67b1-44c4-a7bf-ac7a28fea43b`, attempt PASS, 2026-12-10) ran on the pre-clock-fix host `94300d1f…` and disclosed the defective DISCOVER field `nominal_clock_hz = 20,041,728` (wire `00 d0 31 01`). The candidate-only correction (D-20261210 item 6, literal `8'hD0` → `8'h2D`; host now `89adb9de…`) is statically verified: corrected body CRC-16/CCITT-FALSE `0x00e0`, trailer `e0 00` — exactly the [capability-field audit](../g503-cdc-2026-11-21/discover-clock-field/capability-field-audit-2026-12-09.md) prediction. This re-emit is the first runtime attempt on the corrected host: it re-verifies the LEN-fixed boundary behavior (56/42/10 accepted nibbles, three-sample idle tails, no gaps, §4 framing and CRC) and asserts at runtime that the DISCOVER reply is the expected corrected frame — all twelve §5 fields exact, `nominal_clock_hz` = 20,000,000 Hz.

## Mechanics (mirrors the frozen 83c29e6 package)

- The one-shot runner [run_once.sh](run_once.sh) reserves `runs/discover-reemit-2026-12-11` with `mkdir` (never overwrites an earlier attempt, including one interrupted before compile), copies [inputs.sha256](inputs.sha256) (13 pins) into the attempt, verifies it before and after, records one compile (iverilog, 30 s bound, 2 s kill grace), one simulation (vvp +wave, 30 s) and one offline check ([check_reemit.py](check_reemit.py), 30 s) as argv/stdout/stderr/rc per stage, and writes `attempt.rc`. A script rerun cannot recreate or overwrite that attempt directory.
- [commands.json](commands.json) declares exact argv and cwd; [review_receipts.sh](review_receipts.sh) is the supervisor read-only criterion: pin re-verification (13/13 pre/post, pre == post), nonempty artifacts, all stage rcs zero, and a checker re-run against the retained ledger — it launches no simulation.
- [check_reemit.py](check_reemit.py) is the frozen 83c29e6 boundary verification (ledger structure, edge alignment, idle tail, REPLY↔nibble cross-check, §4 framing and CRC via the frozen `check_capture.py`) **plus** the DISCOVER capability-field assertion against the offline-predicted corrected frame (`EXPECTED_DISC` in the checker).
- [test_reemit.py](test_reemit.py) are the offline controls (synthetic ledgers, no simulator): the saved pre-fix frame must FAIL exactly on `nominal_clock_hz`; the corrected frame must PASS.

## Deltas from the frozen 83c29e6 package

| Item | 83c29e6 (2026-12-09/10) | re-emit (2026-12-11) |
|---|---|---|
| host | `94300d1f…` (pre-fix) | `89adb9de…` (clock corrected) |
| attempt dir | `runs/g503-lenfix-wire-boundary-2026-12-09` | `runs/discover-reemit-2026-12-11` |
| pins | 12 | 13 (adds the frozen `check_boundary.py`, now imported) |
| checker | `check_boundary.py` | `check_reemit.py` (superset: + DISCOVER fields) |
| expected DISC clock field | `00 d0 31 01` (disclosed defect) | `00 2d 31 01` (20,000,000 Hz) |
| expected DISC trailer | `d8 9f` | `e0 00` |

Everything else — testbench (byte-identical copy, SHA-256 `cb50be2f…`), request sequence, handshake, bounds, per-stage receipts — is identical to the frozen package.

## Route

One regular pi-durateam MCP job in the ASIC root. The worker invokes `argv.runner` exactly once, not in a retry or as a criterion. The supervisor runs `argv.supervisor_read_only` once. If prerequisites, route or the fresh path are unavailable, stop rather than substitute or duplicate the attempt. Record the job ID and actual receipts.
