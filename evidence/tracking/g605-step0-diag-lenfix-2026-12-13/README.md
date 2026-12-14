# G6.05 Step 0 — observational diagnostic: LEN-fix response over-read (2026-12-13)

**Purpose.** Isolate why the D07-v2 DUT never reaches `running` under the frozen
B17-era g401 corpus (Step 0 attempts 1-4: 0/34 scenarios). Observational only —
the frozen g401 harness and the four failed attempt dirs are untouched.

**chipsim routing.** The owner granted "u may use chipsim if needed." chipsim MCP
is bound to the `programmable-fixture` root (hardware role `engine.sv`), not the
`g303_nibble_host`/`g2_c128` ASIC DUT, so it cannot simulate this target. The
diagnostic therefore used **iverilog** — the same simulator the frozen g401
harness uses — for a faithful result.

**Observability-only edits to the TB copy** (vs the frozen generated TB):
1. `$dumpfile` -> `diag.vcd`.
2. added `$dumpvars(0, tb.dut)` (full DUT hierarchy; the frozen dump is
   `$dumpvars(1, tb.raw_pins, ...)` = pins only, no internals).
3. added a bounded timeout `initial begin #10000000 ... $finish; end` (10 us)
   to avoid the ~3e10 ns spin to `$fatal`.
No stimulus, handshake, or checking logic was changed.

**Reproduce** (from this directory, with the staged D07-v2 RTL under `rtl/`):
```
iverilog -g2012 -s tb -o diag.vvp rtl/g303_nibble_host.sv rtl/dut/*.sv diag_tb.sv
vvp diag.vvp
```
`diag.vcd` (~6 MB) is gitignored; regenerate with the commands above.

**Finding (definitive).** D07-v2's response LEN byte = `d_len + 5'd1` (includes
STATUS per G1.03 sec.4; owner-approved `b2f15f0`). The host transmits `d_len+5`
bytes (`last_rbyte = 4+resp_len`, unchanged from B17). The frozen TB reads
`LEN + 5` bytes (`diag_tb.sv:129-135`), so for D07-v2 it over-reads by one byte
and its final `recv_byte` waits forever for `rvalid` -> deadlock at frame 0 in
all 34 scenarios; the core never loads/runs. VCD: `up` rises t=524948; frame-0
response `resp_active` t=974903->3824618, `resp_len`=23, `rbyte` 0->27 (28
bytes), `rvalid` drops at 3824618; `executable_valid`=0, `running`=0, host
`state`=ST_EMPTY, `core.begin_load/arm/start`=0 throughout.

**Classification.** (b) corpus/harness incompatibility — D07-v2 is spec-correct;
the frozen g401 response parser matches B17's disclosed LEN defect. Not a D07-v2
defect. Corrects the provisional session-control hypothesis (root-cause `da4f61f`).

Full record: `docs/work-log.md` entry `G6-20261213-step0-rootcause-confirmed-lenfix-overread`
(commit `934b99f`). Path forward (adapt frozen TB parser vs use the documented
G1.03 sec.4 adapter) is an owner decision; no harness adaptation performed here.
