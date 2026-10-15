# ChipSim adder integration baseline

Step 2 connects the unchanged js-challenge adder to ChipSim's native cocotb
adapter. This is setup evidence for G0.03, not completion of G0.03.
One testcase passed, zero failures/skips. Existing test drives 20 and 30 and
asserts 50. No reset behavior, counting, wraparound or injected-error test yet.

## Commands (from repository root)

```sh
scripts/run-tool.sh node /home/dev/chipsim/scripts/chipsim.mjs design plan --project . --target simulation
scripts/run-tool.sh node /home/dev/chipsim/scripts/chipsim.mjs design run --project . --target simulation
# Use the returned job ID:
scripts/run-tool.sh node /home/dev/chipsim/scripts/chipsim.mjs job status JOB_ID --project .
node /home/dev/chipsim/scripts/chipsim.mjs --design .
node /home/dev/chipsim/scripts/chipsim.mjs --vcd evidence/G0/chipsim-adder-2026-10-15/tb.vcd
```

The project wrapper activates the existing Python environment. ChipSim snapshots
src/project.v, test/tb.v, test/test.py and test/Makefile. Its Makefile options
point PWD and PYTHONPATH at the snapshot's test/ directory because the template
uses PWD-relative paths while ChipSim executes from the snapshot root.
The first planning probe used a missing root Makefile; corrected configuration
uses the existing test/Makefile. No simulator run failed during this setup.

The testbench now selects tb.vcd only with CHIPSIM_VCD defined; its default
remains tb.fst. ChipSim supplies that define and FST= to select VCD. No design
constants, clock period, RTL logic, dependency or PDK pins changed. Tools remain
Icarus 12.0 and cocotb 2.0.1. No observers or source-debug capture used in this
cocotb run; VCD is waveform-only, not process/source-event debugging.

The lock has no additional external data dependencies. Installed simulator,
cocotb/Python and ChipSim still live outside the repository; tool identities
and ChipSim runtime fingerprint are captured by the run. This is not a portable
complete environment lock. Local .chipsim/ holds workspaces and graph records;
selected logs, XML, VCD and run record are copied here for lasting evidence.
G0.02 acceptance review and G0 approval remain open. Physical results still
cover the adder, not the future counter. No protocol correctness is claimed.
