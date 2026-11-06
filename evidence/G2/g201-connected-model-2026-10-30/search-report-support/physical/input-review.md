# Proposed inputs awaiting parent approval
Scope: same reviewed g2_record_fetch.sv, R=8, 128/256-byte flop-backed inference;
not complete candidate, host interface, G1 reset/safety or G2.05 completion.

Wrapper: 8-bit held address, synchronous clear on !rst_n. Address-load and a
command on the same edge use the OLD held address in the model. ui_in supplies
write data directly. ui_in[7] selects status, otherwise held_address[2:0] selects
raw record byte; all bytes are dynamically visible, including invalid raw data.
Status [7:0] = error,record_valid,loading,executable_valid,busy,request_ready,
fetch_accepted,consume_accepted. uio inputs 0..7 map address_load,begin_load,
write,seal,fetch,consume,cancel,execution_active. Outputs uio_out/uio_oe are zero.
ena intentionally unused, no gating or G1 deselection safety claim. Primitive
debug-only output registers may optimize out when unobserved; record/fetch data
and all 1024/2048 store bits must remain after synthesis. Adapter cost: eight
held-address flops plus reset/enable and 64-to-8 data/status selection logic.
Synthesis may combine logic; report standalone estimates vs mapped totals honestly.

Constraint changes ONLY in new variant dirs: CLOCK_PERIOD 20 -> 49.9950005 ns
(parent requested 20.002MHz fast bound), uncertainty 0.25 -> 0.5ns. Explicit
input max5ns/min0, output max5ns/min0; no false paths/multicycles. Inherited PDK
input driver sg13cmos5l_buf_4/X, output 6fF, clock transition0.15ns, 5% early/late
derate and max fanout10. SDC propagation follows inherited LibreLane phase flag.
These assumed internal-screening allowances do not certify G1 pad/board timing.
All outputs including static uio are constrained. Reset is synchronous normal
input. Period constant is the parent's rounded fast-bound value.

PDK/tool/allocation/density/max signal layer unchanged. No SRAM. Custom SDC uses
PNR_SDC_FILE and SIGNOFF_SDC_FILE. Correction to preparation route: installed
pyosys SYNTH_SDC_FILE exists only as commented code, NOT supported; do not set it.
Synthesis receives CLOCK_PERIOD/ABC constraints; pre-PNR STA checks actual SDC.
Source+config manifest follows official generation and causal sanity.
Physical launch requires later parent ACK after synthesis report.
