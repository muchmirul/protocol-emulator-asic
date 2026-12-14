# Attempt 2 — PASS (all 10 checks) — 2026-12-14

Command: `bash attempt2/run-attempt2.sh`; log `attempt2/precheck.log` (EXIT_CODE=0).
Started 19:42 local (11:42 UTC); completed ~21:06 local (13:06 UTC); wall ~84 min, dominated
by the full SG13CMOS5L KLayout DRC (4982.02 s per results.xml).

Result: **PASS** — 10/10 checks PASS (results.xml / results.md); full DRC 332 rule
categories, 0 violations (drc_sg13cmos5l.xml <items> empty); yowasp-yosys 0.63 parsed the
mapped netlist clean.

Only delta vs attempt 1: submission/info.yaml is the minimally-quoted copy
(sha256 9bf43572...; title/description double-quoted, inner text byte-preserved).
Frozen original b836b13e... NOT modified; physical tree read-only. See input-manifest.json.

Interpretation: diagnostic that a REQ-001 submission passes the official precheck once the
U9 info.yaml fix is adopted; adoption itself is an owner/coordinator flow-change decision.
