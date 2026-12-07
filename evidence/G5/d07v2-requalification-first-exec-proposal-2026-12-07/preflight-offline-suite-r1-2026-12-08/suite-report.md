# Preflight offline suite r1 — fixed-suite pass (2026-12-08, offline-only, owner approval delegated by advisor)

**Grant:** advisor "fpga chip js" review of 166d2014 (bounded offline correction only; native GA3 and candidate-mode execution NOT approved): one separately named offline preflight revision, one fixed-suite pass and one local checkpoint/Progression entry, at a quiet sole-writer handoff from clean 166d2014 with all original and derived pins unchanged; fix only the identified scenario decoding and pinned capture format problems and close the initialization gap conservatively; stop on guard drift, parser error or wrong result; no fixes or second run under this grant.

## Preconditions (verified 2026-12-08)

HEAD `166d2014c0b8a12689aa5681b0491f844ef71cc5`, clean tracked tree (two pre-existing untracked build dirs only), sole writer (no running subagents). All original and derived pins unchanged: capture (trace `246e9e90…`, native.log `1ba2ea61…`, scenario.json `d91c33d8…`), B17 tb.sv `87174acf…`, failed tool `1b5305f9…`, builder `84825b73…`, r2 `79c14f98…`, generator `bfac9365…a9d3`, scenario source `68ca51c5…70a7c57`, image `2779f088…62b402`, archived N1 `bf803902…`. Guard re-verified (all 10 input pins + tool + HEAD) immediately before the pass: ALL OK.

## The revision: `preflight_capture_r1.py` (separately named; failed `preflight_capture.py` preserved unchanged)

