# G2.01 — Hardware state 01: first reset-release bit

Progress note — November9,2026: G2.01 is complete within its agreed finite scope;
see [current project progress](project-progress.md) and the
[completion report](../evidence/G2/g201-completion-2026-11-09/completion-report.md).
This earlier reset-bit proposal remains a draft. G2.01 completion does not approve
or verify its asynchronous reset implementation or a final architecture.

DRAFT for owner review, 2026-10-27. One proposed stored bit, not selected or
implemented chip hardware. No RTL or ChipSim run is added by this definition.

## Why this element first

The proposed input sampler needs defined reset behavior. Start with the first
reset-release bit because its external sources already exist in the wrapper.
G1 requires asynchronous reset assertion, at least two clocked release stages,
and the interface to remain inactive through the first two rising edges after
external reset release, becoming ready after the third. This first bit alone
does not meet the whole contract. See `reset-recovery.md` §2.

The earlier `g2-logic-table-draft.md` is a behavioral/operations reference, not
the hardware truth/next-state table requested by the owner. The owner confirmed
that the requested form is current stored state + control/data inputs -> next
stored state. No earlier operation-table review is approval of this proposal.

## Stored value and concrete proposed connections

| Item | Proposed hardware connection |
| --- | --- |
| Stored value | `reset_release_s1`, one bit, denoted `Q` below |
| Clock | Existing top-level `clk`, rising edge |
| Asynchronous clear control | Combinational `clear_release = NOT(rst_n AND ena)`, from the existing top-level ports |
| Data input | Constant binary `1`; not a host/program/control-table field |
| Write enable | None. Capture the constant on every rising edge while clear is inactive |
| Proposed Q destination | D input of a later reset-release stage; that stage is not defined here |
| Forbidden direct uses | Q must not directly enable execution, host handshake or protocol outputs |
| STOP / fault | No connection to this bit; their required execution/output-safety effects remain separate, mandatory logic |

`clear_release` is a combinational wire, not another stored bit. Power-up Q
is unspecified until reset or deselection clears it; no initialized power-up
flip-flop is assumed. These are proposed connections. The active RTL remains the G0 counter and has none of
this reset-release logic. There is no mux from an arbitrary data source and no
program-controlled reset bypass.

## Hardware truth / next-state table

Binary digital conditions only. Each `Q_next` is the stored value after the
specified event. Current Q and all inputs are evaluated before the event.

| Current Q | `rst_n` | `ena` | Event | Q_next |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | Clear active; no clock needed | 0 |
| 0 | 0 | 1 | Clear active; no clock needed | 0 |
| 0 | 1 | 0 | Clear active; no clock needed | 0 |
| 0 | 1 | 1 | Rising `clk` | 1 |
| 1 | 0 | 0 | Clear active; no clock needed | 0 |
| 1 | 0 | 1 | Clear active; no clock needed | 0 |
| 1 | 1 | 0 | Clear active; no clock needed | 0 |
| 1 | 1 | 1 | Rising `clk` | 1 |
| 0 | 1 | 1 | No rising `clk` (including clear deassertion) | 0 |
| 1 | 1 | 1 | No rising `clk` (including clear deassertion) | 1 |

When `rst_n=1` and `ena=1` and there is **no rising edge**, Q holds, including
when clear is deasserted. Falling clocks do not write Q. Assertion of either
clear source sets Q to 0 even with a stopped clock. Clear wins a coincident
rising edge. STOP/fault changes do not write this bit; they are not substitutes
for reset or for the independent output-release path.

```text
clear_release = !rst_n || !ena

if clear_release:       Q becomes 0 asynchronously
else on rising clk:    Q_next = 1
else:                  Q holds
```

This is a first-stage element, not a clean reset-release indication. No later
stage may read same-edge newly stored Q implicitly: a clocked consumer reads
old Q. The next stage, third-edge readiness, deselection lockout and mandatory
external-reset-after-reselection behavior need separate state/logic tables.
Raising `ena` must not itself authorize session resume. This bit alone cannot
distinguish reselection from an authorized reset sequence.

## Review and ChipSim boundary

Review the one-bit storage, constant D, clock edge, clear polarity/sources and
restricted destination first. No new chip frequency, reset pulse width,
physical delay, total reset-stage count or candidate capacity is selected.
The one bit is this proposal's scope, not a total resource allocation.

After owner review, translate this exact rule into an isolated SystemVerilog
lesson and check current Q=0/1, each reset/selection combination, hold without a
rising edge, clear with a stopped clock and clear/clock priority. Inspect the
recorded source, elaborated connections and waveforms together in ChipSim.
Do not use normalized behavior-table ticks as physical clock edges or cite a
vendor PDF as evidence for our authored design.

External reset deassertion is asynchronous. Binary simulation cannot establish
metastability resolution, reset recovery/removal, glitch-free reset-tree logic,
pad delay or cell suitability. This first-stage output is not qualified for
ordinary logic consumption. Physical implementation and complete reset/safety
behavior remain unverified. No simulation, formal, synthesis or physical result
is created by this table. G2.01 remains In progress; architecture selection,
three-candidate scope and G2 acceptance are unchanged.
