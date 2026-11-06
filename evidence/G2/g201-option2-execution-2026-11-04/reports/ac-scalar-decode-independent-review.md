# Independent read-only A/C SCALAR decoder review

2026-11-04. **No blocking binary combinational decoding defect found in the reviewed revision.** This accepts only the isolated raw-decode boundary for subsequent separately reviewed composition. It is not controller approval, loaded-candidate execution, G1 compliance, a physical result, architecture adoption or a G2.01 pass.

## Reviewed inputs and method

Read `examples/g2-connected-model/ac-scalar-decode/{g2_ac_scalar_decode.sv,README.md,tb_ac_scalar_decode.sv}`, final `ac-scalar-decode-result.md`, all three frozen source/command/result/log manifests, tool wrapper bytes/identities and evidence-file joins. Compared source and independent expectations directly with canonical `candidate-ac-control-formats.md` §§1–3 (SHA-256 `016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`), A/C executable audits, current supplied owner-theses/task snapshots, G1 approval and workflow separation. Current owner option2 still requires executable and tested A/B/C models before G2.01 closure.

Only text reading, hashing and this report write were performed. No native command, DUT compile/rerun, new test, project import, source edit, dependency install, ChipSim/physical/reset experiment, archive reuse or Notion action occurred. Python was only an observer. No constants changed.

## Binary decode findings

|Area|Independent finding|
|--|--|
|All OP encodings and reserved masks|All24 OP00..17 agree with AC; OP18..1F always illegal. Allowed ARG masks match every named field. C LOOP mask00001 and BRANCH0003f force removed target bits zero; A preserves masks0007f/00fff. No raw extra action bit is admitted. GPIO/ROUTE, literal/serial, condition, mask, loop, timer/WAIT/reason/WCFG field widths agree.|
|Extra legality|ROUTE mode3/active mode0; source>10; condition>18; CMASK value outside mask; LSET outside1..16; empty TCLEAR; END not01/02; FAULT not11/12/13/18; and WCFG limit0 all reject. Zero timer operands are statically representable; dynamic arming legality remains absent. STAMP rejects exactly OP0F..13 and17.|
|Whole-record bounds|`next_end`, `branch_end`, `alt_end` are11bits. Raw C NEXT63 gives end1024, which fits11bits and cannot alias0. Committed length is9bits; nonzero, record alignment and128/256 elaborated store bound are checked. All NEXTs and every C ALT are checked even unused/terminal; A LOOP/BRANCH encoded targets are checked regardless of selected condition/count. A ALT is ignored. Raw C NEXT[5:4] also makes encoding illegal, without truncating its separate bounds computation.|
|Condition selection|0/1 constants;2..9 old Observed[0..7];10 old F;11/12 loops==0;13 consumed<initialized;14 RX count<capacity;15 exact `(Observed & CMask)==CValue`;16/17 loops==1;18 nbit==8&&collect all match. ARG5 inversion applies only CMP/BRANCH/WAIT. Source selectors0/1/2..9/10 likewise match constants/old Observed/old F. Reserved essential selectors return native x rather than an invented datum.|
|Successor wiring|A LOOP target ARG[6:1], BRANCH ARG[11:6], C ALT, and direct NEXT are correct. BRANCH uses old selected condition; LOOP takes target on old selected count>1, otherwise NEXT. Old LOOP0 remains a separate dynamic fault. Successor wires are intentionally not acceptance outputs and can carry values even when static flags reject the record.|
|Classification|`is_timer_bypass` is exactly OP0F..13, never WCFG17. WAIT/END/programmed-FAULT are14/15/16. Flags are not execution permission, including on illegal encodings. No additional non-timer bypass was introduced.|

The source is genuinely combinational: three complete `always @*` blocks with defaults/case coverage, continuous wiring, no clock/reset/event storage or latch-dependent path. Parameters are fixed elaborations, not runtime controls. Only C_SCALAR0/1 and STORE_BYTES128/256 are supported/tested; arbitrary parameter values are outside the documented contract.

### Old-state and endpoint boundary

The actual source paths are direct caller inputs, not new-Shift/new-F bypasses. However, this unit cannot establish that a future caller supplies **old registered** Observed/F/counts: it has no clock or enclosing state. It has no Shift or endpoint input/output and no DRIVE endpoint mux. Therefore endpoint direction and old-Shift DRIVE/SHIFT/load handoff are **not implemented or proved here**. DIR remains in the original ARG for a future consumer; testing both SHIFT direction bits demonstrates that source selection ignores DIR, not that serial endpoint/update behavior works. README/result do not claim otherwise.

C outer KIND/padding/held-valid checks, source-valid/serial/RX/TX lifetime/count guards, loop exhaustion, pin policy, timer arithmetic/rearm, WAIT guards, fault-reason arbitration and global same-edge veto remain caller obligations. Static flags are independent rather than prioritized or hidden by each other.

## No accidental pending timing disposition

No Now/D/L, resident-valid, PHASE, ORIGIN, gate/deadline or acceptance/fault-latch interface exists. Static flags being combinational does **not** decide whether an illegal resident row is acted on immediately while Now<D or only at its eligible edge. C gated ORIGIN0 missing-event fault timing is likewise untouched. WCFG non-timer classification is the literal existing OP0F..13 bypass boundary, not a new owner choice. No controller implementation or pending material semantic decision is approved by this review.

