# G5.03 Option B — offline adjudication of retained reply bytes (2026-12-09)

**All three retained byte sequences pass the documented §4 decoder. The complete simulated wire frames and simulator exit remain NOT ADJUDICATED. D07-v2 remains uninstalled.**

Owner decision `b2f15f0`; original [attempt](../lenfix-verify-2026-12-09/report.md), commit `68d2a7f`, host SHA-256 prefix `94300d1f04d6`, job `9f187c30-00fb-42f2-88bf-a98dd339c63f`. The original checker and its tuple-unpacking failure remain unchanged. A separate [offline checker](check_capture.py) uses the unchanged [G1.03 §4 contract](../../../../../docs/interfaces.md). It checks reply tags/order, opcode, STATUS, LEN range, exact captured byte span and little-endian CRC-16/CCITT-FALSE.

| Reply | OPCODE | LEN | STATUS | Captured bytes | Received and recomputed CRC word |
|---|---:|---:|---:|---:|---:|
| DISCOVER | 80 | 24 | 00 | 28 | 9fd8 |
| STATUS | 81 | 17 | 00 | 21 | 555d |
| Invalid opcode 30 | b0 | 1 | 01 | 5 | 1173 |

[Qualification](qualification.log): six test methods passed (rc=0). Controls include the published CRC vector, a fixed valid frame, wrong CRC, illegal LEN at both ends, truncation, extra logged byte, nonresponse opcode, wrong STATUS with valid CRC, malformed or incomplete capture and nonzero CLI exit. [Capture check](offline-capture.log): 3/3, rc=0. Independent review by `g503-offline-review` (`sub-53525e3e`) computed the same three words with a separate bitwise implementation and confirmed the limitations below. [Manifest](manifest.json) pins both commands and their inputs/outputs. The original nine observed source/tool pins and three retained artifact hashes match; that is a checkpoint identity check, not independent worker-side launch provenance.

The old bench uses observed LEN to choose how much to read. It does not record `R_VALID`/`H_READY` immediately after each final nibble. The next two successful commands support eventual readiness after DISCOVER and STATUS: `R_READY` is off outside `get`, so a persistent unread nibble would block the next request until timeout. That is not a direct boundary witness, and there is no subsequent request after the rejected opcode. Static RTL predicts the drain: `resp_len=d_len`, `last_rbyte=4+resp_len`, and the accepted high nibble of that byte clears `resp_active`. It is not a same-attempt pin observation. The old job snapshot had no independent simulator rc or supervisor check receipt. `PASS lenfix reply capture` and `$finish` are not an exit-code receipt.

This supersedes “no adapter verdict” for **the three logged sequences only**. No new HDL run, RTL or contract edit, job action, install, push or gate move. B17 frozen; the no-progress pass is pre-LEN only; G5.04 scopes unchanged, G5.05 blocked, G6/G7 held; C3 and combined attempt unused.

## Proposed next check — requires its own execution grant

One bounded candidate-only HDL attempt on the same host SHA. Prepare and pin the exact bench/manifest and tool route before execution. Use a fresh output path; preserve the interrupted job and all retained artifacts. No B17 run, RTL edit, install or release.

- For each of the same three requests, capture pin-level accepted nibbles (`R_VALID && R_READY`) without using reply LEN to stop reading. For these specific no-action responses, expect 56/42/10 transfers. Record the first inactive `R_VALID`, restored `H_READY` after the final transfer, and an idle window even after the last request. Flag premature termination, extra data, unknowns, or a deadline. Compare independently bounded rows against §4 and the expected opcode, LEN and STATUS.
- Retain the cycle-stamped boundary witness, compile/simulation/checker exit codes and streams, pre/post input pins and supervisor receipts. A shell criterion must propagate child failure rather than report the exit of a trailing `echo` or `cat`. Missing or ambiguous evidence remains NOT ADJUDICATED.
- A pass would apply to these three directed replies only. READ_RX's deferred-data path and the LEN revision's no-progress behavior are not covered and overall G5.03/installation disposition remains separate.
