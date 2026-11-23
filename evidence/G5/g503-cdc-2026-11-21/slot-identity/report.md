# Which layout would an installed B17 slot have to contain?

**Use `tt_um_g3_c128_256`, not the repository-root counter, to identify B17.** The archived B17 user-macro GDS is 40,693,254 bytes, SHA-256 `0ae2b9a36a37703cad5d42b5e0e457aafd63333cde540fd6b5fd68a05d3f25bb`. A public shuttle slot matching this layout or its source revision was not found. REQ-019 remains open: the known macro behavior and the unknown installed pad behavior are different findings.

| Evidence | What it identifies |
|---|---|
| Root of `baseline-hw-v0.1` (`57c21a7cb1eef068f5973191520fc33b270c0293`) | `info.yaml` selects `tt_um_muchmirul_js_challenge`, `src/project.v` only. Its counter drives dedicated outputs and ties **all eight** `uio_oe` bits to zero. The root test makefile selects `project.v` too. This is the retained smoke fixture, not the emulator. The correct `8x4` allocation and CMOS5L workflow do not establish what was integrated. |
| Frozen G4.06 `phys-01` | The run configuration names `tt_um_g3_c128_256`. All seven input RTL hashes match the freeze manifest. The final GDS, LEF, DEF and mapped netlist each match their state-selected source byte for byte by SHA-256. The GDS contains **46 structure definitions**, one unreferenced top (`tt_um_g3_c128_256`) and no undefined structure references. The LEF exposes eight separate `uio_oe` terminals. These are macro ports, not package pad enables. |
| Public TTIHP27a records | The [dated public-source check](public-records.md) found no entry for this shuttle in the pinned project index. The public shuttle API returned 404, and staging had no branches or commits. A future-shuttle listing or an index revision is not a slot assignment. These results do not exclude a private or future allocation. |

**Why identity matters.** A root-counter run in which no protocol pin ever drives cannot test release *from active drive*. Likewise, a final user-macro layout does not show a top-level mux, power-off clamp or package pin. Neither is a substitute for the [mapped B17 reset finding](../mapped-reset/report.md). No build, upload or hardware operation was performed.

### Request to the integrator

1. Supply the shuttle/build revision, project manifest or placement row, selector address and macro instance. Match source hashes or the layout digest above; if the layout was renamed, merged or regenerated, provide the build provenance or equivalence record rather than requiring a byte-identical whole-chip GDS.
2. From that same build, show the path from each of the eight macro OE ports through selection/isolation to its pad's drive enable, including polarity, clamp control and pad-to-package map. Identify the source and availability of any clock required for isolation.
3. Supply the platform/board revision and sequence for **selected reset with a stopped clock** separately from **deselect → power-down → power-up/reselect**. State when isolation asserts and releases relative to selection, rails, reset and clock edges, and what prevents stale drive before fresh reset and reload. A steady-state statement about power loss does not answer either transition question.

If these records do not exist yet, record “not assigned” or “unavailable”; do not infer a pin state, reinterpret a counter precheck as B17 evidence, or advance G5.03. No change to the frozen tag, root project, requirements, constants or owner decisions.

### Reproduce the local identity check

From the repo root, use a fresh scratch directory with the archived `phys-01` files accessible:

```sh
scratch=$(mktemp -d)
git archive -o "$scratch/b17.tar" 57c21a7cb1eef068f5973191520fc33b270c0293 -- info.yaml src/project.v .github/workflows/gds.yaml test/Makefile test/tb.v evidence/G4/g407-freeze-20261118/freeze-manifest.json
python3 -B evidence/G5/g503-cdc-2026-11-21/slot-identity/identify.py "$scratch/b17.tar" > "$scratch/identity.json"
cmp "$scratch/identity.json" evidence/G5/g503-cdc-2026-11-21/slot-identity/identity.json
```

The [identity record](identity.json) includes the selected paths, byte counts and full hashes. The parser reads the Git archive's commit ID and GDS structure names and references; it does not run extraction, routing, precheck or fabrication checks.
