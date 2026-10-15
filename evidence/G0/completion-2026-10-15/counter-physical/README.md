# Current counter physical evidence

Final authoritative result: build-result.json, final/metrics.json, harden.log,
precheck-reports/results.xml, warning-dispositions.md, timing-interpretation.md.
Source/config inputs: run-inputs.json (immutable launch record, runtime_status
running is historical). precheck-inputs.json is also a launch snapshot; its
hardening-running note is superseded by build-result.json after actual exits
and final GDS+LEF byte identity. precheck-result.json is terminal; layout/ has
matching local GDS+LEF. Historical-dated runner directory was reused but current
counter inputs/reports/logs/hashes are separately archived here.

Highest captured cgroup kernel memory.peak2025123840bytes. Sampling5s captures
kernel peak-to-date, not instantaneous RSS; final unsampled~3.1s caveat retained.
Wrapper RSS124544KiB is not EDA peak. No OOM observed. No peak headroom guarantee
for future protocol RTL. Mandatory checks passed; no waiver. Counter fixture
only, no silicon/protocol/electrical/Fmax claim. See docs/g0-completion-report.md.