**Nonblocking documentation caution:** README says “The consumer chooses any reason/priority, and when to inspect them.” Read this only as “this isolated block does not choose them.” A future consumer is still bound by G1 STOP/new-fault/lowest-numeric-reason/expiry/global-veto rules and the unresolved owner timing disposition; this sentence does not authorize arbitrary priority. Narrowing that wording before integration would avoid confusion. It is not a logic mismatch in this unit.

## Test independence and limits

The hand-authored TB transcribes canonical masks rather than importing the assemblers or reading DUT decode tables. Checks observe public outputs through four parameterized instances. No `force`, hierarchical DUT write, fabricated valid/acceptance port or Python hardware model appears. Integer record-end formulas, per-bit CMASK implication, explicitly chosen old sources and asymmetric counter pairs provide useful independent expectations rather than merely calling the production function.

The final TB covers the reported finite domains: all32 OPs and both STAMPs; each forbidden ARG-bit flip; complete ROUTE/LSET spaces and END/FAULT reason bytes; all65,536 CMASK immediate pairs; OP×64NEXT×16ALT at both image extents; all512 raw lengths and explicit target domains; old direct selectors/inversions; asymmetric32×32 loop and TX/RX comparisons; nbit/collect combinations; matching and single-bit-mismatching mask conditions; successor/ALT separation; and independent static-flag combinations. Raw illegal C targets in some successor checks are appropriate because successor is wiring, not acceptance.

Final log family counts sum to **4,368,080 checkpoints at915,289 stimulus vectors across four elaborations**, including32 X/Z diagnostic checkpoints; binary-only count4,368,048. Counts match the final result report. Earlier483,797/2,619,568 and885,849/4,227,792 runs remain separate successful TB revisions; DUT hash is identical across all three. Do not add counts across attempts or call checkpoints distinct complete input valuations.

This is not exhaustive over every joint20-bit ARG/state input, a formal equivalence proof, a mutation/sensitivity check or integrated old-state proof. Single forbidden-bit tests are useful because the actual rejection logic is an OR of unused bits, but are not themselves all possible bit combinations. Computed mask-condition checks cover equal values and one-bit mismatches, not every arbitrary stored CValue triple. These limits do not expose a source mismatch.

Native `case`, `==`, comparisons, XOR, logical operators and ternary merging preserve ordinary SV four-state behavior, but can legitimately mask an irrelevant unknown when another term decides the result. Eight X/Z probes (32 checks) are retention diagnostics only, **not** universal X propagation, fail-safe unknown rejection, metastability, conditioning or four-state correctness. The binary-only claim is properly explicit.

## Evidence and provenance joins

The final run is `ac-scalar-decode-20261104T025151325771Z/`.

- Its precompile source manifest binds frozen SV/TB/README/project-wrapper and authority identities. Compile arguments equal the predeclared command and name those exact frozen SV/TB paths. Simulation names the executable built by that command. Repo sources still match the frozen compiled identities.
- I independently recomputed **all listed file hashes and byte sizes in all three `evidence-file-identities.json` files**, including each executable and full native VCD. All match. Their source-manifest hashes also match. Final VCD is218,987,804bytes; SHA-256 `5fb4c5d311dc83a79309cd451559193d7c1a01460df5e988c5eee0599a9090fa`. No waveform-content reanalysis is implied by hashing it.
- Logs record Icarus/vvp12.0 stable, empty compile warning logs, compile/simulation exit0 in all three attempts and no failed attempt to erase. The final source/result counts and all13 protection identities agree. Scoped `git diff --check` is a recorded exit0; for new untracked files it is not a comprehensive whitespace check or semantic test.
- The frozen project wrapper activates `frozen/.venv`, a symlink to the project environment, then resolves `iverilog`/`vvp` via PATH. Observed stock wrappers forward to the local ChipSim-HDL-tools binaries; executable headers also identify Icarus12 and that runtime-library directory. Current observed wrapper/binary hashes match the retained after-execution identity file.
- **Provenance limit:** resolved PATH wrappers/compiler/runtime binary hashes were captured **after execution**, not in the precompile source manifest. The result correctly discloses this. The environment symlink is not an immutable environment snapshot, PATH resolution is not before-build bound, and compiler backends/VPI/runtime-library bytes are not fully pinned. Existing evidence is sufficient to review the reported native unit observation, but does not establish a fully content-addressed before-build toolchain. Do not relabel after-run identities as before-build identities. No rerun was needed/requested for this source/evidence review.

### Exact final identities

|Reviewed item|SHA-256|
|--|--|
|`g2_ac_scalar_decode.sv`|`a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4`|
|`tb_ac_scalar_decode.sv`|`49b3ecda1bda6ba2f84d861655c98505cfd14f548831918dde801984505af392`|
|`README.md`|`bd99ca9c13175202223a45c593c0877dd6e1442cedf67fc179a96e0dfd05d4ec`|
|Final precompile manifest|`eb2d75a4cb148fcdd6168e035242a4606d2bc2cf289b2b2a7120a39259ca5387`|
|`ac-scalar-decode-result.md`|`ca1cb315f4dc7ba90b715ff29cae1f575698343ba974108eae8b36cad673b2eb`|

## Disposition

No material raw binary decode defect found; retain the reported unit result within its stated boundary. Preserve the two pending timing questions, literal WCFG classification, independent static flags, old-input and endpoint integration obligations, four-state limitations and toolchain provenance limit. No extra owner question, architecture/resource change, controller approval or G2.01 closure follows. Logic/physical/support cost is unmeasured/unknown, not zero. AI-assisted independent readback is not independent human certification.
