# Independent candidate-B loaded pin checks — concise research report

## Result and source identity

**20 positive nominal cases passed; 3 deliberately wrong requirements failed
as intended.** Positive checks total **28,892 assertions**.

Tested fixed hardware source SHA256:
`fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`.
This matches the source currently on disk. The author confirms it is the final
frozen source after both parent-requested fixes; no further edit or rerun is
pending. The20 positive final runs apply to this exact revision.

| Checks | Cases | Observed result |
| --- | ---: | --- |
| SPI modes0–3, TX/RX A6/3D,00/FF,FF/00,55/AA | 16 | Correct MOSI decode and public RX;16edges/8samples per byte |
| UART TX8N1, A6,00,FF,55 | 4 | Correct LSB-first decode, start/stop and terminal checks |
| Wrong expected SPI RX byte, SPI timing, UART TX byte | 3 | Intended named failures; retained logs |

SPI:1MHz;500ns halfcycles;550ns CS lead/lag. Switching patterns provide minimum
500ns MOSI setup/hold. UART:8700ns bit period,114942.529baud (−0.2235% vs115200).
Both checkers verify OE=0 and pin_value=0 outside RUN.

## Independence and evidence

Only the public interface header and approved requirements/encoding were used
to author checkers. Actual images/TX bytes are loaded through public strobes
before RUN. SPI MISO updates causally65ns after CS/change edges. The checker
decodes actual resolved CS/SCLK/MOSI, not row fields or the author's expected
trace. No DUT implementation source oracle, hierarchical injection, or real-time
execution-control delivery is used.

Detailed current results: `results-final-pin-checks.json`. Exact commands,
compiled-source snapshots, images, hashes, VCDs and failed logs are under `runs/`.
Older cd407ce... and dd55... passes are preserved separately in their original
run directories and historical reports. Parent found slot-promotion and encoded
loop-target validation defects outside these positive pin cases; final checks
were recompiled/rerun after those fixes. No positive pin failure was observed in
this bounded matrix, and no timing requirement was relaxed. Inherited
serial-slice timescale compiler warnings are retained.

## What is not established

One byte/frame per transaction only: no multi-byte gaps, intertransaction CS-high
2–3us,16byte transfer coverage, UART RX or baud/start-phase/jitter corner sweep.
Ideal observed input and zero output-pad delay mean no synchronizer/filter,
pad/board/electrical or physical timing qualification. No full hostCRC/COMMIT,
START-nibble epoch, reset release, STOP/watchdog safety matrix, area, architecture
selection, complete G1/G2 acceptance, or human certification follows.

Multibyte images supplied later are assembly artifacts only for this review;
no checker expansion or extra protocol/host implementation is authorized by
this report. User's final scope is researchG2 plus report, not solving all
candidates.

Related author research report: `../candidate-b-search-report.md`.
No additional simulation or scope extension was performed after final source
confirmation. Independent checker work is complete under the user's research
and report scope.
