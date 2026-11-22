# Optional Glasgow C3 verification plan

G5 is the home for results. The FPGA worker reports the board enumerated without sudo and the stock UART applet built. Neither is a protocol-emulator build or capture. No toolchain, board, or ChipSim run was started for this note.

| When | Use and evidence to retain |
|---|---|
| G3 integration | If separately approved, build an **offline** iCE40HX8K fit with frozen B17 and a separate FPGA wrapper for clock/reset/enable, host transport and bidirectional pins. Save source identities, wrapper/constraints, resource and clock reports. If it does not fit or meet the chosen clock, record the limit; do not change the frozen ASIC RTL. |
| G4 vector reuse | Reuse existing UART/SPI/I²C vectors and edge expectations. Start with the [identified SPI mode-0 vector](vector.json). Its 256 write bytes match the raw image, not the 263-byte container. The original scripted peer returned `80…8f`. A physical MOSI-to-MISO loopback should instead return the transmitted 16 bytes. |
| G5 optional replay | Before attaching anything, verify board revision, voltage compatibility, logical-to-physical mapping and absence of opposing drivers. Record clock and sample rate. If fit is successful, capture CS, SCK, MOSI and MISO, and record host STATUS/READ_RX. Compare CS windows, rising-edge samples, bytes, reason `01`, counts `16/16` and reference `5049` RUN ticks against the same B17 image and loopback in simulation. Use a ChipSim trace only if bound to the correct source, image and fixture; do not substitute the scripted peer trace for a loopback. If no fit, Glasgow may be the external peer/analyzer for a larger prototype. |
| G7.04 bring-up | Retain the raw capture, source and image IDs, clock, wiring map, levels, host transcript and decoder settings as a repeatable silicon test. Recheck the real board/pad mapping before reuse. No silicon measurement yet. |

No held-out protocol credit, G6 signoff, gate change or new execution authorization. FPGA edges cannot establish ASIC pad timing or selection/power behavior. The advisor received the planning handoff; no additional hardware job is assigned.
