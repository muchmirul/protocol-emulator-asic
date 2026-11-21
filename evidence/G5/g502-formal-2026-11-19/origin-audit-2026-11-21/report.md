# G5.02 — Anonymous input provenance and RX property epoch

**G502-20261121-input-origin · 2026-11-21T04:30:50Z · OPEN.** Read-only frozen inputs and separately generated evidence. No new solver verdict, equivalence result, requirement waiver, or gate decision.

## Which hardware was modeled

The archived `properties_fml.sv:46` instantiates `g2_c128` with **no parameter override**; `dut_fml/g2_c128.sv` defaults to **128 bytes**. Frozen integrated `tt_um_g3_c128_256.v` sets `IMAGE_BYTES=256` in the host, which propagates it to the core. Identical source hashes do not establish parameter-equivalent implementation. The historical model concerns the 128-byte core configuration, not the 256-byte B17 integration. That limitation applies to the original, revised-STOP and cover wrappers, not merely to model frames missed by a short bound.

## What the anonymous inputs are

Using Yosys 0.33 (`2584903a060`), regenerate the original model with identical **22,887** numbered records after stripping comments (source locations in comments differ). Then tag the scratch netlist with `setundef -anyseq` **without** `-undriven`. Match each *numbered* original anonymous input to a tagged no-init/no-next state by comparing the complete export after normalizing only those 266 state declarations back to input declarations. The canonical records are again identical. This is a structural identity check for an audit, not permission to pass the tagged model to the current engine: its initialization policy would add a zero constraint on uninitialized state entries.

[Origin map](origin-map.json): 23 named inputs and 266 anonymous entries. All 266 entries bind to X bits in lowered RTLIL. Of them, 192 are in core mux operands, 43 in serial/payload muxes, 19 in fetch muxes, five in pin muxes, and seven have only net aliases with no cell/port user. The 259 mux entries are exactly the earlier bad/output structural cone set. The same X cell/port/bit positions appear immediately before and after `clk2fflogic`; `check -assert` detects no obvious undriven-net/driver problem in this export. This resolves origin, not reachable influence or legal masking. Uninitialized storage and sampled clock history are a separate question; do not replace X with zero or infer power-up state from the map.

[Independent source review](independent-review.md) traces three examples: input 1977 affects RX payload when `rx_read_valid=0`; input 16610 is in a TX memory data branch whose corresponding example write enable is suppressed on clear; the examined route from input 438 to `ao1` is blocked by a conflicting `running && held_valid` guard. These exact examples do not establish a masking proof for all sites, properties, or reject paths.

## RX assertion replay

The wrapper's `ab2` compares the committed **last-run** `rx_count` with the **next ARM** capacity. An untouched frozen core instantiated with the same 128-byte parameter as the formal wrapper executes a 96-byte test program and commits one RX byte (`ff`). A legal re-ARM sets the next capacity to 0 without a new START; the last-run capacity stays 1 and the last byte remains valid. The original assertion evaluates false. This is a directed RTL counterexample to the **property as written at the core interface**, not an observed B17 host failure, overflow, or BTOR trace replay.

A replacement obligation needs three separate checks: count vs latched run capacity, pending write provenance and commit slot, and read validity/data within the committed prefix. Treat accepted shift and pending push separately from the later commit. Do not replace `ab2` with a single comparison and claim buffer safety.

## Reproduction and remaining work

- From the repo root, `python3 -B evidence/G5/g502-formal-2026-11-19/origin-audit-2026-11-21/audit_origin.py /tmp/<new-empty-directory>` produces the JSON table. The capped version took 4.23 s and 122,516 KiB peak RSS. The initial `-v -x -i -ywmap` combination stopped at a backend assertion; the corrected run uses `write_btor -v` only for the tagged export. The first JSON comparison incorrectly assumed integer sigbit IDs were stable across exports; a one-to-one renumbering audit fixed that without loosening the canonical BTOR check. [Export log](export-attempts.log), [first audit failure](first-audit-failure.log).
- [Projection replay](rx-epoch.log): pinned assembler, 128-byte capacity, a six-row program derived from the previous C128 RX-prefix case, and all five frozen source hashes. The bench drives inputs away from the edge and does not force storage. Exact command and output are in the log; [source receipt](source-receipt.json) binds inputs.
- For any renewed formal attempt, explicitly instantiate 256 bytes, define driven reset and clock correspondence, qualify X behavior and reachable covers, and revise/check bounds, STOP and RX properties against their actual epochs. Compare only defined post-reset outputs. Current BMC/induction and covers remain **diagnostic/inconclusive for B17**; no heavy work resumed. The proposed simulation/inspection fallback remains an owner decision, with Must obligations unchanged.
