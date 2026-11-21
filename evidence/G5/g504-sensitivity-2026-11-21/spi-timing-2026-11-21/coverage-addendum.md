# G5.04 — REQ-021 / D05-V21 coverage addendum

2026-11-21T04:07:16Z. Supplements the [initial checker report](../report.md) without overriding older results. All four fault categories now have a named native detection for a selected case. This is not full coverage of every behavior or an approval to start G5.05.

| Obligation | Native discriminator and source | Limits / disposition |
|---|---|---|
| Interior timing and SPI-edge sensitivity | [Mode-0 11/9 phase-split](report.md) rejected by raw SCK assertion; [F1](../report.md) still supports peer-shift effects on UART data and timing. | Digital selected cases only, not wrong-CPHA or all SPI modes and PHASE lengths. Edges after arbitrary host pauses are outside exact calibrated peer assumptions. |
| Executing branch | [ACK/NACK native fault](../native-faults-2026-11-21/report.md); unchanged peer inputs, checked PC, STOP and terminal. | Clean NACK fixture lacking STOP stays open as G5.03 workload issue. No coverage claim for all conditional encodings. |
| Independent data path | [UART READ_RX native fault](../native-faults-2026-11-21/report.md); exact length and data, independently valid CRC, same observed pin timing. | Host readout fault only; not proof of arbitrary RX core or buffer safety. |
| V13-LOAD admission | [B17 bad image CRC](../image-validity-2026-11-21/report.md) makes same image runnable only when the integrity guard is removed. F2 retains incomplete COMMIT trap. | Separate bounds/entry/stale-state invalidators not covered by checksum fault. Recovered valid control has real RUN/OE. |
| V15-FAULT bounds, illegal open-drain drive-high, and watchdog failure | Recorded normal/negative evidence in earlier stages, plus the [G5.03 timing review](../../g503-cdc-2026-11-21/timeout-bounds-2026-11-21/report.md). | Still need exact executable source/method mapping to these named failure checks or keep holes explicit. Exact normal watchdog expiry alone does not test a disabled watchdog. No package I/O/CDC sign-off. |
| Exclusions and complete traceability | [Independent coverage review](../native-faults-2026-11-21/independent-coverage-review.md) lists the provenance and limitations. | Peer cannot control CSn, but the DUT's CSn can be measured; untested edge extremes are not unreachable. PHASE widths not chosen by the retained images, other workload branches and analog pins are not credited. V21 still needs complete Must-by-Must evidence/disposition mapping. |

**G5.04 remains open** for evidence mapping and review. G5.02 fallback and G5.03 D07 owner questions remain separate, and no owner authority or held-out protocol is inferred from these simulations.
