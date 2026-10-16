# G1 owner approval — provisional baseline for G2

Decision date: 2026-10-16. The owner answered **"ok approve"** to the final
question approving G1 as a provisional specification baseline and proceeding
to G2 architecture comparison. This is the authoritative approval addendum to
the revision1.1 package at local commit40dad9bb6e0e167574ab56b977725e6207d26c3b.
It supersedes pending-owner-approval wording in the retained review snapshots.

## Decisions confirmed through the questionnaire

1. **Bounded starting scope:** UART115200 with separate TX/RX; SPI controller
   modes0–3,1MHz within bytes with inter-byte gaps; I2C7-bit controller targeting
   100/400kHz under its documented envelope. Finite1–16data-byte transfers,
   combined I2C write+read total at most16, one active protocol, no streaming.
   Later extensions are reviewed separately; new programs after fabrication must
   fit fixed hardware. Larger transfers/concurrency/streaming are not guaranteed.
2. **Host operation:** local MCU/FPGA adapter, preload program/input data, run
   independently, then read results. Dedicated input/output pins carry host
   traffic; all eight bidirectional pins remain available to protocol programs.
3. **Temporary resources:**20MHz,128–256byte program exploration,16byte TX/RX
   and40% mapped standard-cell usable-area objective are starting comparison
   targets, not permanent limits, measured capabilities or organizer mandates.
   Final budgets must follow program sizes, worst-case timing and area evidence.
   Do not reject a useful candidate solely to preserve an unsupported estimate.
   Record a budget mismatch and propose a reviewed change instead of silently
   changing limits or reporting a failing contract as passed. Q1 workload scope
   remains in force until a separate change is approved.
4. **Independent verification:** separate data, pin-timing and fault checks;
   preserve negative results. After hardware/interface freeze, select a genuinely
   new previously unimplemented protocol distinct from UART/SPI/I2C and execute
   it using loaded program/configuration only on unchanged hardware. Hardware
   changes require re-freeze and selection of a different unimplemented protocol.
   No held-out protocol is chosen now. AI review is not human certification.
5. **Safety/recovery:** hangs and illegal operations stop execution and release
   outputs; preserve only complete received bytes, marking interrupted results
   partial; require recovery/reload. Physical STOP and independent timeout
   protection are required. Emergency release need not finish a legal protocol
   waveform; external devices may need reset. Exact timeout values stay
   provisional. Synchronous STOP/timers require a clock; clock loss needs the
   documented asynchronous reset/selection-isolation path.
6. **Final gate decision:** approve the above as the provisional G1 baseline and
   proceed to G2. Detailed timing, electrical and interface proposals are working
   assumptions to test, not achieved results or separately certified choices.
   Material changes return to the owner before hardware freeze. Organizer rules
   and source-backed protocol constraints are not waived by provisional status.

## Disposition and limits

- G1.01 remains Done under its earlier approval. G1.02–G1.07 may be marked Done
  for their specification/review deliverables; G1 may be marked Passed with this
  provisional-baseline qualification. Earlier questionnaire notes kept Review
  pending this final confirmation; those are historical, not unresolved votes.
- All design verification remains **Not run**. The previous27+12 document checks
  are historical specification evidence, not hardware tests or this approval.
- The owner's approval is not independent human technical certification and does
  not satisfy the later human review of generated-code tests.
- G2 architecture comparison is authorized. No architecture, ISA, memory
  technology, implemented capacity, actual frequency or physical fit is selected.
- No numerical constants, RTL/config/tests/tools, official tool pins or physical
  allocation change in this approval. No simulation/formal/synthesis/route/
  precheck/ChipSim run and no public push/release is authorized by this record.
- Historical evidence directories remain byte-for-byte unchanged. Their manifests
  refer to their recorded revisions, not later approval annotations in current
  docs. Current approved technical matrix remains the revision1.1 correction
  matrix, read together with this approval's provisional-target conditions.

## G2 handoff

Read the relevant Notion G2 task and its acceptance before starting each step.
Compare candidate mappings and whole-system costs using explicit common
assumptions; measure image sizes, critical paths and resource/physical costs.
Report unsupported tools and missing evidence before relying on them. Use
independent checkers. ChipSim's combined source/waveform view is the preferred
hardware-review view, but does not replace missing formal/physical/analog tools
or evidence. Revisit Fast-I2C observation compensation, SPI return capture,
fixture/pad qualification and resource fit. Bring material spec changes back
for owner review rather than silently weakening the baseline.
