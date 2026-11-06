# Corrected A/C supervisor source review

2026-11-04. **The exact four changed lines match the root disposition and correct SR-1/SR-2 at source level. No additional material issue was found in this limited diff/composition review.** This is not a compiled, simulated or checker-verified result and does not authorize native execution.

## Authority and scope

Read the complete `root-material-defect-disposition.md`, SHA-256 `2c3ab048d11d63395475ac685d08114a4884a2b25b218648df72e846e2c6799c`. Compared the original six reviewed SV texts with all six current files, checked the implementers' before/after snapshots and repair JSON, and traced the corrected predicates through existing rejection, cancellation and automatic-stage paths. Only the A/C supervisors differ, with exactly two same-line edits each. Producer assembler hashes remain unchanged against the original frozen manifests. No shared decoder, payload, pins or fetch change occurred.

The old final report remains immutable: `runtime-source-review.md` SHA-256 `7036ed92b0352d1ce922823fb843e39909bfd01616613082f09b0543d2fb3d35`; `source-readback.json` SHA-256 `e15cc932259c506bfc26860b63d82575622e2cf1b8332abc9d42ea4ed8b7c52d`. Both were reread and match those hashes. This new report supplements rather than replaces their old-source conclusions.

## Exact identity joins

Paths below are relative to `/home/dev/protocol-emulator-asic`. All six files still matched these corrected hashes at final recheck. Original A/C text equals each implementer's `*.before.sv`, and current A/C text equals each `*.after.sv`; all corresponding repair-report source and root-disposition hashes agree. The four common files are identical to their original frozen smoke copies and old reviewed texts.

| Source | Original reviewed SHA-256 | Corrected reviewed SHA-256 | Difference |
|---|---|---|---|
| `examples/g2-connected-model/candidate-a/runtime/g2_a32.sv` | `8cd22775c4406ce6b0bdfc98bb29b2e38d0b5c92a94a5fd637311adeaf5a64d7` | `0e5a654427dc82fc7390c7a04f6fcd5dcf4f6cdc52e99a3184eff9fc870dea35` | two authorized expression edits |
| `examples/g2-connected-model/candidate-c/runtime/g2_c128.sv` | `a7ddf3e33c13b424a6343851bb2b9e07d1ff0c9cac1d8af24f2b20297cc9c688` | `1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253` | two authorized expression edits |
| `examples/g2-connected-model/ac-scalar-decode/g2_ac_scalar_decode.sv` | `a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4` | `a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4` | byte-identical |
| `examples/g2-connected-model/ac-shared/g2_ac_serial_payload.sv` | `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84` | `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84` | byte-identical |
| `examples/g2-connected-model/ac-pins/g2_ac_pins.sv` | `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4` | `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4` | byte-identical |
| `examples/g2-connected-model/g2_record_fetch.sv` | `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150` | `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150` | byte-identical |

The complete diffs are included in the JSON readback. Applying only the two authorized literal substitutions to each old supervisor reproduces its entire corrected file exactly. Line counts, declarations, ports, constants and every sequential block are unchanged.

## Source findings on the repair

### SR-2: RUN read now enters existing global veto

- A67 and C85 append `||(running&&rx_re)` to `host_illegal`.
- Old RUN plus `rx_re` now supplies reason13 independently of ordinary eligibility or pending automatic stages. Existing minimum-reason arbitration still allows an earlier independent reason to win; STOP retains its unchanged priority.
- A94–99/106/146 and C95–103/172–173/352 carry the reason through `reject_now`, ordinary `fire`, fetch cancellation and shared payload/pin global veto. Payload83–86 consequently suppresses both TX response and RX commit on that edge; cancellation invalidates pending control rather than publishing it. No new action-to-raw-guard dependency was added.
- OffRUN the added term is false. Neither command count changed; no read+mutator offRUN conflict rule was introduced. The same payload87 complete-prefix read predicate remains in place. Prefix count/data retention follows the unchanged cancel branch, not the destructive accepted-begin clear path. Terminal physical pin release remains supplied by unchanged pin cancellation/output gating.

