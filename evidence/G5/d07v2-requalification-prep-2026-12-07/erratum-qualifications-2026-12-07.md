# D07-v2 requalification prep — controlling qualifications (erratum, 2026-12-07, records-only)

**Status: records-only erratum appended beside `report.md` and `pin-verification.json` (both files unmodified; hash results and dated entries intact).** Per advisor "fpga chip js" (2026-12-07), delegated approval on behalf of the owner, applied at a quiet single-writer handoff on unchanged clean tracked `58bec51`. Preconditions verified before writing: HEAD `58bec514eb5840c4c8b5919ea677a13693d450fb`, clean tracked tree, no active subagents, single writer.

The 2026-12-07 static pin verification results stand unchanged (D07-v2 source set 7/7; B17 set + bench 8/8; G5.01 B17 RTL 6/6; GA3 v2 image MATCH). The following qualifications control how the dated checklist claims in `report.md` / `pin-verification.json` / the Notion progression entry are read (corrections 4–5 supersede the checklist's dated wording):

1. **Gap B CASE 0–4 is optional, not mandatory.** CASE 3 is directed candidate evidence only. The questions "fault vs framed STOP" and "watchdog vs normal completion" remain open. (The report's "MUST REPEAT" phrasing for the full CASE set is a dated checklist claim, superseded.)
2. **LIMITABS GA1/GA2 is legacy characterization, not the mandatory 22,000-edge per-wait check.** The mandatory Gap A item is the 22,000-edge per-wait expiry check only.
3. **Carry-forward is leaf file bytes only** — not pin timing or electrical behavior. (The report's "pin/electrical" carry-forward wording is superseded: unchanged files carry forward byte-identity; timing/electrical behavior is re-verified by the gated native runs, not carried.)
4. **G4.06: candidate screening / release validation is separate** from candidate-only digital evidence and from baseline re-freeze. No G4.06 item is merged into the D07-v2 digital requalification evidence; §5.4 (chipsim/GPU + re-freeze decision) remains NOT approved.
5. **§5.2 is a required run-time guard, not established by hashing.** The `flock -n` + 20 s + 512 MiB native.lock envelope must be applied per native check at run time; static pin verification does not satisfy it.

**No gate properties changed. No native execution. No scope, writer, revision, or input change.**
