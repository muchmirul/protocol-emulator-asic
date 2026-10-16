# Correction checks — 2026-10-16

Run from /home/dev/protocol-emulator-asic in the project's .venv:

1. `.venv/bin/python evidence/G1/specification-2026-10-16/validate_specification.py`
   — original27 document/arithmetic/preservation checks pass. This validates the
   original arithmetic/plan and preserved files, not corrected new-protocol execution.
2. Before editing current docs, `sha256sum --check --quiet evidence/G1/specification-2026-10-16/SHA256SUMS`
   — original39-entry manifest passed. After editing, its docs refer to commit8efdccd.
3. `git archive --format=tar --output=/tmp/g1-correction-2026-10-16/baseline.tar 8efdccd docs evidence/G1/specification-2026-10-16`
4. `.venv/bin/python evidence/G1/correction-2026-10-16/validate_correction.py --baseline-archive /tmp/g1-correction-2026-10-16/baseline.tar`
   —12/12 corrected document/readback/preservation checks pass. The original manifest
   is checked against its recorded commit archive, not current revised docs.
5. `git diff --check` — pass for current authored changes.

The first correction-validation attempt reported four pre-existing formatting
variations between untouched Markdown and original JSON (spacing/range glyph).
The validator now normalizes only whitespace and en-dash versus '..' range
notation. No unrelated acceptance rows were changed to satisfy the check. The
failed diagnostic is retained in correction-validation-initial.json.

All design obligations remain Not run. No hardware test, synthesis, formal,
route, precheck or ChipSim job. Exact acceptance wording also received a separate
read-only AI review; this is not independent human certification.
