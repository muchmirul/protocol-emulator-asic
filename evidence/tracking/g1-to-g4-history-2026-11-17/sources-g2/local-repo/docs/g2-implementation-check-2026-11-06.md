# G2 implementation cross-check — 2026-11-06

Scope: read/hash-only inspection of `/home/dev/protocol-emulator-asic` source,
configuration and retained build records against current G2 tracking. No assembler,
compiler, simulator, project checker, synthesis or physical command was executed.
No hardware or numerical constants changed. This is not an acceptance review.

## Active build versus experimental models

- `src/project.v:19-30` implements only an 8-bit synchronous-reset counter.
  Bidirectional output data and enables are tied to zero.
- `info.yaml:15-21`, `src/user_config.json` and `test/Makefile:9-15` select
  `project.v` only. Root `chipsim.design.json` also selects the counter tests.
  The candidate models are not integrated into the active ASIC top or root test.
- A exists at `examples/g2-connected-model/candidate-a/runtime/g2_a32.sv`:
  a sequential 32-bit record consumer with finite fetch, scalar decode, payload,
  pin policy, timers, lifecycle and fault-veto composition. Component instances
  are at lines124-173; sequential updates start at175.
- B exists at `examples/g2-connected-model/candidate-b/g2_b64.sv`:
  finite image/TX/RX storage, active/lookahead records, concurrent serial/GPIO,
  waits, branches/loops and synchronous safety. Stored state begins at31;
  serial instance is at210; clocked updates begin at226. Actual SPI modes0–3
  and UART TX programs/images exist under its `programs/` and `images/`.
- C exists at `examples/g2-connected-model/candidate-c/runtime/g2_c128.sv`:
  finite 128-bit descriptor consumer, shared components, scalar and resident
  PHASE/BYTE logic. Components are at151-198; PHASE logic at264-320,
  BYTE logic at322-340 and clocked updates at367. Code presence is not evidence
  that all PHASE/BYTE behavior was accepted or tested.
- Shared finite image fetch, serial payload, scalar decode and pin-policy
  modules are actual SystemVerilog, not Python behavior substitutes.
  The evaluation harness records paired pre/post state and immediate four-state
  pin callbacks. Python supports assembly, provenance and observation/checking.

## Current source identity against retained execution

| Candidate | Current SHA-256 | Retained evidence boundary |
|---|---|---|
| A32 | `0e5a654427dc82fc7390c7a04f6fcd5dcf4f6cdc52e99a3184eff9fc870dea35` | Fresh corrected six-case report |
| B64 | `fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af` | Final-source bounded B reports |
| C128 | `1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253` | Fresh corrected six-case report |

The B cross-check matched all14 candidate artifact-identity entries and all7
November3 current/frozen harness input identities. B core/serial/assembler also
match the later November4 B-class retained manifest and actual source snapshots.
Nine protocol mapping stems exist: four one-byte SPI, four finite multibyte SPI,
and one-byte UART TX. Multibyte image presence is not an executed pin-test pass.
UART RX and all I2C loaded mappings are absent from that inventory.

All12 A/C completed producer-manifest hashes matched their final handoffs.
The separate A/C source review also checked all60 candidate/shared RTL entries
(five per run): current bytes, frozen bytes and declared identities all matched.
The root cross-check separately matched54 source/testbench bindings from its
origin-path-filtered manifest subset (9distinct paths). This checks identity, not test correctness
or future reproducibility. Historical pre-producer manifest observations were
not confused with completed checker-input identities. Documentation changes
such as the owner-requested AGENTS handoff edit are not RTL mismatches.

## Remaining gaps and tracking disposition

- A/C each have a scalar smoke plus five narrow fresh witnesses, not all
  advertised operations or complete UART/SPI/I2C mappings.
- Full declared narrow-case acceptance remains withheld: raw-consume metadata
  is not directly enforced and five literal raw-wire expectations are
  contradicted. Source contains independent cancel/global-veto logic; this does
  not resolve whether the owner's requirement means raw intent or accepted work.
- B has actual bounded SPI/UART TX mappings and broader semantic witnesses,
  not full UART RX/I2C/baseline, host/reset/conditioning or pad/corner coverage.
- Public fixture preload/ARM/START and synchronous clear/STOP are not the
  complete G1 host/framing/CRC/COMMIT/recovery or asynchronous reset/isolation.
- Physical storage/fetch results belong to the separate isolated experiment,
  not synthesis/routing of any full A/B/C chip. No complete physical signoff.
- No selected architecture/ISA baseline is integrated. Root
  `docs/architecture.md`, `docs/isa-or-configuration.md` and
  `docs/adr/ADR-001.md` are absent; that alone is not a proof of correctness or
  failure, but no accepted decision record was found.

Current partial statuses are supported: G2.01–G2.06 In progress,
G2.07 Blocked, G2 Blocked/unpassed. In progress means partial work exists, not
that upstream dependencies are waived or execution is currently authorized.

Live authority remains `HOLD_AFTER_FRESH_LIMITED_TESTS_COMPLETE`, SHA256
`ea08140ef7d6581d08f69075ad325eeb3ce526d9653233469f81bd3dd3337475`;
A/C execution and preparation grants are empty. Next step is owner clarification
of raw-consume semantics, then separately scoped exact authority if changes or
new tests are requested. No source/expected/checker repair follows from this check.
