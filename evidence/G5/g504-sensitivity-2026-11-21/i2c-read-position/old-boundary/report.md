# Where the earlier program loses the second read byte

Controlled variable: target-only A5 ACK assertion time. Same 16-row B17 program and transport as [the retimed control](../../i2c-standard-retiming/report.md). The peer still sends `C3 69` if asked. `boundary.py` measures resolved pins and both SDA drivers in the A5 ACK slot even when the ordinary two-byte host check fails. All nine slots had a target-only ACK and more than 0.3 µs setup; STOP was observed in every trial.

| Core period (ps) | Last tested two-byte ACK latency (ps) | First tested short-read latency (ps) | Also short at (ps) |
|---:|---:|---:|---:|
| 50,005 | 1,000,099 | 1,000,100 | 1,000,101 |
| 50,000 | 999,999 | 1,000,000 | 1,000,001 |
| 49,995 | 999,899 | 999,900 | 999,901 |

The distinction is one 1-ps simulation quantum on either side of 20 clocks after the fall. At exact coincidence the fixture schedules the peer drive after that cycle's input observation. This is not an analog setup/hold or metastability result. All these latencies are within the project's 3 µs limit. The three two-byte cases ended `01`, TX/RX 2/2, 10,194 ticks, READ_RX `C3 69`. The other six put `C3 NACK P` on the bus, ended `02`, TX/RX 2/1 at 8,367 ticks, and returned a CRC-valid RANGE (`05`) to the two-byte READ_RX. No second byte or successful single-byte host read is claimed. The raw waveform, logs and extracted rows are retained here. From the parent directory run `python3 -B boundary.py /tmp/new-read-position-boundary` (new path). Script success means the observed modes were identified; these six are failures of the requested transfer.
