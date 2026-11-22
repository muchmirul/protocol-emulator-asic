# G5.04 reporting erratum — SPI wrong-edge sensitivity

Recorded 2026-11-22T07:56:55Z. Correction to the dated 2026-11-22T07:19:38Z reconciliation. No gate changed and no test was run.

## Correction

- The SPI wrong-edge mutation did **not** change CS, SCK or terminal state. In `spi-sample-edge-2026-11-21/results/observations.json`, clean/mutant/restored CS and SCK arrays are identical, all finish DONE (`terminal` `[6, 1, 16, 16, 5049]`), and all show 22 validated frames.
- The mutation changes the shifted sampling rows (e.g. clean `[124,1,1]`, `[144,0,0]`, `[436,1,1]`; mutant `[114,1,1]`, `[134,1,1]`, `[426,1,1]`) and the host-visible `host_rx` bytes (`[128,129,130,131,132,133,134,135,136,137,138,139,140,141,142,143]` in clean/restored, versus `[192,192,193,193,194,194,195,195,196,196,197,197,198,198,199,199]` in the mutant). The mutant output is wrong through read-RX despite identical terminal state.
- The earlier statement that the retained trace changes CS/data and terminal results is incorrect; it is one genuine mode-0 wrong-edge sensitivity. This is separate from `traceability-2026-11-21/retained-audit.json`'s retained 16 separate CS windows, which show the retained fixture is not one required multi-byte transaction across one CS. The 16-window fact does not make the isolated sensitivity invalid; do not conflate them.

## Link correction

The correct relative link from `evidence/G5/g504-sensitivity-2026-11-21/traceability-2026-11-21/approved-reconciliation-2026-11-22.md` to `evidence/tracking/g5-advisor-approval-2026-11-22/report.md` is `../../../tracking/g5-advisor-approval-2026-11-22/report.md` (verified from disk). The prior `../../../../tracking/...` path did not resolve.

## Scope

G5.04 remains OPEN; this is a reporting/evidence correction only. No G5.04 closure, gate acceptance or owner approval changed. No G5.02/G5.03/D07 gate was advanced.
