# G3.02 progress (durability log, append-only)

- 2026-11-12 start: repo confirmed bab32f3; evidence/G3/g302-2026-11-12/ created; common/ copied from g301.
- 2026-11-12 context read: docs/g3-execution-context.md + docs/g302-reset-analysis-v0.1-draft.md read fully.
- 2026-11-12 RTL re-verified for pinned codes (no re-derivation of G3.01 facts):
  - arm before seal: host_illegal (arm && !executable_valid) -> 0x13 (g2_c128.sv)
  - start before seal/arm: host_illegal (start && (!executable_valid || !armed)) -> 0x13, NOT 0x15;
    0x15 is start_policy_bad = pin policy ((iv|io|od)&~allow)!=0 || (iv&od)!=0.
  - begin_load mid-run: host_illegal ((cmd_count!=0)&&running) -> fault 0x13 (G3.01 f3-config-beginload-midrun: ticks=51, 0x13); 0x03 is host-STOP-only.
  - image_we limits: write_legal = loading && count<256 && addr==count; seal_legal = loading && count!=0 && count%16==0; reject -> fetch_reject -> 0x13 (not running).
  - start_bounds: entry*16+16 > loaded_count -> 0x14; static_bounds (row target beyond committed) -> 0x14.
  - clear_execution clears executable_valid/loading/loaded_count (g2_record_fetch.clear_control) + pins goe=0 (g2_ac_pins.clear) + core state.
  - pin CFG (initial_value/oe/drive_allow/open_drain) latched in ONE always_ff block on run_start edge (atomic).
- 2026-11-12 harness ready: common/gen_tb.py extended in place (bounded image_we{n} reads; new image_we_at{addr,data} step).
- 2026-11-12 case set designed: 36 cases in 5 families (f1-legal-load 4, f2-length-limits 12, f3-incomplete-start 8, f4-reset-validity 6, f5-pin-policy 6).
- 2026-11-12 close-out (retry-2 worker): re-ran all 5 families with common/run_dir.py; 36/36 PASS, summary.json/summary.md regenerated, pass==total verified per family (f1 4/4, f2 12/12, f3 8/8, f4 6/6, f5 6/6). No anomalies: no expect/RTL/harness drift found.
- 2026-11-12 close-out: docs/g302-results-v1.0-draft.md written (acceptance mapping, per-case tables, pinned codes incl. 0x13-vs-0x15 correction, gap record, harness changes, evidence index).
- 2026-11-12 close-out: manifest.sha256 written (195 entries; G3.01 file set: common/ + 36 specs + 36x{case.json,verdict.json,image.hex,trace.vcd} + 5 summary.json + prep doc; sorted; sha256sum -c passes 195/195).
- 2026-11-12 G3.02 CLOSE-OUT COMPLETE: 36/36 pass (f1 4/4, f2 12/12, f3 8/8, f4 6/6, f5 6/6); results doc + manifest + summaries delivered; no anomalies; parent notified.
