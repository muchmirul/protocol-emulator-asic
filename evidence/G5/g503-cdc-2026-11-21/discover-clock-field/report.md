# What clock does frozen B17 report to a host?

**DISCOVER reports 20,041,728 Hz, not 20,000,000 Hz.** This is a hard-coded capability value, not a measurement of the clock that ran the test. Also, a host using the [documented response framing](../../../../docs/interfaces.md) cannot validate this reply: the length byte does not include STATUS. The timing bounds in clock edges do not change.

### Bytes accepted on the host link

The [saved B17 reload capture](../arm-reload-backpressure/capture/edges.csv) begins with a DISCOVER exchange. The [decoder](audit.py) reads only pre-edge ready/valid transfers for frame 0, combining the low nibble first. Request edges 13…20 give `00 00 0f 1d`; response edges 21…76 give the following **28 bytes / 56 nibbles**. The label `payload` below includes the status byte as in the specification, regardless of how B17 counts LEN.

```
op LEN | payload (24 bytes starting with status)                                      | CRC lo hi
80 17  | 00 01 28 c1 01 00 01 10 10 18 00 d0 31 01 80 84 1e 00 f0 55 00 00 01 00   | 17 5a
```

* **Length:** `docs/interfaces.md` §§4–5 specify `STATUS, RESULT[LEN−1]` and 24 payload bytes for DISCOVER. The frame contains all of them: one `00` status plus **23 result bytes**. B17 emits LEN=`17` hex (23), whereas the spec requires `18` hex (24). No result byte is missing. A decoder following the documented LEN consumes the last payload byte and the CRC low byte as its CRC (`00 17`, value `0x1700`); its calculated CRC is `0xf834`, and `5a` remains. That is a **derived parser outcome**, not a second host run. Over the full B17 body, CRC is `0x5a17`, matching the trailer. The archive checker used B17's `5+LEN` total size, so its CRC pass does not establish interface compatibility.
* **Clock:** payload offsets 10…13 are little-endian `00 d0 31 01` = `0x0131d000` = **20,041,728 Hz**. The contract at §3 and the layout at §5 specify 20,000,000 (`00 2d 31 01`). The field is high by **41,728 Hz (+2,086.4 ppm)**. The ±100 ppm operating-clock assumption is separate; the wrong field does not show that a physical clock is fast. [Frozen host](../../g501-adversarial-seeded-2026-11-19/rtl/g303_nibble_host.sv) lines 245–256 assign 23 result bytes and these exact literal clock bytes; lines 386–388 form the body and CRC. The historical [G3.03 repair note B4](../../../../docs/g303-results-v1.0-draft.md) says “clock 16 -> 20 MHz”; it is not byte-level evidence for B17.
* **Controls:** status OK, wire revision 1, architecture `c128`, format 1, capacity 256, TX/RX 16/16 and max payload 24. The adjacent timer fields decode to **2,000,000 watchdog cycles, 22,000 short-wait cycles, 65,536 host-gap cycles**, as specified. Matching advertised counts are not proof of enforcement at the right event.

### Consequence for deadlines

| Count | At the specified nominal 20 MHz | If divided by the DISCOVER field |
|---|---:|---:|
| 65,536-edge host gap | 3.276800 ms | 3.269978 ms |
| 2,000,000 RUN edges | 100.000000 ms | 99.791794 ms |
| 4,259,840-edge whole-transaction bound, including rejections | 212.992000 ms | 212.548539 ms |

Using the reported frequency would understate these durations. Use actual supplied clock edges or the stated clock-range assumption for wall time; do not infer the oscillator rate from a discovery packet. The [whole-transaction report](../host-transaction-lifetime/report.md) now distinguishes 24 payload bytes from 23 result bytes. Its two maxima, 4,128,768 and 4,259,840 edges, still bound final transfer **or** blocking under continuous selected operation without reset or physical STOP. They are not delivery guarantees. No change to RTL, protocol, loader, timeout, hardware or approval status.

**Reproduction:** from this directory `python3 -B audit.py` exits 0 and reproduces [result.json](result.json); `python3 -B audit.py --require-contract` emits identical JSON and exits **2** for the observed contract mismatches. `sha256sum -c manifest.sha256` checks the evidence files. [Inputs](inputs.json) pin the source to the B17 freeze and the transfers to the archived hashes. This is a re-decode of a simulation capture, not a new simulation, clock measurement or installed-pad test.
