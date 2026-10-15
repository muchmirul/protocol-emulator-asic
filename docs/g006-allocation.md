# G0.06 — allocation and flow-input freeze

Decision: retain the official CMOS5L **6x4** baseline. The public announcement
was fetched on 2026-10-15 and still describes 8x4 as a possible expansion.
No current authorization or complete 8x4 project build was found or claimed.
A size entry in a template would not establish organizer permission.

Pinned configuration: evidence/G0/completion-2026-10-15/allocation-freeze.json,
with configuration byte copies in frozen-inputs/. DIE_AREA 1289.28 x 710.64 um includes the
fixed template geometry, not an assertion of usable logic area. Metal4 routing
limit stays unchanged. Current counter has eight state bits, no SRAM. This
qualifies no future memory macro, program capacity, or protocol architecture.

info.yaml describes a 100kHz fixture clock (10us simulation cycle). The unchanged
upstream physical CLOCK_PERIOD=20ns is a stricter 50MHz constraint, not a measured
silicon speed and not a 100kHz testbench change. No clock/design/PDK/tool/allocation
constant is changed by this freeze. Future changes require a recorded reason,
new configuration, tests and affected physical/precheck results.

The previous adder 6x4 build/precheck passed but cannot qualify the counter.
Current counter physical result is recorded separately in docs/g0-completion-report.md
after actual completion:80stages and9/9prechecks PASS for matching counter
artifacts. See that report for scope/hashes; this allocation decision alone is
not physical evidence.

Fallback stays 6x4. To depend on 8x4 later: obtain current organizer authorization,
resolve compatible official template/DEF/PDK revisions, run the entire project's
physical build and precheck, inspect timing/power/memory integration and record
hashes and review. No 8x4 implementation is needed to complete the 6x4 baseline.
