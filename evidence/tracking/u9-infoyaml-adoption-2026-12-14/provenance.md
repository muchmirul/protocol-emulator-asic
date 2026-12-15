# Provenance — submission info.yaml (U9 adoption)

Decision: **D-20261214-u9-infoyaml-adoption** — APPROVE option (a), limited
(recorded in evidence/tracking/g607-review-dispositions-2026-12-14/
decision-record.md; owner-delegated technical review, 2026-12-14; approval
request agentmsg_5a65c377-7177-4969-ab83-95b728f740ff; delegated session
01a2735b-bca1-72c3-bd1a-1524454cd727).

- Adopted bytes: SHA-256
  9bf435727314260a1072255a44c894f3fa1e938d823aec9c18c2c801c049f521
  (info.yaml in this directory; byte-copy of
  evidence/G6/g606-precheck-d07v2-2026-12-14/attempt2/submission/info.yaml,
  hash verified identical at copy time).
- Historical pin retained:
  b836b13ee19c215d24ba6da8fc4e95096da4052d58a59a2b89a02c4b902869fc
  (frozen physical-run input
  /home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-20261213/c128/info.yaml;
  untouched; remains the pin for the phys-d07v2-01 run record).
- Change: exactly two lines — project.title (line 2) and project.description
  (line 5) wrapped in double quotes; inner text byte-identical. Reason: the
  official Tiny-Tapeout precheck's strict PyYAML load crashes on the unquoted
  ": " sequences (precheck.py:448, ScannerError) — finding U9, attempt1 FAIL.
  Attempt2 with this quoted variant: 10/10 checks PASS (exit 0), including the
  binding full SG13CMOS5L KLayout DRC (332 rule categories, 0 violations).
- Scope: quoting ONLY. Not an endorsement of the historical B17
  title/description text as public D07-v2 metadata; no clock, RTL, or
  physical changes; no submission, push, or refreeze authorized.
- Submission-packet requirement (per the decision): the packet must identify
  that its info.yaml is this quoted variant (this provenance) and that the
  physical-run record pins the unquoted historical variant.
