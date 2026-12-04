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

## Correction (2026-12-04 — advisor `fpga chip js`, delegated approval; records-only, no rerun)

- **Superseded claim (this receipt, "Result" bullet):** "native.log retains the frame sequence (ARM frame status=00/S_BADSTATE path, RESPEND state=7)."
- **Reason:** that wording conflated the final log line (`FRAME 4 status=00`, the closing status query) with the ARM frame and is misleading. The original bullet stands as written at receipt time; this correction supersedes its frame description only.
- **Correct oracle (from the unchanged `attempt-1/native.log`):** `FRAME 2 status=04` — S_BADSTATE on the ARM command with no image (RESPEND state=1, sticky=1, sreason=04); no RUNSTART sampled anywhere (no execution); the in-protocol STOP command (frame 3) drives RESPEND state=7 (STOPPED) with sticky cleared; the later status frame 4 returns status=00 with RESPEND state=7 (STOPPED), crcok=1. The physical `hstop` pin was not driven; STOP here is the in-protocol STOP command.
- **Waveform identity (pinned):** `attempt-1/trace.vcd` — 4,343 bytes, SHA-256 `b57f1bc00b9e1e73ce92baec4c532e3d94b14fb4d71f993b8372f8dec48457ca` (verified against working-tree bytes before commit; tracked-blob digest re-verified from the correction commit and recorded in the work-log receipt). Preserved as **one local tracked evidence artifact**: force-added under the standing blanket `*.vcd` ignore (`.gitignore:4`); `.gitignore` unchanged; no other VCDs added. **Retrieval limit: local repository only — no push, no upload.**
- **Advisor independent verification (recorded):** six B17 source hashes matched; the staged scenario differs from the canonical one only in the VCD output path; a temp-only checker replay and TB generation reproduced the verdict and the TB byte-for-byte.
- **Unchanged:** the PASS verdict, all limits (not G5.01 acceptance; the 14 first-run failure records remain missing; acceptance held), and the no-rerun scope.
