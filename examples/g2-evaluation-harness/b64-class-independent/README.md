# Independent compact B class checks

Scope: preregistered checker-only verification of the missing advertised B classes.
The original whole-B audit and readback remain immutable. No DUT is compiled or
run by these files. The checker does not implement a general RTL simulator.

`expectations.json` enumerates source-derived accepted-action ticks, old/new
status endpoints, branch decisions, terminal results, and public RX prefixes.
`timing-derivation.md` explains the byte-read/old-valid timing used to derive
them. `coverage-ledger.json` separates current-SHA D/P20/H32/E25 evidence,
planned supplement classes, assembler/component checks, and known limits.

`check.py BUILD --output OUTSIDE_BUILD/result.json` consumes a completed producer
attempt. Use the repository `.venv/bin/python -B` and the exact frozen checker
copied into that attempt. The output and checker command receipt belong outside
the producer build; an incomplete own-command receipt is not treated as input.
All failed attempts and checker revisions must remain separate and immutable.

The checker verifies frozen source/tool/per-command/artifact inventories, native
commands, assembler/bin/hex/metadata/raw-patch joins, exact public preload and
arm/start settings, full pre/post edge capture, all122 JSON/VCD fields, immediate
pin callbacks, four-state resolved wires, explicit operation endpoints, veto
and terminal stored-state holds, and the complete public16-address RX prefix.
Native waveform evidence is not human acceptance or physical pad evidence.

Checker units are synthetic corruption sensitivity only, never HDL coverage.
A frozen source revision needs new exact root GO before producer commands.
No constants, G1, DUT, assembler, baseline mapping, protocol completion, watchdog,
physical/reset/host claims, winner, or .01 acceptance are changed here.
