# B17 UART RX order — independent source and retained-capture check

**Finding:** One program bit fixes the bit reversal for correctly sampled 8N1 data. In the old early and late captures the first wrong byte is already wrong at the RX RAM write, before host readback. This is a static prediction for the correction and an independent decode of the old logs, not a new simulation.

## Source to image

Control is `evidence/G5/g503-cdc-2026-11-21/uart-rx-deadline-image`, not the original G4 golden. In `image/program.json` change only `/rows/4/dir` from `0` to `1` (PHASE `bits`, zero-based row 4). It is a common header for both phase descriptors, not two changes to `sample_mode`. `examples/g2-connected-model/candidate-c/assemble.py:50,141–145,207–208` places it at **record[111]**, then emits 16 little-endian bytes. `g2_record_fetch.sv:167` puts byte lane *i* back into bits `[8*i +: 8]`. File offset `4*16 + 111//8 = 77 (0x4d)`, bit 7, mask `0x80`: `0x10 → 0x90`. Row word in listing order: `1543100000aeff57000000aeff570000 → 1543900000aeff57000000aeff570000`.

Flipping that bit in memory in the old 256-byte binary gives SHA-256 `9e2181390f3ecd264d3fd2b88d89fc379cd0a133ec973b0e35c37084b222d9ee`, CRC-16/CCITT-FALSE `70b9` (BEGIN bytes `b9 70`), versus old `bb1fc9d49806d8a8cc68fd5fbf165808902817fcf95f681f05b3221e20c4194e`, `fda0`. This predicted binary matches the scratch candidate `image/image.bin` byte-for-byte. Its parsed `program.json` equals the control with exactly the stated field changed. I checked the assembler hash against the control build script and all seven original RTL files against the G4.07 freeze manifest and the old capture receipt.

## Wire, shifter, RAM and readback

`g2_c128.sv:308–317` selects header bit 111 for `serial_dir`. The adjacent bits `[110:107]` still select `input_src=2` = observed P0. `repeat_minus_one=3` executes four phase pairs. Each phase lasts 174 clocks and requests one shift of the observed value at +87 (`sample_mode=0`). For wire value `x`, the successive data cells are `x[0]` through `x[7]`. `g2_ac_serial_payload.sv:166–175` shows the old shift `S ← {S[6:0],bit}` and new shift `S ← {bit,S[7:1]}`. After exactly eight shifts, the old `S[7:0]` is `{x[0],…,x[7]}` and the new `S[7:0]` is `{x[7],…,x[0]}`. RX_PUSH copies S to pending data; the next accepted commit writes that pending byte at the RX count, and host reads addressed RAM without another reversal (same RTL, lines 74–88,145–150,172–175). Byte order across addresses does not change.

Thus old store = `reverse8(x)` and corrected store/read = `x` for **all 256 possible sampled bytes**. An independent integer evaluation of those eight shifts for each input found 240 old mismatches and zero corrected mismatches; the 16 bit-palindromes cannot distinguish directions. For the directed walking-one/walking-zero payload, in increasing RX address order:

```
wire / corrected RAM & READ_RX  01 02 04 08 10 20 40 80 fe fd fb f7 ef df bf 7f
old RAM & READ_RX (prediction) 80 40 20 10 08 04 02 01 7f bf df ef f7 fb fd fe
```

**Shift-out caveat:** `dir` also selects the proposed and registered serial drive bit: **old S[7] → new S[0]** on a drive action (payload RTL lines 82,166–169; pre-shift value when drive and shift coincide). Not a general RX-only knob. For this image both `drive_at=255` disable drive; both `pin_cmd` and `route_cmd` are zero, as is `exit_cmd`; no scalar DRIVE or TX operation exists. The receive-only load has no pin drive permission; OE remains zero. `nbit`, collect, addresses, count and schedule are not functions of S; the literal is reloaded each byte. No payload-dependent route, timer, tail branch or new fetch. BEGIN/checksums and host response CRCs covering changed bytes are expected to change; CRC changes are not extra protocol instructions.

## Where the old data first diverges

I decoded `capture/early.log` and `capture/late.log` directly (not via `observations.json`, the peer byte list or `tests/score.py`). From the first P0 falling transition, I sampled the recorded P0 level at each middle of ten cells, each 174 × 50,005,000 fs. All changes were on this grid; each decoded frame had a low start and high stop. I compared those bytes to each `WRITE`, the settled `RAM` at the same edge and address, and the accepted READ_RX request/reply nibbles (low nibble first; both CRCs verified in both cases).

```
P0, decoded as UART:   00 18 24 3c 42 5a 66 7e 81 96 a5 bd c3 db e7 ff
WRITE, RAM, READ_RX:   00 18 24 3c 42 5a 66 7e 81 69 a5 bd c3 db e7 ff
```

Offsets 0–8 match. At offset **9** the data cells in time order are `0 1 1 0 1 0 0 1` = UART `96`, not `69`. Frame 9 starts at 889,438,935,000 fs early / 10,839,233,815,000 fs late. The commit for address 9, count 9 → 10, carries `69` at edge **19395 / 218371** respectively; settled RAM is `69`. Both READ_RX(0,16) replies are `a2 10 00` + the RAM line above + `26 ae` (little-endian CRC). All subsequent offsets also match. This is the first and only *byte* divergence; it is not a host nibble-packing artifact. The other 15 test bytes and the single-byte A5 are palindromes.

## Unchanged deadlines and limits

The rows containing `LIMITEVT 201960` and `LIMITEVT 239950` did not change. E=0 on RUN entry, no stamps, `Now=run_ticks+1`, equality expires; row 7 installs the later absolute limit after the first push, not when a start is merely seen. Additional bytes do not extend that limit. For identical directed stimuli under the old continuous clock, final START-OK edge 1126 and settled RUN 1127 give these expectations:

| Case | Terminal / count | Clocks from RUN | Clocks from START-OK |
|---|---|---:|---:|
| Idle high | FAULT/0x11, 0 | 201960 | 201961 |
| One A5 then idle | FAULT/0x11, 1 (A5) | 239950 | 239951 |
| 16 adjacent, early; same start/cell schedule with walking data | DONE/01, 16 | 28783 | 28784 |
| 16 adjacent, 9.999875-ms start | DONE/01, 16 | 227759 | 227760 |

The two silence paths leave 39 clocks to the 202,000-clock first observation bound and 25 clocks to the 239,976-clock 12 ms bound respectively, both from START-OK at 19,998,000 Hz. The positive cases must complete by that latter bound **with exact** wire-to-host equality. The old early/late timing values are measurements of the control fixture; equal timing for the correction is a prediction, not independent candidate runtime evidence.

Both scalar WAITs (`cond=2`) and the PHASE sample source read **uio_in[0]/P0**, not documented UART RX `uio1/P1` (`docs/workloads.md` §§3–4). No remapping or connector/pad qualification. `wait_stop` waits for a high level with `stable_ticks=2`; it does not fault immediately on a low stop sample with framing reason `0x18`. A later high can satisfy it; persistent low can time out instead. Valid directed frames and silence say nothing about malformed-stop discard/recovery, break, jitter, all clock/peer phases, analog margins, or electrical behavior. This program change also does not repair fault image invalidation/partial flags or reset/STOP behavior. No RTL, simulator, Git, Notion or project-file changes by this reviewer.
