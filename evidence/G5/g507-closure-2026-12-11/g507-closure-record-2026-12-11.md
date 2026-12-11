# G5.07 closure record — G5 review record, verification baseline, list of qualified claims (2026-12-11)

**Authority:** owner decision D-20261211 (in-channel, 2026-12-11): G5.01 accepted under
option A; G5.07 closure authoring approved; G6 execution granted (new pi-durateam
job); DISCOVER re-emit granted (bounded one-shot); D07-v2 install folded into the
G6 grant; G7 remains held. Prior receipts: D-20261210 (G5.05 ratified, G5.06
accepted, `83c29e6` grant, item-6 clock correction, G6/G7 hold).

**Scope of this step:** records-only authoring of the G5.07 output. No HDL change,
no simulation, no execution, no installation, no upload, no release in this step.
This record certifies the G5 stage review for handoff; it does not itself pass G6
or G7, and a scoped pass or waiver is not release acceptance.

## Live G5.07 acceptance (verbatim)

> Required evidence reviewed; held-out result checked against freeze;
> unknown/conditional results disclosed; exact versions handed to physical closure.

Problem: "Physical release needs a reviewed logic baseline and explicit residual
assumptions." Output: "G5 review record, verification baseline and list of
qualified claims." — this document is that output.

## Clause-by-clause satisfaction

### 1. "Required evidence reviewed" — SATISFIED
- G5.06 requirement-to-evidence delta (26 Musts + REQ-022 + REQ-028, 28 rows)
  **accepted by the owner on 2026-12-10 (D-20261210)** as the requirement-to-evidence
  map for G5 closure. Delta: `evidence/G5/g506-closure-prep-2026-12-09/requirement-evidence-delta.md`
  (sha256 `f5bc3126a3404d0cb6eae6f5bc4e1690ce2b8bd2074efaf82def391fef54fbfd`),
  independently reviewed (functional `sub-147b4930`, assurance `sub-64df9fab`),
  62 hashes pinned, four Notion readbacks.
- The gap analysis that blocked clause 1 (G5.06 not accepted; non-passing Must
  rows) is superseded: acceptance is recorded, and the non-passing Must rows are
  carried as their accepted dispositions (scoped waivers 1/3, open deferrals 2/4/5,
  NOT ADJUDICATED rows) rather than as failures of this review. See the G5 review
  record below and the delta for row-level dispositions.

### 2. "Held-out result checked against freeze" — SATISFIED
- G5.05 held-out candidate: **PS/2**, corrected static rework completed
  (`evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/ps2-corrected-static-2026-12-09/`,
  report `report.md` + `review-ps2-corrected-static-2026-12-09.md`).
- Replay machine is the original B17 machine copied verbatim (sha-verified against
  the frozen baseline) with documented additions only; **21/21 assertions ALL
  PASS** (rc=0); source-conformant in both directions; PS/2 stop/ACK semantics
  verified against the protocol spec (device clocks 11 edges per host byte; host
  drives only the ACK pulse; stop = data-line release on a clocked edge).
- Independent static review: **ACCEPT-WITH-NOTES** (8 PASS / 0 FAIL / 4 NOTE;
  worker `sub-77484126`; committed `b12cee4`).
- **Owner ratified the PS/2 held-out selection (G4.07-D5) on 2026-12-10
  (D-20261210)**; Notion G5.05 page read back Status Done.
- Checked against the G4 freeze: `evidence/G4/g407-freeze-20261118/`
  (`freeze-decision-20261119.md`, `freeze-manifest.json`, `manifest.sha256`,
  `owner-decision-packet-20261119.md`, `review-record.md`); frozen B17
  `baseline-hw-v0.1` / `57c21a7cb1eef068f5973191520fc33b270c0293`.
- Qualifier: the held-out qualification is **static/model-level** (paper replay
  under the blanket G5.05 authorization). HDL/native execution of the corrected
  PS/2 images requires separate authorization and has not been performed; that
  execution scope belongs to G6.

### 3. "Unknown/conditional results disclosed" — SATISFIED
See the Disclosure Inventory below; it carries the gap analysis clause-3 inventory
forward with the 2026-12-10/11 state updates.

### 4. "Exact versions handed to physical closure" — SATISFIED
See the Verification Baseline below. D07-v2 remains **uninstalled** at the time of
this record, so the exact-version handoff is the frozen B17 baseline plus the
pinned candidate deltas (per the gap analysis clause-4 analysis); materialization
of the installed image is the G6 install step granted under D-20261211.

## G5 review record (per substage)

