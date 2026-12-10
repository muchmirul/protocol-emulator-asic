# G5.03 DISCOVER capability-field audit — 2026-12-09

**Records only.** Evidence basis commit `23d726c`. No RTL, contract, checker, boundary-pin, simulation, MCP job, re-freeze, install, push or gate change. Completes the in-flight record from the work log (`G5-20261209-g503-discover-capabilities-in-flight`): reconcile the complete archived DISCOVER capability payload on frozen B17 and on the LEN-fixed D07-v2 candidate against [docs/interfaces.md](../../../docs/interfaces.md) §§3–5 and against every host-side consumer in the repository, and state what a separately authorized correction would have to verify.

## Inputs (SHA-256, see [receipt](capability-field-audit-2026-12-09-receipt.json))

- Frozen B17 DISCOVER reply, frame 0 of the archived reload capture: [`arm-reload-backpressure/capture/transcript.json`](../arm-reload-backpressure/capture/transcript.json) — `80 17 00 01 28 c1 01 00 01 10 10 18 00 d0 31 01 80 84 1e 00 f0 55 00 00 01 00 17 5a` (28 wire bytes, 56 accepted nibbles).
- LEN-fixed D07-v2 DISCOVER reply: [`lenfix-verify-2026-12-09/run.stdout`](../d07-v2-wire-compatibility/lenfix-verify-2026-12-09/run.stdout) — `80 18 00 01 28 c1 01 00 01 10 10 18 00 d0 31 01 80 84 1e 00 f0 55 00 00 01 00 d8 9f` (28 wire bytes).
- Host RTL: frozen B17 [`g303_nibble_host.sv`](../../g501-adversarial-seeded-2026-11-19/rtl/g303_nibble_host.sv) and LEN-fixed candidate [`candidates/d07-v2/src/g303_nibble_host.sv`](../../../../candidates/d07-v2/src/g303_nibble_host.sv).
- Contract and consumer documents as pinned in the receipt.
- Prior records: [historical decode](report.md), its [independent review](independent-review.md), [result.json](result.json), and the [LEN-fixed deferred-READ_RX audit](../d07-v2-wire-compatibility/lenfix-deferred-read-rx-audit-2026-12-09.md).

## Decode of both saved replies against §5

§5 payload (24 bytes including STATUS), little-endian:

| offset | field | spec | B17 (LEN `17`) | LEN-fixed (LEN `18`) | match |
|---|---|---|---|---|---|
| 0 | STATUS | `0x00` OK | `00` | `00` | yes |
| 1 | wire_revision | 1 | `01` | `01` | yes |
| 2:3 | architecture_id | `0xC128` | `28 c1` | `28 c1` | yes |
| 4 | image_format_revision | 1 | `01` | `01` | yes |
| 5:6 | image_capacity | 256 | `00 01` | `00 01` | yes |
| 7 | TX_capacity | 16 | `10` | `10` | yes |
| 8 | RX_capacity | 16 | `10` | `10` | yes |
| 9 | max_frame_payload | 24 | `18` | `18` | yes |
| 10:13 | nominal_clock_hz | `00 2d 31 01` (20,000,000) | `00 d0 31 01` (20,041,728) | `00 d0 31 01` (20,041,728) | **no, both** |
| 14:17 | run_watchdog_cycles | 2,000,000 | `80 84 1e 00` | `80 84 1e 00` | yes |
| 18:19 | short_wait_timeout_cycles | 22,000 | `f0 55` | `f0 55` | yes |
| 20:23 | host_gap_timeout_cycles | 65,536 | `00 00 01 00` | `00 00 01 00` | yes |

The two saved replies are byte-identical except LEN (`17`→`18`) and the CRC trailer (`17 5a`→`d8 9f`). The only capability field off spec, on **both** revisions, is `nominal_clock_hz`: `0x0131D000` = **20,041,728 Hz** versus 20,000,000 (`0x01312D00`), +41,728 Hz (**+2,086.4 ppm**).

CRC recomputation (CCITT-FALSE, check vector `123456789`→`0x29B1` verified offline):

- B17: CRC over all 26 body bytes = `0x5a17`, matching its own trailer. A §4 parser using the wire LEN `17` computes `0xf834` over the first 23 body bytes and reads trailer bytes `00 17` — a derived parser mismatch already recorded in the historical decode; it follows from LEN excluding STATUS, not from this field.
- LEN-fixed: CRC over the first 26 body bytes (`2+LEN`) = `0x9fd8`, matching the trailer; the §4 parser is now consistent. This is why the saved 3/3 byte verdict (shape/opcode/LEN/STATUS/CRC) holds within its scope.
- If only the clock field were corrected on the LEN-fixed frame, body `80 18 00 01 28 c1 01 00 01 10 10 18 00 2d 31 01 80 84 1e 00 f0 55 00 00 01 00` would carry CRC `0x00e0`, trailer `e0 00`; LEN, byte count (28 wire bytes, 24 payload) and every other field would be unchanged.

## Provenance

