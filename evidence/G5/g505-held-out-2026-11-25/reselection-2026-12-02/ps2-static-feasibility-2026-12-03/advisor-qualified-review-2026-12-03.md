# G5.05 PS/2 — Qualified review record (delegated owner review)

Date: 2026-12-03
Subject: `5b95ee3` (PS/2 static feasibility study, `report.md`) + binaries A
`80c9057c…` / B `7f9d9252…` + replay `model/ps2-b17-replay.py`.

This is an **append-only qualification record**. It does not modify the study,
the preserved draft snapshots, the corrected binaries, or the replay; it records
the owner's delegated review (2026-12-03, delivered via the `fpga chip js`
advisor session) and how this session dispositioned it.

## Verdict (delegated owner review, 2026-12-03)

PS/2 `5b95ee3` is a **two-fixture Python replay, not source-conformant
feasibility**, and is **not approved for HDL/hardware**. The study's
"statically feasible in both single directions / ALL PASS" conclusion is
**qualified** by the three concrete gaps below. The binaries and the replay are
**preserved unchanged**.

## Concrete gaps

1. **A clocking — not source-conformant.** A clocks the device-to-host frame
   from the host, while the pinned `ps2-gpio.c` receive path is driven by
   **device clock events** and checks separate start / data / parity / stop. The
   modeled extra **host ACK clock pulse** (A row 10) is not that transaction.
2. **B stop / clock-qualified ACK — not verified.** The pinned TX path has
   distinct **parity, stop and ACK clock phases** (`ps2-gpio.c` L320–338). B's
   peer clocks only **nine data/parity bits** and then invents an ACK **after
   DATA release**, so the saved trace does not verify a real **stop** or a
   **clock-qualified ACK**.
3. **B initial setup — reported setup rejected / model mismatch.** B's report
   `initial_value=0x02` with `open_drain=0x02` is **rejected by the frozen host
   BEGIN** (`g2_c128.sv` L289–292). The replay model actually used
   `initial_value=0, initial_oe[1]=1`, so the run **did not check the reported
   setup**.
- In addition: A's parity is checked **against a fixed expected bit** (0xFA →
  P=1), not a received-byte parity check (the already-disclosed B17 limit — no
  `rx_mem` readback path into control logic).

## Disposition (this session, 2026-12-03)

- **Preserved unchanged:** binaries A `80c9057c…` / B `7f9d9252…`, the corrected
  schedules, the preserved draft snapshots (`6cf3476f…`, `c1563bdf…`), and
  `model/ps2-b17-replay.py`.
- **Qualified the local handoff** (`PROJECT_CONTEXT.md`) **and** `PROGRESS.md`
  with these gaps (the "feasible / ALL PASS" framing is superseded).
- **No Notion duplication:** the advisor is handling the G5.05 Notion task note;
  this session posted no duplicate.
- **Stop at this result:** no automatic HDL, hardware, publication, freeze
  change, or gate move. PS/2 is not advanced to HDL/native on this evidence.
- **Not a project-wide pause:** the blocked candidate does not stop unrelated
  work. Next eligible work under D01: a read-only **G5.04
  coverage/acceptance crosswalk** against the existing loader/STOP and
  boundary/branch captures.

## Non-claims (restated)

This record is paper-only. It authorizes no HDL, native run, synthesis, STA,
hardware, gate/status change, or publication. It changes no baseline, freeze, or
release state.
