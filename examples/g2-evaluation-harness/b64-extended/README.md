# B64 extended loaded-image tests (experimental)

G2.01 stays open. This new package exercises unchanged B64; it does not select
an architecture or establish G1/protocol/physical compliance. Authority is the
2026-11-04 option-2 Notion snapshots in the parent session evidence directory,
read with `AGENTS.md`, `docs/g1-approval.md`, and workflow separation.

Native SystemVerilog owns all DUT behavior. `tb.sv` only preloads actual image
bytes/TX through public ports, starts, supplies external peers and STOP using
fixed delays from the public start edge, and drains RX. Hierarchy reads are
observation/assertion only. No force, DUT-array/state writes, program control
injection, accelerated clocks or shortened watchdog. The unchanged assembler
in candidate-b encodes every explicit row; there are no implicit instructions.

25 named scenarios include final-fill/retirement hit and missed deadline, timed
TX-unready rejection, and all16 initialized RX slots plus overflow.

`cases.json` records expectations before execution. Short cases capture every
posedge pre-state and 1ps-settled post-state from time zero through a fixed
terminal-tail window, plus immediate four-state pin callbacks and VCD. Callback
order at equal timestamps is simulator scheduling, not source/delta causality.
The two watchdog cases execute every 20MHz edge through tick2,000,004 but log
only initial/periodic/terminal landmarks and use every-edge native assertions;
no full-edge trace/VCD claim is made for those long cases.

Fixture assumptions/constants: ideal conditioned inputs/output wires, nominal
20MHz (50ns), 256B image, TX16/RX16 hardware maxima, TX A6, RX expected3D,
pullups P0..5, external X onP6/Z onP7, 1ps post-edge sample. WAIT stable_ticks
counts intervals since the first true sample, not inclusive samples. Hardware
watchdog remains2,000,000. Timing expectations are hand-derived from the fixed
byte-read latency; a separate read-only agent reviewed them before the first
run. The source and checker are AI-authored, not human/independent certification.

`run.py` freezes all listed sources/model/assembler/wrapper/authority before
assembly/compile into a unique external `B-extended-*` attempt. It records
identities, argv, cwd, environment, exits, tool versions, outputs and result hashes.
The wrapper snapshot uses an explicitly recorded symlink to the existing project
venv; no dependency installation occurs. Commands compile frozen paths only.
Run from the project environment: `.venv/bin/python examples/g2-evaluation-harness/b64-extended/run.py ARTIFACT_PARENT`.
`check.py BUILD SCENARIO --output NEW_RESULT` checks frozen evidence with
separate data, pin/time and fault expectations, not a second behavior simulator.

Coverage is focused, not exhaustive: attached route old A6->4D/Driven1 then old
4D->Driven0; PP/OD/constant takeover/release with peer low; actual eight-input-bit
RX write/readback and later canceled byte publication; TX response occupancy and
empty/repeated consume; taken/not-taken branch stale-fetch cancellation; bounded
LOOP0/LOOP1/CALL/RETURN and zero/empty/nested faults; WAIT success, pulse rejection
and real stability-success/expiry tie; policy rejection/lowest execution reason;
real watchdog during WAIT and against prefetched completion.

Omissions include full UART/SPI/I2C mappings, exhaustive decoder/field/address
patterns and arbitrary memory address encodings, all stop/cancel stages, held-out protocol,
framed host/CRC/COMMIT/recovery/partial flags, asynchronous reset/selection,
clock loss, physical watchdog independence, conditioning/CDC/pads/electrical,
clock corners, formal proof, synthesis/route/physical area. B64 has no hardware
nbit/ShiftValid/collect/partial lifecycle: only the first program-proven complete
byte is claimed retained; the second incomplete byte is not claimed guarded by
hardware completeness tracking. No model, approved constant or protected path
is changed. Full results and failures are external `B-extended-result.md`.