**Source disposition:** the omitted RUN-host fault path is corrected, including eligibility-independent ordinary/automatic veto. Native edge timing, externally resolved pins and retained-prefix observations are still unproven for this revision.

### SR-1: encoding-invalid FAULT no longer contributes operand reason

- A116 adds `&&!static_illegal` to the existing `eligible&&is_programmed_fault` qualification.
- C355 adds the same qualification to the unchanged `running&&held_valid&&kind==0&&eligible&&is_fault` guard.
- The shared decoder still classifies reasons00/01/reserved reasons and unused operand bits as illegal. C's existing `static_illegal` additionally includes SCALAR padding. Those encoding-invalid rows therefore retain the independent13 contribution; their raw low operand byte can no longer erase it or replace it with01/11/12. In particular, C00 can no longer turn static13 into zero.
- This does **not** add `!static_bounds` or conflate the flags. Bounds14 derivation and valid programmed-FAULT minimum-priority arbitration are textually unchanged. A legal FAULT encoding with an independent bounds condition retains its previous arbitration behavior, as required by disposition.
- Old-held/eligible qualification, timer behavior, fault order, STOP/newfault handling, terminal status and fetch consumption logic are otherwise unchanged. PHASE/BYTE action logic is byte-identical.

**Source disposition:** encoding-invalid programmed reasons are now excluded as required. The repair does not expand legal reason encodings or change the ISA/assembler.

## Declared state unchanged

No declaration, array, sequential block or stored-field assignment changed. Current cost ledgers' per-field maps match the maps read for the old review; both repair reports agree. New Q bits: **0**.

| Candidate | Controller | Fetch nonarray | Payload nonarray | Pins | Nonarray total | Arrays at128/256B | Stored total at128/256B |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 173 | 85 | 62 | 38 | 358 | 1280 / 2304 | 1638 / 2662 |
| C | 226 | 189 | 62 | 38 | 515 | 1280 / 2304 | 1795 / 2819 |

These are actual declared stored bits, including diagnostics and duplicated arm/payload RXcapacity, not mapped/synthesized area. Category subtotals remain differently grouped between A/C and are not normalized comparison claims. Full host, conditioning/CDC/filter/pads, async safety/reset/selection and physical clock/area/timing/power remain unknown/unqualified. The two expression edits add combinational logic only; its mapped cost or timing has not been measured.

## Residual regression and qualification limits

The old A93/C237 initial smoke passes apply only to their exact **old** frozen hardware; no pass is transferred to these corrected hashes. This review did not run DUT, compile, simulation, checker or project imports, and did not independently certify any new expected vectors or readiness. Root GO remains required after independent pre-native freeze bound to exact corrected sources and unchanged/shared producer identities.

Required narrow regression classes remain those in the root disposition, not new native results:

1. Corrected-image initial scalar rerun with unchanged independent six-row expectations.
2. Publicly loaded raw FAULT00, FAULT01 and unused-bit-illegal FAULT with otherwise allowed low reason; retain exact raw bits/producer-patch identity.
3. RUN `rx_re` at a legal ordinary action and separately q+1 pending TX-response/RX-commit edges; check same-edge global veto, cancellation, terminal status and elapsed count.
4. Public retained-prefix reads, actual resolved pin release and STOP/newfault priority through the terminal tail. OffRUN behavior must remain unchanged.

Schedules must remain fixed/public, with no private DUT writes or PC-triggered stimuli. No broad Cartesian coverage, PHASE/BYTE execution proof, owner-semantic change, G1/G2 acceptance, constraint waiver or human certification follows from this review.

Method: Python text/JSON reads, literal diff reconstruction and SHA-256 only; no shell/native/project/checker commands or imports. Reviewer edited no existing file. New files are only `corrected-source-review.md` and `.json` in this source-review directory. Assumptions unchanged: nominal20MHz/50ns, ideal registered resolved observation, initialized-binary logic rather than four-state/CDC proof. Constants changed: **[]**.
