# C128 PHASE/BYTE finite expected-case ledger

**AUTHORING ONLY — no DUT/native execution, outcome reads or coverage claim.**

Files: `c128-manual-programs.json` is the exact hand-packed seven-image catalog; `c128-phase-byte-cases.json` gives nine public scenarios and required landmarks. The first-ready derivation remains preserved, not overwritten. Fixed-map views were added at the checker author's request. No worker-owned runtime/harness/checker file was edited.

## Packing and timing

Each SCALAR is `(NEXT<<120)|(ALT<<116)|(OP<<111)|(ARG<<90)`; STAMP and low90 are zero here. PHASE uses the documented header/upper fields, followed by `(phase0<<48)|phase1`; each phase is `duration<<32 | drive_at<<24 | sample_at<<16 | pin<<13 | cmd<<11 | gate<<8 | origin<<7 | sample_mode<<5 | stamp_gate<<4 | route_cmd<<2`. BYTE is `2<<124 | NEXT<<120 | NEXT<<116 | PUSH<<115 | LOAD_KIND<<113 | COLLECT<<112 | DRIVE_AFTER<<111 | DIR<<110 | LITERAL<<102`. Every byte is written little-endian. No production assembler/project import was used. Per-record fields and raw hex words are both supplied for review.

START establishes tick0; request1 reads2..17, assembles3..18, held-valid after18, first consuming edge19. Retire at p implies request p+1 and next action p+19. Autonomous phases retain the current record; repeat has no fetch bubble. All programs fit a128-byte store using32..80 committed bytes. Unwritten trailing bytes are not part of committed length.

## Finite cases

|Case|Derivation / terminal|
|---|---|
|Old A6, repeat2, old F tail|LOAD19, ROUTE38, phase0 B57: Drive1 and Shift4D from old A6; phase1 entry60/Fcapture61; phase0 repeats64 with Drive0/Shift9B; phase1 entry67/Fcapture68. At71 old F=1 but current P1=0; exit P0high/detach and select ALT4. END90 reason02.|
|ORIGIN0 offset0, false gate|LOAD19/WCFG38/B57. Entry P0high commits57; gated sample0 cannot execute at entry. Missed57 faults58 reason13 even while gatefalse.|
|Earlier miss overrides later equality|Same image; P1 becomes oldhigh58, equal DRIVE_AT1 deadline58. The earlier sample0 deadline57 is already missed; global fault58 vetoes drive/capture/transition.|
|ORIGIN0 event equality succeeds|B57, gatefalse58, G59 exactly equals B+DRIVE_AT2 and SAMPLE_AT2. No earlier enabled event; Drive1 and Fcapture P2=1 occur59. O stays57; transition61 even with gatefalse61; retire63, END82.|
|ORIGIN0 end equality succeeds|WCFG19/B38, both data events disabled. Gate firsttrue41=B+duration3; transition41 permitted. Retire43, END62.|
|ORIGIN0 end false|Same image, no peer event; end deadline41 does not transition while false. Fault42, not41 and not deferred to gateexpiry54.|
|ORIGIN1 gate and offset0 same G|LOAD19/WCFG38/B57. No timed effects58/59. G60 accepts one old-observed high pulse; O=E=60 and simultaneous Drive1/Shift4D occur60. Input false61 does not unlatch recognition. Phase1 entry64 drives P0low; tail false/retire66 -> END85.|
|BYTE TX-only|TX A6: request19,response20,load21(count1),drive22(Driven1),retire23,END42. Route stays detached; P0 remainslow until release.|
|BYTE PUSH+TX|First BYTE request19/response20/load21/drive22/retire23. PHASE samples P2 bits00111101 at42,44,46,48,50,52,54,56: shifts4C,98,31,63,C7,8F,1E,3D. Retire58. PUSH+TX S77 snapshots3D; commit78(count1/collect0); request79,response80,load81 Shift5A(count2),drive82(Driven0),retire83,END102. OffRUN RX read must return3D, not laterShift5A.|

## Public peer, wires and evidence window

P0 is output-only in the cases (`initial_oe=drive_allow=01`, ODmask00). Peer drives only P1/P2 (`peer_oe=06`) and starts stable for at least2 offRUN edges. Initial P1high is used only for the repeat/F-tail case; all other peer initialvalues arezero. A peer event is a whole OE/value assignment on the falling edge after RunNow=p. The ideal registered front-end first makes that change OLD to the consumer at p+2. No direct observed input injection, own-release bypass or unknown physical threshold timestamp is used.

The parent confirmed ideal pullups on all8 resolved lanes. Uncontested release is therefore1; opposing enabled values would be X, but these cases never overlap DUT/peer enables. Semantic input masks in landmarks identify only the used condition; they do not waive all8-lane resolved-wire/callback truth. Ideal pullups/registration do not qualify pads, CDC, filters, physical delays or electrical timing.

Require every rising-edge pre/post pair from START0 through terminal inclusive, immediate resolved four-state callbacks (including the initial unknown transition), VCD, and32 additional offRUN rising edges. Drain RX only offRUN: request valid committed indices starting at offRUN edge+2 and compare only with rx_read_valid. No reload/start occurs during drain. Terminal old-RUN edge commits run_ticks=decisionNow; later offRUN edges freeze it and first-terminal reason/status/counts/prefix, cancel pendingvalid and keep all outputs released. In fixed `tracks`, `first/last/changes.tick` use the physical observation-edge ordinal relative to START0; after terminal, ordinal advances but run_ticks does not. Other case event/assertion ticks are RUN decision ticks. `resident_intervals` intentionally begins at first consuming action, not at final fetch assembly or first held-valid; the separate fetch rule supplies that ownership boundary.

## Boundaries

Only small loaded control literals were chosen: durations1..4, repeat2/8, gatewait16. **No approved G1 constant changed.** No STOP/expiry/watchdog coincidence, static-invalid suite, every BYTE variant, full protocol mapping, physical timing, total-cost/area, reset/host or acceptance result is claimed. The separate independently owned BYTE-nine-path ledger/checker may extend future scope; this ledger does not inherit it. The owner decision supplies synchronous first-edge-after-miss faults, not an asynchronous reliability guarantee. Parent supplied current Notion snapshots; this author read them and G1/workflow, not live Notion. Parent owns live status updates.
