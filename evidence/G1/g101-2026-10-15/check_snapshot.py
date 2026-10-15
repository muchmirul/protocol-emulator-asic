import collections, hashlib, json
from pathlib import Path
root = Path.cwd()
evidence = root / "evidence/G1/g101-2026-10-15"
data = json.loads((evidence / "classification-snapshot.json").read_text())
rows = data["requirements"]
ids = [r["Req ID"] for r in rows]
checks = {
    "unique_complete_REQ_001_to_028": sorted(ids) == [f"REQ-{i:03d}" for i in range(1, 29)],
    "basis_priority_statement_acceptance_source_review_present": all(all(r.get(k) for k in ["Basis", "Priority", "Statement", "Acceptance", "source_review"]) for r in rows),
    "basis_counts": dict(collections.Counter(r["Basis"] for r in rows)) == {"Competition":9,"Project target":6,"Engineering control":12,"Stretch":1},
    "priority_counts": dict(collections.Counter(r["Priority"] for r in rows)) == {"Must":26,"Should":1,"Could":1},
    "no_approval_or_verification_promoted": all(r["State"] in ["External baseline", "Proposed", "Deferred"] and r["Verification state"] == "Not run" for r in rows),
    "protocol_cases_are_project_targets": all(r["Basis"] == "Project target" for r in rows if r["Req ID"] in ["REQ-009", "REQ-010", "REQ-011"]),
    "stretch_is_deferred_could": all(r["State"] == "Deferred" and r["Priority"] == "Could" for r in rows if r["Basis"] == "Stretch"),
    "held_out_remains_proposed_must": any(r["Req ID"] == "REQ-024" and r["State"] == "Proposed" and r["Priority"] == "Must" for r in rows),
    "no_private_mailbox_links_in_new_review_files": all("mail.google.com" not in p.read_text() for p in [root/"docs/requirements.md", evidence/"classification-snapshot.json"]),
}
result = {"scope":"Structural document checks only, not source authentication, scope approval or hardware verification", "checks":checks, "pass":all(checks.values())}
print(json.dumps(result, indent=2))
(evidence / "document-checks.json").write_text(json.dumps(result, indent=2)+"\n")
raise SystemExit(0 if result["pass"] else 1)
