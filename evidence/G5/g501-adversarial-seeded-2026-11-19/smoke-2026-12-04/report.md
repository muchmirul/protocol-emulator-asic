# G5.01 first smoke test — attempt-1 receipt (2026-12-04)

**Status: PASS (single directed case; new evidence; NOT G5.01 acceptance).**

- **Authorization:** owner "do it" (2026-12-04) delegated the owner-run first smoke test to the worker per [docs/g5-worker-handoff.md](../../../../docs/g5-worker-handoff.md). Starting tip `b446c3d`; in-flight record `6f8c165`.
- **Scope:** single scenario `h4-arm-noimg` (H4 buffer boundary: ARM with zero image -> S_BADSTATE, no execution; STOP -> STOPPED). No sweep, no retry, no RTL change, no other G5 work.
- **Inputs:** scenario sha256 `9c7675e5b3b2…`; all six staged RTL inputs re-verified against the frozen B17 (`57c21a7`) G4.07 freeze manifest at run time — zero mismatches.
- **Envelope:** shared nonblocking `evidence/G5/native.lock`; 20 s / 512 MiB per native invocation enforced externally (`tb/run_g501.py` does not enforce project limits, so its exact two native command lines were driven under per-invocation `flock -n` + `timeout -k 5 20` + 512 MiB vmem with the canonical gen/check modules and source list unchanged; see `attempt-1/envelope.json`). Both invocations completed rc=0 with wide margin.
- **Result:** checker **PASS** — 5 frames, 0 runs, 0 bad CRC, no errors (`attempt-1/verdict.json`). `vvp` $finish at tick 221 (11,050,000 ps); `native.log` retains the frame sequence (ARM frame status=00/S_BADSTATE path, RESPEND state=7).
- **Limits:** new directed evidence for one case at one attempt. It does not replace the 14 not-recovered first-run failure waveforms and per-run verdicts (retention criterion) and does not establish G5.01 acceptance. G5.01 acceptance remains held; the named reviewer's REJECT stands on the retained first-run record.
- **Artifacts:** `attempt-1/` (native.log, trace.vcd, sim.vvp, verdict.json, scenario.json, tb.sv, envelope.json, run-record.txt).
- **Reviewer:** AGENT SELF-REVIEW (qwen session) — disclosed per D05 closure rule; named independent checker: canonical `tb/check_g501.py`.
