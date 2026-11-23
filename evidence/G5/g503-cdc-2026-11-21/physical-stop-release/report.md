# When does the host become ready after physical STOP?

**Frozen B17 was already ready before the first rising edge with STOP low. The archived host sent nothing on that edge.** This distinguishes early readiness from actual acceptance in the G5.03 recovery evidence. It does not change the earlier finding that STOP restored framing after a partial-request timeout.

Let `E` be the rising edge that sampled STOP **high** in the [existing timeout bench](../timeout-bounds-2026-11-21/tb_timeout.sv). The bench uses a 50 ns clock (`:1–13`). The times below follow from its event controls, not from a measured propagation delay or a new waveform.

| Time from E | What the archived bench did or checked |
|---|---|
| 0 | Sampled STOP high after the timed-out request. The bench had dropped H_VALID and R_READY on the preceding falling edge (`:81–86`). |
| +25 ns | Set STOP low on the falling clock edge. |
| +26 ns | Checked `uo[7:4] == 0001`: H_READY=1, R_VALID=0, RUN=0 and ALERT=0 (`:86–87`). The [saved log](../timeout-bounds-2026-11-21/timeout-replay.log) reached the later recovery marker and exited 0. This proves the assertion passed **24 ns before** the first rising edge with STOP low. It is not a 1 ns electrical delay measurement. |
| +50 ns | First rising edge with STOP low. H_VALID was still 0. No request nibble transferred. |
| +75 / +100 ns | `discover()` used `put()`, which waited for the next falling edge before raising H_VALID. The first fresh DISCOVER nibble transferred on the **second** rising edge with STOP low (`:21–27,36–37,48–50,88–89`). The reply task checked status and length and drained the reply; it did not verify its CRC. |

**Why readiness can precede the edge.** In frozen `g303_nibble_host.sv:127–132,435–445,464–468,653–657`, sampling STOP high clears the parser, active reply and block. STOP itself gates H_READY combinationally. If the link is otherwise up, lowering STOP removes that gate; H_READY does not wait for a registered low sample. A fresh valid nibble meeting setup could therefore be captured on the first low rising edge **according to the source**. No such transfer was applied or observed in this capture. This is not evidence of a stale request, data loss or a miscapture.

[Reset/recovery §2](../../../../docs/reset-recovery.md) describes readiness after STOP is sampled low and requires the host to discard old H_VALID and begin a fresh frame. The archived recovery is compatible with a host following that sequence; it does **not** establish that B17 withholds readiness until then. This is about host framing after an off-run timeout, not first-edge protocol OE release during RUN, stopped-clock reset, or pad timing. It neither requires a new host guard interval nor qualifies one.

**Provenance.** The bench, log and [source receipt](../timeout-bounds-2026-11-21/source-receipt.json) matched the archived [manifest](../timeout-bounds-2026-11-21/manifest.sha256); all seven integrated sources matched the receipt for `57c21a7`. See [checked inputs](inputs.json). No new simulation, STA, hardware operation, receiver study, or change to the contract, timing constants or RTL. G5.03 remains open.
