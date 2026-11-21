# G5.03 — Response bounds and clock/reset crossings: checkpoint

**G503-20261121-static-audit-start · 2026-11-21T03:04:58Z · OPEN.** Engineering started per live G5.03 dependency G5.01; this does not pass G5 or change Notion Status. Baseline `baseline-hw-v0.1` at `57c21a7cb1eef068f5973191520fc33b270c0293` unchanged. Seven active physical-flow RTL sources match the G4.07 manifest. The five core sources also match the inherited G3.04 inventory sources byte-for-byte.

- [Crossing inventory](crossing-inventory.md): one internal clock domain; raw external pad observations and host controls are not synchronized in B17. The host release counter is not a reset-deassert synchronizer. The prior core-only inventory and its sampled testbench pad model are not evidence for external conditioning.
- [Timing claim table](timing-claims.md): reconstructs first-valid, action service, and backpressure separately; derives the internal no-progress and watchdog paths from the RTL. UART/SPI/I2C workload bounds retain their external preconditions. Internal STA and selected loopback tests do not qualify pads, threshold/interface timing, phase uncertainty or metastability.

## Directed integrated edge check

The compiled DUT is `tt_um_g3_c128_256` plus its six B17 files, from the seven hash-verified original paths in the freeze manifest. `tb_release_edges.sv` loads the UART TX setup frames from the frozen G5.01 `h1-uart-midrun` prefix, waits until P0 is driving, applies each input away from a clock edge, and samples before and after the next edges. No force/init of DUT memory, no clock pause and no analog pad model. The response reader drains all bytes; it checks setup status, not the response CRC or all protocol behavior. The first attempt failed because the bench used the wrong response length convention to drain the frame; preserved in `release-edges-attempt1.log`. The corrected run uses the frozen RTL response layout and does not reinterpret this harness issue as a DUT defect.

| Input asserted during driving RUN | OE before first sampled edge | OE after first sampled edge | OE after second sampled edge |
|---|---:|---:|---:|
| `rst_n=0` | `01` | `01` | `00` |
| `ena=0` | `01` | `01` | `00` |
| physical `STOP=1` | `01` | `01` | `00` |

In all three cases host ready/valid gated before the first edge. After sampled reset, H_READY was low after edge 3 and high after edge 4. The test passed **as a check of observed RTL behavior**, not of the stronger requirements in `docs/reset-recovery.md:46–54`. This is a confirmed digital discrepancy at the integrated user-module boundary. Nothing in these sources shows clock-independent release, a deassertion synchronizer, or physical STOP OE release on the first sampled edge. Platform isolation could bear on the external reset/deselect impact if separately evidenced; it is not an assumption that closes the issue. Treat this as a potential release blocker until the owner reviews it under D07. Do not change or re-freeze the DUT, choose the held-out protocol, or weaken the contract without a decision.

Reproduce from the repo root with `iverilog -g2012 -s tb -o /tmp/g503-edges.vvp evidence/G5/g503-cdc-2026-11-21/tb_release_edges.sv` followed by the seven `rtl_and_reviewed_semantics` file paths from the freeze manifest (on the same compile command); then `vvp /tmp/g503-edges.vvp`. See `release-edges.log`. No heavy solver or physical rerun was launched.

Next: obtain owner direction on the discrepancy; verify exact timeout boundaries and remaining workload/peer bounds, and carry unresolved findings into G5.06. Do not credit G5.03 closure or external electrical sign-off.
