# Renamed physical smoke test

Input commit: `138941d35f4423a836f4781c8be532a5710e36f7`.
Top: `tt_um_muchmirul_js_challenge`. CMOS5L 6x4, unchanged upstream adder.
Hardening passed, exit 0, all 80 stages, in 2560.4 seconds.
Magic DRC, LVS and routing DRC error counts: zero.
GDS SHA-256: `38997defc508f0fca43e994f9edbe02c232864df1b49a9bbef931c8610b3a7be`.

Separate pinned precheck attempt 1 failed: 8/9 checks passed, but pin check
could not open the omitted adjacent LEF. Attempt retained in precheck-attempt-1/.
Matching final LEF added; full pinned precheck retry PASS, 9/9 checks,
zero errors/failures, in 1133.2 seconds (18 min 53 sec) on unchanged GDS.
Reports are saved in precheck-reports/.
Gate-level simulation NOT RUN. No counter, reset or protocol verification.
No sequential clock sinks; generic SDC is not a sequential timing signoff.
Full flow warnings remain in harden.log and flow-warning.log.
No allocation, design logic, clock or dependency pin changed for this rebuild.
GDS snapshot in layout/ is local; its hash is recorded here.
G0 review and approval remain open.
