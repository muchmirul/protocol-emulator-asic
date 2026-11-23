# D07-v2 interrupted replay: response-wire review

**234/234 replies pass candidate framing; 0/234 pass `docs/interfaces.md` §4.** I decoded the six original `broader-replays/interrupted/results/*/wire.json` files, not regenerated traffic. Fixture totals: h1-midload 30; h1-spi-midrun 45; h1-uart-midrun 44; h1-i2c-midrun 45; h5-afterstop 26; post-start 44. All 234 request lengths, request CRCs and reply opcodes match. CRC check: `crc_hqx(prefix, 0xffff)`, `123456789` → `29b1`, trailer low byte first.

| Observed response LEN | Calls | Consequence for a strict host |
|---|---|---|
| 0 (211) | BEGIN 11, WRITE 164, COMMIT 10, ARM 11, START 10, framed STOP 5 | Illegal: STATUS alone needs LEN=1. Among these mutating requests, 210 returned candidate OK; one ARM returned BAD_STATE, not evidence that all 211 requested mutations occurred. |
| 16 (16) | STATUS 14, READ_RX 2 | STATUS + 16 result bytes needs LEN=17. Host reads one result byte as part of CRC. |
| 23 (7) | DISCOVER 7 | STATUS + 23 result bytes needs LEN=24. Same shifted CRC. |

For every reply `r`, `n=r[1]`: candidate has `len(r)=5+n` and the CRC over `r[:3+n]` matches its last two bytes. The documented frame has `4+n` bytes; CRC over `r[:2+n]` should equal `r[2+n:4+n]` interpreted little-endian. **No accidental equality in this corpus**, even if illegal LEN=0 is mechanically checked. Equality alone elsewhere would not cure the extra trailing byte. Example DISCOVER: shifted wire CRC `00 17`, expected `34 f8`, actual candidate trailer `17 5a`. All seven DISCOVER payloads report `00 d0 31 01` at payload bytes 10–13, or **20,041,728 Hz**, not the specified **20,000,000 Hz** (`00 2d 31 01`). This is a field value, not a clock measurement.

Malformed acknowledgments do not prove the DUT ignored a mutation; never blindly resend. A host that stops at the documented boundary can leave a candidate reply outstanding. START is pending until its actual last success nibble is accepted; do not infer RUN from a short read or infer no RUN after draining the full reply. Use physical STOP/reset to restore framing and reestablish state before further mutation. The 23 read calls do not themselves modify workload state, but their results cannot be accepted as valid. The six archived candidate-aware directed verdicts still pass their tested checks; this is an interoperability failure, not evidence that the ordinary runs failed. No simulation, hardware access, tracker action, repo edit or constant change.
