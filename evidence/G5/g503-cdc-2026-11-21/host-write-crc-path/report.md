# A legal WRITE uses the image CRC register on the reported slow host path

The slow-corner timing report starts at `ui_in[0]` rising and ends at `_62661_/D` falling. The [mapped register](../host-input-budget/path-inputs.json) stores `dut.img_crc[3]`. In one archived WRITE, the input changed in that direction, and the rolling image CRC computed from the accepted bytes changed bit 3 in the required direction. This establishes a functional reason to time the endpoint. It does **not** show that the exact sequence of gates switched on that transfer or that B17 missed the capture.

## What was observed and what was calculated

The checker decoded both nibbles of each byte at accepted rising edges in the [archived capture](../arm-reload-backpressure/capture/edges.csv). All 27 requests and 27 replies match the [transcript](../arm-reload-backpressure/capture/transcript.json), including their CRCs. For each of 16 accepted WRITEs it also matched all 16 bytes and addresses on the core image-write interface. Frame numbers are zero-based.

| Frame 16 (WRITE at offset `0x00e0`) | Evidence |
|---|---|
| Final accepted request nibbles: `C` at edge 1045, `3` at edge 1046 (52,275 ns) | Pre-edge samples: both transfers had H_VALID and H_READY. The second completed the frame CRC `0x3c18`; dispatch was asserted. All four data pins changed, not just bit 0. |
| Host chose WRITE; reply `91 00 00 95 83` | Post-edge action `2` (WRITE); ACK was accepted over subsequent edges. Core image writes at edges 1048–1063 covered addresses 224–239. |
| Rolling image CRC `0x5d6b` → `0x0471`, bit 3: 1 → 0 | **Calculated, not sampled.** Seed `0xffff` at BEGIN; extend over image bytes only, excluding frame headers, offsets and frame CRCs. The final 256-byte CRC `0x6800` equals the value declared in BEGIN, and COMMIT returned OK. Only frame 16 of the 16 WRITEs had both rising input bit 0 on the last nibble and falling calculated image CRC bit 3. |

The final request nibble is **not image data**. In frozen `g303_nibble_host.sv:127–136,195–210,227–243,306–319,498–529`, it completes the received frame CRC comparison. For this otherwise legal WRITE a match selects the CRC update over the payload already buffered; a mismatch leaves the old image CRC. With the same registered state and all other input bits fixed, a final nibble of `2` instead of `3` would compare `0x2c18` instead of `0x3c18` and select hold instead of update. This is a Boolean comparison, not a second frame sent to pins. It demonstrates dependence on bit 0, not sensitization of each mapped cell arc.

## Where the modeled time went

For the **data leg only** in the [saved slow path](../host-input-budget/slow-setup-path.rpt), the input pin crossing was at 5.004807 ns and the endpoint D crossing at 44.146526 ns: **39.141719 ns pin-to-D**. This is not the setup requirement. The separately reported capture-clock path, uncertainty and cell setup set the required time. The archived digital capture supplies no such gate delays.

| Part of this one reported path | Count | Sum of printed incremental delays (ns) |
|---|---:|---:|
| All combinational cell arcs | 112 | 38.919361 |
| XOR and XNOR arcs (subset) | 16 + 31 | 17.081883 |
| `dlygate4sd3` arcs (subset) | 5 | 3.748700 |
| Net increments on cell inputs and endpoint D | 113 | 0.222362 |

The cell and net sums differ from the endpoint subtraction by 0.000004 ns because the printed rows are rounded. Counting arcs does not assign their time to a particular RTL expression. These values are for one reported path, not every CRC path or the worst delay of the chip. Do not mark the path false or multicycle just because image RAM writes continue *after* dispatch: the host CRC assignment is on the dispatch edge. Conversely this evidence does not prove the exact path is sensitizable. Neither a timing exception nor a design change is justified by the transaction alone.

[Independent review](independent-review.md) confirmed the sampled transfers, CRC calculation, cell counts and their limits. The post-edge action code alone is not a transition witness: it was already 2 from the prior WRITE. At dispatch the action index and done flag reset, and the response became active.

**Reproduction:** from this directory, `python3 -B audit.py | cmp - result.json`. The [source hashes](sources.json) cover the frozen RTL, the checked path excerpt and endpoint mapping, the bench, and both archives. The [original reader error](extractor-first-failure.txt) is retained: cold-reset taps contained `x` before the first frame. The corrected reader excludes only pre-frame rows after checking both valids are zero; every in-frame value is parsed unchanged. The reporting run exited 0. No new simulation, STA, hardware access, RTL edit, constraint change or gate acceptance. REQ-020 and G5.03 remain open.
