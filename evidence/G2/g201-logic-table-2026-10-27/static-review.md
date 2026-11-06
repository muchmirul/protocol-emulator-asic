# Independent read-only static review — logic table v0.1

Reviewed `docs/g2-logic-table-draft.md` against AGENTS.md, workflow-separation.md, g1-approval.md, the supplied Notion theses/task snapshots, and workloads.md, interfaces.md and reset-recovery.md. Scope: behavioral/state/control table before hardware selection, not an executable encoding or closed cycle model. No repository/Notion edits, tests, RTL, simulation or other execution evidence.

## Finding: explicit CPHA=0 terminal trailing-edge action is missing from the rows

**Medium; a narrow behavioral-table gap, not an unproved-hardware finding.**

Exact draft text (section 4):

- S2 (line 119) requires `Explicit next change edge due; next bit available`, then `present next MOSI bit and advance TX position`, with next phase `sample edge`.
- S3 (line 120) has next phase `change edge or byte finish`.
- S4 (line 121) is enabled only once `Eight bits captured and required final trailing edge/hold complete`.

For modes 0 and 2, the eighth sample is the leading edge. A final trailing return-to-CPOL edge must still occur. After that final sample there need not be any next transmit bit (particularly at the last byte). S2 as written is therefore not the terminal-edge row: it requires another bit and advances TX, and its successor requests another sample. S4 cannot produce the missing edge because it requires that edge already complete. S4's timing note correctly names the obligation (`CPHA=0 still needs its eighth trailing return-to-idle edge after final sample`), so this is a missing explicit action/condition in the table, not absence of awareness or a claim of implemented failure. Modes 1 and 3 do not have this gap: their eighth sample is already the final trailing edge.

**Sources:** workloads.md §5.1 mode mapping/first-edge behavior and §5.2 selected waveform (eight complete clocks, no partial-byte completion); reset-recovery.md §5, normal completion (`SPI completes final clock and CS timing, deasserts CS before release`).

**Minimal correction:** add a CPHA=0 final-return row/branch after the eighth sample: at the scheduled trailing edge, return SCLK to CPOL, retain MOSI through its required hold, do not require/consume/launch another TX bit and do not capture a ninth bit; then enter byte finish. Alternatively expand S2 into explicit ordinary-change versus terminal-return cases with separate guards/actions/successors. Keep all existing half-cycle and CS lag requirements. This chooses no circuit, encoding, concurrency, register or extra hardware resource.

## Other checks and disposition

- **Four SPI modes:** mode mapping matches G1; CPHA=0 preload, CPHA=1 first leading launch, full duplex, first-MISO CS access case, byte gaps, hold/CS timing and peer reinitialization are retained. The terminal-row issue above is the only concrete gap found. Capture linkage and reaction budgets are correctly unestablished, not timing passes.
- **I2C:** low/release-only behavior; physical-low ordering before SDA change; actual-high recognition after SCL release; minimum/maximum observation windows; ninth-clock target ACK/NACK; legal STOP after target NACK with DONE/PEER_NACK; final read NACK; combined repeated START without STOP; acquisition, stretch and independent timeout rules are present. Terminal SDA-high/stuck-SDA details are explicitly open, not silently claimed to work. No request to settle their hardware implementation is made.
- **UART:** TX and RX remain separate; LSB-first 8N1, adjacent frames, final full TX stop, stop-validity-before-RX-commit, false-start/no-byte behavior, framing-fault prefix retention, first-start and whole-RUN RX deadlines are retained. Sampling/start-validation and nonintegral-bit schedule are explicitly unestablished. The disclosed deadline-edge/reason/consumption questions are not pass claims.
- **Lifecycle/results:** asynchronous reset/deselection, third-edge release readiness, level-sensitive physical STOP, new-fault priority over framed STOP/completion, watchdog same-edge priority, host progress-edge exception, delayed START until final response transfer, complete-prefix-only abort results, explicit bounded store acceptance and no same-edge old/new bypass are retained. Pending effects must be cancelled. Host source references preserve the detailed wire contract rather than inventing a second host specification.
- **Authority/scope:** no unsupported owner approval, G2 acceptance, inherited Qwen/default ISA/resource choice, dedicated protocol engine, physical qualification, free fetch/memory/branch port, automatic timing repair, or weakened G1 numerical limit was identified. Logical roles and proposed controls are clearly separated from selected stored hardware/implemented connections. The document does not need chosen widths/ports/encodings to serve as the requested first behavioral table.

**Overall:** suitable for behavioral owner review after the small CPHA=0 terminal-row correction. No executable mapping, timing feasibility, physical compliance, architecture selection or G2 acceptance is established by this review. No constants changed and no additional environmental assumptions adopted.