| Stage | Status at closure | Verdict / disposition | Key evidence |
|---|---|---|---|
| G5.01 adversarial seeded | **Accepted (option A, D-20261211)** | Seeded defects detected; first-run failure reproduced and caught; 14 first-run waveforms unrecovered — labeled unavailable under option A (limitation, not mismatch) | `evidence/G5/g501-adversarial-seeded-2026-11-19/g501-acceptance-evidence-package-2026-12-10.md` (sha256 `375e8fa7d714e6ee7748ef2071a698c53574f065bc5705948a80c59f1268b55b`) |
| G5.02 formal | Accepted within scope | Formal inconclusive; fallback accepted within scope (delta REQ-022 row); tracker label `Backlog` dated 2026-12-02 (drift recorded `915f13f`, not corrected) | delta REQ-022 row; `evidence/G5/g502-formal-2026-11-19/` |
| G5.03 CDC / boundary | Complete (stage evidence accepted via G5.06) | GA3 requalification bundle `b914ec8` (191,733/191,733 records, tick-aligned; r1 ACCEPT; r2 27/29 with candidate-as-control limitation); T5 **ESTABLISHED** `eaeec81` (pre-LEN host, pre-STOP only, 22,000 edges per wait); B17 replay 29/29; DISCOVER audit 11/12 §5 fields exact + isolated `nominal_clock_hz` defect (corrected, see qualified claims); `83c29e6` one-shot boundary attempt **PASS** (12/12 pins, 3 replies, supervisor PASS, independent VCD reconciliation PASS) | `runs/g503-lenfix-wire-boundary-2026-12-09/` (18-file manifest + receipts, committed); `evidence/G5/g503-cdc-2026-11-21/` |
| G5.04 sensitivity | Stage review closed; overall G5 open until this closure | Owner disposition `b2f15f0`; stage review closed `db29df6`; scoped waivers 1/3 (owner-confirmed stage-scoped); open deferrals 2/4/5 (carried as disclosures, not resolved) | `evidence/G5/g504-sensitivity-2026-11-21/` |
| G5.05 held-out | **Ratified (G4.07-D5, D-20261210)** | PS/2 statically qualified (21/21, both directions source-conformant); independent review ACCEPT-WITH-NOTES (`sub-77484126`, `b12cee4`) | `evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/ps2-corrected-static-2026-12-09/` |
| G5.06 closure prep | **Accepted (D-20261210)** | 28-row requirement-to-evidence delta accepted as the G5 closure evidence map; two independent archival reviews; 62 hashes pinned; four Notion readbacks | `evidence/G5/g506-closure-prep-2026-12-09/requirement-evidence-delta.md` |
| G5.07 closure | **This record** | G5 review record + verification baseline + qualified claims authored; G5 stage closed for handoff to G6 | this file |

## Verification baseline (exact versions)

| Identity | Value (sha256 / ref) | Role |
|---|---|---|
| Frozen B17 baseline | `baseline-hw-v0.1` / `57c21a7cb1eef068f5973191520fc33b270c0293` | Frozen logic baseline (G2 C128 selection) |
| Frozen candidate-c core | `examples/g2-connected-model/candidate-c/runtime/g2_c128.sv` — `1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253` | Pinned RTL identity for replay/baseline checks |
| G4 freeze | `evidence/G4/g407-freeze-20261118/` (`manifest.sha256` + owner decision packet) | Freeze against which held-out results are checked |
| D07-v2 candidate core | `candidates/d07-v2/src/g2_c128.sv` — `c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79` (differs from frozen: adds `framed_stop`) | Candidate delta core (not the frozen core) |
| D07-v2 host | `candidates/d07-v2/src/g303_nibble_host.sv` — `89adb9de0a4b06205a419a6d18447e4efdb6a177172aeb5e2734e851bc2335cf` | LEN fix (L410 `{3'b0, d_len + 5'd1}`) + DISCOVER clock literal (L276 `8'h2D`, + provenance comment) |
| Frozen assembler | `examples/g2-connected-model/candidate-c/assemble.py` — `2a4aa29d7991dff2…` | Image assembly for the candidate |
| `83c29e6` boundary attempt | `runs/g503-lenfix-wire-boundary-2026-12-09/` (18-file `manifest.sha256` + supervisor receipt + VCD reconciliation) | LEN-fixed wire-boundary evidence (candidate-only) |
| Install state | **D07-v2 uninstalled** (REQ-020 installed evidence absent) | Physical closure versions = frozen B17 baseline + pinned candidate deltas; installed image to be materialized at the G6 install step (granted D-20261211) |

## List of qualified claims

1. **D07-v2 LEN fix is wire-compatible with the B17 framing** — qualified by the
   `83c29e6` one-shot scope: three replies only (DISC 56 / STAT 42 / REJ 10 nibbles,
   3 idle each, no gaps), 12/12 pins pre/post; no pad timing; deferred READ_RX
   **NOT ADJUDICATED**; candidate-only (not installed).
2. **PS/2 is the qualified G5.05 held-out candidate** — qualified as
   static/model-level: verbatim B17 replay machine (sha-verified) + documented
   additions, 21/21 assertions, both directions source-conformant, independent
   ACCEPT-WITH-NOTES; HDL/native execution not performed (G6 scope).
3. **DISCOVER `nominal_clock_hz` correction** — statically verified: edited
   literal decodes to 20,000,000 Hz (LE `00 2d 31 01`), corrected body
   CRC-16/CCITT-FALSE `0x00e0` / trailer `e0 00` matches the audit's exact
   prediction; pre-fix capture reproduced `0x9fd8` / `d8 9f`. Runtime
   re-emit **granted (D-20261211), execution pending**.
