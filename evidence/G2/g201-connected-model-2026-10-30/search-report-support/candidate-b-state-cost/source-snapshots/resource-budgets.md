# G1.04 — Resource budgets and architecture-blocking assumptions

> **Owner approval — 2026-10-16:** G1 is approved as a **provisional baseline for G2**.
> See [g1-approval.md](g1-approval.md) for the questionnaire decisions and conditions.
> Resource targets are temporary; detailed timing/electrical/interface proposals
> remain assumptions to test. Material changes need owner review. Pending-approval
> wording in the earlier review text below is historical, not the current status.
> This approval is not hardware verification or public-release permission.

Revision 1.0, 2026-10-16. Proposed requirements baseline for OWNER REVIEW, not
achieved implementation. No ISA, CPU/PIO/hybrid candidate, memory technology or
actual release frequency selected here. Fixed future silicon is the constraint;
loaded programs must fit implemented limits. See g1-decisions.md for rationale.

## Binding constraints and proposed exploration envelope

| Resource | Limit / target | Basis and meaning |
| --- | --- | --- |
| Process/allocation | Official CMOS5L6x4; no 8x4 dependency | Public organizer rule refreshed2026-10-16; larger size conditional |
| Outer die rectangle | 1289.28 x710.64um =916213.9392um² | Pinned official template geometry, not usable logic area |
| Core rectangle | (2.88,3.78)..(1286.4,706.86)um;1283.52x703.08um | G0 final floorplan; exact geometry area902417.2416um², report rounds902417um² |
| Comparison clock | 20 MHz nominal +/-100 ppm | New exploration assumption;50ns nominal, not G0 measured Fmax or release clock |
| Program/config body | Candidate capacity128–256 bytes; transport max256 | Finite exploration; each required mapping must fit advertised capacity and entry/alignment bounds |
| TX / RX payload storage | 16 bytes each | Preloaded/drained outside RUN; no host streaming/finite-service assumption hidden |
| Host request/reply staging | Up to24bytes each | Atomic CRC-validated command and stable response; sharing requires explicit ownership/lifetime proof |
| Combined I2C workload | Write+read total<=16 data bytes | Both nonzero for combined; address bytes not stored as payload |
| Register/execution state | Initial allowance <=256bits | Includes PC, execution state and datapath registers; not program/payload store, loader/CRC/status, GPIO/CDC or watchdog state; candidate must itemize all separately |
| Short timing interval | At least65535ticks representable,16bits sufficient | Example budget for short delays; not a mandated timer implementation |
| SCL release wait timeout | 22000ticks | Nominal1.1ms, allowing1ms target-added stretch plus line/sync margin |
| Whole RUN watchdog | 2000000ticks | Nominal100ms;21bits sufficient for count; independent bounded stop must survive program loops |
| Host partial/response timeout | 65536ticks | Nominal3.2768ms;17bit literal count or16bit overflow implementation both possible |
| I/O | 8input+8output+8bidirectional, separate clk/rst_n | Documented platform/FAQ interface; host uses input/output buses, protocols use generic uio; electrical specs remain conditional |
| Initial stdcell area objective | <=0.40*(Acore - Amacro - Areserved) | Entire mapped non-filler design incl execution, loader, memory if cells, buffers, timers, CDC and control; macro footprints/halo/blockages counted once in excluded area |

The256bit register/execution allowance is an exploration guardrail, not a claim
that all support logic fits256bits. Candidate cost sheets must separately itemize
loader/parser/CRC, image-valid state, status and length counters, output-policy
masks, host/protocol synchronizers, watchdog/short timer, memory controllers and
clock/reset logic. No unbudgeted category is free. Reject or review a candidate
that exceeds a declared exploration allowance rather than quietly raising it.
No fixed number of gates/instructions/ports is assumed. For every architecture
compare128 and256byte stores if feasible; report actual workload image sizes.

For no macros/reservations, the40% screening objective is approximately
360966.8um² using rounded report core area. It is deliberately conservative and
may be revised with measured G2 place-and-route evidence. It is not an organizer
maximum, an implemented area, a blanket rejection rule for superior candidates,
or proof that40% is routable. PL_TARGET_DENSITY60 and existing physical inputs
are not changed. If SRAM is selected, subtract its actual footprint, halo and
obstructions once; validate all required views/power/model/legal placement and
its CMOS5L support. An unqualified macro is not a capacity shortcut.

## Total-state and clock arithmetic

