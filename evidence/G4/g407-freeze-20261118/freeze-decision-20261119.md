# G4.07 freeze decision (owner disposition recorded)

Date: 2026-11-20T00:04:41Z | Authority: owner acceptance conveyed in-session 2026-11-19 — "i accept all recommendation" — applied to
`owner-decision-packet-20261119.md`. This record executes the accepted recommendations. The packet and review-record
are unchanged (append-only history preserved).

## Dispositions (all per packet recommendations)
1. **G4 gate: PASS.** G4.07 review decision: accepted. Evidence basis: G4.01–G4.04 closed, G4.05 closed,
   G4.06 COMPLETE (B17 69.2233% util, DRC/LVS/antenna clean, 0 timing violations 3 corners), G5.01 COMPLETE
   (149/149 PASS, zero DUT defects), chipsim cross-toolchain corroboration 2/2 PASS, red-team search FINDINGS
   (no DUT defects; 2 terminal-reason branches added to coverage).
2. **Freeze tag APPROVED: `baseline-hw-v0.1`.** Frozen at commit `57c21a7cb1eef068f5973191520fc33b270c0293`. Documented deviation from the packet's
   8d8c519 suggestion: the tag is placed at the descendant commit that additionally carries the G5.01 red-team
   evidence and this freeze record, so the tag covers the full verification evidence as recommended. Baseline
   artifacts are byte-identical to the manifest at `57c21a7cb1eef068f5973191520fc33b270c0293` — re-verified read-only 2026-11-20T00:04:41Z: **140/140 file hashes
   match, 0 mismatch, 0 missing** (supersedes the 8d8c519 verification; both valid).
3. **Defect dispositions:**
   - D1 (B17 slow-corner setup margin +3.112 ns): **ACCEPT** as a recorded characteristic; 0 violations at 3 corners.
   - D2 (max-slew slow corner 18 vs 7): **ACCEPT** within checker tolerance; no DRC violation.
   - D3 (provisional 40% utilization objective): **CD-1 RETIRED** — the provisional screening objective is retired;
     **69.2233% recorded as the frozen PPA baseline** (utilization was a provisional screening objective, not a
     challenge pass criterion).
4. **Contract promotion + format reference:**
   - `docs/operation-config-contract-v1.0-draft.md` **promoted to v1.0 at this freeze** (content unchanged; manifest
     sha256 `501a9b6e8461020e73b087b818e185ae3fcbff986ac7bf9f0bd030975fd35a6f` remains valid).
   - **Pinned operation/assembler format reference:** `examples/g2-connected-model/candidate-c/ASSEMBLER.md`
     sha256 `e5caf894596d4a94ad001ec548869882d4bb27fc1b28a5b9dc2ecb00cca904f7` (+ `assemble.py`
     `2a4aa29d7991dff221676094aa6576c0438672f1b42213aa481fa21d7ff41c4e`). Golden program.json format (per-WP
     `tools/goldens/*/program.json`) remains the de-facto program description format.
5. **Baseline commit CONFIRMED:** no re-freeze; the intended baseline commit remains valid (140/140 at `57c21a7cb1eef068f5973191520fc33b270c0293`).

## Owner-only items NOT covered by this acceptance (no recommendation was offered in the packet)
- G3 owner acceptance + CD-1/CD-2 sign-off record (not evidenced locally).
- G5.05 held-out protocol selection (post-freeze; G5.05 depends on G5.04).

## Effect
G4.07 gate: **CLOSED (accepted)**. The hardware baseline `baseline-hw-v0.1` is frozen. G5.02+ may proceed against
this baseline. All post-freeze work must reference `baseline-hw-v0.1` / `57c21a7cb1eef068f5973191520fc33b270c0293` and must not mutate the frozen
artifact set (append-only evidence only).
