# Gap-2 release-target disposition — decision brief (records-only, 2026-12-13)

**Purpose:** prepare the owner/advisor decision that G6.05 requires BEFORE gate-level
simulation, so nothing idles when the authorized G6 flow run completes. This brief records
facts and options; it decides nothing and changes no gate.

## The decision (from the GLS plan §4 and the G6→G7 closeout map step 5)

Record the exact release-target disposition before GLS execution: **which design set is the
release target, and whose negative results must be dispositioned in the GLS matrix.** The GLS
matrix includes the Gap-2 directed collision case (CASE-3) against the exact release target.

## Recorded facts (sources below)

1. **B17 negatives** (Gap-2 watchdog handoff, 2026-12-09):
   - CASE 3 (physical STOP + deadline + real overflow): **FAIL** at the raw core assertion
     (bench rc=1, line 130); expected STOPPED/no-FAULT/reason 03, observed FAULT 0x10.
   - CASE 0–2 (append-only qualification): settled CRC-checked `image-valid=1` retained in
     FAULT, contradicting `docs/reset-recovery.md:126` (immediate image/arm invalidation
     required). The bench logs but does not assert this bit. Concrete separate mismatch.
2. **D07-v2 pre-LEN CASE 3: PASS** (one directed candidate result; same pre-edge tuple;
     settled STATUS 07 / reason 03 / valid=0). Explicit limits: no VCD, no actual elapsed
     2M run, no pad timing, no CASE 0/1/2/4 for this revision; **no transfer** to the current
     LEN-fixed host or to the mapped netlist. The gate-level CASE-3 on the D07-v2 installed
     image is still to be run in G6.05 (this flow run's `final/nl` netlist is its input).
3. **Re-freeze is owner-only** (run card §4b; map §4): if the release uses D07-v2, a new
     baseline tag is a separate owner action after this run. B17 stays frozen `57c21a7`.
4. **This run's outputs** (G6.03/04 evaluation) and the **Step 0 D07-v2 RTL baseline**
     (G6.05 plan; `037feb3`) are the evidence inputs; the disposition is recorded before
     GLS, whatever they show.

## Options (owner/advisor)

- **A — Release target = D07-v2 installed image.** GLS CASE-3 runs against it (expected
  PASS per the pre-LEN directed result, to be verified at gate level, not assumed). B17
  negatives (CASE-3 FAIL; image-valid retention) are dispositioned as historical/superseded
  with disclosure. If released, D07-v2 re-freeze (new baseline tag) is a subsequent owner
  action. G6.06 manifest identity = D07-v2 (post-run hashes).
- **B — Release target = frozen B17.** GLS runs against B17; the CASE-3 FAIL and the
  image-valid retention must be dispositioned as release blockers, waived with scope, or
  disclosed per the G5.04 pattern. D07-v2 remains an unelected candidate; this run's
  D07-v2 evidence stands as candidate evidence only.
- **C — Other scope combination** (owner/advisor states it; the GLS matrix and dispositions
  follow the stated scope).

## Consequences if decided

G6.05 GLS matrix scope + CASE-3 target; G6.06 release-manifest identity; G7 submission
content; (option A) the re-freeze decision timing. The decision is recorded in the work log
and Notion with a stable event ID, append-only.

## Sources

- `evidence/G5/g504-sensitivity-2026-11-21/gap2-g605-watchdog-handoff-2026-12-09.md`
- `evidence/tracking/g605-d07v2-gls-plan-2026-12-12/plan.md` §3–4 (`f5092b4`)
- `evidence/tracking/g6-g7-closeout-map-2026-12-12/map.md` steps 4–6
- `evidence/tracking/g6-d07v2-flow-run-card-2026-12-12/run-card.md` §4b, §7
- `evidence/tracking/g6-readiness-refresh-2026-12-12/report.md` (G6.05 row)