4. **GA3 requalification** — bundle `b914ec8`, 191,733/191,733 records with tick
   alignment, r1 ACCEPT; qualified by candidate-as-control limitation: r2 27/29
   (B17-specific C1/C5 post-STOP checks not asserted by the candidate mode) and
   pre-LEN host scope for T5.
5. **Saved 3/3 DISCOVER byte verdict** — valid in its stated scope
   (shape/CRC/opcode/LEN/STATUS); pre-fix capture discloses the `nominal_clock_hz`
   field mismatch (claim 3).
6. **G5.01 seeded-adversarial verdict** — qualified by 14 unrecovered first-run
   waveforms labeled unavailable under option A (D-20261211).
7. **`83c29e6` attempt PASS** — qualified by job `78399d2f` retained **blocked**
   (provider timeouts, correction limit reached, independent reviewer
   unavailable): the engineering verdict rests on the retained attempt artifacts +
   locally executed supervisor receipt (exit 0) + independent VCD reconciliation
   (120 records, PASS), per the run card's evidence contract.
8. **G5.04 deferrals 2/4/5** — **not claimed resolved**; carried as open
   disclosures with the G5.04 stage review closed `db29df6`.

## Disclosure inventory

- G5.04 scoped waivers 1/3 (stage-scoped, owner-confirmed); open deferrals 2/4/5
  (not resolved).
- G5.01: 14 unrecovered first-run waveforms, labeled unavailable (option A).
- DISCOVER pre-fix clock field on saved captures; corrected in the candidate host
  (`89adb9de…`), runtime re-emit pending (granted).
- D07-v2 uninstalled; REQ-020 installed evidence absent; REQ-021 regression
  acceptance held (per the accepted delta).
- Delta rows carried as accepted dispositions: NOT ADJUDICATED / scoped-waiver /
  deferral rows per `requirement-evidence-delta.md` (28 rows, accepted D-20261210).
- chipsim MCP limitation: server 0.3.0 routes fixture results only
  (`/home/dev/chipsim-projects/mcp-workbench`), no ASIC-root override — disclosed
  as tool coverage; reported in-channel to the chipsim maintainer (harness
  messaging blocked; maintainer session dormant).
- pi-durateam provider-timeout pattern: job `78399d2f` workers/reviewer aborted on
  provider timeouts; job retained blocked for maintainer investigation; reported
  in-channel.
- Glasgow C3 reserved; unused combined attempt preserved (per standing constraints).
- Tracker label drift: G5 stage rows dated, not corrected (`915f13f`).
- Harness observations (non-engineering): two consecutive auto-refinements in this
  session not reflected in harness state readback (recorded
  `G5-20261210-auto-refinement-runstate-refresh` outcome and
  `G5-20261210-auto-refinement-postaudit-refresh` outcome).

## Open items handed to G6 (granted D-20261211, execution pending)

- D07-v2 installation (materializes REQ-020 installed evidence; pre/post pin
  evidence pattern per the `83c29e6` attempt).
- DISCOVER re-emit (runtime verification of the clock correction).
- G6 execution via a new pi-durateam regular job (brief to carry the supervisor +
  independent reconciler evidence contract).
- G7 release remains **held** until G6 results are in; release acceptance is the
  owner's.

## Limits

- Records-only step: no HDL, simulation, execution, installation, upload or
  release performed here.
- This record certifies the G5 stage review for handoff; it does not pass G6 or
  G7, and no scoped pass, waiver or draft in it is release acceptance.
- Historical statuses in cited documents are preserved as dated; this record does
  not rewrite them.

## Source pins (sha256, repo-relative)

- `evidence/G5/g506-closure-prep-2026-12-09/requirement-evidence-delta.md` — `f5bc3126a3404d0cb6eae6f5bc4e1690ce2b8bd2074efaf82def391fef54fbfd`
- `evidence/G5/g507-closure-readiness-2026-12-09/g507-closure-readiness-gap-analysis.md` — `5439e664a96be0e6c825a2661c2d3bb78192184d6e4ba5abefe02f7cadea8776`
- `evidence/G5/g501-adversarial-seeded-2026-11-19/g501-acceptance-evidence-package-2026-12-10.md` — `375e8fa7d714e6ee7748ef2071a698c53574f065bc5705948a80c59f1268b55b`
- `candidates/d07-v2/src/g303_nibble_host.sv` — `89adb9de0a4b06205a419a6d18447e4efdb6a177172aeb5e2734e851bc2335cf`
- `examples/g2-connected-model/candidate-c/assemble.py` — `2a4aa29d7991dff221676094aa6576c0438672f1b42213aa481fa21d7ff41c4e`
- `runs/g503-lenfix-wire-boundary-2026-12-09/manifest.sha256` — 18-file attempt manifest
- Notion: G5.07 page `3f8c71b601838187bbcff9dbc67345b2`; Progression
  `41bc71b6018381559afaf8749d4242bf`; event journal `41bc71b6018381b9936ddf4a5315dae0` — receipt entries appended 2026-12-11.
- Evidence basis repo tip at authoring: recorded in `receipt.json`.
