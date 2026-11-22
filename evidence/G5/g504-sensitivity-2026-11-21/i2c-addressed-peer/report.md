# Address-aware I²C replay: target works; the retained program does not perform a combined transfer

**REQ-011 stays open.** A synthetic controller completed an addressed write-then-read against the new target. The original `i2crs` program did not, with either B16 or frozen B17 host/core sources. Substituting the right address bytes in TX data was insufficient. This tests a particular loaded program, **not** whether any program for the unchanged engine could work.

| Case | Measured result |
|---|---|
| Synthetic combined transaction | `S A4 ACK 3C ACK Sr A5 ACK C3 ACK 69 NACK P`. The target alone acknowledged both address fields and the write byte. The controller acknowledged `C3` and released for the final NACK. The same resolved-bus decoder used for the DUT reproduced the first control transaction. |
| Synthetic rejection controls | After an early NACK of `C3`, the target released for eight extra clocks. It ignored a wrong address (`A6`) and ignored an ensuing `A4` data byte, then acknowledged `A4` after a fresh START. |
| B16 and B17, unmodified program and TX `05 A4` | First field = reserved `02`/R. Target released for the ninth clock: NACK. Instead of stopping there, controller issued Sr and sent `A4` (`52`/W). No ninth rise followed that field. Wire STOP observed. Engine DONE reason `01` rather than PEER_NACK `02`, TX=2/RX=0 at 3,499 ticks. |
| B17, same program; TX changed to `A4 A5` | First field = `52`/W, low ninth, but **both** controller and target held SDA low. No write payload before Sr. After Sr came `52`/R bits without a ninth rise. No read data, no wire STOP through the end of capture, although terminal pins were high/high. Same DONE `01`, TX=2/RX=0 at 3,499 ticks. |

The target model logs its **intent** to ACK when it recognizes an address after eight bits. A wire ACK requires the ninth clock and controller release. The decoder checks the resolved bus and each pull-down separately. All three DUT runs completed 21 host frames with OK replies and valid response CRCs. Neither host success, terminal counts, idle pins nor a model printout proves that the addressed bus transaction completed.

## Reproduce

From this directory with Linux, Python 3 and Icarus/vvp 12.0, use a new output directory:

```sh
python3 -B run.py /tmp/i2c-addressed-new
python3 -B check.py /tmp/i2c-addressed-new --require-conformance
```

The first command exited **0**: the peer controls passed and the three known DUT failure traces reproduced. The second exited **1**: the DUT did **not** meet the selected wire sequence. See the [summary](runs/summary.json), [conformance log](runs/conformance.log), [raw captures](runs/raw-vcd.zip), and per-case transcripts in `runs/`. The checked replay agreed with the initial diagnostic run on all three DUT transcripts (ignoring VCD header date). Native runs were serial and bounded to 20 s / 512 MiB per compile/simulation.

[Inputs and hashes](manifest.json): six integrated sources per DUT (nibble host plus five core files; not the full Tiny Tapeout top). B17 hashes match the freeze inventory. The same 240 image bytes were extracted from the actual WRITE frames in every DUT bench. Only ARM_DATA TX bytes and their transport CRC differ in the address-fields case. The synthetic controller and target were authored separately. [Target](addressed_peer.sv) assumes an ideal wired-AND bus, address `52`, a known read stream `C3 69` then `FF`, and >1 ps between distinct events. No stretch, timing closure, analog behavior, physical board, or hardware execution is claimed. No RTL, frozen workload, or product constant changed.

**Next:** before trying new hardware, design a loadable program for this exact positive transaction. Check it fits the 16-row instruction store, includes both ninth clocks, releases SDA before target ACKs, exits on NACK, emits STOP, and returns `C3 69` over READ_RX. Reuse the same target without relaxing it. If the row or timing budget fails, record the limiting instruction/path before proposing design changes. Even a passing directed run would not close the full [REQ-011 workload](../../../../docs/workloads.md).
