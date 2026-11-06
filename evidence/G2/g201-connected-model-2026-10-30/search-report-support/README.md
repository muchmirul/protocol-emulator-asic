# G2 search report support — 2026-10-30

Main report: [`docs/g2-search-report-2026-10-30.md`](../../../../docs/g2-search-report-2026-10-30.md).
This is bounded research evidence, not original G2 gate acceptance.

- `candidate-*-control-format.md`: exact experimental formats; A/C analytical
  proposals only, no full executable baseline claims.
- `candidate-b-independent-check/`: independent final-core SPI/UART pin evidence,
  20 positive runs /28,892 comparisons and3 expected negative failures. Historical
  earlier-core checks are explicitly separate. Read `results-final-pin-checks.json`.
- `candidate-b-state-cost/`: independent source/generic-Yosys inventory on frozen
  fc9e90... B64; favorable execution lower bound262bits exceeds256 guardrail.
- `i2c-candidate-checker/`: independent threshold checker, recorder and causal peer
  **self-tests only**; no connected candidate trace through the full chain.
- `physical/`: reviewed isolated FFimage/fetch inputs and official synthesis;
  physical-cutoff.json and physical-01-cutoff.log record the incomplete detailed-route run at report cutoff; no final signoff is claimed. A later result is supplemental.
- Parent reviews explain same-edge rejection, data lifetimes, before/after source
  discrepancies and actual experiment authorization, not owner architecture approval.

Sibling directories retain serial connected import/correspondence, independent
serial/fetch checkers and native fetch partial source/wave review. Complete
physical run trees remain at
`/home/dev/protocol-emulator-asic-g2-physical/record-fetch-20261030/`.
No active counter/G1 inputs, requirements, SRAM qualification, or statuses changed.
