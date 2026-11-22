# Receive overflow: how much can the host read?

**The chip returned only completed bytes in these tests. It did not reliably report an empty buffer configuration after RECOVER.** This is a candidate-only simulation of the saved SPI0 program. Sixteen distinct TX bytes were driven over the host port, with a digital MOSI→MISO loopback. The only change between workloads was the requested RX capacity. Each checked wire reply included its CRC.

| RX capacity | Execution result | READ_RX with no prior sticky host error |
|---:|---|---|
| [0](prefix-0.log) | First push faulted, 0 commits, 1 TX consumed | NO_DATA; no RAM read |
| [1](prefix-1.log) | Second push faulted, 1 commit, 2 TX consumed | Retained byte readable twice; (1,1) RANGE |
| [15](prefix-15.log) | Sixteenth push faulted, 15 commits, 16 TX consumed | Full 15-byte prefix and last byte matched; (15,1) RANGE |
| [16](prefix-16.log) | DONE, 16 commits, no overflow | Full 16-byte prefix and last byte matched; (16,1) RANGE |

Overflow produced FAULT reason `0x17` and marked partial RX. No extra commit, write wrap, pin re-enable or illegal read strobe was observed. The three faulted trials reported image-valid=1 instead of 0; the [cap-15 assertion](conformance-15-mode1.log) fails and the [DONE control](conformance-16-mode1.log) passes. This extends the [earlier runtime address-fault finding](../image-buffer-boundaries/report.md); it is not a second image-valid mechanism.

**Additional failure: stale counts in EMPTY.** On RECOVER, READ_RX correctly became BAD_STATE and issued no RAM read. Core initialized TX, consumed TX, RX capacity and RX count cleared, as did the reported state flags, reason and accepted count. Yet the packed STATUS result still reported 16 initialized TX bytes and the previous armed RX capacity. On clean [FAULT → RECOVER](clean-RECOVER-15.log) the pair was 16/15, and on clean [DONE → RECOVER](clean-RECOVER-16.log) it was 16/16. The same discrepancies were observed after an intervening RANGE rejection. Neither a prior sticky error nor an execution fault was needed. This is a metadata failure, not observed access to stale data.

`docs/interfaces.md` specifies that RECOVER clears TX count and that counts without initialized metadata are zero; `docs/reset-recovery.md` defines EMPTY and preservation of the complete prefix in FAULT. In candidate `g303_nibble_host.sv:247,281,289–297,522,627–630`, STATUS uses host `armed_tx`/`armed_rx`; RECOVER clears the core but leaves these host fields unchanged. The bench decodes the candidate's G3 packed fields, not a claim of G1 byte-layout compliance. The prefix-only tests intentionally do **not** count the lifecycle discrepancies as passes; separate conformance modes assert them. No silicon, physical timing, other protocol or exhaustive bound is inferred.

[Source identities and all invocations](run-artifacts.json) · [Owner decision and proposed retests](owner-decision.md).