- The value is a **hard-coded RTL literal**, not a measurement or a parameter. Frozen B17 host, OP_DISC branch (`evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/g303_nibble_host.sv:245–256`, body/CRC at 387–388) and LEN-fixed candidate (`candidates/d07-v2/src/g303_nibble_host.sv:268–280`, byte `8'hD0` in the `d_result` concatenation at line 276) both emit `00 d0 31 01`. The candidate inherits the literal from the B17 line.
- The [G3.03 fix log](../../../docs/g303-results-v1.0-draft.md) §6, item B4, records the intent: “DISCOVER constants: arch 0x28C1 -> 0xC128 (LE), clock 16 -> 20 MHz”. So the intended value was 20 MHz and the constant written was 20,041,728; the [historical independent review](independent-review.md) confirmed no repo-approved exception to the field in the interface, change record or engineering reports.

## Consumer scan (what the mismatch implies)

- **No host-side tool in the repository validates the spec value, and none uses the advertised field for timing.** The only spec-checking consumer of the field is the audit script itself ([audit.py](audit.py)), which decodes it and flags the mismatch.
- **Legacy testbench oracles are DUT-matched, not spec-matched.** `evidence/G3/g303-2026-11-12/common/build_cases.py:19` and `evidence/G3/g305-end-to-end-2026-11-15/tb/build_scenarios.py:44` hard-code `DISC_RESULT = "0128c101000110101800d0310180841e00f05500000100"` — the 23-result-byte string **with the wrong clock bytes** — and `evidence/G3/g305-end-to-end-2026-11-15/report.md:129` states it explicitly “(matches DUT d_result)”. Every archived `crcok=1` DISCOVER line in G3/G4/G5 native logs therefore matches the DUT’s own output; it is not a spec conformance witness for the clock field.
- **The documented host model uses the spec 20 MHz, not the field.** [docs/g303-host-protocol-analysis-v0.1-draft.md](../../../docs/g303-host-protocol-analysis-v0.1-draft.md) lines 63–82 specify the layout (`[10:13]nominal_clock_hz=20000000`) and derive its cross-checks (2,000,000 cycles = 100 ms, 22,000 = 1.1 ms) at 20 MHz. The DUT’s own timers count clock edges and are verified by edge count, so the field does not drive any DUT behavior.
- **Consequence if a host trusted the field:** wall times derived from advertised cycles would be understated by 0.2082% (65,536-edge gap 3.269978 ms vs 3.276800 ms; 2,000,000-cycle RUN 99.791794 ms vs 100.000000 ms; 4,259,840-edge transaction 212.548539 ms vs 212.992000 ms). This is a metadata accuracy defect, not a measured clock error and not an adapter-budget failure (±100 ppm is the adapter assumption, and nothing measured here touches it).

## Disposition

1. **Isolated metadata defect, not a capability-level mismatch.** Eleven of twelve capability fields match §5 exactly on both revisions, including the architecture/format/capacity/counts a host would gate on; the timers are edge-counted and independently verified. The defect is one hard-coded literal in the host RTL, inherited unchanged into the LEN-fixed candidate.
2. **The saved 3/3 byte verdict remains valid in its stated scope** (frame shape/opcode/LEN/STATUS/CRC) and says nothing about capability values; a future PASS of the frozen `83c29e6` three-reply boundary check must disclose this field mismatch, as the run card already requires.
3. **Deferred READ_RX is unaffected and remains NOT ADJUDICATED** (separate obligation, unchanged).
4. **Frozen B17 is not touched** by this record.

## What a separately authorized correction would have to verify

Candidate-only (D07-v2 is uninstalled; no B17 change, no re-freeze):

1. Edit the one literal `8'hD0` → `8'h2D` in the candidate OP_DISC `d_result` (line 276) so payload [10:13] = `00 2d 31 01`; pin all other inputs.
2. Re-emit the DISCOVER reply and verify: LEN still `18`, 28 wire bytes, 24 payload bytes, every other field byte-identical to the saved capture, and CRC trailer `e0 00` (recomputed, not asserted).
3. Verify the producer chain: the value must come from the host literal (this audit), with the bench/checker still not reading the field; a spec-conforming checker that validates all twelve §5 fields would be the first consumer to witness the corrected value.
4. Disclose in any downstream boundary/attempt record that the pre-correction captures (B17 frame 0, LEN-fixed 3-reply save) advertised 20,041,728 Hz.
5. This correction is a candidate edit and needs its own grant; it is **not** part of the frozen `83c29e6` card, which must stay unchanged, and it grants no installation or execution authority.

## Limits and disclosures

- Records-only static reconciliation and arithmetic on saved bytes; no new simulation, no MCP submission, no hardware, no Notion or repository state change beyond this record and its receipt.
- The delegated independent consumer review `g503-discover-consumer-review` (`sub-54821cbf`) exited without replying: its provider reported a usage-limit park (session parked, zero work performed, verified from the child session log). The consumer scan above was therefore completed inline by this session with the same read-only bounds; no other delegation was used for this record.
- No claim is made about installed or physical clock behavior. The ±100 ppm adapter budget, pad timing and G6.01 constraint qualification are untouched.
