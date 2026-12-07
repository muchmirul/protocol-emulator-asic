# Run card — G5.04 Gap A 22,000-edge directed per-wait expiry on D07-v2 (single native run, pending separate execution review)

**Status: run card for the qualified r1 oracle (`95712e18…`); no execution has occurred. This card pins the exact invocation, tool/version, attempt path, scenario/VCD transform and acceptance/stop rules for the GA3 check only.** Separate from the unspent combined-transfer grant (stays conditional/unspent).

## 1. What runs

One bounded native execution of the pinned GA3 `ga3-gate22k-out-of-bound` scenario (peer stretches SCL 40,000t > 22,000 per-wait bound → directed limit expiry, fault reason 0x11) with the **D07-v2 candidate RTL** as DUT. 2 native invocations (compile, sim). First attempt per phase is the record.

## 2. Pinned inputs (re-verify at run time, checklist §5.3)

| input | identity |
|---|---|
| DUT 6-file compile set | `candidates/d07-v2/src/{g303_nibble_host.sv, g2_c128.sv, g2_record_fetch.sv, g2_ac_serial_payload.sv, g2_ac_pins.sv, g2_ac_scalar_decode.sv}` — full SHAs in `../d07v2-requalification-prep-2026-12-07/pin-verification.json` (6/6 MATCH 2026-12-07). Wrapper `tt_um_g3_c128_256.v` pinned, **not compiled** (tb instantiates the host directly) |
| Image | `clock-stretch-2026-12-05/images/ga3-gate22k-v2-224B.bin` — 224 B, CRC-16/CCITT 0x805F, SHA-256 `2779f088…62b402` |
| Scenario | `clock-stretch-2026-12-05/scenarios/ga3-gate22k-out-of-bound.json` — SHA-256 `68ca51c5…70a7c57`; 22 frame items; row 6 stamp, row 7 LIMITEVT 22000, row 8 WAIT cond=2 |
| TB generator | `g501 tb/gen_tb_g501.py` — SHA-256 `bfac9365…a9d3` (host module declaration byte-identical B17 vs D07-v2, verified 2026-12-07 → compatible without modification) |
| Oracle | `check_gapA_d07v2_r1.py` — SHA-256 `95712e18730d4d2c8042fff55695698c1f0b1d3be58af4ee587f803bc67faca3` (qualified 2026-12-07, `checker-qualification-r1-2026-12-07/report.md`) |
| Envelope | `( flock -n 9 \|\| exit 75; ulimit -v 524288; timeout -k 5 20 <cmd> ) 9>LOCK` per native invocation (required run-time guard, §5.2) |

## 3. Tools / versions

- `iverilog` 12.0 (stable) — `/home/dev/.local/bin/iverilog`
- `vvp` (Icarus Verilog 12.0) — `/home/dev/.local/bin/vvp`
- `python3` 3.12.3 — `/usr/bin/python3` (phases A/D/E; oracle is stdlib-only)
- `LOCK` = `/home/dev/protocol-emulator-asic-qwen/evidence/G5/native.lock`

## 4. Attempt path and phases (exact invocation)

Attempt dir (new; B17 `measurement/` untouched): `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/attempt-d07v2-ga3/`

1. **Phase A (pure python):** load the pinned scenario; inject `spec["vcd"] = <attempt-dir>/trace.vcd`; write `<attempt-dir>/scenario.json`; `gen_tb_g501.build(spec, <attempt-dir>/tb.sv)`. **This is the actual scenario→TB transform**: the pinned 22-frame scenario drives the H-protocol stimulus; the 224 B pinned image is carried in the op-17 frame payloads and loaded by the op-16 loader frame; the VCD dump (timescale 1 ps, 50 ns grid, first posedge 25 ns) covers `pin_oe, peer_oe, peer_val, observed_pins_g, alert` (+ bench internals). No other transform of the scenario or VCD occurs.
2. **Phase B (native):**
   `( flock -n 9 || exit 75; ulimit -v 524288; timeout -k 5 20 iverilog -g2012 -s tb -o <attempt-dir>/sim.vvp <6 D07-v2 sources, §2 order> <attempt-dir>/tb.sv ) 9>$LOCK 1><attempt-dir>/compile.log 2><attempt-dir>/compile.stderr`
3. **Phase C (native):**
   `( flock -n 9 || exit 75; ulimit -v 524288; timeout -k 5 20 vvp <attempt-dir>/sim.vvp ) 9>$LOCK 1><attempt-dir>/native.log 2><attempt-dir>/native.stderr`
4. **Phase D (pure python):** `/usr/bin/python3 <oracle> <attempt-dir> <attempt-dir>/verdict.json` (28 predicates; overall PASS required).
5. **Phase E (pure python):** run-record (phase rc/wall, all artifact SHAs: tb.sv, sim.vvp, compile.log/stderr, native.log/stderr, trace.vcd, scenario.json, verdict.json) + report.

## 5. Lock / cap / product and first-failure preservation

- **Lock:** nonblocking `flock -n` on the shared `evidence/G5/native.lock`; if another native run holds it, the invocation exits **75** (recorded, not retried).
- **Cap:** `ulimit -v 524288` (512 MiB virtual memory) + `timeout -k 5 20` (20 s per native invocation, 5 s kill grace; exit 124 on timeout).
- **Products preserved:** every phase writes its artifacts to the attempt dir; the **first attempt per phase is the record**; all artifacts are retained on success and failure.
- **First failure:** first predicate FAIL, non-zero compile/sim rc, or envelope exit (75/124) → **stop immediately**, preserve all artifacts, **no retries, no cap bumps, no fixes, no retargeting, no checker adjustment to force a pass**. A G1 (W4) deviation (ALERT − T* ≠ exactly 22,000 periods) is a D07-v2 timing finding reported with the raw VCD evidence. The model-level oracle may be iterated **against the saved capture only** — native artifacts are never regenerated for a parser/checker fix.
- **Stop on drift:** changed revision, pins, writer or scope, or unexpected failure → report rather than spend a native attempt.

## 6. ChipSim suitability

**Not applicable; native iverilog/vvp is the path.** This check is defined on the project's pinned iverilog fixture (gen_tb_g501 TB + 6-file DUT set + §5.2 native envelope). The ChipSim MCP is a managed workflow/benchmark harness (`chipsim_benchmark_*` evaluates UTF-8 candidates ≤64 KiB against captured contexts with its own native stages; `chipsim_job_*`/`chipsim_release_*` run durable managed jobs and release packaging) — it cannot host this pinned bench, the envelope's lock/cap, or the VCD + fixture-ABI artifacts the r1 oracle requires. The native path above is therefore the run card's fallback **and** primary invocation; no ChipSim call is part of this check.

## 7. Acceptance (for the D07-v2 capture, once granted and run)

- Overall oracle PASS (28/28), including: W4 raw delta ALERT − T* = exactly 22,000 × 50 ns; W5 continuity; W6/W7 peer abort/hold; S-* stimulus binding; T3 settled STATUS via ABI (STOPPED, reason 0x11, consumed_TX 1); T4/T5 tick consistency; T6 PIN released + alert sticky.
- T*, grid offset, elapsed_RUN_cycles, flags/dlen/acc and E/L are **measured/recorded from the D07-v2 capture** (B17 values are reference only, never asserted).
- Any FAIL → stop rules of §5; the first attempt stands as the record.
