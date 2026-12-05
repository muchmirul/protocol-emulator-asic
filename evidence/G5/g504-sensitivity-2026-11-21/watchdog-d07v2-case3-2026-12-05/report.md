# D07-v2 (uninstalled candidate) watchdog CASE 3 — one bounded run

**Result: PASS.** The uninstalled D07-v2 candidate passes the exact Gap B CASE 3 that frozen B17 failed, on the unchanged bench. This is evidence for the owner's baseline disposition decision; it is not an install, re-freeze, or acceptance.

## Authority and scope

Owner grant (2026-12-05, delegated via advisor `fpga chip js`): "Run D07-v2 CASE 3 once and the two digital Gap A checks under the existing limits. Keep B17 frozen; no waiver, install, or re-freeze."

Scope of THIS run: **D07-v2 CASE 3 only** (not CASE 0-4), one compile + at most one native attempt, under the existing envelope (shared `evidence/G5/native.lock`, `flock -n`, 20 s, 512 MiB per invocation). First outcome preserved verbatim; no retries. B17 remains frozen and unchanged; D07-v2 is used read-only as an uninstalled candidate (NOT installed).

## What ran

- Bench: `evidence/G5/d07-candidate-v1/watchdog-priority/watchdog_tb.sv`, SHA-256 `e677c211…` (unchanged; same bench as the B17 Gap B run and the D07-v1 precedent).
- DUT: the seven D07-v2 candidate sources (`candidates/d07-v2/src/`), all verified against `evidence/G5/d07-candidate-v2/candidate-source-sha256.json`. D07-v2 differs from B17 in exactly 3 of 7 sources: `g2_c128.sv`, `g2_record_fetch.sv`, `g303_nibble_host.sv`; the wrapper `tt_um_g3_c128_256.v` is byte-identical to the frozen B17 wrapper (`d205a9e0…`).
- One compile (rc 0, empty log/err) → `attempt-1/build/watchdog.vvp` (SHA-256 `a194e44f…`, 357,874 B; digest recorded, binary not committed).
- One native attempt: `vvp …/watchdog.vvp +CASE=3` (rc 0, 0.186 s).

## Result

First log (`attempt-1/case3.log`, SHA-256 `5dd3bbd7…`), verbatim:

```
before edge case=3 actual prior ticks=623 Now=2000000 STOP=1 overflow=1 reject_reason=10
after edge ticks=2000000 running=0 fault=0 reason=03 OE=00 rx= 1 consumed= 2
STATUS state=7 reason=03 ticks=2000000 partial=1 valid=0 rx= 1
PASS case 3
watchdog_tb.sv:140: $finish called at 99426000 (1ps)
```

| Field | Expected (bench CASE 3) | D07-v2 actual | Match |
|---|---|---|:---:|
| Terminal reason | `0x03` STOPPED | `0x03` | ✓ |
| fault | 0 | 0 | ✓ |
| running | 0 | 0 | ✓ |
| OE | 0 | 0 | ✓ |
| run_ticks | 2,000,000 | 2,000,000 | ✓ |
| Settled STATUS state | `0x7` | `0x7` | ✓ |
| Settled STATUS reason | `0x03` | `0x03` | ✓ |
| READ_RX | rx=1, consumed=2 | rx=1, consumed=2 | ✓ |
| Bench verdict | PASS | `PASS case 3` | ✓ |

## Mechanism and contrast with B17

CASE 3 is the deadline-edge STOP-priority collision: the host asserts STOP one tick before the 2,000,000-cycle deadline while the watchdog is armed to fire at that same edge.

- **B17 (Gap B, FAIL):** the host registered `core_stop` one cycle late (`g303_nibble_host.sv`), so at the deadline edge the core's STOP-first arbitration (`g2_c128.sv`) saw `stop=0` and latched the watchdog FAULT `0x10` → `reason=10`, `fault=1`, bench NOT-PASS.
- **D07-v2 (this run, PASS):** the `before edge` line shows the watchdog armed (`STOP=1 overflow=1 reject_reason=10`) one edge prior; at the deadline edge D07-v2 resolves to `reason=03 STOPPED, fault=0`. D07-v2's host/core correctly register and arbitrate STOP so STOP wins the collision. This is the exact behavior B17 lacked.

This is a wrapper-simulation result on the candidate sources. It does not establish electrical/pad timing, full elapsed-watchdog reachability, or any other Gap B case (CASE 0/1/2/4 were not run under this grant).

### Mechanism qualification (2026-12-05, advisor review — append-only)

The sentence above ("D07-v2's host/core correctly register and arbitrate STOP so STOP wins the collision") is imprecise and is qualified here; the original attempt, first log, and PASS result are retained unchanged.

Exact D07-v2 mechanism (source audit of `candidates/d07-v2/src/`):
- The host does **not** register `core_stop` earlier. It drives the core `.stop` input **directly** from the raw wire signal: `g303_nibble_host.sv:69` `wire wire_stop = ui_in[6];` → `:160` `g2_c128 ... .stop(wire_stop)`. The B17 `A_STOP` action and the one-cycle-late `core_stop` register path are **removed** in D07-v2, so the core sees `stop=1` combinationally at the same edge (no host-side registration delay).
- `stop_sampled` (`g303_nibble_host.sv:92-93`, `always @(posedge clk) stop_sampled <= up && wire_stop;`) is a **separate** register used only to gate the host handshake `rvalid`/`hready` (`:141`, `:143`); it is **not** the core `.stop` path.
- The controller rework in `g2_c128.sv` also contributes: `if(running) run_ticks<=Now[20:0]` (the final sampled RUN edge counts toward elapsed cycles, even on STOP); the `if(stop)` branch now sets `done<=0;fault<=0;reason<=8'h03` unconditionally (no fault guard); and a new `framed_stop` branch. Together these make STOP win over the coincident watchdog fault at the deadline edge.

Corrected attribution: D07-v2 resolves the CASE 3 collision by (a) driving the core `.stop` combinationally from `wire_stop` (no late `core_stop` register) and (b) reworking the `g2_c128.sv` STOP/fault priority — **not** by "registering core_stop earlier." The B17 FAIL attribution (host registered `core_stop` one cycle late) remains accurate for B17. No new native execution; the attempt and first log are unchanged.

## Disposition and limits

- **PASS is evidence for the owner's baseline disposition decision** (keep B17 with a documented limitation vs. move the baseline to a D07 candidate), not permission to act on it.
- Per the owner's recommendation, a v2 pass means **review which other checks need repeating before any baseline change** — that review and any baseline change are separate owner decisions not covered by this grant.
- D07-v2 remains **uninstalled**; B17 remains **frozen**; no waiver, install, re-freeze, gate, publication, or hardware access.
- OE=00 and the raw terminal are the bench's own single-sample/deposit checks; the settled STATUS is the bench's host-frame decode. No waveform was dumped (the bench has none; none added).
