# ChipSim connected-circuit feature availability audit

Date: 2026-10-30. Scope: local, read-only availability audit for G2. No implementation.

## Conclusion

**The feature exists in a different local worktree, but not in the CLI on PATH.**

Use the existing checkout directly, with no installation, branch change, pull, or symlink change:

```sh
node /home/dev/chipsim-sync-20261027/scripts/chipsim.mjs circuit help
```

The active `/home/dev/chipsim/addthis.md` is accurately labeled “not implemented” for its stated old checkout. That is not the state of every local checkout. This conclusion is supported by actual executable code, read-only CLI results, and eight freshly run pure tests—not by treating the specification or the newer documentation as execution evidence.

## Local source inventory

| Location | Identity / result |
|---|---|
| `/home/dev/chipsim` | HEAD `2423e8b69a0d82cbccb0630f5916b508d9073a35`, branch `main`; only untracked `addthis.md`. No connected command. |
| `/home/dev/chipsim-sync-20261027` | Registered worktree, HEAD `35ba254382ed9fa579efc2ee11fe087fcfe8a8c9`, branch `codex/csv-inputs-sync`; clean before/after audit. Contains actual connected implementation. |
| `/home/dev/chipsim-public-agent-work` | Separate checkout, HEAD `3baacddde3f8fad86d3b35a5e046ade3b4c21ad7`, branch `main`; clean. No `src/circuit` or circuit CLI dispatch. |
| `/home/dev/.local/bin/chipsim` | Symlink resolves to `/home/dev/chipsim/scripts/chipsim.mjs`, the old checkout. |

The main repository's local refs include `backup/local-before-sync-20261027` at `2423e8b`, and locally stored `origin/main` at `35ba254`. No remote freshness was assumed and no fetch occurred. The only worktrees registered in that repository are `chipsim` and `chipsim-sync-20261027`.

Relevant newer commits:

- `08ec77bf1a23400ce871ca5a9656315d82831df7` — “Add connected circuit state models and validated HDL correspondence”.
- `35ba254382ed9fa579efc2ee11fe087fcfe8a8c9` — “Document connected circuit workflows for coding agents”.

Other likely ChipSim directories in `/home/dev` were inspected only at top level: `chipsim-design-output`, `chipsim-research`, `chipsim-projects`, `.chipsim`, and `chipsim-evolution-proof`. They are artifacts/projects/tools rather than additional top-level ChipSim package checkouts. This was not an exhaustive filesystem search. No private session transcripts were searched or read.

## Fresh execution evidence

All project execution used the project's native Node interface, Node `v22.23.2`.

| Command / observation | Actual audit result |
|---|---|
| `/home/dev/.local/bin/chipsim circuit help` | Exit 1, `ChipSim: Unknown option circuit`. |
| New worktree `node scripts/chipsim.mjs circuit help` | Exit 0; version-1 `chipsim-circuit-result`; advertises inspect/check/step/build/run/verify/validate/import and `--circuit`. |
| New worktree `node scripts/chipsim.mjs agent help` | Exit 0; returns absolute `AGENT_CIRCUITS.md`, `CONNECTED_CIRCUITS.md`, managed starter and JSON/RTL example paths. |
| New worktree `circuit inspect examples/connected-circuit/swap.json` | Exit 0; actual connected relation, fixed B.Q→A.d/A.Q→B.d links, simultaneous old-state semantics, explicit A=0/B=1 and clock=0 initialization. |
| New worktree `circuit check examples/connected-circuit/swap.json` | Exit 0; `ok:true`, `complete-scoped-proof`; 2 domain bits, 4 assignments, BDD 4 nodes/4 operations. |
| New worktree `circuit check examples/connected-circuit/counter-capture.json` | Exit 0; `ok:true`, `complete-scoped-proof`; 10 domain bits, 1024 assignments, BDD 14 nodes/26 operations. |

These coverage results mean rule completeness and agreement over every binary old-state/input assignment at one edge. They **do not** mean RTL equivalence, temporal properties, reachability, physical timing, or G2 correctness.

Fresh selected pure regression command:

```sh
cd /home/dev/chipsim-sync-20261027
node --test --test-name-pattern='^(connected swap|load/hold tables|exact symbolic coverage|connections reject|symbolic and concrete|large state|connected counter/capture|circuit CLI discovery)' test/circuit.test.js
```

Result: **8 tests passed, 0 failed, 0 skipped**, approximately 222 ms. This selection intentionally excluded bundle-writing, native simulator, import, managed-job and TUI tests. It exercised:

