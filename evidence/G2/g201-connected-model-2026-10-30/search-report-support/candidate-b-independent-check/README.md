# Candidate-B independent SPI test scope

Authoring starts 2026-10-30 from fresh authority-before-loaded-and-physical.json,
AGENTS.md, approved G1 and docs/workloads.md §5. No DUT source-derived oracle.
Existing serial-slice and record-fetch checkers are preserved untouched.

First target: public byte-loaded Candidate B, SPI mode0, one A6/3D full-duplex
byte. Peer drives MISO only in response to CS assertion/change edges; no real-time
execution controls or hierarchical array access. Decode actual CS/SCLK/MOSI and
read published RX through the public interface. Subsequent modes/data require
the same hardware/source revision and ordinary loaded images.

Independent nominal pin requirements from G1 §5: 16 alternating SCLK edges per
byte, sample convention by CPOL/CPHA, 450..550ns half-cycles, mean frequency within
±0.5% of 1MHz, MOSI setup/hold≥100ns, CS lead/lag500..600ns. For multiple bytes,
additional idle at CPOL10..11us under CS. CS-high intertransaction gap2..3us is
checked only if multiple transactions occur in a trace. One byte cannot establish
inter-byte/intertransaction gap behavior. Bound CS assertion→deassertion350us.

Fixture clock20MHz nominal (50ns). Peer output responds after65ns at CS/change
edges, within G1 source allowance, before its next sample edge. observed input
is ideal digital feed-through from peer; no CDC, ASIC pad/board, translator,
metastability, filter or qualified physical timing. OEs outside active RUN must
be zero where interface implements that policy. Host/CRC/final START nibble,
reset release, watchdog/STOP completeness remain outside this bounded trace.

Keep mismatches, including wrong returned data or 10-cycle scheduling failure;
do not relax pin timing to make candidate pass. Independent wrong expected byte
or timing requirement must produce its own named failure against the unchanged
positive setup, not be confused with an ordinary DUT timing failure.

Status: interface/source-ready requested from author. No simulation yet.

## First actual mode0 results — 2026-10-30

Unchanged core SHA256 `cd407ce207d908138ad05bd648a90c2fbf98466d63650bfc96ebb28a0e4564fd`,
88-byte/11-row image `spi-mode0-byte.hex`, native Icarus project wrapper.
First TX A6 / peer3D **passed 796 checks**, actual MOSI A6, public RX3D,
16 SCLK edges and 8 samples. Measured CS lead/lag550ns, all halfcycles500ns,
minimum observed MOSI setup/hold500ns, mean clock1MHz. Native VCD at
`runs/mode0-a6-3d-01/trace.vcd`. Exact sources/image/commands/hashes are retained.
Loader/core ports only; no DUT implementation read for oracle construction.
Compile0 retained inherited serial-slice timescale warning.

The 65ns-delayed peer updates only after CS/change edges. Zero front-end delay
means this pass does not validate the G1 synchronization/pad/board latency path.
This one-byte, one-transaction trace cannot establish required gaps or16-byte
capacity. Neither full host, reset release, watchdog nor all safety is checked.

All-zero/all-one/alternating data and deliberately wrong byte/timing expectations
are run separately with unchanged core/image; see logs and forthcoming results.
Other modes/UART await their loaded images. No positive timing bound is relaxed.

## Additional SPI modes — actual results

Modes1,2,3 A6/3D also passed on identical fixed core hardware and 72/88/72-byte
loaded images. No DUT mode port exists: MODE configures only the independent
peer/checker, and the loaded image controls hardware. Each had16edges/8samples,
550ns lead/lag,500ns halves,min500ns setup/hold,1MHz. Native traces are retained
in `runs/mode{1,2,3}-a6-3d-01/`. All00/FF, FF/00 and55/AA variations also passed
in each mode: **16 positive SPI runs total**, plus the two retained mode0 wrong
requirement failures. `results-spi-modes123.json` records identities and runs.

A separate independent UART TX checker is authored/compiled; it measures actual
8N1 transitions against G1's115200±0.5% rate and bounded phase envelope, samples
at nominal midpoints, and checks full stop before DONE. Its loaded image remains
pending; compilation alone is not UART evidence.

## Source revision boundary

The16 passing SPI runs above are **historical checks of core cd407ce... only**.
Parent subsequently found a cold/late-fill slot-promotion contract violation
that these positive pin cases did not expose. The model author is correcting it;
those results do not validate the corrected core or establish old-slot semantics.
All prior source snapshots/results are preserved. New runs must name the new
hash without relaxing any pin timing requirement. The current checker adds
outside-RUN pin_value=0 alongside OE=0; previous compiled checker snapshots
remain preserved. No current-core pass is claimed until rerun.

## Current tested revision and final one-byte/frame result

Current checked core SHA256:
`fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`.
After both parent semantic-review fixes, all checkers were recompiled from source
and **20 positive cases passed**: four SPI modes × four TX/RX patterns, plus four
UART TX patterns. Three intentional wrong-byte/timing requirements failed with
named checker errors. `results-final-pin-checks.json` is the current summary;
earlier results are historical revisions, not substitutes for this rerun.

All SPI modes retain550ns CS lead/lag,500ns halfcycles,1MHz; A6/55 patterns show
minimum500ns MOSI setup/hold. For static bits a1000000ns printed sentinel means
no observed transition, not a measured interval. UART8N1 actual-pin decoding
passes A6/00/FF/55; measured bit period8700ns gives114942.529baud (−0.2235%).
Start→DONE settled observation87074.999ns; stop-tail pin transitions continue to
be monitored after midpoint. Both checkers require outside-RUN OE=0 **and**
pin_value=0. Native VCDs for A6 examples are retained in final run directories.

These are20 nominal one-byte/frame tests, not complete SPI/UART/G1 qualification.
All gap,16byte, UART RX/corner, CDC/pad/electrical, fullhost/reset/safety limits
above remain. A new multibyte image does not retroactively cover those limits;
any follow-up needs its own causal peer/checker and recorded results.
