# B17 blocks a stalled host link but does not record LINK_TIMEOUT

**Finding:** On the 65,536th consecutive eligible edge without a transfer, the frozen host blocks the link as required. If timeout is the first host error after reset, the diagnostic must change from clear to `LINK_TIMEOUT` (`0x0E`). In B17 the sticky flag and reason instead remain `0/0x00`. Blocking was observed in the saved integrated test; the diagnostic values follow from the source, not a sampled STATUS reply.

| State before expiry | Required sticky flag / reason at expiry | Frozen B17, source result |
|---|---|---|
| Reset, no earlier host error | `1/0x0E` | `0/0x00`: missing first error |
| Earlier sticky rejection, no intervening clear | `1/first error` | `1/first error`: preserved, not overwritten |

The [interface contract](../../../../docs/interfaces.md) specifies the timer and timeout latch at line 69, the status code at 97, and first-error priority at 100. In the [frozen host](../../g501-adversarial-seeded-2026-11-19/rtl/g303_nibble_host.sv), reset/deselection and physical STOP take precedence over the timer. With neither present, an accepted nibble wins even on edge 65,536. Without an acceptance, lines 449–461 set `link_blocked` and cancel parsing/the response, but write neither diagnostic register. The only nonreset assignment to `sticky_reason` is the dispatch-time first-error latch at 532. Dispatch requires an accepted nibble (135–136); it cannot supply a diagnostic on the expiry edge. `S_TIMEOUT` is only declared (63).

**What the host can see.** `ALERT` combines execution fault, sticky host error and blocked link (657); an oversized length can also block (478–480). An alert is not a timeout code. While blocked, both handshakes are disabled, including STATUS and framed STOP. Physical STOP restores framing and clears the sticky flag, but does not write the raw reason byte (435–445); reset clears both fields. A stale raw reason with the flag clear is not a valid timeout history. No post-STOP timeout readback is required by this finding.

**Why the old PASS stands.** The [bench](../timeout-bounds-2026-11-21/tb_timeout.sv) and [saved log](../timeout-bounds-2026-11-21/timeout-replay.log) cover partial requests, stalled replies and cancellation of a pending START without driving a pin. `blocked()` checks the alert/handshake pins and internal block flag; it never checks either sticky register. Recovery uses DISCOVER, not STATUS. Thus the old timing and cancellation results and the [finish-or-block bound](../host-response-lifetime/report.md) stand. None establishes diagnostic conformance. A future correction should check the flag **and** reason at expiry before recovery, with both initial states in the table; keep the existing boundary-accept and START-cancel controls. This is a verification criterion, not authority to change the design.

[Independent source review](independent-review.md) · [pinned inputs and assignment locations](source-receipt.json). Scope: frozen B17 `57c21a7`, running clock, selected, out of reset, no physical STOP at expiry. No simulation, board access, RTL or timing-constant change. G5.03 remains open.
