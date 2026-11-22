# Glasgow C3 fit result

The full frozen DUT alone used 12,761 of 7,680 HX8K logic cells (166%, 5,081 over) before adding the Glasgow wrapper. This blocks the tested mapping; there is no placed/routed frequency, bitstream, board capture or reserved bench window. No device programmed or driven. The 20 MHz argument is a target, not a measurement. Next operator action: identify a larger FPGA board with a compatible interface for C3 to analyze; report its model and availability before scheduling pin work.

All 18 worker-manifest entries and all seven frozen RTL identities were checked against local artifacts. See [fit report](fit/fit-report.md), [pack utilization](fit/pack-report.json), [tools and commands](fit/commands.txt) and [verification](fit/verification.json). `nextpnr --pack-only` returned success despite overcapacity: use the LC count for this decision. No constants changed. The SPI simulation is independent of this resource screen.
