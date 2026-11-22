Static oracle (selected, reset released, clock running). Core START acceptance sets `run_ticks=0`; it follows the host’s final START-response transfer by one edge. On each subsequent edge with pre-edge `running=1`, 22-bit `Now=zero_extend(run_ticks)+1` is counted, even on STOP/fault. Old ticks 1,999,998 gives Now 1,999,999 (no watchdog); 1,999,999 gives 2,000,000 (expiry).

Use a decoded RX_PUSH with shift_valid, collect, eight bits, no pending byte, and count=capacity. Before expiry this yields FAULT/0x17; at expiry FAULT/0x10 wins. Sample physical STOP on that same collision: expect STOPPED/0x03, not FAULT, with host transfer cancelled. STOP also invalidates image/arm and marks the interrupted run partial. All three suppress enqueue/commit, freeze RX prefix and TX consumption, release pins, and count the final edge. Verify the prefix by READ_RX. A separate push *with room* one edge earlier tests cancellation of a genuinely pending commit at expiry.

G1.06 requires post-priority STATUS. RTL snapshots pre-edge fields at final request-nibble dispatch; its host FAULT monitor updates on a later non-dispatch edge and does not clear image_valid. Later STATUS can check settled ticks/reason/partial but cannot establish collision-edge coherence or excuse retained validity. STOP cancels a coincident STATUS entirely.

Depositing only run_ticks before sampling, then observing real push/full, veto, and terminal outputs, checks local arbitration at the injected boundary. It does not demonstrate two million uninterrupted increments from START, natural collision reachability, all wait/host interleavings, or physical timing.

Sources: reset-recovery §§3–5; g2_c128:345–386; g2_ac_serial_payload:74–87,109–115,145–149; g303_nibble_host:274–287,434–445,498–502,635–642.
