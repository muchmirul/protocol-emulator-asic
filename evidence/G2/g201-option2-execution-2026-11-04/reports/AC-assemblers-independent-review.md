# Independent A32/C128 offline assembler review

Date: 2026-11-04. **Accepted for the reviewed offline encoding scope; no blocking field-layout/static-legality defect found.** This is independent AI-assisted review, not human certification, runtime execution evidence or G2.01 acceptance. No assembler/repo file was edited by this reviewer.

## Authority and bounded answer

Compared both `candidate-{a,c}/assemble.py`, tests and `ASSEMBLER.md` against the exact A/C format (`candidate-ac-control-formats.md` §§1–3; SHA-256 `016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`), bounded definitions and common assumptions/trace/cost boundaries. Read the A/C worker result reports, including the retained C initial expected-literal test failure and its later passing revision. Current option2 authority still requires all three executable SV candidates and tests before G2.01 closes; these Python encoders do not meet that requirement alone.

Both tools faithfully encode the existing **experimental** member, not an approved final ISA/architecture. Their documented source API differences are harmless: A STAMP is optional boolean/default false; C STAMP is required integer0/1. They are not normalized or made runtime-semantic defaults by this review.

## Exact encoding findings

### A32

- All24 legal OPs00..17 match AC §2; OP `[31:27]`, NEXT `[26:21]`, STAMP `[20]`, ARG20. Every named field's low bit/range matches the table; unused ARG bits are structural zero, not raw overrides.
- GPIO/ROUTE, serial, CMP/CMASK, loop/branch, time/WAIT, END/FAULT and WCFG constraints agree. ROUTE mode3/active mode0 reject; sources11..15 and conditions19..31 reject; CMASK outside-mask value rejects; LSET1..16; nonempty TCLEAR; exact END/FAULT reason sets; timer/WCFG STAMP rejects.
- All NEXT and LOOP/BRANCH operands resolve and range-check against actual committed row count, including terminal NEXT and untaken branch/loop targets. Zero is legal; no fallthrough/wrap, instruction insertion or label-generated row.
- Finite128/256 variants allow1..32/64 rows; image is exactly4bytes per row, little-endian, no filler. Boolean/float/null/numeric-string operands reject; string targets are exact labels, including numeric-looking labels.

### C128

- Header KIND `[127:124]`, NEXT `[123:120]`, ALT `[119:116]` agrees. Only SCALAR0/PHASE1/BYTE2; both targets always checked, including unused/terminal successors.
- SCALAR OP `[115:111]`, STAMP110, ARG `[109:90]`, low90bits zero agree. Scalar constraints match A with embedded LOOP target[6:1]/BRANCH target[11:6] structurally zero and ALT as taken target. No redundant raw target field can override them.
- PHASE header repeat/direction/input/tail/exit fields match `[115:96]`. Phase0 is `[95:48]`, phase1 `[47:0]`. All duration/event/pin/gate/origin/sample/stamp/route fields match their local48bit positions; local[1:0] remain zero.
- Duration1..65535; enabled offsets0..254 must be `<duration`; **255 disables rather than being compared as an enabled deadline**. A disabled sample requires mode0. Gate0 requires origin0; gates5..7/route3/reserved source/condition values reject even when events are disabled. Max enabled254 at duration255 and disabled255 at duration1 are handled correctly.
- BYTE push/load/collect/drive/direction/literal fields match `[115:102]`, low102bits zero. ALT=NEXT after label resolution; load3 rejects; push0/load0 rejects; nonliteral load requires literal0; no load requires collect0/drive0; no drive requires dir0. No hidden action or field default is inserted.
- Finite128/256 variants allow1..8/16 descriptors, exactly16bytes each, little-endian and no filler. Labels/target/type/schema restrictions are consistent with the documented API.

## CLI, preservation and identities

Both emit exact little-endian `.bin`, byte-addressed `.hex`, review-only numeric `.rows.hex`, listing and metadata. Image hashes bind actual encoded bytes. A CLI binds exact source bytes/hash/size; its in-memory API does not invent a raw-source hash. C explicitly distinguishes canonical API source hash from exact CLI raw source hash. This difference is documented and acceptable; no cross-tool metadata uniformity is required.

All output destinations are preflighted, including symlinks/dangling symlinks, and then opened exclusively. An existing destination refuses before creating earlier outputs, while a later I/O failure may leave partial **new** files as documented. This is not an atomic multi-file transaction; no deletion/overwrite fallback exists. CLI duplicate JSON fields reject. A expected invalid invocation exits2, C exits1; that documented CLI difference is not an encoding defect.

Source files and format/test/docs were copied and hashed before launching commands. Runs use the repository `.venv/bin/python -B`, with frozen source snapshots, not kernel imports. Full commands, outputs, exit codes and manifests are retained under:

`ac-assemblers-independent-20261104/` beside this report.

