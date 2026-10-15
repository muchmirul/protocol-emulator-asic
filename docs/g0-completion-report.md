# G0 completion report — 2026-10-15

**Decision: PASS for reproducible CMOS5L counter-fixture flow.**
Review: Prime Agent explicit self-review under Notion D07, with separate AI
read-only evidence audits. No outside person attended or approved; AI assistance
is not independent certification. This is not protocol, architecture or release signoff.

Project `js-challenge`, local `/home/dev/protocol-emulator-asic`;
top `tt_um_muchmirul_js_challenge`. **Local only: no push or repository recreation.**
Physical input commit `6f22d96445b39cd1219c078c23bcadcef41b12ae`; reviewed fast
check commit `74cac27`. Completion docs/evidence are a later local commit.

## Task acceptance review

| Task | Result and evidence |
| --- | --- |
| G0.01 rules/capacity/environment | PASS. Official announcement refreshed; Ubuntu24.04.4,15GiB RAM,~166GiB free at start; tools/Docker verified. Prior user-confirmed20hands-on h/week retained, not reconfirmed. `docs/build-baseline.md`, completion `environment.txt`, official source snapshot, `ai-baseline-audit.md`. |
| G0.02 scaffold/provenance | PASS. Official paths/source list and chosen top agree; exact pins and Apache-2.0/template history retained. Current source/configuration hashes and copies archived; Python runtime3.11.16 vs wheel-banner3.11.9 reconciled. `docs/scaffold-provenance.md`, `frozen-inputs/`, `allocation-freeze.json`, physical `run-inputs.json`. |
| G0.03 pin smoke test | PASS. Real cocotb2/2pass for synchronous active-low reset/count/wrap/restart/unused outputs; same tests reject isolated+2 mutant with2real expected1/got2 pin assertions, native make2. `docs/g003-smoke-test.md`, `evidence/G0/g003-counter-2026-10-15/`. Combined ChipSim source/hardware/waveform debug uses same RTL and supplementary Verilog harness, not replacement acceptance tests. |
| G0.04 fast local checks | PASS. `scripts/check.sh`: Icarus syntax, pinned-container Verilator lint and real ChipSim cocotb. Reviewed clean exit0/2pass; isolated+2 exit1/2real assertions; native make2. Inputs differ only mutant RTL. Terminal readiness, XML, required checks, archive exports and hashes checked. `g004-reviewed-positive-2026-10-15/`, `g004-reviewed-negative-2026-10-15/`, `docs/g004-local-check.md`, completion `ai-fast-check-review.md`. |
| G0.05 official physical build | PASS. Current counter80/80stages exit0; MagicDRC/LVS/finalroutingDRC0errors. Pinned precheck9/9pass exit0. FinalGDS andLEF byte-identical prechecked snapshots. Runtime/memory/warnings/hashes below; `counter-physical/build-result.json`, logs, final metrics/netlist, reports. |
| G0.06 allocation/freeze | PASS. Official6×4 retained,8×4conditional/unqualified, no8×4dependency. `docs/g006-allocation.md`, allocation freeze and copies. |
| G0.07 review/readiness | PASS by explicitly labelled self-review. Checklist, artifacts, capacity and owned follow-ups assessed; no missing physical result hidden by simulation. `docs/g007-flow-review.md`, this report and separate AI audits. |

All completion evidence paths without another prefix are under
`evidence/G0/completion-2026-10-15/`. Reviewed fast-check folders are under
`evidence/G0/`. `task-acceptance.json` saves actual task criteria; final
`completion-manifest.json` binds current inputs/artifacts. Historical adder
manifests/results remain immutable and do not qualify the current counter.

## Actual physical result

- Official invocation: `/usr/bin/time -v scripts/run-tool.sh ./tt/tt_tool.py --ihp --harden`.
- Hardening: exit0,80/80stages, **1631.4s (27min11s)**;
  flow finish2026-10-15T10:00:07Z. GDS **4,191,270bytes**.
- MagicDRC0,LVS0,finalroutingDRC0; antenna violations0; supply-grid violations0;
  critical disconnected pins0.17ordinary disconnected inputs are ignored
  ena/ui_in/uio_in. Routing iteration0 had4violations; final iteration repaired them.
- GDS SHA-256 `12904522aabd6253bf0b357dca7cde43c2a65419c72679da7ded5b00c702ecc4`.
- Matching LEF SHA-256 `c9ec8e4ff1cd3f482c0c3bb45c41fb904bffa6e76c5f1295d38dfdc6db359530`.
- Both final artifacts byte-match archived precheck inputs. Layout is saved
  locally in `counter-physical/layout/`; generated large layout need not be Git tracked.
