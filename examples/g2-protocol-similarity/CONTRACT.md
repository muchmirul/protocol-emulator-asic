# Protocol similarity simulation studies

Owner request: use ChipSim to simulate each approved protocol and report
similarities, prioritizing required connections before logic and timing.

These are separate SystemVerilog protocol study fixtures with known peers and
visible signal/data/control paths. They are NOT a proposed chip architecture,
loaded-program evaluator, three selected peripherals, full G1 implementation
or proof one fixed shared network implements all workloads. Testbench control
delivery, storage and time delays are fixture machinery, not free chip hardware.

Keep simulations binary and causal. Show driver intent separately from observed
resolved pins and received bytes. Peers may respond to observed protocol events,
preloaded bytes and finite declared delay; no hierarchical state injection,
future-aware input, force/bind or removal of bad evidence. Ideal digital pins
and delays do not prove analog/CDC/pad behavior.

Baseline requirements are docs/workloads.md and docs/g1-approval.md, interfaces.md,
reset-recovery.md and resource-budgets.md. Existing constants remain unchanged.
Chosen fixture bytes, delay points, sizes and case scope must be reported and
not promoted to chip defaults. Retain failed runs. Use Chipsim's actual HDL
backend and record source identities, native logs, VCD and linked debug sessions.

Parent independently checks pin events/data and compares paths across fixtures.
Each fixture must document which required workload cases are covered and omitted.
Do not claim exhaustive UART/SPI/I2C compliance or G2 acceptance from this study.
