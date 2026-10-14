# G0.05 physical smoke-test progress — 2026-10-14

Input commit: 4183ecf2005b1d443c9bd1d3e1fa89430f3c5036. Official template combinational
adder tt_um_example; process ihp-sg13cmos5l; 6x4. Not protocol hardware.

## Executed result

GDS streamout generated: `layout/tt_um_example.gds` (4,145,294 bytes).
SHA-256: f8aa0fcad69b1f4d0fe76ea38fdb4b9245cd9c313b08cae9e91809cd5d3ac33b.
Dimensions: 1289.28 x 710.64 micrometres.

Official precheck source d66cf179e7bc4d296362ab7e2e3b344dc3c4f665:
9 tests, 0 errors, 0 failures; command exit 0; elapsed 873.9 seconds.
See results.md/results.xml and precheck-summary.json. Pinned default.nix
KLayout 0.30.4/Magic 8.3.568 use container wrappers; Python uses a separate
host venv. This is not a GitHub CI run. No host Nix or sudo changes.

## Repair and open checks

Initial hardening failed because CMOS5L symlinks reference shared files in the
SG13G2 sibling directory omitted by the prior sparse checkout. Restored that
sibling at the same PDK commit and corrected scripts/install-pdk.sh. CMOS5L
selection and all design constants/RTL/tool pins are unchanged.

Hardening completed PASS (exit 0), all 80 stages, in 2200.6 seconds
(36 min 41 sec). Magic DRC, LVS and routing DRC error counts are zero. Final GDS
SHA-256 matches the prechecked snapshot exactly. Gate-level simulation has not run. The adder has no clock sinks, uses fallback SDC and does not verify
sequential timing, reset or program loading. G0.02/G0.03 acceptance and the G0
review are not established. IR source-location warning and unsupported routing
rule warnings remain in logs; selected passing timing metrics are not a chip
frequency claim. Docker resource peaks require separate measurement; time -v
alone does not capture container memory reliably.

Layout preview is a visualization only, mostly filler in this tiny fixture.
