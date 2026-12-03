# Independently pinned sources — JTAG TAP transition table (fetched 2026-12-03)

Purpose: independent sourcing of the 16-state IEEE 1149.1 TAP controller transition table,
per the delegated-review correction (advisor `fpga chip js`, 2026-12-03). The bundled oracle in
`../jtag-first-failure-2026-12-02/tap-oracle.py` was written from memory and proved wrong on four
states; these sources replace it as the reference.

## Primary source

- **OpenOCD v0.10.0** — tag `v0.10.0`, tag object `ddc903da6a306db3...` (openocd-org/openocd).
  - File: `src/jtag/interface.c`, function `tap_state_transition(tap_state_t cur_state, bool tms)` —
    the complete 16-state transition table (TMS=0 and TMS=1 next state for every state).
  - Same file also contains the hardware-validated TMS path tables `long_tms_seqs` / `short_tms_seqs`
    (comment: "the table submitted by Jeff Williams on 3/30/2009 ... it works OK for me on MC1322x").
    Those paths are consistent only with the `tap_state_transition` table (checked), and inconsistent
    with the bundled oracle.
  - Pinned: `openocd-v0.10.0-src-jtag-interface.c` (sha256 `0dd8b7f5ffdcaa87a50680962523f41987985c136ce8cb676b9381b49b4c86f8`)
    from `openocd-v0.10.0.tar.gz` (sha256 `67c29b9079a6d261a9833d83e5601d8dead11561444199be63621c7107ef1ef1`).

## Cross-check source

- **urJTAG** — mirror `shuckc/urjtag`, HEAD `a3b604f1c854de178188e11bd722508885434912`
  (upstream SourceForge urjtag mirror; last push 2023-12-27).
  - File: `src/svf/svf.c`, function `urj_svf_goto_state()` — SVF execution walks the TAP between
    states using the standard transition edges (TMS value per state pair).
  - Pinned: `urjtag-src-svf-svf.c` (sha256 `3c4e9a5277089461d4b5b3066f9167d8afeb6ad83d011bd6b78ea72245cb8fa0`)
    from `urjtag-master.tar.gz` (sha256 `9211d513aaedca852a8fc342cb428b1641a77217307328d90899b0c15c37b2bc`).

## Auxiliary pins (context, not the table)

- `wikipedia-jtag.html` — en.wikipedia.org/wiki/JTAG (fetched 2026-12-03; state machine described in
  text; no full transition table in the article). sha256 `684bc1c0aa2383efc60aa6fcbb900c7000c616f2f718bad243582e90981683ea`.
- `openocd-core.c`, `openocd-bitbang.c`, `jtag.h` (OpenOCD v0.10.0) — TAP state enum / usage context.
- `urjtag-state.c`, `urjtag-tap_state.h`, `register.c`, `tap.c` (urJTAG) — state encoding / usage context.

## Result

Both independent implementations agree with each other and with the table stated in the delegated
review (Select-DR: 0→Capture-DR, 1→Select-IR; Select-IR: 0→Capture-IR, 1→Test-Logic-Reset;
Capture-xR: 0→Shift-xR, 1→Exit1-xR). The bundled oracle inverted exactly those four states.
The corrected table is implemented in `../tap-oracle-standard.py` (this directory).
