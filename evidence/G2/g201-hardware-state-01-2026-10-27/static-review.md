# Read-only static review — hardware state 01

Scope: `docs/g2-hardware-state-01.md`, one proposed first reset-release bit only. Reviewed against `AGENTS.md`, `reset-recovery.md` §§2–3, `interfaces.md` port map, and supplied Notion thesis/task snapshots. Read `src/project.v` only to confirm source boundaries; active RTL remains the G0 counter.

## Findings

None within this bounded binary, event-based definition.

- The eight table rows, hold rule and equation agree: asynchronous `!rst_n || !ena` clear dominates a rising edge; otherwise every rising edge captures constant 1; without either event Q holds. No write enable or arbitrary data source is implied.
- `clk`, `rst_n` and `ena` are real wrapper ports with the stated roles. Constant D and the clear wire are designer-proposed connections, not existing protocol RTL or loaded controls. Q is restricted to a future reset-release stage, with old-Q capture semantics and no direct execution/handshake/OE use.
- Omitting STOP/fault from this reset-chain bit does not change G1 priority. Their mandatory independent effects are explicitly retained; this bit is not presented as lifecycle state or as the complete reset/safety path.
- No material G1 conflict identified. In particular, automatic Q rise after reselection does not itself violate lockout because Q grants no permission and the draft explicitly requires separate lockout/external-reset logic. Third-edge readiness and all-output asynchronous masking remain acknowledged, unimplemented whole-system obligations—not established behavior.
- No whole-reset completion, CDC/metastability safety, physical qualification, owner approval, architecture selection or G2 acceptance claim is made. The draft expressly limits the table to binary behavior and proposed hardware.

Assumptions: supplied authority snapshots are the review baseline; the parent-provided owner clarification calls for a true current-state/input/next-state table. No constants changed. No repository/Notion edits, tests, simulation or implementation were performed by this review. This is conceptual AI review, not proof or independent human certification.
