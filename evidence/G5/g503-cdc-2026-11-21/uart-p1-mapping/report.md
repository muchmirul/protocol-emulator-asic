# P1 receive test stopped at reset; no UART result

**The P1 image is verified statically. Integrated P1 reception is untested.** The [separate image](build.json) passed the assembler and raw-row validator. Independent [source review](mapping-review.md) confirmed four selector changes, one bit each in rows 3, 4, 5 and 10. These move the two start waits, serial sampler and stop wait from P0 to P1; the other instruction bits and all seven frozen B17 RTL files are unchanged. P0 held high would distinguish start and data on P1, but not an incorrectly selected stop-high input. The row-5 decode was checked separately.

**Observed:** [compile](capture/compile.exit) exited 0. The sole [native run](capture/after_run.log) exited 1 at 25,002,502 fs (first rising reset edge + 2 fs). The only pin levels printed were P0=1 and P1=1 at 1 fs. The failing check at `suite/tb_deadline.sv:108` combines the unused inputs and all output enables; it did not print which bit or value failed. No request, RUN, transmitted UART vector, RX write, RAM readback or CRC-checked host reply occurred. The functional scorer was not run. This is not evidence of a driven pad or a bad receiver.

**Explanation from frozen source, not a captured waveform:** the host registers `core_clear` on reset edge one, then the core and pin block consume it on the following edge. The bench checked for known-zero output enables one edge too early for this cold-start functional test. This does not dispose of B17's separate [first-edge release failure while driving](../report.md).

**Disposition:** preserve this first failure; no retry. A separately scoped receive test should record raw input and OE values on both reset edges, distinguish cold-start initialization from the first-edge isolation requirement, and keep the full ownership, byte and host checks during the transaction. No RTL, timing constants or golden image changed; no board access or G5.03 acceptance.

[Attempt command and lock record](suite/attempt1.log) · [bench diagnosis](bench-diagnosis.md) · [source hashes](capture/inputs.json) · [original test plan](plan.md). Raw fatal log SHA-256: `3650870a6829d8dd4fbb6fefc5af90b6581b3aaa0994f6de1fcbab9ca159ade9`.
