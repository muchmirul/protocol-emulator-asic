# A/C SCALAR decode — isolated native unit result

2026-11-04. **PASS within the binary combinational unit scope. Parent independent
review is still required before integration.** This is not loaded A/C execution,
G1 compliance, G2.01 acceptance, final-member adoption or a winner selection.

## Delivered boundary

Only new repository files under
`examples/g2-connected-model/ac-scalar-decode/` were written:

- `README.md`: concrete inputs → combinational connections → legality table first.
- `g2_ac_scalar_decode.sv`: finite raw static encoding/bounds decode, old condition
  and shift-source selection, OP classification and successor-row wires.
- `tb_ac_scalar_decode.sv`: independent hand-authored unit expectations and masks.

No clock, reset, state, loader, held-valid, scheduler, fault latch, acceptance,
source-valid fabrication or protocol engine was added. No production Python
behavior model, assembler imports, private force or hierarchical DUT write is used.
The test only hand-initializes ordinary input ports and observes outputs.

`C_SCALAR=0/1` and `STORE_BYTES=128/256` are elaboration constants. All four
variants ran together. `static_illegal` and `static_bounds` are independent,
including explicit both/neither/encoding-only/bounds-only tests. No fault reason
or timing decision is encoded. Whole-record address ends are 11-bit; the largest
raw C NEXT end is1024, not truncated to a target or address width. Raw C NEXT
upper2bits are encoding-illegal; C NEXT and ALT are bounds-checked on every OP.
A ALT is ignored. A branch/LOOP targets and all NEXT operands are checked even
untaken or terminal. Length is nonzero, record-aligned and at most STORE_BYTES.

Timer OP0F..13 only is bypass-class; WCFG17 is not. Timer zero remains encoding-
legal; dynamic arming legality is not this block. CMP/BRANCH/WAIT alone apply
ARG5 inversion. Invalid essential source/condition selectors reject and return
native x, never invented valid data. Native X/Z diagnostics do not extend the
binary semantic claim.

## Authority and unresolved decisions

Read AGENTS.md, G1 approval, workflow separation, supplied fresh
`notion-theses-before-decode.json` and `notion-task-before-decode.json`, exact
`candidate-ac-control-formats.md` and A/C executable audits. These identities
are bound by each precompile manifest. Current owner option2 requires A/B/C each
executable and tested; no architecture/member/ISA winner follows here.

**Neither pending material choice was selected:**

1. When a consumer checks a static-invalid resident row while Now<D.
2. C PHASE gated ORIGIN0 missing-gate missed-deadline fault edge.

The decoder has no Now/D/phase inputs and no fault/acceptance outputs. It also
does not check dynamic old-loop0 exhaustion, timer arming/rearm/overflow,
WAIT D/L guards, pin policy, TX response availability, RX/serial lifetime or
count/extent invariants. Consumers must compose those guards and review when
to use the static flags. No integration is claimed.

## Executed native evidence

All compiles consumed a newly frozen SV/TB/README and `scripts/run-tool.sh`;
`source-identity-before-compile.json` and exact command JSON existed first. A
frozen `.venv` symlink points to the project's environment. Tool-version commands,
compile/simulation outputs, exits, durations, full native VCD and file identities
are retained per attempt. All compiler/runtime version and compile commands
exited0; compile logs were empty (no Icarus warnings). **No failed compile or
simulation occurred; no failed evidence was removed or relabeled.** Earlier
successful test revisions remain separately retained.

|Evidence directory|Stimulus vectors|Observed-output assertion checkpoints|Compile / simulation|
|--|--:|--:|--|
|`ac-scalar-decode-20261104T024850018251Z`|483,797|2,619,568|0 / 0|
|`ac-scalar-decode-20261104T025010326075Z`|885,849|4,227,792|0 / 0|
|`ac-scalar-decode-20261104T025151325771Z`|915,289|4,368,080|0 / 0|

The SV decoder is identical across all three attempts. Test-only refinements
extended all old computed conditions across CMP, BRANCH and WAIT individually,
then made loop/TX/RX inputs asymmetric to catch swapped source connections and
covered both SHIFT direction bits. Counts are not added across attempts; final
coverage is **915,289 vectors / 4,368,080 assertions across four elaborations**.

