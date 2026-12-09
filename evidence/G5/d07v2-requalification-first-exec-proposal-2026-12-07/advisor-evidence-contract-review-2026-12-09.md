# Advisor evidence-contract review on e422bc6 — 2026-12-09 (records only)

**Source:** advisor `fpga chip js` (owner-requested session review), delivered 2026-12-09.
**Scope of this doc:** records the advisor's review verbatim-in-substance, my read-only verification of the two cited source limitations, and the named bench gap. **No native GA3, no candidate mode, no Option A/B implementation, no gate move, no push, no C3 access, no combined-attempt spend, no instrumentation, no run-card edits, no checker changes, no new run records.** This doc is a decision record, not a run.

## 1. Advisor framing (as delivered)

- **Review only.** Native GA3 and candidate mode are **not approved**. **Neither Option A as written nor Option B implementation is approved.**
- The **exact B17 arithmetic survives**, but **neither W1 nor W4 full-window uniqueness follows from it**.
- **Keep `ce44dfd` as six observed tool/guard matches, not independent PSAW adjudication.** The checker has two source limitations (verified below). These are **source limitations, not evidence that a retry happened**.
- **Preserve `5205d06f` as the December 8 reconciliation, not new authority.**

## 2. Cited source limitations in `psaw_checker.py` — verified read-only

| Cite | Advisor claim | Verified against source (line numbers 1-indexed) |
|---|---|---|
| `:282–284` | copies preset behavior labels | **Confirmed.** `:282-283` sets `fields = {"case_match": "MATCH" if not mism else "MISMATCH", "mismatches": mism, "behavior_result": c["behavior"], "stop_decision": c["stop"]}`. `behavior_result` and `stop_decision` are the **preset labels from the case definition** (`c["behavior"]`, `c["stop"]`), not independently derived. `:288-289` repeat them into `program-record.json`. So `case_match=MATCH` means **observed tool outputs conformed to preset expectations**; it is a conformance/tool-guard match, **not** an independent PSAW adjudication. |
| `:219–285` | invokes r2 before checking unexpected r1 outcomes | **Confirmed.** r1 is invoked at `:219-236`, r2 at `:237-255`, and the r1-vs-expected mismatch check runs at `:258-273` — i.e. **after** r2 is invoked. Each tool is invoked **once** (no retry); this is a source-ordering characteristic, **not** evidence an actual retry occurred in any run. |

**Consequence (accepted):** `ce44dfd` is recorded as **six observed tool/guard matches** (tools produced preset-expected outputs; guard did not drift; expected stops honored). It does **not** constitute an independent PSAW adjudication, and **candidate T5 remains NOT ADJUDICATED in every case** (same-attempt alignment record ABSENT).

## 3. Evidence contract required for any future proposal (advisor-defined)

For any future proposal, require **one immutable, uniquely identified attempt bundle**:
1. Exact source/bench/image/scenario/tool pins; argv/cwd; raw VCD/log/stdout/stderr/rc; and a **run manifest pairing their hashes to the same acquisition and completion**.
2. Keep the **complete raw dump through the independently logged finish**.
3. For `[E', finish]` and the actual `[lo', finish]` search, bind an **intact dump scope and writer completion**, enable/disable/reset history, and **known strictly earlier seeds** for all consumed signals.
4. Show from **independently checkable same-attempt evidence** that coverage is **continuous** and relevant changes were **not dropped** — e.g. a **sequenced monitor or event ledger** covering the same signals/transition semantics, **reconciled with the VCD**. A **clock-only sentinel cannot establish per-signal integrity**.
5. **Record X/Z and ordering, same-tick conflicts, and gaps explicitly.**
6. **Missing or ambiguous evidence => dependent uniqueness/hold/release checks are NOT ADJUDICATED, not a pass; on independently complete evidence a real mismatch is FAIL.**
7. A **new shorter search window changes the oracle**, it does not qualify the unchanged r2.

### T5 record requirements (advisor-defined)
- Record **actual timescale, clock origin/period, and observed start/terminal clock edges**; **same-attempt timestamped** RUNNING rise, RUNSTART, release/enable state, terminal state/fault transition and ALERT source; plus **WAITEND sample time, exit cause and core ticks**.
- **Separate** tick-index/log offsets and **WAITEND.wt (guard only)** from **WAITEND.ticks**.
- **Establish uninterrupted RUN, stable up, unique fresh expiry and no competing terminal cause independently**, then apply exact modulo/quotient timing.
- **An ALERT edge, end marker or paired hashes alone prove none of these.**
- **If the current bench cannot record those facts without modification, name the gap.** (Named below.)

## 4. Named bench gap (read-only assessment; no modification)

Assessed against `runs/s1/` (guard-manifest.json, native.log, trace.vcd, run-record.json). The current bench **cannot** record the contract's same-attempt, independently checkable record **without modification**:

1. **No run manifest / uniquely identified attempt bundle.** `guard-manifest.json` binds trace.vcd + native.log + scenario.json + r1/r2 tool SHA256, but it is a **drift-guard** manifest: it does **not** pin source (RTL)/bench (`tb.sv`)/image, carries no argv/cwd, no run ID, and no acquisition/completion binding.
2. **No continuity/coverage proof.** No sequenced monitor or event ledger reconciled with the VCD. The VCD extent is **first-to-last** (1007 markers in S1), not proven gap-free; the **S2 divergence** (r2 rc0 29/29 with the tail truncated, last marker 1,183,125,000 < finish 4,186,600,000) shows a 29/29 count does **not** establish tail coverage. A clock-only sentinel cannot establish per-signal integrity.
3. **No same-attempt log<->waveform alignment.** `native.log` is **tick-indexed** (RUNSTART tick=1125; WAITEND wt=22539, ticks=22537, reason=11); `trace.vcd` is **ps-timestamped** (`$finish at 4186600000 (1ps)`). **Zero log lines co-locate a tick index with a waveform timestamp**; no record binds the two streams to the same attempt. WAITEND.wt and WAITEND.ticks are tick-domain values and must not be conflated with each other or with waveform timestamps.
4. **T5 facts not recorded as a same-attempt aligned record.** No record of actual timescale, clock origin/period, observed start/terminal clock edges, or timestamped RUNNING rise / release-enable / ALERT source / WAITEND sample time aligned to waveform time.

**Closing this gap would require bench/instrumentation modification** (a sequenced monitor or event ledger reconciled with the VCD, a run manifest with source/bench/image/argv/cwd + acquisition/completion binding, and a tick<->timestamp alignment record). **That is not granted here.** Until it is, dependent uniqueness/hold/release checks (incl. candidate T5) remain **NOT ADJUDICATED**.

## 5. Holds reaffirmed (unchanged)

No gate move. No push. No C3 access. No combined-attempt spend. No native GA3. No candidate mode. No Option A/B implementation. No instrumentation, run-card edits, checker changes, or new run records. Framed STOP remains a separate host-visible verdict. `5205d06f` remains the December 8 reconciliation, not new authority. B17 remains frozen (`57c21a7`). D07-v2 remains uninstalled.

## 6. Status

- `ce44dfd`: **six observed tool/guard matches** (reframed per advisor); not an independent PSAW adjudication.
- Candidate T5: **NOT ADJUDICATED** in every case.
- GA3 requalification: **blocked** on the advisor-defined evidence contract (attempt bundle + continuity + same-attempt alignment), which the current bench cannot satisfy without (ungranted) modification.
- Next (authorization-dependent): a future proposal must carry the §3 attempt bundle; the bench gap (§4) must be closed by a separately granted instrumentation/bench change before any native/candidate run can adjudicate T5.
