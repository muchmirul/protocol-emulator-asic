# Independent review: first request nibble to finish or block on frozen B17

**Tight overall: 4,259,840 clock periods (212.992 ms nominal at 20 MHz). Tight for an OK transaction: 4,128,768 periods (206.4384 ms nominal).** The former can end in a transferred rejection or a blocked link, not a successful command. Time zero `E` is the edge accepting the low nibble of the opcode. Endpoints are rising-edge indices relative to `E`, excluding `E` itself; counting both endpoints adds one sampled edge, not one period. Assume released, selected, unblocked, continuously clocked B17, without intervening reset, deselection or physical STOP. No bound on waiting for `E`, wall time with a stopped clock, or recovery after block.

**Source.** `evidence/G4/g404-switching-2026-11-17/rtl/g303_nibble_host.sv` SHA-256 `5d9b29037c153e718d553506e7579ceac16d752f86402f229dcf5d8472181e10`, matched to `evidence/G4/g407-freeze-20261118/freeze-manifest.json` (`rtl_and_reviewed_semantics`). Line references below are to that copy. This is an RTL derivation, not timing measurement or simulation.

* `E` is an accepted transfer and resets `np_cnt`. While `parsing || resp_active`, a request or reply acceptance has priority and resets that counter, including when its old value is 65,535. Otherwise the 65,536th consecutive unproductive edge blocks the link and drops parser/reply state (448–461). Thus each active interval after a transfer ends within `W=65,536` periods in another transfer or block. Idle is untimed. Reset/deselection, reset-release hold, and physical STOP have priority outside this counting branch; they abort, not complete, a transaction (74–81, 393–449). A blocked START_PENDING cancels start; only accepting its final success nibble triggers start (457–460, 537–551). Block need not set a new sticky reason; `link_blocked` itself suppresses both handshakes and asserts ALERT.
* An accepted request with payload `P=0..24` needs `Q=2(P+4)` nibbles: opcode, length, payload, two CRC bytes. Both directions are low nibble first in logic, despite the introductory MSB-first comment (127–136, 466–495). Complete high nibble of CRC_HI dispatches at `T`, at most `E+(Q−1)W`; the accepted dispatch edge itself resets the timer. Post-`T` the reply is active at byte 0 low nibble and excludes further requests. Its last byte index is `4+L` for `L` result bytes, so `R=2(L+5)`, including the separate status byte. The first reply transfer is possible on `T+1`; no extra dispatch cycle or budget is added. CRC_HI can be withheld until `action_done`, but these edges also count as no progress; internal actions do not reset the timer (127–136, 498–515, 537–638).
* Induct over nibbles remaining. At most `(Q−1+R)W` periods after `E` either the reply's final high nibble transfers or a gap expires. A block in lieu of the last transfer costs the *same* last interval, not another one. An arbitrarily stalled peer is not promised delivery.

| Dispatch outcome (241–388) | Q req nibbles | R reply nibbles | Max intervals from E |
|---|---:|---:|---:|
| DISCOVER OK | 8 | 56 | 63 |
| STATUS OK | 8 | 42 | 49 |
| READ_RX OK, count 1..16 | 12 | 12..42 | 23..53 |
| WRITE_IMAGE / ARM_DATA OK at largest supported payload (18) | 44 | 10 | 53 |
| BEGIN_IMAGE OK | 34 | 10 | 43 |
| START OK | 12 | 10 | 21 |
| RECOVER / COMMIT / framed STOP OK | 8 | 10 | 17 |
| Any dispatched rejection, P=0..24 | 8..56 | 10 | 17..65 |

`d_len` defaults to zero; only successful DISCOVER, STATUS and READ_RX set it nonzero. CRC mismatch is checked ahead of opcode/semantic guards, producing BAD_CRC, not BAD_LENGTH. A valid CRC, DISCOVER with P=24 gives BAD_LENGTH after the entire request, with no action; P=24 cannot succeed on any opcode. Pairing the longest permitted request with DISCOVER's longest reply (111 intervals) is impossible. Even the longest *successful* request has only an empty-result ACK.

**Attaining schedules (analytical).** Space every next request transfer exactly `W` periods apart (`H_VALID=0` on the intervening edges); then likewise pulse `R_READY` at each `W`th edge. On a legal CRC-correct empty DISCOVER, dispatch is at `E+7W`; reply transfer 56 ends at `E+63W`. On CRC-correct DISCOVER with P=24, dispatch BAD_LENGTH at `E+55W`, transfer 10 ends at `E+65W`. Both have `A_NONE`, hence no CRC_HI service stall. Alternatively withhold `R_READY` for the entire final interval in either schedule: block at the exact same endpoint.

**No dispatch.** For LEN>24, accepting the high nibble of LEN (fourth accepted request nibble) blocks on that edge: at most `E+3W` = 196,608 periods, 9.8304 ms nominal; no payload/CRC drain or guaranteed reply. An individual partial frame times out `W` after its last acceptance. Tight latest pre-dispatch block for P≤24: `E+55W` = 3,604,480 periods, 180.224 ms nominal. Use P=24, transfer the first 55 of 56 nibbles at boundary spacing, and omit the final CRC_HI high nibble. Before length decoding, a stall likewise blocks within `W` of the last acceptance. No unwritten payload, recovery edge, core run time or next transaction is counted.
