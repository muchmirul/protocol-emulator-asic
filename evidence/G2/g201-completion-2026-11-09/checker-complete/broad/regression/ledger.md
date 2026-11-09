# Independent ROOT defect-regression ledger — authoring only

Read entire root-material-defect-disposition.md and current HOLD. No DUT compile,
native simulation, project import, production assembler, expanded outcome, or
worker expected result is used. These are fresh source-derived expectations, not
claims predating any worker diagnostic runs. Root exact GO is still required.

## Finite family (both A32 and C128)
- FAULT00, FAULT01, FAULT18 plus reserved ARG bit8=1: one row, NEXT=ALT=0,
  legal producer source FAULT18 with a fixed public image-byte patch. All must
  reject static encoding reason13 at g (A7/C19). Illegal reason never arbitrates.
- RUN rx_re on legal GPIO at g: reject13, no GPIO effect, actual pins released.
- RUN rx_re on TX_REQ response edge g+1: reject13; pending/response canceled,
  consumedTX remains0. Public TX preload=[0xA5].
- Two-byte scalar graph: LIT0collect,LSET8,(SHIFTsrc1,LOOP2)x8,RX_PUSH,
  LIT0collect,LSET8,(SHIFTsrc1,LOOP7)x8,RX_PUSH,END. First snapshot19g,
  first commit19g+1; second snapshot38g; RUN rx_re at38g+1 rejects13,
  vetoes pending commit, retains only first prefixFF (A267/C723).
- Same second-commit image, STOP+RUNrx_re at38g+1: physical HOST_STOP03 wins NEW13,
  retains first prefixFF; fault pending effects canceled.

Public events after_run_tick=p assert at tick p+1 only; all other controls off
except ordered public preload, fixed RUN window, 4 tail clocks, 16 drain reads.
All cases run_edges=expected terminal tick. first rising edge25000ps, settled25001ps.
Pull-up resolved actual wires, old registered observations, four-state strings,
actual byte PC, full held row, immutable words, metadata and raw patch joins,
and trace/VCD/pincallback completeness remain required. No private writes.

All scalar words are manually packed from published fields. A words use
OP<<27 | NEXT<<21 | ARG. C words use NEXT<<120 | ALT<<116 | OP<<111 | ARG<<90.
C LOOP target remains zero in ARG; ALT is loop destination. Program source
contains only legal fields, raw mutation is a frozen producer patch manifest.
Minimum cases:7 per branch, no operand Cartesian sweep. No new architecture,
G1 constant, reset, physical qualification or broad acceptance claim.

STOP reason correction: initial task said STOP10 in error. Authoritative
docs/reset-recovery.md reason table gives 0x03 HOST_STOP; 0x10 is RUN_TIMEOUT.
No DUT outcome supplied this correction. Both STOP cases use done=0/fault=0/reason03.
Authority SHA256: c7787d4eefb8b62fc6786a72f6babcd9143ccf8d18dd7c2d9f4ab41380f571ad.

Assumptions: nominal20MHz/50ns, ideal conditioned registered resolved input,
physical/asynchronous/full host lifecycle unknown. Constants changed=[].
