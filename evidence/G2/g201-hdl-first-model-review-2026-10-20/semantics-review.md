# G2.01 isolated HDL-first v0: independent static semantics review

Date: 2026-10-20. Read-only review of `/home/dev/protocol-emulator-asic/examples/g2-control-model/CONTRACT.md` and `control_model.sv`.

- `control_model.sv` SHA-256: `bf1b8c03f28f9db9028cd70417243f8a9732b6439444d22c737b603e6dee2fb0`
- `CONTRACT.md` SHA-256: `1795abb58b6c9edc642098db46d449c97dec944b792d98f9ffd33e18d8ef2ee7`
- Method: source/contract inspection and independent hand calculation. No simulation, formal, synthesis, physical, protocol or hardware result is claimed by this review. No repository or Notion edits were made.
- Scope: review proposal only. The fixed capacities and delays are illustrative, not selected ASIC resources/ISA or G1 numerical changes. Full G2.01 acceptance and A/B/C comparison remain open. This is an AI review, not independent human certification.

## Finding

**No concrete functional contract/model mismatch identified by static inspection.** The points below record correspondence and limits rather than claiming proof.

## Semantics correspondence

1. **Origin and fetch cost.** Start latches the four-bit count, PC=0 and tick=0, enters FETCH, and does not fetch that edge. The next active edge increments tick to 1 and samples row 0; HOLD first dispatches at edge 2. Every nonfinal dispatch enters FETCH, so the next issue cannot be closer than two edges. The registered holding row prevents live table delivery. (RTL lines 115–120, 133–149.)
2. **Validation and width.** Raw `cfg_addr` is exactly three bits and indexes eight rows. Count 1..8 is checked; the four-bit `{1'b0,pc}+1` comparison correctly recognizes row 7 as the eighth row before a three-bit PC rollover. Loaded validity is checked before table row fields are accepted. Action/operand checks match NOP/TAKE/OUT_DST zero operands, READ range 0..3, and action codes 0..4. Checks are at FETCH, not preflight of the whole image. (61–75, 109–117, 148–149.)
3. **Exact entered-edge timing.** `entering_edge` is nine bits, so tick 255 does not silently become entered edge 0. FETCH rejects due <= entering edge; HOLD rejects due < entering edge and dispatches only at equality. No sort, rounding, catch-up, second compensation or free implicit wait exists. (42–44, 65–80.)
4. **Old-state memory.** READ at k latches the address and enters WAIT1. The old-phase case advances WAIT1 to WAIT2 at k+1, then captures the ROM byte and enters RESPONSE at k+2. Old phase must already be RESPONSE for TAKE, so earliest TAKE is k+3; a TAKE scheduled on response-production edge faults and prevents even that normal response commit. Responses hold until TAKE; TAKE invalidates by returning IDLE but retains response bits. Only one request/response slot exists. OUT_DST uses old dst. (78–80, 128–146.)
5. **Output latency and completion.** OUT at k sets p0; old p0 advances to p1 at k+1; old p1 reaches the registered pin/OE at k+2. `effect_valid` is a one-edge pulse even when a later effect repeats the same byte. DRAIN advances the same pipeline and uses old valid/phase values, so DONE is at least one edge after final dispatch and one edge after last effect. DONE retains pin state. (85–86, 119–126, 140–152.)
6. **Priority and atomic cancellation.** Reset > STOP > sticky fault > external-control fault > overflow > fetch/issue fault > normal commit is implemented. Error evaluation takes priority over every pipeline or memory advance on that edge. STOP prevents config/start/issue/effect activity and clears execution, output and transaction state while preserving loaded rows. In already-FAULT state, STOP keeps FAULT and fault_code; only reset clears the sticky fault and bitmap. (61–80, 84–108.)
7. **Finite execution.** Active old tick=255 faults on the next edge before wrapping or any normal commit. This also bounds an unconsumed final response in DRAIN. Finite tick does not guarantee successful completion: an otherwise well-formed program can reach the bound and fault. (65–66, 103–107, 119–120.)

## Hand-derived planned trace

This table is independently calculated from the prose contract, not a captured simulation. Values are post-edge. `effect=none` means effect_valid=0. Pin output enable becomes 1 on edge 4 and remains 1 through DONE in this trace.

