# Bounded G2.01 evaluation harness

This is the current reusable copy of the checked G2.01 source, case definitions,
public-fixture materializers and independent evidence checkers. Historical harness
copies and rejected attempts remain unchanged. Completion status and actual results
are recorded in [the evidence index](../../../evidence/G2/g201-completion-2026-11-09/README.md).

The candidates are executable **SystemVerilog hardware models**. Python packs
public inputs, assembles programs and checks output; it does not supply hardware
behavior. The root ASIC build remains the G0 counter. No final architecture is
selected by this package.

## Contents and use

- [Candidate definitions](candidate-semantics.md): A32, B64 and C128 parameters,
  encodings, finite delivery/old-state rules, legal effects and cost boundaries.
  The original document's preparation label is historical; status is in the
  evidence index. These remain experimental members, not a final ISA.
- [Shared profile](shared-profile.json): approved comparison assumptions and
  documented branch-specific guards, timing and terminal differences.
- `b64/`: existing separately checked B64 trace/manifest API and common contracts.
- `check_startup.py`: source-bound synchronous clear/START/RUN-window audit,
  with only the first clear PRE running=X exception.
- `families/`: bounded A/C common, timer/fault, regression, residual and resident
  case/program definitions with separately authored checks. Existing B evidence
  and its harness remain at the parent level and are reused at exact source identity.
- `safety/`: fault/STOP cancellation, committed-prefix preservation and internal
  native-VCD joins. Only the initial parameter-only VCD dump is permitted; waveform
  filtering/resumption remains rejected.
- `check_consumption.py` and `trace-schema-consumption.json`: paired84 schema,
  direct accepted-consumption pulses, cancellation and native internal-VCD joins.
- `runners/`: public loading/stimulus and exact-plan snapshotting execution for
  this configured workspace. A host events are one-clock pulses; C uses the explicit
  public timeline. Execution requires fresh reviewed paths/manifests; old grants
  and attempts cannot be reused.
- `chipsim-fixture/`: the same fixed A32 scalar example with tested EOF/whitespace
  handling. Its program, hardware, clocks and capture limits are unchanged.
- `costs/`: eight-category declarations with unknown whole-system costs kept null.
  Storage bits are not mapped area, power or a physical ranking.

From this repository, inspect and verify the package with:

```sh
python3 -B examples/g2-evaluation-harness/validated-g201/harness.py verify
python3 -B examples/g2-evaluation-harness/validated-g201/harness.py cases
```

The checker interfaces accept a producer manifest and retain their specific
`--case`/`--expectations` and `--output` arguments. Inspect `check FAMILY --help`
for the selected checker. Example:

```sh
python3 -B examples/g2-evaluation-harness/validated-g201/harness.py check consumption /absolute/manifest.json --case /absolute/case.json --output /new/consumption-result.json
```

The watchdog checker requires `--validation-sources` to keep any post-run checker
edition separate from the original execution freeze. A new checker PASS never
rewrites an old failed result. Original producer sources, actual commands, raw
logs, continuous waveform and native assertion receipts remain mandatory.

## Evidence limits

The completed finite case selection is A10 plus C29, with qualified exact-source
A scalar reuse and retained B evidence. Actual2M watchdogs, ChipSim linkage and
the final disposition have separate records. Named operations/paths and negative
cases are recorded individually; source presence and unreachable rows receive no
execution credit. The suites do not prove every possible program or environment.

Nominal50ns/+1ps ideal digital fixtures and provisional finite image/TX/RX limits
are explicit assumptions. Full protocol mappings, host/framing/recovery,
asynchronous reset/conditioning, pads, physical timing/PPA, architecture selection
and the post-freeze held-out protocol keep their later acceptance obligations.
Current execution plans and some historical authority references are absolute to
this configured workspace; this package does not claim a hermetic or portable
toolchain. AI-authored review/test evidence is not human certification.

Use the watchdog cases under `families/ac-execution-independent/residual-watchdog-validity-host-v7/watchdog/cases/`. Older residual cases with the same basename have different applicability contracts and are intentionally rejected by the v7/v9 checker.