1. All four swap states, reordered declarations/connections, no initialization edge.
2. Exhaustive load/hold/synchronous reset, reversed table row order, held/falling clock.
3. Missing/conflicting rule witnesses, explicit priority, inconclusive resource budgets.
4. Missing/duplicate/illegal connections, widths, X/Z, unsupported constructs and loops.
5. Arithmetic and selected expressions against independent concrete expectations.
6. Compact 128-bit state coverage.
7. All 1024 counter/capture old-state/input assignments and selected mux path evidence.
8. Actual circuit command discovery/inspection and structured invalid-step diagnostics.

No full regression suite, native HDL simulation, Yosys import, formal job, terminal session, build, or artifact `circuit validate` was run by this audit. Historical full-suite results in the docs were read but are **not fresh results** and do not validate G2.

## Exact identity and fingerprint checks

Specification SHA-256: `4a0c79a35f5767a839d6118164c5bf491173d4ea34ceb2808b33732498c6a5c0` (10947 bytes). This equals the specification hash cited by the newer feature guide.

CLI-returned source hashes were independently checked against local file bytes:

- Swap JSON: `6ceaaed7ab6a01ece17779b788e3379e8010eb45a292973fb64961cd4c5b265e` (1236 bytes).
- Counter/capture JSON: `67e6d76d558b6b84a65bc6b5cf126c6edf103b3aaeed87d97543d8da0160e6e7` (3439 bytes).

The actual exported `compilerIdentity()` was invoked read-only through Node in the newer worktree:

```sh
node --input-type=module -e 'import {compilerIdentity} from "./src/circuit/files.js"; console.log(JSON.stringify(await compilerIdentity(), null, 2));'
```

Result: `id=chipsim-connected-circuit`, `version=1`, SHA-256 `c52016510d8655c157afff491056918be332e8a745d5d42a999890d0e9ff0a30`. It fingerprints expression, BDD, model, relation, HDL, files and importer modules.

Additional exact source fingerprints:

| File (relative to newer worktree) | SHA-256 |
|---|---|
| `scripts/chipsim.mjs` | `42be24311590da0dbe1c679f94a7b37cd8a39eadf746f2f42883b0146b249616` |
| `src/circuit/commands.js` | `54d2b3d508c8308454ad3d71c479f821e0ca264e90f1438fa301ce1f841b4d9a` |
| `src/circuit/model.js` | `395d9396c976adb5bfe59ab86ca08f102dfead0b7b733cd52e6f70ed0006b0b2` |
| `src/circuit/relation.js` | `7b703b9b7b55bf6dfc5cacf9ec7aa976d33207e421e4301da2e8e86acb404e68` |
| `src/circuit/import.js` | `740e94e0b48966ac4a1ba07970349b14c54feb89456b9bc6511ee0390047a79e` |
| `docs/CONNECTED_CIRCUITS.md` | `16a99575b8e18a3b9b524e1a8c7f07db85010b2253d0189ea33611b495c8892b` |

This establishes current source/command identities. It does not validate an existing G2 derived bundle; none was supplied or generated in this audit.

## Actual implementation evidence

All source references below are in `/home/dev/chipsim-sync-20261027`:

- `scripts/chipsim.mjs:14–15`: dispatches `circuit` to real `src/circuit/commands.js`; also supports `--circuit` and the circuit TUI view.
- `src/circuit/commands.js`: calls typed reader/compiler, `checkCoverage`, `evaluateStep`, bundle generation/validation and the real importer. It returns structured outcomes, not a spec placeholder.
- `src/circuit/model.js:95–325`: separate `chipsim-circuit` version-1 schema, explicit binary initialization, named ports, typed expressions, numeric priority, declared single drivers, legal source/destination paths and acyclic combinational dependencies.
- `src/circuit/relation.js:55–157`: guards/D expressions read an unchanged `old` network; `next` is separate; post-commit network settling happens after every state update is determined. `checkCoverage` starts at line 160 and uses the actual BDD implementation.
- `src/circuit/hdl.js:6,144,187`: generated HDL, correspondence testbench, and SMT-LIB relation emission.
- `src/circuit/import.js:17,318`: actual Yosys netlist-to-model derivation and external lowering flow, not a label-only import.
- `src/circuit/files.js:36,126,443`: compiler identity, build/run/verify, and bundle read/identity validation.
- `src/design/adapters.js:526ff`: managed circuit task execution; includes scoped coverage/simulation/correspondence evidence handling.
- `src/circuit/view.js`: connected model loading, portable sessions and native observations.
- `test/circuit.test.js`, `test/circuit-import.test.js`, `test/circuit-managed.test.js`, `test/circuit-tui.test.js`: substantive semantic, negative, native, integration and terminal tests exist. Only the eight pure tests above were executed here.

