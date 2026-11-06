# Parent independent trace-check plan (written before reading new producer RTL)

The parent will query ChipSim's native `waveform.json` timestamp projection;
source/RTL/debug events remain separate review evidence. No resampling or
post-hoc waveform repair. Exact time values retain each file's declared scale.

UART: find actual serial line falling start; sample eight LSB-first data bits
at 1.5..8.5 receiver nominal bit periods; check start validation at0.5 and stop
at9.5. Compare reported complete byte/valid count to independently reconstructed
line values, verify no byte after false start/invalid stop in declared case.
Check realization of nominal/source bit duration vs fixture declaration; do not
claim a tolerance sweep or architecture clock feasibility.

SPI: detect actual CS assertion/deassertion and16SCLK edges. Check idle CPOL,
500ns nominal halfcycles inside450..550, CS lead/lag500..600, and leading vs
trailing sample-edge choice from CPHA. Independently reconstruct8MOSI/MISO bits
at their permitted bit windows and compare both receiver results. Check MOSI
setup/hold>=100ns at peer sample edge, CPHA0 first valid bit+final return, CPHA1
final trailing sample. Check native capture strobes refer to correct bit window;
physical SCLK and internal capture need not coincide. Retained intentional
checker failure must not be counted as protocol success.

I2C: use resolved actual lines. Separate START/repeatedSTART/STOP from clock
bits; decode every9risingSCL edges into byte+ACK/NACK, data MSBfirst. Check each
9thclock completes low, final read NACK, data/ACK ownership, and never-high
open-drain drive intents. Measure stable wire low/high phases, data changes in
low periods, SDA setup, START/STOP timing and terminal bus-free for declared
profile. Compare own SCL release with actual high during target stretch; wait
must not complete at release. Exclude disclosed stretch/special phases from
no-stretch rate measurement, report exact exclusions. Binary ideal rise is not
actual electrical qualification, and event wait is not an implemented clocked
observation/fetch path.

Compare required connectivity, not source code similarity: TX source->pin,
input->received state, input->predicate/progress, schedule->pin/capture,
independent drive vs resolved ownership, framing+validity and safety. A role
shared across protocols is only a sharing opportunity; no port count/latency/
shared network is selected or verified by separate reference fixtures.
