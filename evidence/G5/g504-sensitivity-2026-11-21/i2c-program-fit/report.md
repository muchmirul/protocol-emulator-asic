# Addressed I²C combined transfer in a new B17 loadable program

A 16-row program on the unchanged B17 host and core wrote `3c` to 7-bit target `52`, issued a repeated START, read two bytes and generated a STOP. The host returned the bytes observed on the wire. The same program stopped correctly when the target declined each of three fields. **This is a functional result, not Standard-mode timing conformance.** It does not change the disposition of the [older 240-byte program](../i2c-addressed-peer/report.md) or close REQ-011.

## What ran

`program.json` assembles to `combined.bin` (256 bytes, all 16 rows, entry 0; SHA-256 `d6f7fdac886775f15492cae850ecb0a4e107bb96d03077b23ad332d3d3cd7cff`). The 263-byte `combined.img` includes a container header that is **not** sent in WRITE. The host sent BEGIN, sixteen 16-byte WRITEs, COMMIT, ARM with `02 02 a4 3c`, and keyed START. The read address `a5` is a program literal. None of the read data is. On a write the shift register fills with ones so the controller releases SDA for the peer's ninth clock. After Sr a flag distinguishes the read leg. Row 9 samples eight SDA bits; row 10 pushes them to RX. Row 3 is reused for the last read NACK. Row 14 generates an actual STOP; remaining RX room distinguishes early peer rejection from a completed read.

`run.py` reassembles and checks all image outputs, checks the six RTL source hashes against the freeze inventory and runs Icarus serially (20 s / 512 MiB per subprocess). The testbench uses the B17 nibble host and five core sources; it is not the full chip, board or analog pad model. It checks reply CRCs and compares packed STATUS with diagnostic outputs. `wire_oracle.py`, written separately, checks raw pin values and low-drive sources, complete nine-clock groups and transition order, terminal counts and host frames. It does not use the peer's printed interpretation as its wire oracle. See `captures/` for raw traces, host/peer logs and bench inputs. `first-positive/` preserves the first run before replay. The optional container header was subsequently matched to TX=2/RX capacity=2; the loaded rows and the host inputs did not change.

## Results

| Peer behavior | Resolved transfer (hex) | DONE reason | TX consumed / RX stored | Ticks | Host READ_RX |
|---|---|---:|---:|---:|---|
| Nominal | S A4 ACK 3C ACK Sr A5 ACK C3 ACK 69 NACK P | 01 | 2 / 2 | 9,927 | C3 69 |
| Complement both target bytes | S A4 ACK 3C ACK Sr A5 ACK 3C ACK 96 NACK P | 01 | 2 / 2 | 9,927 | 3C 96 |
| Refuse address+W | S A4 NACK P | 02 | 1 / 0 | 2,117 | not requested |
| Refuse write payload | S A4 ACK 3C NACK P | 02 | 2 / 0 | 4,015 | not requested |
| Refuse address+R | S A4 ACK 3C ACK Sr A5 NACK P | 02 | 2 / 0 | 6,130 | not requested |

S/Sr/P are SDA transitions while SCL stays high. In each successful transfer the first three ACKs are target-only; the first read ACK is controller-only and the last read NACK is released by both. On the three refusal paths neither side pulls down for the rejected ninth, with no further byte before STOP. The single extra SCL rise before Sr/STOP sets up that event; it does not make another data group. All five cases had identical request bytes through keyed START. Their 107 reply frames passed the CRC and content checks (22+22+21+21+21). The first run and subsequent replay are controls, not additional coverage categories.

## Timing finding and next test

The [timing review](timing-review.md) measured initial START hold at **3.000 µs** vs the **4.2 µs** Standard project minimum. Fourteen falling SCL edges coincided with SDA transitions; the fixture resolves such ties in favor of SCL. Eight of 43 within-leg periods were **10.950–13.950 µs**, outside the 10.000–10.526316 µs Standard window. The other 35 were 10.000 µs with no positive clock-error margin. A correct byte trace is not evidence that the pin timing meets the specification. Keep this image as a failing timing control. Next: test a *separate* loadable image for Standard hold, data ordering and period limits without changing the RTL, functional oracle or limits. Fast-mode, stretching/stuck bus, bus acquisition, payload range and electrical behavior remain outside this test. The target cannot pull SCL low. No frozen workload, product constant, gate or status was changed.

## Reproduction

From this directory in the checkout, run `python3 -B wire_oracle.py captures` for the retained five-case check, or `python3 -B run.py /tmp/i2c-combined-new` to rebuild and simulate in a **new** directory. The fresh five-case replay exited 0; its five host logs and five VCDs (excluding the VCD date field) matched the retained five. The oracle checks functional behavior, **not** the timing limits above.
