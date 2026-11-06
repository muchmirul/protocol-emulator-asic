# Experimental shared serial state path — proposal for review

G2.01 bounded candidate component, not selected architecture. Primary executable source will be SystemVerilog with derived ChipSim connected inspection; this is model authoring, not editing the active ASIC circuit. Proposed experimental constants: one 8-bit Shift state and one 1-bit Driven state, plus explicit control inputs. These are resource choices to test, not new approved chip allocations. No memory, control fetch, synchronizer, output enable, reset-release or protocol controller is supplied for free by this component.

## Why test this connection

SPI exchanges bits while outgoing bits remain needed. That does not necessarily require separate TX/RX shift registers. Once a TX bit has been captured externally, its position can be reused for an incoming bit, provided a separate output latch preserves the currently driven value through the required hold window. UART TX/RX are separate workloads; I2C also uses one data direction per byte with a separately handled ninth ACK bit. This is a sharing hypothesis, not a complete protocol mapping.

## State, connections and controls

| Element | Width | Fixed incoming paths | Outputs |
| --- | --- | --- | --- |
| Shift | 8 | payload_data[7:0]; its own Q[6:0]/Q[7:1]; observed_bit; explicit synchronous clear/load/shift controls | low/high endpoint selector; complete byte Q; shift feedback |
| Driven | 1 | selected old Shift[7] or Shift[0]; explicit synchronous clear/drive controls | held data bit for a future pin-value/OE composition |
| EndBit | 1 derived | old Shift[7], old Shift[0], lsb_first | selected old endpoint |
| ShiftD | 8 derived | old Shift[6:0] or Shift[7:1], observed_bit, lsb_first | left shift with low-bit insertion or right shift with high-bit insertion |
| Conflict | 1 derived | load and shift | reports unsupported simultaneous load+shift; suppresses ordinary updates, no source-order repair |

Ports: clk; clear_execution; load; shift; drive; lsb_first; payload_data[7:0]; observed_bit. Control inputs represent component boundaries only; a full candidate must connect them to finite stored controls and decoding. `observed_bit` is already sampled/conditioned by a future explicit path, not an assertion of zero-latency pin access.

## Exact state-update rules

All RHS and guards read the same old state. Priority is explicit:

| Condition at rising edge | Shift_next | Driven_next | Meaning |
| --- | --- | --- | --- |
| clear_execution=1 | 0 | 0 | Synchronous deterministic execution-state clear; not asynchronous chip reset |
| clear_execution=0 and load=1 and shift=1 | old Shift | old Driven | Invalid resource request: no ordinary update; enclosing control must trap before pin effects |
| clear_execution=0 and no conflict | load ? payload_data : shift ? ShiftD(old Shift, observed_bit, lsb_first) : old Shift | drive ? EndBit(old Shift, lsb_first) : old Driven | Atomic independent accepted updates |
| No rising edge | old Shift | old Driven | Hold |

`load+drive` is legal and Driven receives the OLD Shift endpoint, not new payload. If first-bit drive from newly loaded payload is needed, the programmer must explicitly use a later edge or propose and charge a real bypass path; none exists here. `shift+drive` is legal and Driven again receives the old endpoint. `clear_execution` dominates both conflict and controls. Initial all-zero values are a declared isolated-model scenario for supported ChipSim import, not silicon power-up guarantees.

## Independent intended checks

- All 256 Shift values, both directions, both incoming bit values: shift matches arithmetic bit movement and drive sees the old endpoint.
- Hold, clear dominance, load without bypass, illegal load+shift suppression; reordered source declarations do not change intended behavior.
- Bounded sequence: load TX byte, drive old endpoint, then repeat capture/shift followed by next-bit drive for eight bits. After each shift, verify outstanding TX bits and accumulated RX bits; after eight, Shift equals incoming byte and emitted bits reconstruct original TX. Drive remains held across capture. This is a serial-state lifetime check, NOT an independently qualified SPI waveform.
- UART right-shift receive accumulates LSB-first samples into the correct byte; no automatic ninth ACK/stop sample is included.
- Intentionally wrong same-edge/new-state drive must fail independent expected values.

## Timing and cost limits

Nine state bits here do not include the loop/bit counter, control image, fetch, timing, memory, host, input filtering, output/OE policy or safety. No area savings or complete G1 pass follows. SPI capture and drive can be on separate declared edges within the right bit window; complete latency proof is deferred to the composed model, not silently assumed.
