# Negative test: corrupt UART RX stop bit (byte 5)

Same DUT image (SHA-pinned, see ../manifest.json) and program; the testbench
peer drives byte 5 with a LOW stop bit. Observed result:

    TERMINAL done=0 fault=1 reason=11 run_ticks=40000 rx_count=15

The corrupted stop desynchronizes the receiver (its WAIT 1 stop check
re-locks onto the next frame's first HIGH), 15 bytes are committed, and the
run faults on TLIM expiry when the stream ends.

Documented limitation (G2.02 assumption): with the pull-up idle level, the
stop check verifies that the bus returns HIGH (liveness) but cannot express a
per-bit framing-error fault - A32 WAIT has no per-wait timeout (ARM 0x17
gate_wait_limit is not consumed in the candidate A fault logic), and the
pull-up always restores HIGH after the peer releases. The TLIM watchdog is
the final arbiter. A stricter mapping would require a per-wait bound op,
which is a candidate A semantics gap to carry into G2.07 architecture review.