At256imagebytes plus TX16/RX16, raw stores total288bytes=2304bits, before metadata,
registers, counters, outputs, synchronizers or ECC/integrity overhead. At128image
bytes the raw stores total160bytes=1280bits. Host staging/snapshot up to48bytes
adds384bits: total208..336bytes=1664..2688bits before other state. These are
logical storage quantities, not physical area: SRAM and flop implementations
have different access/area/tool costs. Sharing needs proven nonoverlapping lifetimes.

For 20 MHz +/-100 ppm: fmin=19,998,000Hz, fmax=20,002,000Hz. Tick ranges49.9950005..
50.0050005ns. Run watchdog2,000,000ticks ranges99.990001..100.010001ms. It is NOT a
no-later-than100.000ms promise. Host timeout ranges3.276472..3.277128ms; SCL timeout
ranges 1.099890..1.100110ms. Counter widths depend on explicit encoding; represent
N withceil(log2(N+1))bits if a literal terminal count is stored. A stopped system
clock stops synchronous timers; externally asserted reset must force outputs safe.

Critical input reaction must satisfy Lin,max + Cpath,max/fmin + Lout,max <= Dmin.
Lin includes pad/board/input synchronization and observation; Cpath includes
branch, memory, execution stalls and scheduling; Lout includes output/pad/board
and uncertainty. Use pulse-specific min/max inequalities, fmax for minimum
physical durations, and actual source jitter. For SPI and I2C numerical wire
budgets, workloads.md is authoritative. Arbitrary average cycles/bit or zero
input latency is not acceptable. Every future architecture must supply a
worst-case mapping, not just ideal waveform playback.

## Source and physical evidence scope

G0 used exact official template/action/PDK pins recorded in docs/g006-allocation.md
and docs/g0-completion-report.md. Final counter physicalinput6f22d96445b39cd1219c078c23bcadcef41b12ae
completed80stages plus9/9prechecks. This qualifies a reproducible counter flow,
not loader, program memory, protocols or any uncommitted current working tree.
Counter non-filler standard-cell area1130.37um² and 0.12526% utilization cannot
predict protocol hardware capacity. Total instance area that includes filler is
not logic use. Upstream20ns constraint is not achieved50MHz external performance;
100kHz fixture stimulus is not the new protocol system clock.

Current uncommitted RTL/config/tests and untracked tools/architecture artifacts
are outside this G1 review and preserved. Do not use their presence as candidate
approval. No new simulation/synthesis/physical run is claimed by this document.

## Resolved design questions versus scoped follow-ups

| Issue | G1 resolution / fixed assumption | Owner, closure point, consequence |
| --- | --- | --- |
| Program size / memory | Bounded128–256 byte image, no SRAM mandated | Architecture executorG2: map every baseline; fail/review if mapping or total system cannot fit |
| System clock | Provisional 20 MHz +/-100 ppm comparison envelope | Architecture executorG2, physical ownerG6: measured synthesized/routed evidence; reopen timing if changed |
| Host service | Preload/run/drain; exact host protocol and active gap timeout | Implementation ownerG3: host adapter/test vectors; no PC hard-real-time assumption |
| Protocol response | Explicit source timing and input envelope in workloads.md | Architecture executorG2: worst-case cycle/pad budget before selecting winner |
| I2C indefinite stretch | Allowed1ms/event and50msaggregate;1.1mswait timeout;100msnominalrun | Verification ownerG4: legal bounds pass, outside bounds fail safely; no universal I2C claim |
| Pad delay/slew/voltage/VOL | Assumed conditional external budgets, not characterized | Physical/board ownerG2/G4/G6: obtain pad data or measure before unconditional external-speed claim; narrow claim if unavailable |
| 8x4 | Not used;6x4fallback binding | Owner before any enlargement: official permission plus full compatible project flow |
| Original private FAQ | Existing source record retained, not reread | Owner rule confirmation before final external attribution/release; source limitation visible |
| Official cutoff/form | DateJan18known, exact cutoff/form pending | Release ownerG7 before submission; do not infer timezone or use signup as receipt |
| Independent review | Separate AI audits, explicit self-review only | Owner before architecture/physicalrelease: seek agreed independent reviewer; no invented sign-off |

G1 has no implicit architecture-blocking numeric TBD within this bounded
exploration envelope. Physical feasibility is intentionally not asserted: G2
must demonstrate candidate mappings under these assumptions and may reject
all candidates. External pad characterization remains a scoped claim risk,
not silently closed by an internal cycle calculation. G1.07 still requires
owner approval of these newly proposed choices before final gate closure.
