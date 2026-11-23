# Independent review: final nibble of a legal WRITE

**Yes at the RTL function and archived transaction level; not established for the full routed path.** In `arm-reload-backpressure/capture`, frame **16** (zero-based), the last accepted request nibble is at edge **1046**. `ui_in[0]` rises between consecutive accepted samples. Independently extending the CRC of the image bytes gives `img_crc[3]` falling on this WRITE. Neither `img_crc` nor any mapped data-path waveform was logged.

## Archived samples versus derived values

Decoded the pre-edge `hn` nibbles on the accepted edges listed in `transcript.json` (`hv=hr=1`), low nibble first within each byte. All 16 WRITE requests, frames 2–17, reconstruct byte-for-byte. All have opcode `11`, LEN `12` hex, successive offsets 0,16,…,240, and response `91 00 00 95 83` (OK). The frozen source header’s “MSB-nibble first” comment is inconsistent with both `byte_done={reqnib,cur_byte[3:0]}` and the saved samples. CRC bit processing is MSB-first within each reconstructed byte, a separate ordering.

| archived sample | `hn` hex | `hv/hr` | `disp` | state | `a_op / a_i / action_done` | response active |
|---|---:|---|---:|---|---|---:|
| edge 1045 pre, 52,225 ns | C | 1/1 | 0 | LOAD | 2/16/1 | 0 |
| edge 1046 pre, 52,275 ns | 3 | 1/1 | 1 | LOAD | 2/16/1 | 0 |
| edge 1046 +1 ns, 52,276 ns | 3 | 1/0 | 0 | LOAD | 2/0/0 | 1 |

`a_op=2` was already present from the previous WRITE; the evidence of a fresh dispatch includes the pre-edge `disp` and the post-edge index/action-done restart. These are saved RTL samples, not pad measurements. Frame 16 starts at 1003; its decoded request is `11 12 e0 00 [00 × 14, e0 0f] 18 3c`. The two-byte offset is little-endian `00e0`; there are 16 image bytes. The request CRC over opcode, length, offset, and image bytes from seed `ffff` is `3c18`; suffix bytes are CRC_LO=`18`, CRC_HI=`3c`. Its final two accepted nibbles `c→3` change **all four** request-data bits, not bit 0 alone.

For the independent image CRC, start at `ffff` after BEGIN (frame 1); chain CCITT `1021`, non-reflected, no final XOR, over only the image bytes `request[4:-2]` of each legal WRITE. At 224 bytes it is `5d6b` (`&8=8`); after this frame at 240 bytes it is `0471` (`&8=0`). Final 256-byte CRC `6800` agrees with BEGIN and the successful COMMIT. Among the 16 final-nibble transfers, 6 have rising bit 0 (frames 2,4,5,15,16,17); only 16 also has the falling rolling-CRC bit. Calculation is reproducible with Python `binascii.crc_hqx(data, previous)`, seeded once for the image, independently at `ffff` for each request.

## What depends on what

Frozen `g303_nibble_host.sv` lines 131–136, 198, 210, 241–244, 306–319, 466–493, 499, 527–529: on final dispatch (`nib_phase=1`, `fbyte=3+f_len`, parsing, accepted), `byte_done` completes CRC_HI, so `ui_in[0]` supplies **received request CRC bit 12**. It is not an image-data bit at this edge. A matching request CRC and legal WRITE parameters select `A_WRITE`, `d_a_len=f_len-2`; the register takes `crc16_ext(img_crc, pvec[16 +: 8*23], d_a_len)`. The offset is skipped. Otherwise a CRC mismatch leaves `d_action=A_NONE`, `d_a_len=0`, and the image CRC holds. The request check can affect both the update selection and the enabled byte count in the computed update.

Static two-case check **at the same pre-dispatch state**, preserving payload, handshake and every other current input bit: final nibble `2` would assemble `crc_rx=2c18`, unequal to `crc_acc=3c18`, hence hold `5d6b` (next bit 3 = 1); actual nibble `3` yields `3c18`, hence update to `0471` (next bit 3 = 0). The mismatch is a Boolean counterfactual, not an accepted archived nibble, not a legal second WRITE, and was not sent to any pins. The actual preceding nibble was `c`, on an earlier parser phase. This shows end-to-end functional dependence with the STA polarity. It does **not** identify a particular sensitized string of mapped gates: other data bits changed, mux side inputs and reconvergent transitions were not captured, and sampled RTL values have no path timing.

## Frozen slow setup report: per-cell delays, not diagnoses

The connected report path starts at rising `ui_in[0]` and ends at **falling D** of the rising-clocked `_62661_`. In the post-fill netlist identified by `host-input-budget/path-inputs.json`, this cell’s D is `net21141` and Q is `dut.img_crc[3]` (verified against the recorded SHA-256). The cell count below includes one **output** arc per data-path combinational instance before `data arrival time`. No capture-clock buffer or sequential-cell setup time is a data-path stage. This classifies library cell types, not HDL expressions; XOR and XNORs need not all represent CRC extension and muxes need not all be update selects.

| data-path output arc class | cells | sum of printed delay increments, ns |
|---|---:|---:|
| XOR2/XNOR2 (16/31) | 47 | 17.081883 |
| mux2 | 10 | 3.312914 |
| other logic (incl. 3 inverters) | 42 | 11.766193 |
| buffers (1 input, 7 fanout) | 8 | 3.009671 |
| dedicated hold/delay gates | 5 | 3.748700 |
| **cell arcs** | **112** | **38.919361** |

The rounded data **net** increments sum to `0.222362 ns`; the input-port/driver row adds `0.004806 ns`. Together the data increments account for `39.146526 ns` from the `+5 ns` external reference (≈3 fs rounding discrepancy in the sum). The displayed time from the input-port row at `5.004807 ns` to D is `39.141719 ns`. XOR/XNOR is the largest class by total delay, ~44% of on-chip delay, not a majority. The largest single cell arc is a NOR4 (`_37484_`, `1.693289 ns`), then hold/delay `hold9662` (`1.305236 ns`). Five delay cells are not 39 ns of delay; removing a counted class is not a validated speedup.

`44.146526 ns` arrival versus `50.515926 ns` required yields **+6.369401 ns** setup slack under the saved previous-edge **+5 ns** launch assumption. This is not the 10 ns before capture contract. Holding internal delays fixed for an input transition at `49.994999−10 ns` would move arrival `34.994999 ns` later, i.e. ≈−28.626 ns slack. That arithmetic is distinct from the separate slow macro Liberty requirement `36.19862 ns`; neither results in a measured board delay or observed bad sample. The archive does not prove the exact STA path sensitized at frame 16, or prove it false; no waiver follows.

**Scope:** read-only text/CSV review and standalone arithmetic, including direct inspection of the archived post-fill endpoint mapping. No simulation, EDA run, hardware, pin stimulus, repository change, Notion edit, or modified design constant. Source/archive identity: frozen RTL SHA-256 `5d9b29037c153e718d553506e7579ceac16d752f86402f229dcf5d8472181e10`, matches `capture/result.json`.
