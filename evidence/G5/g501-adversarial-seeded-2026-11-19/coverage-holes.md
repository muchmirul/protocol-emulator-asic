# G5.01 coverage holes (D05: every hole recorded)

1. **H2 spi-cs-boundary (excluded, no scenario).** The DUT is SPI master: CS
   assertion/deassertion timing is DUT-internal, not peer-controllable. The 16-byte
   transfers in modes 0-3 (s3 baseline, re-verified in G4.04 and in S1 here) exercise
   CS-boundary behavior at the transfer level. No peer-controllable CS-boundary extreme
   with a pinned reference oracle exists, so no scenario is generated.
2. **H2 phase-dur min/max variants (excluded, no scenarios).** The PHASE-row cost
   oracle (19 + 16*dur) is established in G4.05 for the durations present in the
   baseline programs; sweeping arbitrary durations would require pinning oracle
   semantics for durations never executed in baseline (no reference measurement),
   which is out of G5.01 scope (oracle must not be invented).
3. **S2 F2/F3 mutated-DUT runs are negative controls, not defect hunts:** they prove the
   suite detects injected faults; they do not extend functional coverage.
