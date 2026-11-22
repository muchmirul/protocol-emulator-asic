# B17: timed addressed write / repeated START / two-byte read

**Use `stable-sample.json` for this directed workload.** On the unchanged B17 Tiny Tapeout top, it returned the two bytes actually sent by the peer in all 36 reads. All nine peer refusals ended with STOP and no extra data. All 39 in-profile cases passed the applicable digital waveform checks. Six additional reads succeeded with the target deliberately asserting ACK at 3.45 µs: their only timing failure was the target exceeding the project's 3.0 µs ACK-valid limit. These results do not close G5.04 or qualify physical pins.

## Test and result

The host loads 16 complete rows (256 raw bytes), entry 0; the 263-byte image container is not sent. ARM remains `02 02 A4 3C`. The target at 7-bit address `52` supplies either `C3 69` or `3C 96` without a host or program change. Successful transcript: START, A4 ACK, 3C ACK, repeated START, A5 ACK, first byte controller ACK, second byte controller NACK, STOP. The checker examines resolved SDA and both driver enables, including handoffs with no SDA transition. The host returns DONE/01, TX/RX 2/2, 10,155 ticks; both bytes must match in a CRC-checked READ_RX. Address-W, payload and address-R refusals return DONE/02, TX 1/2/2 respectively, RX 0, at 2,327/4,175/6,345 ticks. No READ_RX is requested for an empty prefix.

Each matrix uses three actual clock periods (50,005/50,000/49,995 ps), two data streams, and six measured A5 ACK delays: 1 ps; 20 core periods minus 1 ps and exactly 20 periods (the old image cutoff); 2,000,001; 3,000,000; and 3,450,000 ps. The nine refusals are three refusal locations × three clocks. At 20 MHz the measured intra-leg periods range from 10.20 to 10.40 µs. Across all clocks and paths, shortest SCL low/high are 4.999500/4.299570 µs versus project minima of 4.90/4.20 µs. The probe measures A5 latency from SCL falling after bit 0 to target-only SDA low and checks at least 300 ns setup before the ninth rise. STOP/Sr setup rises do not count as data periods; complete pulse widths are still checked. No threshold was relaxed.

## Why keep two images?

| 256-byte program | SHA-256 of raw WRITE bytes | Registered-input fixture | Direct-input frozen TT top |
|---|---|---|---|
| `program.json` (mask, fall + 1 tick) | `c5839fa684793514268b203c4848edbb2918dd3eecd29bb0a836f8b23f56b2f8` | 45 functional passes | 45 functional passes |
| `stable-sample.json` (separate last bit) | `dd9112c3fe5c25ed3e8c92a5b70cdfdc9962553d8a0b958bb9ebf74e13b058dc` | 45 functional passes | 45 functional passes |

Four matrices, 981 valid reply CRCs each. The registered fixture drives observed inputs through one testbench flop; the frozen TT wrapper connects `uio_in` directly. A passing host result is not sufficient to distinguish sampling behavior. Read-only direct-top probes at nominal clock, C3/69 and exactly 3 µs target ACK showed:

- Mask program: seven of 16 pin-source shifts consumed a serial bit different from raw SDA at the consuming edge. At 384,325,000 ps, raw SDA=0 but the core shifted 1. The wire had already changed for the next bit. An `always @*` block calling a function that reads an external signal (`g2_c128.sv`, lines 119–125, 221, 310–316) is a plausible simulation-sensitivity explanation, **not a demonstrated synthesis or silicon failure**. No hidden flop inferred. Keep this image and both matrices as controls.
- Stable-sample program: row 9 samples seven bits during SCL high. It saves settled SDA in flag F late in the low preceding bit 0. The spare row 11 drives the ninth-slot mask after the eighth falling edge and shifts the saved bit rather than reading the changing pin then. This uses the same number of rows and same payload; FE/FF are ACK/NACK drive masks, not received bytes. The probe showed all 14 high-phase pin shifts matched raw SDA; the two flag shifts matched F. Both monitored runs reproduced their uninstrumented host replies. This does not measure analog aperture or guarantee arbitrary input timing.

## Replay and evidence

From this directory, use new output directories:

```sh
python3 -B matrix.py /tmp/b17-stable-direct-new stable-sample.json direct
python3 -B matrix.py /tmp/b17-stable-registered-new stable-sample.json registered
python3 -B matrix.py /tmp/b17-mask-direct-new program.json direct
python3 -B matrix.py /tmp/b17-mask-registered-new program.json registered
python3 -B probe.py /tmp/b17-stable-direct-new/0_nominal_2999999 /tmp/b17-stable-probe-new
```

`matrix.py` checks the functional transcript, host result, target timing, and every expected waveform timing result, including the single expected peer failure in the 3.45 µs cases. `timing.py` checks positive and refusal traces. `top_direct.py` verifies the seven-source set against the B17 freeze manifest before running the real wrapper. Inputs and results (including raw 1 ps VCDs, request stimulus, log, image, listing, peer and timing JSON) are in `captures/*.zip`, each with a per-file manifest. `captures/observe-{mask,stable}/` retains instrumented bench, native log and waveform. `results.json` records aggregate metrics. Baseline tag peeled to `57c21a7cb1eef068f5973191520fc33b270c0293`. No synthesizable source or host protocol changed. The earlier timing and delayed-read counterexamples remain in their original evidence directories.

Scope: one fixed addressed combined transaction, ideal open-drain resolution, no stretch, two peer streams and directed refusals. No claim for other lengths, stuck bus, acquisition, filtering, Fast-mode, pad delays, routed timing, platform integration, or exhaustive workload conformance. G5.02/03 dispositions, G5.04 review and owner selection for G5.05 remain separate.
