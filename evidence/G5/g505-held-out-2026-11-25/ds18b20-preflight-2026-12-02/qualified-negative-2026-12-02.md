# G5.05 DS18B20 preflight — qualified negative (delegated owner review) — 2026-12-02

**This record qualifies the verdict in `report.md` (2026-12-02) for approval
purposes.** The original static evidence (image, checker, results, manifest)
is preserved unchanged. `report.md`'s verdict `PASS_WITH_UNRESOLVED_ITEMS` is
qualified as: **static feasibility NOT established for this image; the image
is NOT approved for implementation/HDL.**

## Scope and authority

- Delegated review on behalf of the owner (session `fpga chip js`), 2026-12-02.
- Review basis: pinned commit `01f0404`; the reviewer independently verified
  7/7 listed artifact hashes including `image.bin`
  `aa6832be52ca82113eae168ddfde1e551aae944f046d54c60959184c43dcb979` and the
  vendor PDF `066c8a3c7e9222c49e84488840d5cfe9dd109cf0da6ab4a55480cebac8f97f76`.
- Mandate: records-only reconciliation on the same image. Stop on unresolved
  requirements. No new image, no HDL, no hardware, no B17/requirement change,
  no push, no closure, no protocol switch. Preserve the G5.04 dependency and
  the original static evidence.

## Pinned-source re-verification (verbatim, `DS18B20-datasheet-maxim-2019-0719.pdf`)

**Write Time Slots (p.14):**
- "All write time slots must be a minimum of 60µs in duration with a minimum
  of a 1µs recovery time between individual write slots."
- "To generate a Write 1 time slot, after pulling the 1-Wire bus low, the bus
  master must release the 1-Wire bus within 15µs."
- "To generate a Write 0 time slot, after pulling the 1-Wire bus low, the bus
  master must continue to hold the bus low for the duration of the time slot
  (at least 60µs)."
- "The DS18B20 samples the 1-Wire bus during a window that lasts from 15µs to
  60µs after the master initiates the write time slot."

**Read Time Slots (pp.15–16):**
- "Output data from the DS18B20 is valid for 15µs after the falling edge that
  initiated the read time slot. Therefore, the master must release the bus and
  then sample the bus state within 15µs from the start of the slot."
- "All read time slots must be a minimum of 60µs in duration with a minimum of
  a 1µs recovery time between slots."
- "A read time slot is initiated by the master device pulling the 1-Wire bus
  low for a minimum of 1µs and then releasing the bus (see Figure 16)."
- "Figure 17 illustrates that the sum of TINIT, TRC, and TSAMPLE must be less
  than 15µs for a read time slot."
- "Figure 18 shows that system timing margin is maximized by keeping TINIT and
  TRC as short as possible and by locating the master sample time during read
  time slots towards the end of the 15µs period."

**Bus/idle (p.9):** "The 1-Wire bus requires an external pullup resistor of
approximately 5kΩ; thus, the idle state for the 1-Wire bus is high. … Infinite
recovery time can occur between bits so long as the 1-Wire bus is in the
inactive (high) state during the recovery period."

**Initialization (p.14, Figure 15):** reset pulse Low ≥ 480 µs; on release the
5 kΩ pull-up raises the bus; the DS18B20 "waits 15µs to 60µs and then
transmits a presence pulse by pulling the 1-Wire bus low for 60µs to 240µs";
"After the bus master has detected a presence pulse, it can issue a ROM
command."

## Negative 1 — write-slot recovery (TREC) is a negative for this image

`report.md` listed "TREC > 1 µs between write slots" as an unresolved item
with options. Per the delegated review, the pinned requirement (p.14, quoted
above) is not an optional waiver: the encoded PHASE pair repeats
[P0 init-Low][P1 bit] with a 0-tick gap, so a write slot following a write0
slot has **no recovery High interval and no slot-start falling edge after the
write zero** — TREC = 0. That is a **negative** for image `aa6832be…` on the
pinned datasheet.

Correction to `report.md`'s framing: the "19 rows" figure describes the
proposed 3-period-per-slot mapping; it is **not an impossibility proof** that
no 16-row/256 B mapping could satisfy TREC. No such proof is claimed here.

## Negative 2 — read-slot sample time is outside the pinned limit

