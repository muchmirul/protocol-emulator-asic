# UART RX bad stop: the saved run timed out instead of reporting framing

**The historical B16 test correctly observed two completed bytes followed by a break. It did not satisfy the framing-fault requirement.** The fixture expected `0x11` and passed. The workload requires `0x18 UART_FRAMING` on a failed stop check, discard of the bad byte, partial prefix, released outputs and invalidated image (`docs/workloads.md` §4.3; `docs/reset-recovery.md` §5).

## What the trace shows

In `evidence/G4/g401-uart-2026-11-16/out/g6-framing-error`, the peer drove P0 with 174 clocks/bit and no gaps. The accepted historical test used MSB first, not the specified LSB-first P1 mapping. At 50 ns/clock the first three starts fell at 74.800, 161.800 and 248.800 µs. The pin was high at the first two stop centers, low at the third. The third stop began at 327.100 µs; its center was 331.450 µs. The peer held low continuously until 10,059.800 µs. The DUT did not drive the pin.

Core RUN began at 59.775 µs. FAULT rose with reason `11` at 10,059.775 µs: **200,000 RUN clocks, 9.728325 ms after the failed stop center**. This is the shortened image wait limit, not the global 2,000,000-clock watchdog. A bounded response and the correct reason are separate requirements. The required stop was low for an entire bit; shifting the scoring point within that bit cannot make it high.

RX count increased at 155.225 and 242.225 µs and stayed at two through the fault. CRC-valid STATUS frame 21 (`98 10 01 …`) reports FAULT, partial=1, armed=0, **image_valid=1**, reason `11`, count=2. The image remained valid contrary to the fault contract. There was no READ_RX before RECOVER, so this shows the prefix **count**, not its stored contents. With the peer released, RECOVER, a full fresh load, ARM and START, the second run reached DONE/01 at 28,084 ticks. Frame 43 returned all 16 fixture bytes. That is recovery, not automatic resynchronization. All 45 logged reply CRC checks passed.

## What carries over to B17, and what does not

The two generated WRITE sequences reconstruct `uart_rx_fastlimit` (`c0ead2be…`, first limit 200000) and ordinary `uart_rx` (`b7f6bbb9…`, first limit 1048574). Both ran on **B16** host `08699ef5…`. The B17 host hash is `5d9b2903…`. The relevant core and scalar decoder are hash-identical; that supports reading their stop logic, not relabelling the trace as a B17 execution.

Decoding the raw binaries finds row 5 is WAIT for observed high, `stable_ticks=2`, next row 6 RX_PUSH. It uses condition 2 (P0) in both historical images and the separate B17 P0 first-byte image, condition 3 (P1) in the separate P1 image. `g2_c128.sv:254–257,405–408` clears the stable count while low; a false WAIT does not retire or branch to a framing fault. If high arrives later and stays high long enough *before expiry*, the WAIT can succeed. The four images contain no programmed FAULT row. On expiry `g2_c128.sv:358–360` selects `11` for this wait, not `18`. This is source evidence, **not** a measured late-high case, B17 break run, or P1 RX result. The B17 P0/P1 images retain their separate first/later limits (201960/239950).

A corrective candidate should distinguish low at the required stop sample from a missing start: test one low stop followed by idle or a valid frame, continuous break, and a high-stop control. Require `18` for the bad stop, no bad byte or further pushes until RECOVER, released OE, invalid image/arm, and exact readable good prefix. Keep `11` for missing data. Measure reason, flags, pin state, READ_RX and recovery separately. No corrective revision was built or approved here.

[Offline checker](audit.py) · [result in ps](result.json) · [independent review](independent-review.md) · [input hashes](inputs.json). From the repo root run `python3 -B evidence/G5/g503-cdc-2026-11-21/uart-rx-bad-stop/audit.py --strict`: expected exit 2 for wrong reason. Without `--strict`, exit 0 prints the identical measurements. No new simulation, hardware access, parameter or golden change. G5.03 remains open.
