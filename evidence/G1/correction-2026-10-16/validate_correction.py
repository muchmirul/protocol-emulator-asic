#!/usr/bin/env python3
"""Validate corrected G1 document coverage and preservation, not protocol hardware."""
import argparse
import hashlib
import json
import tarfile
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--baseline-archive", type=Path, required=True)
args = parser.parse_args()
here = Path(__file__).resolve().parent
root = here.parents[2]
original = root / "evidence/G1/specification-2026-10-16"
matrix = json.loads((here / "verification-matrix.json").read_text())
old = json.loads((original / "verification-matrix.json").read_text())
rows = matrix["requirements"]
by_id = {row["requirement_id"]: row for row in rows}
plan = (root / "docs/verification-plan.md").read_text()
checks = {}

def check(name, passed, detail):
    checks[name] = {"pass": bool(passed), "detail": detail}

check("all_28_ids_and_classifications_preserved",
      [row["requirement_id"] for row in rows] == [row["requirement_id"] for row in old["requirements"]]
      and len(by_id) == 28
      and all(all(row[field] == prior[field] for field in ("title", "basis", "priority", "accountable_role"))
              for row, prior in zip(rows, old["requirements"])),
      "Same 28 IDs, titles, basis, priority and accountability; 26 Must unchanged")
check("all_design_obligations_not_run", all(row["execution_state"] == "Not run"
      and all(ob["execution_state"] == "Not run" for ob in row["obligations"]) for row in rows),
      "No acceptance correction is a hardware result")
check("sources_resolve", all(source in matrix["sources"] for row in rows for source in row["source_revisions"]),
      "Source references resolve; presence is not independent authentication")

def comparable(text):
    return "".join(text.replace("–", "..").split())

mismatches = []
for row in rows:
    section = plan.split("### " + row["requirement_id"] + " ", 1)[1].split("\n### ", 1)[0]
    for ob in row["obligations"]:
        lines = [f'- **{ob["id"]}**, {ob["method"]}; stage{ob["stage"]}.']
        lines += [f'- {label}: {ob[field]}' for field, label in
                  [("environment", "Environment"), ("pass_condition", "Pass"),
                   ("failure_or_negative_case", "Failure check")]]
        lines += [f'- Planned artifact: `{ob["planned_artifact"]}`.']
        mismatches.extend((row["requirement_id"], line) for line in lines if comparable(line) not in comparable(section))
check("all_markdown_obligations_match_current_matrix", not mismatches,
      {"mismatches": mismatches, "normalization": "Whitespace and en-dash versus .. range typography only"})

changed = [row["requirement_id"] for row, prior in zip(rows, old["requirements"]) if row != prior]
check("only_four_audited_requirement_rows_changed", changed == ["REQ-002", "REQ-005", "REQ-007", "REQ-024"], changed)
required = ["id", "method", "environment", "pass_condition", "failure_or_negative_case", "planned_artifact", "stage"]
check("complete_acceptance_fields", all(all(ob.get(field) for field in required)
      for row in rows for ob in row["obligations"]), "All obligations retain method, assumptions, pass/fail, artifact and stage")

expected = json.loads((here / "expected-notion-requirements.json").read_text())
readback = json.loads((here / "notion-readback.json").read_text())
check("notion_requirement_readback_matches", readback["requirements"] == expected,
      "Four live rows match corrected acceptance and retain original class/priority/state/Not run")
check("notion_review_states_unchanged", all(readback["review_states"].values())
      and all(readback["content_checks"].values()),
      {"review_states": readback["review_states"], "content_checks": readback["content_checks"]})

preserved = json.loads((here / "preserved-user-files.json").read_text())
user_mismatches = [rel for rel, digest in preserved.items()
                   if not (root / rel).exists() or hashlib.sha256((root / rel).read_bytes()).hexdigest() != digest]
check("user_implementation_files_unchanged", not user_mismatches,
      {"count": len(preserved), "mismatches": user_mismatches})
original_hashes = json.loads((here / "original-evidence-hashes.json").read_text())
evidence_mismatches = [rel for rel, digest in original_hashes.items()
                       if not (root / rel).exists() or hashlib.sha256((root / rel).read_bytes()).hexdigest() != digest]
check("original_specification_evidence_unchanged", not evidence_mismatches,
      {"count": len(original_hashes), "mismatches": evidence_mismatches})

manifest_failures = []
with tarfile.open(args.baseline_archive) as archive:
    for line in (original / "SHA256SUMS").read_text().splitlines():
        expected_hash, rel = line.split("  ", 1)
        member = archive.extractfile(rel)
        if member is None or hashlib.sha256(member.read()).hexdigest() != expected_hash:
            manifest_failures.append(rel)
check("revision_1_0_manifest_valid_at_recorded_commit", not manifest_failures,
      {"commit": "8efdccdf64bfc7c5a9056a0f3e21fa7d680ef632", "mismatches": manifest_failures})
old_result = json.loads((here / "original-document-validation.json").read_text())
check("original_27_document_checks_still_pass", old_result["pass"] and len(old_result["checks"]) == 27,
      "Historical plan/arithmetic/preservation only; not new-protocol execution")
result = {"scope": "G1 revision1.1 document consistency/readback/preservation only; no hardware tests",
          "checks": checks, "pass": all(item["pass"] for item in checks.values())}
(here / "correction-validation.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
raise SystemExit(0 if result["pass"] else 1)
