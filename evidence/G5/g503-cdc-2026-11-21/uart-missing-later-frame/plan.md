# UART RX: one valid frame followed by silence

Test the 12 ms complete-or-fault requirement from RUN arming ([workload §4.3](../../../../docs/workloads.md)) on the unchanged frozen B17 top and its normal 256-byte RX image. This is not a second no-start test: retain the original 16-byte RX capacity, deliver one legal 8N1 frame on the input used by the actual loaded program, verify its committed value, then leave RX high with no further frames. Stop after the deadline observations; do not measure the eventual watchdog by extrapolation.

Use the final START-OK handshake and the actual core RUN entry as separate epochs. Record the peer transitions, decoded byte, completed receive count, terminal state/reason, OE and elapsed edges at and just beyond the 12 ms boundary. Check STATUS and its CRC separately from observations inside the digital top. An unexpected verdict must be retained; no repair or clock/timing change is part of this check. No board or pad claim.
