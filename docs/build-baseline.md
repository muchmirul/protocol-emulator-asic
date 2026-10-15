# G0.01 — rules, capacity and development environment

Baseline date: 2026-10-13, Asia/Jakarta. Scope: establish the local development
baseline. This does not approve an architecture or pass the G0 physical gate.
Git records the revision of this document and the evidence files beside it.

## Rules and sources

Reviewed the official [Jane Street announcement](https://blog.janestreet.com/protocol-emulator-asic-competition/)
on 2026-10-13; publication date 2026-09-10. The current public rules require an
open-source programmable protocol emulator, IHP 130 nm CMOS5L using the official
Tiny Tapeout flow, a 6x4 allocation, and submission by 2027-01-18. A possible
8x4 expansion is not an approved allocation. The final submission form and
exact cutoff time/time zone are not published there; recheck before release.
The internal submission target remains 2027-01-11.

The fixed fabricated hardware must support additional protocols through new
programs, within finite area, I/O/electrical, storage and worst-case timing
limits. The baseline protocol examples are UART, SPI and I2C. The proposed
project speeds, architecture, memory, loading/reset behavior and electrical
limits still require their later contracts and verification.

The user confirmed no private rule updates for this setup. The existing project
source register refers to an October 10 organizer FAQ; it was not independently
read during this PC setup. Public rules above were checked directly. No private
email contents or private workspace links are included in this repository.

Additional sources reviewed on 2026-10-13:

| Source | Resolved input and use |
| --- | --- |
| [Official template, cmos5l](https://github.com/TinyTapeout/ttihp-verilog-template/tree/b86a2a781484bcab7ba522dc5de540086695a430) | Template commit `b86a2a781484bcab7ba522dc5de540086695a430` |
| [Official GDS action, ihp-cmos5l](https://github.com/TinyTapeout/tt-gds-action/tree/3412659307918422f3f0727917cf9b499aaca588) | Action commit `3412659307918422f3f0727917cf9b499aaca588`; selects LibreLane `3.1.0.dev3`, support-tools ref `ihp-sg13cmos5l`, PDK `ihp-sg13cmos5l` |
| [Official support tools](https://github.com/TinyTapeout/tt-support-tools/tree/d66cf179e7bc4d296362ab7e2e3b344dc3c4f665) | Submodule commit `d66cf179e7bc4d296362ab7e2e3b344dc3c4f665` on `ihp-sg13cmos5l` |
| [IHP PDK selected by the action](https://github.com/IHP-GmbH/IHP-Open-PDK/tree/2bbec755dc67ca3db0261c3d6163e15735d66710) | PDK commit `2bbec755dc67ca3db0261c3d6163e15735d66710` |
| [Local hardening guide](https://tinytapeout.com/guides/local-hardening/) | General workflow only; its generic IHP/LibreLane defaults differ from the competition action |

The template's old tile-size comment omitted 6x4. The pinned CMOS5L support-tools
table and DEF contain 6x4, and configuration generation accepted it with
`DIE_AREA = 0 0 1289.28 710.64` micrometres. This establishes configuration
acceptance, not GDS/precheck acceptance or usable logic area. The process-specific
Metal4 routing limit was preserved.

## Selected project and computer

The user requested a new local project. Selected path:
`/home/dev/protocol-emulator-asic`, branch `main`, with the official source remote
named `template`. An earlier revision was published, then the user deleted the
GitHub repository and directed local-only development. Any stale origin entry
is not permission to push or recreate it. The Apache-2.0 license is retained.
The current RTL is the G0.03 counter fixture, not the original adder; neither
implements protocol emulation. Historical evidence below retains its original scope.

| Resource | Observed |
| --- | --- |
| Host / architecture | `dev-y`, x86_64 |
| OS | Ubuntu 24.04.4 LTS; Linux 7.0.0-38-generic |
| Processor | Intel Core i5-10300H, 4 physical cores / 8 logical CPUs |
| Memory | Approximately 15 GiB RAM; 4 GiB swap |
| Initial available RAM | Approximately 6.9 GiB; shared with running desktop applications |
| Free storage after setup | Approximately 174 GiB on `/dev/sda3` (288 GiB filesystem); initially 181 GiB |
| Docker | Client/server 29.1.3; running daemon |
| Python | Host 3.12.3; isolated development environment 3.11.16 |
| Simulation | Icarus Verilog 12.0; cocotb 2.0.1; pytest 8.4.2 |
| Physical flow frontend | LibreLane 3.1.0.dev3 |
| Container EDA tools | Yosys 0.66; OpenROAD commit `dcf36133a369abc8f3c5e5738cd4d82e4903c0e0`; Magic 8.3.674; KLayout 0.30.9; Verilator 5.046 |

Docker initially returned permission denied. The user ran
`sudo usermod -aG docker dev`; group membership and daemon access were then
verified. The initial desktop session had older supplementary groups; the fresh inventory
now includes docker membership. `scripts/run-tool.sh` opens a fresh Docker
group context with `sg` when needed;
a new login also picks up membership. No socket permissions were loosened.

The user Python environment lives at `.venv`; exact installed dependencies are
recorded in `requirements-dev.lock`. Support tools are pinned as a Git submodule.
PDK files live outside the project at `/home/dev/opt/asic-tools/pdk`, with
`ASIC_PDK_ROOT` available to override that location. The external action checkout
is `/home/dev/opt/asic-tools/tt-gds-action`. The local wrapper pins the container
to `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a`.
The container has its own Python and EDA tools, separate from the host venv.

## Confirmed engineering capacity

The user explicitly confirmed **20 hands-on engineering hours/week** on
2026-10-13. This agrees with the provisional capacity, so no task estimates or
milestone dates were changed solely for capacity. Holidays, learning, debugging
and review availability remain forecast risks; machine runtime is additional.
The plan contains 204 estimated hands-on hours. From October 13 to the internal
January 11 target is 90 days, about 12.9 weeks or 257 hours at that capacity.
The nominal margin is about 53 hours; this is arithmetic, not a resource-levelled
schedule or a commitment to all milestone dates. Review the forecast weekly.

## Verification and limits

| Check | Evidence | Result and scope |
| --- | --- | --- |
| Docker daemon access | `evidence/G0/environment.txt` | Server query passes in a fresh Docker group context |
| Template RTL simulation | `evidence/G0/rtl-smoke.log`, `rtl-results.xml` | One test passes; 0 failures/errors; exercises the template adder only |
| CMOS5L 6x4 configuration | `evidence/G0/config-generation.log`, `generated-user-config.json` | Official tool accepts metadata/ports and produces the matching 6x4 DEF reference |
| Tool and PDK installation | `evidence/G0/environment.txt`, `container-version.log`, `container-tools.txt`, `pdk-install.log` | Pinned PDK revision and required configuration/models exist; container starts and EDA tool version commands pass |
| GDS, physical timing, precheck, gate-level simulation | No run in G0.01 | NOT RUN; required in subsequent G0 work and for release |

No claim is made about protocol support, electrical pad behavior, implemented
memory, reset/loading recovery, worst-case timing or physical signoff. These
require the later implementation and its own evidence. REQ-001 and REQ-007 are
not fully verified by this baseline; it supplies their rule/configuration inputs.
REQ-025 receives an initial versioned configuration and change record, not a
complete release manifest.

## Reproduce the local checks

```bash
cd /home/dev/protocol-emulator-asic
git submodule update --init --recursive
uv venv --python 3.11.16 .venv
uv pip sync --python .venv/bin/python requirements-dev.lock
scripts/install-pdk.sh
scripts/run-tool.sh scripts/inventory.sh
scripts/run-tool.sh make -C test
scripts/run-tool.sh ./tt/tt_tool.py --ihp --create-user-config
scripts/run-tool.sh python -m librelane --docker-no-tty --dockerized --version
```

`rtl-results.xml` was separately inspected for a testcase and absence of failure
or error nodes. A shell exit status alone is insufficient for the template's
simulation workflow. The PDK installer uses a sparse checkout of the official
action's exact revision, after its initial full download timed out. Preserve
its SOURCES file and revision. Container image identity is recorded with the logs.
Historical adder physical builds/prechecks subsequently passed, recorded in
evidence/G0/renamed-physical-2026-10-14. They do not qualify current counter RTL.
The G0 completion review records the current counter run separately. Do not reuse
an adder result as proof for later RTL.

## Completion audit

G0.01 acceptance is supported by current evidence: official rule sources and
review dates recorded; repository created and versioned; machine/OS, RAM,
storage and daemon access observed; official template/tool/PDK inputs resolved;
20 hours/week confirmed directly by the user. Capacity matches the provisional
plan, so no capacity-driven estimate revision is required. Setup checks and
their limits are recorded above.

Evidence assessment: PASS for the development baseline only, based on captured
commands and inspected artifacts. Agent assessment is not independent review;
reviewer unassigned. G0.01 is ready for Review. Full G0 and linked release
requirements remain separate from this setup assessment. Current external
follow-ups are the precise organizer cutoff and final submission form; they do
not prevent local development. Pinned local precheck tools subsequently became
available in an isolated Docker/Nix environment; the host was not modified for
Nix. See evidence/G0/physical-2026-10-14/precheck-setup/setup-README.md.
No hardware is qualified by this development-baseline document alone.

## G0 completion refresh — 2026-10-15

The official public announcement was fetched successfully again; CMOS5L and
6x4 remain the published rules. 8x4 is still a possibility, not authorization.
Deadline remains January 18, 2027; exact cutoff and final form remain external
follow-ups. Private correspondence was not accessed in this refresh.
New snapshot: evidence/G0/completion-2026-10-15/environment.txt. Approximately
15 GiB RAM and 166 GiB free storage at run start. Actual inventory is authoritative.
Capacity uses the prior explicit user confirmation of 20 hands-on hours/week;
not newly reconfirmed. About 12.6 weeks remain to the January 11 internal target,
roughly 251 available hours at that rate, before holidays/review contingency.
Machine runtime is separate. No broader G1-G7 schedule is promised by a G0 pass.
Cocotb's 3.11.9 startup banner is its wheel compile-time Python; actual runtime
is 3.11.16 (same-process probe in scaffold evidence). This discrepancy is resolved.
Current design contract and debugger: docs/g003-smoke-test.md.
Completed counter hardening80/80exit0 and pinned precheck9/9pass with matching
finalGDS+LEF: docs/g0-completion-report.md and docs/g007-flow-review.md.
The dated initial Review/NOT RUN wording above is historical, superseded by the
explicit2026-10-15scoped self-review and actual completion evidence.
