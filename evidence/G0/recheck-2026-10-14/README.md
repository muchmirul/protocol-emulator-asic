# G0.01 recheck — 2026-10-14 (Asia/Jakarta)

Input project commit: 5f213c410c175e00bda1aa7b921851531e87cd03.
Scope: recheck the saved development baseline; not G0 physical signoff.

## Observed and corrected

The wrapper and inventory used `rg`, which is absent from the current shell
PATH. Initial commands exited 0 but emitted `rg: command not found`; the
wrapper's Docker-group check therefore did not run correctly. These original
logs are retained. Replaced those exact-match and inventory checks with `grep`
and `grep -E`, then repeated the commands successfully without that warning.
No RTL, tile allocation, clock period, dependency pins or protocol targets changed.

## Commands and results

Run from the repository root:

- `scripts/run-tool.sh make -C test SIM_BUILD=sim_build/g001-recheck COCOTB_RESULTS_FILE=/home/dev/protocol-emulator-asic/evidence/G0/recheck-2026-10-14/rtl-results.xml`
  — exit 0; XML contains 1 testcase, 0 failures and 0 errors. Template adder only.
- `scripts/run-tool.sh ./tt/tt_tool.py --ihp --create-user-config`
  — exit 0; CMOS5L 6x4 configuration generated and copied into this evidence folder.
- `scripts/run-tool.sh scripts/inventory.sh`
  — exit 0; Docker daemon accessible, 15 GiB RAM, approximately 169 GiB free
  storage. Tool/template/support/PDK revisions remain the recorded pins.

Exact output and tool versions are in this folder. A separate read-only evidence
audit checks the original manifest and saved logs. The prior user-confirmed
20 h/week is carried forward from the Notion record, not reconfirmed today.
Official rule updates and private correspondence were not checked in this recheck.
GDS, precheck and gate-level simulation remain NOT RUN. Review state remains
Review; no human approval or independent project reviewer is invented.
