# Independent causal I2C peer (simulation only)

`i2c_open_drain_peer.sv` is a new native-SystemVerilog **environment fixture**,
not a candidate controller, synthesizable hardware model, or archived-code reuse.
It observes only `scl_wire`, `sda_wire` and fixture `reset_n`. Outputs
`scl_pull_low`/`sda_pull_low` mean low when 1, release when 0. The bench must
resolve controller and peer low/release drivers onto pulled-up bus nets.
There is no controller-state, command, future schedule, or runtime host input.

Authority read: repository `AGENTS.md`, `docs/g1-approval.md`,
`docs/workflow-separation.md`, `docs/workloads.md` section 6,
`docs/reset-recovery.md`, and the parent directory's `notion-start.json`
(theses, G2 and G2.01). No project/Notion/reset implementation changes were made.

## Configuration and behavior

Parameters are bench-preloaded and constant during simulation:

| Parameter | Default / meaning |
|---|---|
| `MAX_BYTES` | 16 captured write bytes and packed read-buffer capacity |
| `ADDRESS` | 7'h52; accepted range 0x08..0x77 |
| `ACK_ADDRESS` | 1; set 0 to NACK a matching address |
| `NACK_WRITE_INDEX` | -1 (ACK all); otherwise zero-based byte to NACK |
| `READ_LEN` | 1; initialized read bytes, at most `MAX_BYTES` |
| `READ_DATA` | 0x3c; byte zero in bits 7:0, MSB sent first |
| `STRETCH_FALL` | 0 disables; otherwise one-based observed SCL falling-edge index |
| `STRETCH_NS` | 0; low hold from that observed fall, at most 1,000,000 ns |

`timescale` is 1ns/1ps; pass numeric nanoseconds for `STRETCH_NS`.
One optional stretch per transaction is intentional. Falling-edge count includes
initial START's SCL fall and continues across repeated START. The peer asserts
stretch only after that actual fall; it never predicts controller release.
The hold can overlap controller low time, so hold duration is **not** identical
to target-added wait. For the test's 10,000 ns hold and 2,100 ns overlapping low,
controller release waits 7,900 ns for actual SCL high. An external checker must
measure added stretch. One hold <=1 ms also stays within the 50 ms aggregate
contract; general multiple-stretch/environment-budget testing is not provided.

The peer samples bytes at observed SCL rises. It changes ACK/read SDA on observed
SCL falls. ACK is driven only for the ninth clock. After a controller read ACK it
sends the next preloaded byte; after NACK it releases SDA until STOP/START.
Repeated START restarts address parsing and read-buffer indexing, while retaining
complete captured writes/counters. A fresh non-repeated START clears transaction
results. Neither writes nor repeated START dynamically compute a read reply.

## Result interface

- `captured_writes`: byte zero in bits 7:0. `write_count` counts complete captured
  bytes, **including a configured NACKed byte**; `write_acked_count` counts ACKs.
- `read_count`: complete eight-bit payloads emitted, whether controller ACK/NACK.
- `result_valid`: a STOP was observed; not a protocol-compliance certificate.
  `active` runs from START through STOP. A new START clears `result_valid`.
- `last_address`, `last_rw`, `address_matched`, `last_controller_nack`,
  `peer_nack_count`, `fall_count`, `stretch_count` expose observed outcomes.
- `start_count`, `repeated_start_count`, `stop_count` are cumulative since fixture
  reset; other counters/results are transaction-scoped across repeated START.
- Sticky `error_flags`: bit 0 write capacity exceeded (NACK/no overwrite);
  bit 1 read underflow (zero-length address NACK or ACK after last available
  byte; release instead of inventing bytes); bit 2 unknown bus during activity;
  bit 3 some truncated-byte interruptions. The last is **not** a complete
  malformed-waveform detector: STOP/repeated-START preparation can introduce an
  apparent first bit, so a one-bit partial phase is not flagged.
- Fixture reset clears validity/counters and releases outputs immediately in the
  digital model, including canceling an active stretch. This does not implement
  or verify ASIC reset/STOP/watchdog/recovery behavior.

## Native self-tests and reproduction

`peer_selftest.sv` has seven independent bus instances driven by procedural test
stimulus (not proposed DUT/controller implementation):

0. Address+write ACKs and two captured bytes A6/59.
1. Read 3C/C3, controller ACK then final NACK.
2. Write81, repeated START, read3C, final NACK; causal 10 us stretch.
3. Nonmatching address NACK.
4. Configured matching-address NACK.
5. ACK first write, NACK second; captured/ACKed counts stay distinct.
6. Fixture reset during stretch cancels the timer and releases both lines.

All seven passed native Icarus compile/simulation. `compile-01.log` and
`run-01.log` retain the first passing run; its `wait_ns` field accidentally used
`%t` and printed picoseconds. `run-02.log` corrects that display to numeric ns.
This was a log-label correction, not a timing/configuration change. There were
no failed executions to discard. `peer_selftest.vcd` is the final digital trace.
`evidence.json` records commands, exit codes and source hashes.

From any directory (all paths absolute):

```sh
/home/dev/protocol-emulator-asic/scripts/run-tool.sh iverilog -g2012 -Wall -s peer_selftest -o /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/i2c-candidate-checker/peer/peer_selftest.vvp /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/i2c-candidate-checker/peer/i2c_open_drain_peer.sv /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/i2c-candidate-checker/peer/peer_selftest.sv
/home/dev/protocol-emulator-asic/scripts/run-tool.sh vvp /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/i2c-candidate-checker/peer/peer_selftest.vvp
```

## Limits and assumptions

This is an ideal digital low/release model with simulation procedural delay,
not physical 0.3/0.7VDD threshold crossings, RC rise/fall, pad delay, metastability,
Schmitt behavior, leakage or electrical qualification. **Glitch filtering is not
claimed.** Simultaneous/invalid input changes are not exhaustively defined.
Threshold timing belongs to the separate parent checker, not these self-tests.
The test stimulus timings are functional exercisers, not qualified Standard/Fast
rate profiles. Error-flag overflow/underflow/unknown/truncation branches have not
received focused tests. No arbitrary malformed bus, multi-controller, 10-bit,
bus-clear, full workload-length, reset lifecycle or stuck-bus coverage is claimed.
No formal/synthesis/physical/ChipSim source-instrumented review was performed.

All constants above are new fixture/test settings, not changed G1 requirements
or selected ASIC resources. The default 16-byte capacity reflects bounded fixture
scope only. This passing component does not establish candidate correctness,
G2.01 acceptance, or an architecture selection.