SHA-256 `ef80360100a7d859ce05acea587fb243c51774d49d87928f1345c13f207e298a`. Fixes, and only these (each traced to the advisor's review):

- **F1 — scenario opcode decoding:** one helper `opv(op)` (`int(op, 16)` for strings, `int(op)` for JSON integers) at the two STOP/STATUS frame-item call sites. The original called `int(<json-int>, 0)` → `TypeError` (the case-1 crash of 166d2014).
- **F2 — required-event index built from the parsed $var declarations.** The original unpacked three fields from two-field REQUIRED entries (line 128).
- **F3 — Icarus compact value forms accepted explicitly** (fail closed on everything else): single `0/1/x/z` (all bits that bit); compact `b0/b1/bx/bz` (all-same, any width); `b[01xz]{L}` with 1 ≤ L ≤ size = Icarus leading-zero-stripped binary, left zero-padded to size (e.g. `b10` = 0b00000010 on an 8-bit net; `bx` = all-X). Other radices, over-long binary, bare multi-char → REJECT. (The original required exact-width binary and rejected the pinned capture's own `b0`/`bx`/leading-zero-stripped values, e.g. `b0` for 8-bit pin_oe.)
- **F4 — banner regex matches the actual bench line** `VCD info: dumpfile <path> opened for output.` (the original anchored at the path and rejected the real banner).
- **F5 — initialization gap closed conservatively.** The RUN window is derived from the **actual `uo[6]` (RUNNING, g303_nibble_host.sv:665) waveform in the VCD** — no log timestamp, no invented cross-stream time: exactly one 0→1 rise and one 1→0 fall with a known-0 baseline, else REJECT (unproven during RUN). `uo` (wire 8) added to the required signals. Every required signal must be **KNOWN AT RUN ENTRY** (last event at or before entry is known) and hold **KNOWN values throughout [entry, exit] inclusive**; otherwise REJECT as unproven during RUN. T_settle dropped (a late initialization would have moved it past the interval).
- **F6 — behavioral findings recorded, never rejected:** SCL (observed_pins_g bit0) high intervals within the RUN window, and the peer release (peer_oe 1→0) time in the window relative to the first ALERT rise (before/simultaneous/after), under `behavior_findings` with an explicit not-judged note. Known high / early release are behavior findings, not parser errors.
- Explicit allow-list of VCD header sections ($date/$version/$timescale/$scope/$upscope/$var/$enddefinitions/$comment/$dumpall/$dumpvars/$end, single- and multi-line comment forms); any other $-section → REJECT (unknown extension, fail closed).
- Unchanged by design: log landmark checks (presence/uniqueness/order; STOP/STATUS indices scenario-derived), no new cross-stream timing claim (the verdict states the RUN window is VCD-internal), no candidate STOP adjudication, rc 0 ACCEPT / 3 REJECT / 1 error, read-only on inputs.

## Archive of the four gitignored negative VCD inputs

`archive/<case>.vcd.txt` — byte-identical text copies (no regeneration, no broad force-add) of the four gitignored scratch VCDs from the previous suite; each copy's SHA-256 verified equal to the existing pin in `preflight-offline-suite-2026-12-08/scratch/<case>/transform.json` (manifest: `archive/manifest.json`): neg-timescale `c69bc1ac…`, neg-xz-interrupt `d75ee7f6…`, neg-missing-init `b28aa745…`, neg-missing-signal `e997a1f4…`.

## Fixed-suite pass (single pass; identical eight hash-pinned inputs, in order; fresh output location `cases/`)

| # | case | result | required outcome | first reason(s) |
|---|---|---|---|---|
| 1 | pos (pinned capture) | **ACCEPT, rc 0** | ACCEPT/rc0 | — |
| 2 | neg-timescale (scratch) | REJECT, rc 3 | REJECT/rc3 | `$timescale content is '1ns' … (non-1ps timescale)` |
| 3 | neg-n1 (archived malformed N1, used directly) | REJECT, rc 3 | REJECT/rc3 | `backward time step 1183125000 -> 1183075000 ps (marker #962)` |
| 4 | neg-xz-interrupt (scratch) | REJECT, rc 3 | REJECT/rc3 | `alert holds X/Z at t=1183075000 ps within RUN window [56225000, 1183075000] ps (value 'x') (unproven during RUN)` |
| 5 | neg-missing-init (scratch) | REJECT, rc 3 | REJECT/rc3 | `alert not known at RUN entry t=56225000 ps (last event (0, 'x', 'x')) (unproven during RUN)` |
| 6 | neg-missing-signal (scratch) | REJECT, rc 3 | REJECT/rc3 | `alert not declared (missing signal identity)` |
| 7 | neg-log-misordered-stop (scratch log) | REJECT, rc 3 | REJECT/rc3 | `PIN probe (line 69) not between STOP frame (line 71) and final STATUS frame (line 74) (misordered fixture landmark)` |
| 8 | neg-log-missing-status (scratch log) | REJECT, rc 3 | REJECT/rc3 | `FRAME indices [0..20] do not equal exactly 0..21 in order (missing/duplicate/misordered FRAME landmark)` |

**SUITE COMPLETE 8/8 — all required outcomes met.** No guard drift, no parser error, no wrong result; the stop rule never triggered; no fix or second run was needed. Per-case `invocation.json` (exact command, input SHAs, tool SHA, HEAD, UTC timestamp), first `stdout.txt`/`stderr.txt`/`rc.txt`, and `verdict.json` preserved under `cases/<case>/`.

## Positive-case observations (recorded, not judged)

RUN window measured from the uo[6] (RUNNING) waveform: **entry 56,225,000 ps, exit 1,183,075,000 ps** (one 0→1 rise, one 1→0 fall; known-0 baseline from t=0) — exactly the saved B17 waveform. VCD markers: 1,007 (incl. initial #0). Required signals known at RUN entry and throughout the window (pin_oe first known 75,000 ps; peer_oe/peer_val/observed_pins_g/alert/uo from t=0; observed_pins_g X at 25,000 ps is before entry and out of interval). Behavior findings: SCL observed high in 9 intervals within the window (normal clocking; first 56,225,000, last ending 82,175,000 ps — before the stretch); peer release at 1,183,075,000 ps **simultaneous** with the first ALERT rise (not early); both recorded as findings, not judged.

## Boundary (held)

No native compile/sim, no TB or fresh trace generation, no candidate run, no fixture/RTL/baseline changes, no C3, no gate movement, no push or release. r2, generator, scenario, original captures, v3/addendum, failed script, first outputs and transforms unchanged. Separate combined-transfer attempt remains conditional and unused. B17 frozen. `goal.complete()` not called.

## Status

**Preflight r1 delivered and the fixed offline suite is COMPLETE (8/8) with all required outcomes.** Returned for separate review after Git and Notion readback.
