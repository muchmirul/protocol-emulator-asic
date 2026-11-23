# A legal adjacent UART stream loses its second start on the P0 program

The separate B17 RX image `1f6d` can miss a valid frame even on an ideal digital input. In the example below the peer sends sixteen `FF` bytes with valid stops and no gap. The second start ends two clock observations too soon for the program to accept it. The program therefore writes **15 bytes**, waits for one more, and reaches **FAULT/11**, rather than DONE/01. This is a consequence of the frozen RTL and the identified image, **not a new simulation or a measured miss**.

## Peer waveform and clock

Use [the project envelope](../../../../docs/workloads.md) §§3–4: continuous 19,998,000 Hz local clock, peer baud `115200 × 1.015 = 116928`, ideal digital P0, idle high for at least one nominal bit before arming. ARM TX0/RX16, no reset, STOP or host interruption. The local 174-clock sample period gives 114931.03 baud, within the local ±0.5% allowance. Let `S` be the final accepted START-OK nibble and `R=S+1` the internal RUN edge. All offsets below are in local clocks from **S**.

The peer's ideal period is `B=138875/812` clocks (171.028325). For zero-based frame `i=0…15`, choose ideal start `I=-3.25+10iB`. The only actual edges are start falling at `F=I+3.375` and bit 0 rising at `U=I+B−3.375`; data bits 0–7 and the stop are high. The first fall is at **S+0.125**, not before S. Each displacement is smaller than `0.02B=3.420567`. Start spacing stays exactly `10B` and each low lasts `B−6.75=164.278325` clocks. There is no accumulated jitter and no early stop or invalid frame. Receiver start quantization is a requirement on the receiver, not a constraint on the peer's first phase.

## Consecutive low samples, not just wire length

Let H be the first eligible clock edge that sees the start low. The first WAIT needs 118 observations; subsequent WAITs need 156. In `g2_c128.sv:254–257,405–408`, the first match sets `wait_seen` with count zero; a high clears it. On a qualified start both program paths enter PHASE at H+174, shift at H+261+174k (k=0…7), check stop-high at H+1585…1587, commit at H+1607 and next observe start-low at **H+1682**. These offsets agree with the [174-clock control](../uart-rx-first-byte-fit/capture/after_start_ok.log); the [independent derivation](independent-review.md) traces the row-fetch, WAIT and shift logic. They are relative to the first **observed** low, not to the wire fall.

| Wire frame (1-based) | Actual start-low, clocks from S | Eligible low observations | Result |
|---|---|---|---|
| 1 | 0.125 to 164.403325 | 39…156 supply the required 118 | Qualifies; first `FF` commits at 1646. |
| 2 | 1710.408251 to 1874.686576 | Row 3 is ready at 1721. Edges 1721…1874 inclusive give **154**, not 156. | High at 1875 resets the count. No further low in this frame. |
| 3 | 3420.691502 to 3584.969828 | Already waiting; H=3421. The 156th low is at 3576. | Qualifies. |
| 4–16 | Same period and displacements | Already waiting at each fall; 164 or 165 available. | All qualify. |

Every qualified byte has eight samples inside its respective data cells and three observations inside its high stop. After frame 3, the next WAIT begins less than 1683 clocks after each fall, before the next fall at age 1710.283251. The last write is at S+27262, address 14. The program returns to WAIT at S+27337. The peer stays high; no seventeenth frame was promised. The absolute limit expires at **R+239950 = S+239951 (11.998750 ms from S)**. This misses a valid payload byte, not the 12 ms complete-or-fault deadline. No STATUS or READ_RX was sampled for this construction.

## Controls and reproduction

Keeping the frequency, payload and first fall fixed but removing jitter gives the second WAIT **161** lows and predicts DONE/01 with 16 bytes. Keeping the jitter but moving only the first start 1000 clocks later gives **164** and also predicts DONE/01. These are *analytical controls*, not an extra idle-time requirement. All [six earlier captures](../uart-rx-first-byte-fit/report.md) retain their original verdicts. They did not exercise this waveform.

Run `python3 -B check.py | cmp - result.json` here to reproduce the per-frame rational edge times, counts and controls. `sha256sum -c manifest.sha256` checks the retained files. Inputs: [program and image](../uart-rx-first-byte-fit/image/), SHA-256 `e6c9004bc8e2e46df659433df4e24b91c8cc32ef91702ce15497e2138ba5f111`, [seven source identities](../uart-rx-first-byte-fit/capture/inputs.json), frozen B17 `57c21a7`. This is evidence about **one program on P0**, not the workload pin P1, a pad, or a proof against other programs. No DUT, image, constraint or timing constant changed. G5.03 remains open.
