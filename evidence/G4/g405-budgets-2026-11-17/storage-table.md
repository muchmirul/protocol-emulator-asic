# G4.05 storage table — program/configuration vs caps

Date: 2026-11-18. All 15 baseline programs vs the C128/host storage caps. Image rows = WRITE(0x11) frames in the scenario; arm counts from the ARM(0x20) frame; used counts from the source-run WAITEND line (tx=/rx=).

## Caps

| resource | cap | source |
|---|---|---|
| C128 image (FF) | 256 B / 16 rows x 16 B | g2_record_fetch .IMAGE_BYTES(256); 16-row assembler limit |
| tx_mem | 16 B | g2_ac_serial_payload |
| rx_mem | 16 B | g2_ac_serial_payload |
| host request staging | 24 B | G3.03 nibble host (contract constant) |
| host response snapshot | 24 B | G3.03 nibble host (contract constant) |
| pin config | 32 b (4 x 8) | G1 interfaces, static before start |
| arm config | 14 b | G1 interfaces (tx[4:0], rx[4:0], entry[3:0]) |

## Per-program usage (15 baseline programs)

| program | img rows | img B | img row slack | arm tx | tx used | tx slack | arm rx cap | rx used | rx slack |
|---|---|---|---|---|---|---|---|---|---|
| uart-tx | 16 | 256 | 0 | 16 | 16 | 0 | 16 | 0 | 16 |
| uart-rx | 16 | 256 | 0 | 0 | 0 | 16 | 16 | 16 | 0 |
| spi-m0 | 16 | 256 | 0 | 16 | 16 | 0 | 16 | 16 | 0 |
| spi-m1 | 16 | 256 | 0 | 16 | 16 | 0 | 16 | 16 | 0 |
| spi-m2 | 16 | 256 | 0 | 16 | 16 | 0 | 16 | 16 | 0 |
| spi-m3 | 16 | 256 | 0 | 16 | 16 | 0 | 16 | 16 | 0 |
| i2c-w100 | 16 | 256 | 0 | 16 | 16 | 0 | 16 | 16 | 0 |
| i2c-w400 | 16 | 256 | 0 | 16 | 16 | 0 | 16 | 16 | 0 |
| i2c-rs | 15 | 240 | 1 | 2 | 2 | 14 | 16 | 0 | 16 |
| i2c-stretch-ok | 13 | 208 | 3 | 2 | 2 | 14 | 16 | 0 | 16 |
| i2c-stretch-to | 13 | 208 | 3 | 2 | 1 | 15 | 16 | 0 | 16 |
| i2c-r100 | 16 | 256 | 0 | 0 | 0 | 16 | 16 | 16 | 0 |
| i2c-r400 | 16 | 256 | 0 | 0 | 0 | 16 | 16 | 16 | 0 |
| i2c-ack | 15 | 240 | 1 | 1 | 1 | 15 | 16 | 0 | 16 |
| i2c-nack | 15 | 240 | 1 | 1 | 1 | 15 | 16 | 0 | 16 |

## Zero-slack findings

- image at 16-row cap (10 programs): uart-tx, uart-rx, spi-m0, spi-m1, spi-m2, spi-m3, i2c-w100, i2c-w400, i2c-r100, i2c-r400
- tx_mem at 16 B cap (7 programs): uart-tx, spi-m0, spi-m1, spi-m2, spi-m3, i2c-w100, i2c-w400
- rx_mem at 16 B cap (9 programs): uart-rx, spi-m0, spi-m1, spi-m2, spi-m3, i2c-w100, i2c-w400, i2c-r100, i2c-r400
- Host staging (24 B) / response snapshot (24 B): largest single frame is the WRITE frame with 16 B payload (frame = op+len+16+CRC2 = 20 B) — fits with 4 B slack; BEGIN/ARM/STAT/STOP frames are <= 7 B. All 3188 host frames in G4.01-G4.04 logs passed their per-frame budget (see response-budgets.md).

**Consequence:** any program growth (extra rows, >16 B transfer) fails the caps. The held-out protocol program (G5.05) must be sized to these caps; programs at 0 slack have no growth headroom.