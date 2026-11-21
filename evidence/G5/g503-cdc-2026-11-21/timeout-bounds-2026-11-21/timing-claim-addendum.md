# Addendum to the frozen G5.03 timing checkpoint

Original checkpoint: [timing-claims.md](../timing-claims.md).
## 2026-11-21T03:46:46Z — G5.03 timing evidence follow-up (G503-20261121-i2c-claim-reconciliation)

The append-only [timeout follow-up](report.md) adds a directed +65,535/+65,536 host-link witness and a hash-linked prior core watchdog witness. It supersedes the initial “pending exact edge” only for the tested host paths; the watchdog evidence is not an integrated B17 replay.

The [I²C review](independent-i2c-review.md) and [read-only reproduction](i2c-retained-audit.json) qualify the older G4.05 short-wait margin comparison. The three retained stretch fixtures load identical 208-byte images: row 01 encodes an absolute limit of 100,000 RUN ticks and row 07 waits on the first ACK slot. Release at tick 537 puts the fault 99,463 ticks after release, not 22,000; DISCOVER's value is not enforcement. The approximate 52.8 ms figure is a conditional arithmetic budget for a full addressed Standard-mode combined workload, not a measured successful bound or a fault deadline. No retained test exercises that complete workload.

Two selected I²C fixtures also cannot be credited as workload compliant: the ideal digital W400 trace contains 112 SCL-low widths of 1.25 µs (below 1.3 µs normative and 1.4 µs project minima), and the s3 NACK trace has terminal reason 0x02 but no STOP. These are fixture observations, not package measurements. Need protocol-correct loaded-image tests for legal NACK recovery, exact 22,000-edge expiry and acquisition/tBUF, and full combined/stretch timing, plus qualified external pad assumptions. These gaps do not by themselves authorize RTL, interface, or timer changes.