Final assertion breakdown:

|Family|Checks|
|--|--:|
|0 — OP/STAMP/reserved ARG bit flips|3,040|
|1 — immediate ranges and full CMASK encoding pairs|264,776|
|2 — all OP × NEXT × ALT at both 128/256-byte extents|786,432|
|3 — every nine-bit length × targets, including untaken A targets|409,600|
|4 — direct old conditions/sources, inversions, reserved selectors|361,112|
|5 — loop/count/mask/complete conditions and irrelevant booleans|2,508,160|
|6 — old condition/loop successor wires and ALT separation|34,896|
|7 — native X/Z diagnostics only|32|
|8 — independent legality/bounds flags|32|

Coverage includes all32 OPs and both STAMP values; each forbidden ARG bit flip;
all64 ROUTE/LSET encodings; all256 END/FAULT reason bytes; all65,536 CMASK mask/value
pairs; OP × all64 raw NEXT × all16 ALT at128/256 lengths; all512 raw nine-bit
lengths × all NEXT and ALT fields; both A target formats across all rows/lengths,
including untaken branches/LOOP-one; every observed byte/flag/direct condition
and shift source (both SHIFT directions); every reserved condition/source; all
32×32 old loop pairs; all32×32 TX/RX comparison operands in opposite orientations;
all nbit/collect cases; and all observed/mask bytes with equal and mismatching
values. Source0/1 and condition0/1 remain independent of irrelevant booleans.
Successor checks vary old condition/invert, all loop counts/which bits and targets.

The eight four-variant X/Z observations (32 assertions) are **diagnostics, not a
four-state proof**. Binary-domain final assertions excluding them are4,368,048.
No formal proof, mutation/sensitivity run, synthesis, gate-count/area/path timing,
physical/reset implementation, ChipSim capture or protocol loaded-image test was
performed. A native waveform is not a physical capability or whole-candidate pass.

Final VCD: `ac-scalar-decode-20261104T025151325771Z/scalar-decode.vcd`
(218,987,804bytes). All attempts have individual
`evidence-file-identities.json` binding VCD, executable and logs.

Tools: Icarus Verilog12.0 stable; vvp12.0 stable. PATH stock wrappers resolve to
`/home/dev/.local/share/chipsim-hdl-tools/usr/bin/{iverilog,vvp}`; project wrapper
activates `/home/dev/protocol-emulator-asic/.venv`. No dependencies were installed.
Tool identity commands ran through that environment; actual binary identities
and observed wrapper bytes are retained in the final directory. Resolved binary
hashes were observed after execution, not misrepresented as precompile provenance.

## Final hashes and preservation

|Final source|SHA-256|
|--|--|
|`README.md`|`bd99ca9c13175202223a45c593c0877dd6e1442cedf67fc179a96e0dfd05d4ec`|
|`g2_ac_scalar_decode.sv`|`a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4`|
|`tb_ac_scalar_decode.sv`|`49b3ecda1bda6ba2f84d861655c98505cfd14f548831918dde801984505af392`|

Final source hashes match the final frozen compiled copies. Wrapper SHA-256:
`ead345e548090d0d6df3460aabc2cc199b70cbbd6923fdcb941e112b1848c6db`. Exact format SHA-256:
`016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`. Final precompile manifest SHA-256:
`eb2d75a4cb148fcdd6168e035242a4606d2bc2cf289b2b2a7120a39259ca5387`.

`ac-scalar-decode-protection-after.json`: all13 supplied protected-file hashes
still match. Scoped `git diff --check -- examples/g2-connected-model/ac-scalar-decode`
exited0. Existing source/assembler/controller/data/pin/B files, active ASIC/config,
Notion, archive, G0/G1/protected evidence were not edited by this worker. Parallel
owners' unrelated work is not attributed here. Only this owned new subtree and
private evidence/report were written.

**Assumptions/constants:** exact experimental A/C v0 is the model input, not owner-
adopted final hardware. Prescribed finite STORE_BYTES128/256 and C_SCALAR0/1 are
the tested elaborations; no approved numerical constant, width, port count,
latency, timing rule, resource budget or requirement was changed. Combinational
logic cost is unmeasured; missing controller/support/physical costs remain unknown,
not zero. AI-authored tests and review do not provide independent human certification.
