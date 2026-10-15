# Physical warning dispositions — final counter build PASS

- Generic fallback SDC: retain official default;20ns clock target. Report only
  this fixture under generic assumptions, not external protocol timing signoff.
- OpenROAD None threads ORD-0032: flow continued with tool defaults; no tool
  patch or guessed thread count introduced. Final hardening completed successfully.
- LEF58_ENCLOSURE CUTCLASS warnings: router skips unsupported attributes; final
  routing/Magic/pinned KLayout DRC passed; no violations waived.
- Wire-length checker threshold unset: no length-threshold qualification claimed.
- VSRC_LOC_FILES unset: IR report not electrical/top-level supply signoff.
-17 unused inputs no antenna gate info: counter ignores inputs;
  final metrics have0antenna violations and0critical disconnected pins;17
  ordinary disconnected inputs match ignored ena/ui_in/uio_in.
- In-flow KLayout DRC/XOR disabled by upstream config: pinned standalone
  precheck KLayout DRC passed; no claim of two-stream XOR equivalence.
- STA after routing reports0setup/hold violations in3available corners:
  setup worst14.558859ns,hold worst0.221757ns. These are flow metrics under
  its default SDC/model assumptions, not characterized silicon speed.
  Earlier pre-route hold violations are superseded by repaired post-route
  results, not hidden; retain the full logs/metrics.

- Standalone pinned precheck now PASS9/9 on archived hashes in precheck-result.json;
  final GDS+LEF byte identity verified. Required checks not waived.
- Retained upstream deprecated FP_PDN_*/FP_IO_* config names: no guessed rename
  mid-run; resolved configuration archived, later flow upgrades must revalidate.
- Template power/ground Bterms ignored in the relevant application step: final
  supply-grid violations0,LVS0errors,critical disconnected pins0; not a pin waiver.
- Magic CIF unit factor5 messages: representation/unit conversion, not a geometry
  pass by itself; standalone boundary/pin/DRC checks passed, full Magic passed0errors.
- Finite setup slack above is overall, not reg-to-reg setup. The summary reports
  reg-to-reg setup N/A (Infinity sentinel); no Fmax or complete sequential timing
  signoff is inferred. See timing-interpretation.md: endpoint-unique summary
  selection explains N/A; clock-header propagated/virtual flags have a display
  bug. Actual SDC and timing paths show CTS propagation. Inspect targeted
  register-register paths/architecture SDC before future timing dependence.

Final hardening exit0,80/80stages; MagicDRC0,LVS0,routeDRC0. KLayout
standalone precheck9/9PASS on byte-identical finalGDS+LEF. No waiver used.
Equivalence checker skipped by upstream config; no formal equivalence claim.