| Fresh reviewer execution | Result | Scope |
|---|---|---|
| Frozen supplied A suite (`a-supplied-suite/`) | exit0;16methods pass | Offline encoder/CLI checks only |
| Frozen supplied C suite (`c-supplied-suite/`) | exit0;9methods pass | Offline encoder/CLI checks only |
| Reviewer-owned `independent_encoding_checks.py` | exit0;9methods pass | Independent packing/static constraints;233 accepted cases and7,690 expected rejections |

Independent checks use a separately transcribed24-op field table rather than production tables; compare complete A/C scalar words; check C structural zeros, max/disabled offsets across both phases, all reserved selector ranges even with disabled events, and all128 finite BYTE field combinations for push/load/collect/drive/direction/two literal endpoints. They also test bool/float/null/string/container rejection for every scalar operand and representative complete kind fields; numeric-looking labels, highest targets/both capacities, unused target checking, BYTE target equality, canonical source identity/no input mutation, and live/dangling symlink refusal for all five outputs. These are encoding examples/negatives, not hardware runs or a separate Python behavior model.

Fresh independent supplemental checks close the prior C review's stated canonical-hash and symlink-regression gaps **within these tested inputs only**. The C worker's earlier wrong17byte expected BRANCH literal remains a retained failed attempt; this review does not erase/relabel it. No unexpected failure occurred in these reviewer runs. Expected rejection cases are retained by the frozen independent script and its counts/log, not reported as passing DUT simulations.

`inputs-before.json` binds all source/test/doc/contract/result snapshots. `independent-manifest-before.json` also binds the reviewer script before its command. `preservation-after.json` confirms all six repository assembler files match their reviewed snapshots, all frozen inputs remain unchanged, and all13 parent-protected hashes still match. No DUT/runtime/G1/reset source, B64 source or historical evidence was edited.

## Acceptance limits and nonblocking observations

- These are generic syntactic encoders, **not whole-program static schedule verifiers**. Zero timer values are representable, though runtime arming may reject them; this is documented, not target shifting. No Now/E, D/WCFG bypass, early-fault timing, C ORIGIN0 missed-event, WAIT residency, RX/TX validity or source-lifetime decision is made by assembling bytes.
- An enabled PHASE attach plus pin command can depend on saved RoutePin, profile/policy and selected runtime state. Not guessing a route conflict statically is correct; the SV pre-edge guards must reject actual illegal combinations. No static pass proves pin safety or G1 protocol timing.
- Combined I2C payload sum≤16 is an independent workload/program-profile constraint. These generic LSET fields may count data bits/other phases; neither tool may infer protocol intent or add a hidden protocol metadata field. No automatic combined-length claim is made.
- Current suites plus review do not establish every arbitrary malformed Python object behavior or every filesystem race/failure. Inputs are the documented JSON/plain-object schema, not arbitrary user-defined Python objects. Exclusive file creation prevents overwrite but not partial-new-output publication after I/O errors; that limitation is explicit.
- Runtime/SystemVerilog correspondence, executable candidate models, independently checked pin events/stalls/handoffs/old-state/faults, full baseline images/capacity/timing, host CRC/COMMIT, reset/conditioning/physical costs and qualification remain separate obligations. Known A SPI and C Fast-I2C conflicts are retained; no G1 constant or unsupported delay/port is changed to obtain an encoding pass.

**Disposition:** use these reviewed offline assemblers as assembly support for the experimental A32/C128 branches, binding each future run to the exact encoder/image/SV/fixture/checker identities. Do not call this architecture approval or G2.01 closure. No owner question is introduced by these assembler layouts/API differences.

## Exact reviewed source identities

- `examples/g2-connected-model/candidate-a/assemble.py` — `8eda83f2fa538a10907c2c7dbd8a76ab84eb5fce9e6d9d8c5a0172be8732a56e`
- `examples/g2-connected-model/candidate-a/test_assemble.py` — `a6ad43efa18e7d2dbc978fe726e2bc122f5c70947e09db194107e3fe87a19c3a`
- `examples/g2-connected-model/candidate-a/ASSEMBLER.md` — `83c67ac07e2a19644b3dedd1bbca6910c3c33673bf972c5a17bdf6f5e5b69df0`
- `examples/g2-connected-model/candidate-c/assemble.py` — `2a4aa29d7991dff221676094aa6576c0438672f1b42213aa481fa21d7ff41c4e`
- `examples/g2-connected-model/candidate-c/test_assemble.py` — `bfefc3dd381ef55822fc545a950c784a810363c20d953d6513f12b9ab1cd3fa2`
- `examples/g2-connected-model/candidate-c/ASSEMBLER.md` — `e5caf894596d4a94ad001ec548869882d4bb27fc1b28a5b9dc2ecb00cca904f7`

No constants changed. No project code was imported in the orchestration kernel. Fresh commands were offline assembler tests only; no DUT compile/simulation, ChipSim, physical/Evolve, reset implementation, archive reuse or Notion action occurred. Only private review evidence/report files were written by this reviewer.