## Supported route for G2, and hard boundaries

The feature is available; **whether the actual G2 source can use it is a separate question**.

1. Read `/home/dev/chipsim-sync-20261027/docs/AGENT_CIRCUITS.md` and `docs/CONNECTED_CIRCUITS.md` before execution.
2. Use the explicit newer CLI path; leave PATH installation and both checkouts unchanged.
3. Choose one source of truth:
   - Authoritative connected JSON: `check` → `build`/`run`/`verify` produces HDL from the same validated relation.
   - Authoritative supported SystemVerilog: `circuit import` performs actual Yosys lowering, preserving original source/tool identity and retained state-bit mappings. Do not hand-author a different relation and call it extracted RTL.
4. Keep unsupported G2 hardware in the native HDL flow; report exclusion rather than silently rewriting source, inventing initialization, converting async reset to synchronous reset, removing state, or coercing unknowns.
5. Inspect actual source fingerprints, bounds, `coverage`, `originalCorrespondence`, bundle/native outputs and statuses. Larger native case sets are explicitly sampled, not complete proofs.

First supported subset: unsigned binary vectors, acyclic combinational logic, initialized state, one rising-edge clock initially zero, explicit synchronous reset/safety/enable rules. All accepted register updates use the same old-state snapshot. Numeric priority is explicit; equal-priority winners must agree. Every destination has exactly one declared same-width driver; expression reads are constrained to connected local ports.

Unsupported: asynchronous control/reset, latches, multiple/gated clocks, clock-as-data, memories/ports, unknown/uninitialized state, X/Z/resolved buses, black boxes, combinational loops, implicit counters/state ages/pending-event queues, physical/analog timing and CDC qualification.

RTL import accepts one self-contained unsigned SystemVerilog compilation unit, no macros/includes/external memory-file initialization; ordinary zero-based descending vector ports; top name 1–23 ASCII identifier characters; supported primitive gates and positive-edge DFFs, all retained flop bits initialized and on the selected clock. It does not accept arbitrary existing RTL merely because Icarus simulates it.

Key limits: 1 MiB source; 1–64-bit vectors; 1–64 state elements; 512 total state/non-clock-input bits; 128 combinational nodes; 1024 connections; 512 rules; 256 rows per state; 4096 expression nodes (depth 32). BDD budgets are 100000 nodes/2000000 operations. Import has 192 lowered cells. Native exhaustive one-edge correspondence is limited to 12 domain bits/4096 cases; larger domains require explicit `--cases`. Stimulus is at most 10000 events and 10000 ns of testbench scheduling. Resource exhaustion is inconclusive, not pass.

`complete-scoped-proof` is exact rule completeness/agreement only. Native correspondence remains `simulation-only`, even with all one-edge assignments. Mismatch is `counterexample`; failed/incomplete capture is `inconclusive`. Integrity validation can succeed for a stored failed outcome, so inspect `storedOutcome`/`evaluationStatus` too.

## Existing native tools

No tools were installed or configured.

- Node: `v22.23.2`, sufficient for source inspection/BDD/generation.
- `iverilog` and `vvp` are present on PATH at `/home/dev/.local/bin`; Icarus version probe succeeded, **12.0 stable**. The wrapper uses `/home/dev/.local/share/chipsim-hdl-tools/usr/bin/iverilog` and its explicit `-B` library path.
- Yosys is not on PATH, but existing executable `/home/dev/chipsim-research/tools/oss-cad-suite/bin/yosys` responds successfully: **Yosys 0.69+286, git 37f25dae9**. Use the documented `--yosys` option for import.
- `/home/dev/chipsim-research/tools/oss-cad-suite/bin/z3` exists; this audit did not invoke it. Z3 is not a prerequisite for Node BDD checking.

These version probes establish tool availability, not that the G2 design is supported or has passed correspondence.

## Audit conduct and assumptions

Read applicable checkout `AGENTS.md` files, the connected starter's scoped instructions, and relevant licensing/local-reference/workflow/control/connected-feature docs. No private reference originals were needed. Only the requested audit report was written. No source edits, model edits, branch changes, fetches, installs, environment changes, symlink changes or constants were made. Main checkout remained at the stated HEAD with only untracked `addthis.md`; newer worktree remained clean.

Assumptions: registered local checkout identities and current executable bytes are the authority for availability; G2 design acceptance is deliberately not inferred from example coverage or historical test claims. A compatible connected view must preserve the user's actual source semantics and declared scope.