`report.md` designed the read sample at 25 µs (500 ticks) after slot start,
citing a "15–45 µs" master read sample window from Figure 16, and its checker
passed "sample at 25 µs in [15,45] µs window". **That window is not a
permissible sample-window range.** The pinned text (pp.15–16, quoted above)
requires:

1. the master to release the bus and sample the bus state **within 15 µs from
   the start of the slot**, and
2. **TINIT + TRC + TSAMPLE < 15 µs** (Figure 17), with the sample located
   towards the end of the 15 µs period (Figure 18).

Encoded read slot: TINIT = P0 = 250 ticks = 12.5 µs (release at 12.5 µs from
slot start — inside 15 µs); sample at P1 offset 250 ticks = **25 µs from slot
start — 10 µs outside the 15 µs limit**; and
TINIT + TRC + TSAMPLE = 12.5 µs + TRC + 12.5 µs ≥ 25 µs — **10 µs outside the
< 15 µs limit** even before the pull-up RC (TRC > 0, unmodeled). The 12.5 µs
init Low leaves at most nominally 2.5 µs for RC plus sampling — **not
established** in the paper schedule, because the 5 kΩ pull-up RC is not
modeled.

The retained `preflight-results.json` (28/29) is the original checker output
and is preserved as-is; its "read: sample at 25 µs in [15,45] µs window" PASS
reflected the mis-extracted window and is superseded by this record.

## Corrected extractions (superseding two lines of `protocol-source-manifest.json`)

The manifest is frozen evidence; the corrected values, with verbatim source
above, are:
- **Slave write-sampling window: 15 µs to 60 µs after slot initiation** (p.14
  text) — not "15–30 µs" (Figure-16 label mis-read). The encoded bit (stable
  from 12.5 µs to slot end, 90 µs) remains stable across the corrected window.
- **Master read sample: within 15 µs from slot start, with
  TINIT + TRC + TSAMPLE < 15 µs** (pp.15–16, Figures 16–18) — not "15–45 µs".
- **Write 1: master must release within 15 µs after slot start** (p.14) — the
  encoded 12.5 µs init Low satisfies this.
- **Pull-up ≈ 5 kΩ** (p.9) — `report.md` host precondition said 4.7 kΩ;
  corrected.

## Limitations of the paper schedule (reconciliation items, unresolved)

1. **tRSTH / reset-release to first command vs Figure 15:** tRSTH (≥ 480 µs
   idle High before the reset) is satisfied by the host load-phase idle and
   remains a VCD-level check. The interval from reset/presence release to the
   first command in the encoded schedule is not an explicitly specified
   minimum in the pinned text, but the Figure-15 sequence and the pull-up
   rise after release are not explicitly modeled tick-by-tick in the paper
   schedule — recorded as not fully reconciled.
2. **Unbounded pull-up/RC:** the paper schedule models release as an
   instantaneous rise; the 5 kΩ pull-up RC (TRC) is unmodeled everywhere it
   matters (read-slot TINIT+TRC+TSAMPLE < 15 µs; write1 release edge). Static
   compliance of the read slot therefore cannot be established on paper.

## Verdict

**Qualified negative.** For image `aa6832be…` (16-row DS18B20 sequence,
pinned at `01f0404`): static feasibility against the pinned DS18B20
datasheet is **not established** (Negative 1: TREC = 0 on write-after-write0
slots; Negative 2: read sample 25 µs outside the 15 µs limit,
TINIT+TRC+TSAMPLE ≥ 25 µs outside < 15 µs). The image is **not approved for
the implementation/HDL phase** (delegated owner review, 2026-12-02).

Stop on unresolved requirements. No new image, no HDL, no hardware, no
B17/requirement change, no push, no closure, no protocol switch. An owner
decision on how to proceed (e.g., a new image under fresh authorization) is
required before any further G5.05 work.

## Preservation

- Original evidence retained unchanged: `report.md`, `preflight.py`,
  `preflight-results.json`, `program.json`, `image.*`,
  `protocol-source-manifest.json`, pinned PDF, `tracking-receipt.json`.
- G5.04 dependency retained. G5.05 selection remains PROVISIONAL.
- This record supersedes the approval implication of the 2026-12-02
  "preflight complete" record (local handoff, work-log, and the Notion G5.05
  completion post of the same date) — that record's 28/29 checker output
  remains valid as recorded evidence.
