# G1 integration clarifications

2026-10-16, Prime Agent document review; not hardware evidence.

1. Final common envelope is combinedI2C write+readTOTAL<=16data, per target
   stretch<=1ms and aggregate<=50ms,2Mcycle RUN watchdog (100ms nominal),
  22kcycle SCL wait,20MHz+/-100ppm. Earlier worker discussions of200ms,32data,
  0.1%clock,50%area were rejected and are not final contracts.
2. Completion arithmetic now uses actual workload clauses: UART firststart10ms
   plus16adjacent frames at1.5%slowpeer; I2C162periods at95kHz+1msacquisition+
  50msstretch+0.1msspecial phases. No invented cumulative UART gap input remains.
3. Source-key existence check renamed to make clear it is not source
   authentication. Four downloaded primary source hashes independently matched.
4. Host STATUS/READ_RX service in latchedFAULT must remain possible. Only newly
   detected faults preempt command execution, not a continuously latched reason.
5. START_PENDING response timeout explicitly cancels start, invalidates image/arm,
   enters STOPPED and blocks parser until physicalSTOP/reset; protocol OEs stay0.
6. Original G1.01 review is dated history with current approval supersession
   notice. No owner approval of newG1.02–G1.07choices is inferred.

## Final review dispositions R1–R9

- R1: all workload arming/deadline epochs mean RUN entry, not ARM_DATA.
- R2: successful BEGIN_IMAGE added to16-cycle first-response service class.
- R3: pending-start response timeout enters STOPPED, invalidates/disarms and
  blocks link; OEs remain0. Otherwise permitted host transfer counts as progress.
- R4: only newly detected fault events preempt commands; multiple new faults
  choose lowest numeric reason while suppressing all offending side effects.
- R5: narrowed unapproved diagnostic proposal to PEER_NACK terminal reason only;
  no phase/byte index claimed by wire rev1. No new protocol-specific field added.
- R6: FAULT for COMMIT limited to CRC-valid, well-framed, state-permitted semantic
  failures. Malformed frame/length/state rejection does not mutate image/data.
- R7: selected TI peer requires reset/reinitialization after aborted/uncertain
  transfer; CS-high gap alone does not reset shift-register phase.
- R8: reciprocal UART mismatch bound2.0304569%; conservative phase sum0.355393,
  still below0.5. Workload, JSON and validator updated.
- R9: final reports no longer claim publication/commit before actual receipt.
- Held physical STOP preserves an already-recorded interrupted-RX partial flag.
- Retained risk: I2C high-time/rate contract needs actual latency-range/timestamp
  proof in G2. Feasible pin arithmetic is not a schedulable architecture proof.

These are specification changes only, awaiting owner approval. No design,
clock, pad, test, toolchain or physical-allocation constant was modified.