- Precheck command: `/usr/bin/time -v scripts/run-tool.sh bash evidence/G0/physical-2026-10-14/precheck-setup/run-precheck-reference.sh /home/dev/protocol-emulator-asic/evidence/G0/completion-2026-10-15/counter-physical/layout/tt_um_muchmirul_js_challenge.gds`.
- Precheck: exit0, **9/9**, zero failures/errors/skips, **723.1s (12min3s)**.
  Official pinned checks use host isolated Python plus Nix-pinned Docker CLIs
  KLayout0.30.4/Magic8.3.568; not native CI nix-shell or hosted-CI evidence.
  Runtime wrappers/source pins/versions archived in `counter-physical/precheck-runtime/`.
- Highest captured container kernel `memory.peak`: **2,025,123,840bytes
  (1.886GiB)**, includes container processes/cache, not host wrapper.5s sampling,
  last sample10:00:03.885UTC; container finishes10:00:07. Unsampled final seconds
  could theoretically increase peak before cgroup removal; this is not a claim
  of an exact final lifetime measurement. Raw samples retained. Wrapper RSS
  124544KiB is separate and **not EDA peak**. No OOM observed.

## Frozen flow and timing scope

- Template `b86a2a781484bcab7ba522dc5de540086695a430`;
  GDS action `3412659307918422f3f0727917cf9b499aaca588`;
  support/precheck `d66cf179e7bc4d296362ab7e2e3b344dc3c4f665`.
- PDK `ihp-sg13cmos5l`, revision `2bbec755dc67ca3db0261c3d6163e15735d66710`;
  shared sibling files support symlinks, not process substitution.
- LibreLane3.1.0.dev3, image
  `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a`.
-6×4,die1289.28×710.64um,Metal4route limit;8statebits,noSRAM/program capacity.
- Metadata100kHz/10us simulation stimulus **differs intentionally** from retained
  physical20ns constraint. Neither is measured silicon speed; no clock pin changed.
- Post-route STA reports0setup/hold violations in fast1.32V−40C,
  typical1.20V25C,slow1.08V125C available corners. Overall worst setup
  **14.558859ns**,hold **0.221757ns**, under generic defaultSDC/I/O assumptions.
- Reg-reg setup summary N/A reflects endpoint-unique selection dominated by
  reset-input paths; no finite reg-reg slack invented. Clock header virtual/
  propagated labels have an upstream display typo; actualSDC and paths show CTS
  propagation. `counter-physical/timing-interpretation.md` and AI audit explain.
  No characterized Fmax, protocol timing or full release signoff claimed.

## Warnings and limits

`counter-physical/warning-dispositions.md` records generic fallbackSDC,
None-thread defaults, unsupported router LEF enclosure attributes, deprecated
upstream config keys, ignored powerBterms/unit conversion messages,17unused
input antenna annotations,unset wire-length threshold and supply-source limits.
No required checks waived. In-flow KLayoutDRC/XOR and equivalence are skipped by
upstream configuration; separate pinned KLayout precheck passes. No XOR/formal
or gate-level simulation claim. IR/power estimates are not electrical signoff.
Counter simulation and layout establish fixture flow only: no new protocols,
ISA,loader/validity/storage/power-loss recovery,fullREQ-008/021,board or silicon
functionality. Future architecture/memory needs independent experiments.

## Capacity and owned follow-ups

Prior20hands-on h/week retained. Remaining original G1–G7 estimate is191h
(204total minus13G0h),~251h gross to internalJan11target fromOct15; nominal~60h
margin, **not a levelled schedule**. Runtime can run unattended; measured27min
hardening/12minprecheck are for a tiny counter, not forecast for protocol RTL.
No planned dates or estimates silently changed.

| Follow-up | Owner / due |
| --- | --- |
| Reconfirm capacity/forecast | Project owner; next weekly check2026-10-22 |
| Exact organizer cutoff/timezone/form | Project owner; beforeG7.05 submission |
|8×4authorization and own full qualification | Project owner; before any allocation change/dependence |
| Memory implementation and targeted sequential/architecture timing | Implementation owner; G2.05/G2critical-path feasibility before architecture freeze |
| Full reset/loading/recovery and project coverage | Implementation/DV owner; correspondingG1–G5requirements/tasks |
| Mapped-netlist simulation | DV owner; G6.05before release readiness |
| Author identity/transitive licenses/CIpins | Release owner; G7.02before publication |
| Independent architecture/physical release review | Project owner; seek before architecture/release decisions; current G0 explicitly self-reviewed |

No open G0-blocking defect remains after completed mandatory physical checks.
These scoped exclusions do not waive later requirements.

## Assumptions and constants

Acceptance text and D07 in Notion govern this review.20h/week is prior confirmed
capacity, not fresh confirmation; official rules may change. Global top-name
registry uniqueness was not checked. Historical setup selected project/top,
CMOS5L6×4 and pins; G0.03 changed adder to8bit+1counter and metadata0→100000Hz.
Physical20ns was unchanged. +2exists only isolated fault copies. Completion
added local checks with operational30000mswait and filename-onlylint waiver,
not design constants. No RTL/test/design/clock/allocation/tool/PDK constants
changed during this completion session; no push/recreation.