| Edge | Controller action | Effect byte | Memory phase | p0/p1 valid | Pin byte | dst |
|---:|---|---|---|---|---|---|
| 1 | FETCH row0 | none | IDLE | 0/0 | 00 | 00 |
| 2 | issue OUT_IMM A5 | none | IDLE | 1/0 | 00 | 00 |
| 3 | FETCH row1 | none | IDLE | 0/1 | 00 | 00 |
| 4 | HOLD row1 | A5 | IDLE | 0/0 | A5 | 00 |
| 5 | issue READ 2 | none | WAIT1 | 0/0 | A5 | 00 |
| 6 | FETCH row2 | none | WAIT2 | 0/0 | A5 | 00 |
| 7 | HOLD row2 | none | RESPONSE | 0/0 | A5 | 00 |
| 8 | HOLD row2 | none | RESPONSE | 0/0 | A5 | 00 |
| 9 | issue TAKE | none | IDLE | 0/0 | A5 | A5 |
| 10 | FETCH row3 | none | IDLE | 0/0 | A5 | A5 |
| 11 | HOLD row3 | none | IDLE | 0/0 | A5 | A5 |
| 12 | issue OUT_DST | none | IDLE | 1/0 | A5 | A5 |
| 13 | FETCH row4 | none | IDLE | 0/1 | A5 | A5 |
| 14 | HOLD row4 | A5 | IDLE | 0/0 | A5 | A5 |
| 15 | HOLD row4 | none | IDLE | 0/0 | A5 | A5 |
| 16 | issue OUT_IMM 3C | none | IDLE | 1/0 | A5 | A5 |
| 17 | DRAIN | none | IDLE | 0/1 | A5 | A5 |
| 18 | DRAIN | 3C | IDLE | 0/0 | 3C | A5 |
| 19 | DONE | none | IDLE | 0/0 | 3C | A5 |

Required endpoint pulses are exactly edges 4, 14 and 18, including a repeated A5 effect on edge 14. DONE is edge 19. Fetch edges are 1, 3, 6, 10 and 13. A checker must inspect effect_valid/OE as well as pin changes; pin value alone cannot detect the edge-14 repeat.

## Important boundary consequences for independent checks

- An invalid next row found on FETCH can cancel an earlier in-flight OUT. A resource fault on HOLD can cancel a pending output effect on that same edge. This follows the explicit all-faults-before-normal-commit priority, not a mismatch.
- At entered edge 255, normal activity can still occur if old tick=254. Any still-active state on the following edge faults. Therefore a final OUT due 253 can have an effect at 255 but cannot reach DONE (would need 256). A final OUT due 252 can effect at 254 and reach DONE at 255. A final NOP due 254 can reach DONE at 255. These should not be silently repaired by shifting the program.
- An unloaded row and malformed action do not fault at START; they fault on their FETCH. This model has no all-image preflight or schedule feasibility compiler.
- No simultaneous multi-action row exists. READ/TAKE do not overlap with another same-edge row action, and no same-edge response or dst bypass is implemented.

## Missing scope / limits (not defects against this toy contract)

- No source parser/compiler, range checker or image encoder is implemented. Inputs are fixed-width raw HDL signals; out-of-range source integers can be truncated before reaching those signals. Do not claim source-range rejection from this interface alone. Pre-encoding range validation remains required for any future loader/compiler. The same applies to due, action and operand widths, not just cfg_addr.
- The output compensation rule is external preparation: issue = target effect - 2. The model accepts due issue edges only. It does not implement target/tolerance input, a compensation compiler, calibration, uncertainty, negative-offset validation or protocol timing checks.
- The eight-row table is control storage with explicit FETCH; the separate four-byte constant ROM is not writable SRAM or a general data-memory model. No real memory mapping/access timing/area result follows from these declarations.
- No pin input/CDC/filtering path, UART/SPI/I2C workload, data-integrity result, host/preload/readback interface, image validity/security, complete-byte/partial result policy, physical STOP, asynchronous release, independent watchdog, loader recovery, full G1 safety, pad/electrical timing or physical qualification is implemented.
- Synchronous STOP/reset require a functioning clock and do not demonstrate G1 clock-loss behavior. The active tick overflow is a toy bound, not an independent watchdog.
- Fixed count/latency/resource choices and implementation should be reviewed before use as a shared A/B/C comparison baseline. No candidate, ISA, architecture, real frequency or capacity is selected.

## Suggested concrete test coverage

Retain positive trace plus negative checks for config+start precedence; count 0/9..15; every unloaded fetch location; illegal action and each constrained operand; due at/before FETCH; TAKE on response-production edge; READ while busy; unconsumed final response; old-tick-255 overflow; reset/STOP/fault on an effect edge; STOP while faulted; sticky fault against later config/start; all eight rows/count=8; and repeated-value effects. These checks should be independently derived and preserve failed runs. No test results are asserted by this static review.
