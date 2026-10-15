# Timing report interpretation — 2026-10-15

Read-only separate AI review traced two summary quirks in pinned LibreLane
corner.tcl; see ai-fast-check-review.md for exact inspection evidence.

1. Clock report Virtual=yes / Propagated=no is a display bug: its code sets
is_virtual=yes when is_propagated is true and never sets the displayed propagated
flag. Actual archived SDC has set_propagated_clock and path reports include CTS
network latency. Do not infer a missing physical clock from those display labels.
2. Reg-to-reg setup N/A/Infinity is not evidence that the counter lacks paths.
Summary uses endpoint-unique worst setup paths then filters register-register;
all8D endpoints' selected worst paths start at rst_n with4ns input delay, and
other8 selected paths are register-output. No register-register path survives
that selection. Actual mapped netlist contains8feedback DFFs and pinned cell
library has setup/hold arcs. Exact finite register-register setup slack is NOT
reported by this summary; no invented numerical value or Fmax is claimed.

Overall checked-corner setup/hold violation counts are0; reported overall
setup worst14.558859ns,hold0.221757ns under unchanged20ns generic SDC, default
I/O delays/driving/load models. Counter-only flow readiness, not electrical or
protocol signoff. Architecture-specific constraints and targeted sequential
path reports belong to later timing feasibility work before design dependence.
No tool/source/PDK/clock pin changed to hide reporting issues.
