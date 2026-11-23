# Owner accepted the limited G5.02 fallback for REQ-022

Recorded 2026-11-23T02:20:52Z. In response to “Do you accept this limited G5.02 fallback so we can proceed to G5.03, or defer it?”, the owner replied **“yes i accept”**. The engineering method was already selected at `d406b0a`; this is the owner's disposition. Proceed to G5.03 review. No other decision is implied.

The accepted method for REQ-022 (Should) is directed simulation and inspection, restricted to the tested property, configuration, sequence and observation. **Formal remains inconclusive.** No Must is waived. No pad, external SPI or release qualification, candidate promotion, new freeze, or owner-controlled Status change. See the [method decision](fallback-decision.md), [formal review](report.md) and [five-family evidence map](../../g504-sensitivity-2026-11-21/traceability-2026-11-21/fallback-evidence-addendum.md).

## Commits checked in the local work repository

Before recording the decision, the worktree was clean at `37b0ba6`. Checked the following commit ancestry and report/receipt objects in Git; did not rerun tests.

- `d406b0a`: G5.02 fallback method. Frozen B17 remains `57c21a7`. Its bounds guard rejected the invalid successor before drive; after FAULT the image-valid flags remained set even though restart was denied. [Frozen observations](../../g504-sensitivity-2026-11-21/integrated-row-bounds/report.md).
- `ffe5f64`: [D07-v2 directed candidate validation](../../d07-candidate-v2/report.md). The integrated digital tests observed FAULT revoking permission and preserving completed receive bytes. `797df2b` adds [switching, interruption and reload results](../../d07-candidate-v2/broader-replays/report.md); readback receipt `07aebcb`. These results do not replace B17.
- `189bcbe`: [D07-v2 record-fetch block on C3](../../glasgow-c3-planning/candidate-block-feedback/hardware-run/report.md); readback receipt `37b0ba6`. All 20 hardware observations matched the expected rows and native simulation. The fixture supplied revoke. This is not an integrated hardware FAULT or external SPI capture.

Next: [G5.03 review and remaining decisions](../../g503-cdc-2026-11-21/owner-review-after-g502.md).
