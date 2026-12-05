# G5.04 Gap A — two digital checks (NACK recovery, combined+stretch): disposition 2026-12-05

**Outcome: NACK-recovery case is covered by existing B17 evidence (cited, not re-run). Combined+stretch case is BLOCKED within this grant's scope (no valid fixture available; attempt NOT spent).** No native attempt was spent on either Gap A check; no waiver, install, re-freeze, or hardware access.

## Authority

Owner grant (2026-12-05, delegated via advisor `fpga chip js`): "Run D07-v2 CASE 3 once and the two digital Gap A checks under the existing limits. Keep B17 frozen; no waiver, install, or re-freeze." The "two digital Gap A checks" are the digital portions of Gap A still open after the verified 22,000-edge expiry: **legal NACK recovery** and **combined/stretch timing** (`docs/g5-worker-handoff.md:44`, REQ-011/016). Electrical/pad timing remains under G5.03 and is not closed here.

## Preflight (advisor, 2026-12-05) — why the 224-byte image was not used

The advisor's preflight found that the GA3/GA4 224-byte per-wait variant image is a **write-only stretch fixture**: both shift phases have `tail_cond=0` and identical next/alt, the image has no receive leg or repeated START, and row 13 is an unconditional END 01. **Changing only the peer cannot make it a positive combined-transfer or NACK-recovery test**; a frame/terminal checker PASS on it would not establish those claims. Accordingly, the two draft scenarios built on that image (`drafts-not-run-preflight-rejected/`) were **preflight-rejected and never executed** (no compile, no native attempt, no capture). The advisor directed reuse of the verified addressed fixtures and wire oracle already in the tree.

## Check 1 — legal NACK recovery: COVERED by existing B17 evidence (cited, not re-run)

The requirement is: a **legal target NACK followed by a controller STOP, with no further byte**. This is already established on frozen B17 by two independent, wire-oracle-checked evidence sets (both on the unchanged six freeze-checked B17 sources):

- `i2c-program-fit/` (16-row combined program; independent `wire_oracle.py` checks raw pin values, low-drive sources, complete nine-clock groups and transition order, terminal counts and host frames). Three refusal paths, each an actual target NACK → controller STOP (P) with no further byte:
  - Refuse address+W: `S A4 NACK P`, DONE 02, TX/RX 1/0, 2,117 ticks.
  - Refuse write payload: `S A4 ACK 3C NACK P`, DONE 02, TX/RX 2/0, 4,015 ticks.
  - Refuse address+R: `S A4 ACK 3C ACK Sr A5 NACK P`, DONE 02, TX/RX 2/0, 6,130 ticks.
  - Report: "On the three refusal paths neither side pulls down for the rejected ninth, with no further byte before STOP."
- `i2c-standard-retiming/` (same combined program, Standard-mode retimed; `simulate.py` checks wire ownership and host results independently of `timing.py`). `replay.log`: `nack-write-address … PASS ticks=2465`, `nack-payload … PASS ticks=4307`, `nack-read-address … PASS ticks=6540` — each STOP/reason 02, RX0.

Both use the addressed (write-then-read) structure with a genuine ninth-bit NACK and a controller STOP, verified by an independent wire oracle. **This satisfies the digital NACK-recovery check; no new one-shot was spent.** It is functional/qualified-pad evidence (ideal wired-AND), not Standard-mode timing conformance (the i2c-program-fit timing review is a failing timing control; i2c-standard-retiming is the retimed control) and not electrical closure.

## Check 2 — combined + stretch: BLOCKED within this grant's scope (attempt NOT spent)

The requirement is: a **combined (write + repeated START + read) transfer with clock stretch**, establishing resolved S/Sr/P, addressed W/R ninth-bit ownership, a measured controller release / peer SCL hold, and returned RX bytes matching the wire.

**Why it cannot be met within scope:**
- The only combined (write+Sr+read) fixture in the tree — the 16-row `i2c-program-fit`/`i2c-standard-retiming` program — has **no per-wait mechanism** (row decode: no LIMITEVT 0x12, no WAIT 0x14) and its target **cannot pull SCL low** (no stretch). It cannot therefore establish a per-wait stretch bound or a measured peer SCL hold.
- The only stretch fixtures in the tree (GA3/GA4 22k, `i2c-stretch-90000`) are **write-only** (no receive leg, no repeated START) and so are not combined transfers.
- No existing fixture has **both** the combined structure **and** a peer SCL hold under the per-wait bound. Building one would require a new loadable image combining the combined-transfer structure with the per-wait LIMITEVT/WAIT mechanism and a stretching peer — a new image design beyond this bounded one-shot grant (and any such image would be new evidence requiring its own preflight/oracle, not a records-only citation).

**Disposition:** the combined+stretch digital check is reported as a **blocker without spending the attempt**, per the advisor's preflight ("If the exact fixture cannot meet preflight within scope, report the blocker without spending its attempt"). It remains an open Gap A digital item (to be scheduled under a future grant that includes the image design). The verified 22,000-edge per-wait expiry (write-only stretch fixture) and the addressed NACK→STOP / combined functional controls remain valid and unchanged.

## Scope limits

- Digital / qualified-pad only (ideal wired-AND bus model); not Standard-mode or Fast-mode timing conformance; not electrical/pad closure (G5.03); not acceptance.
- No native attempt was spent on either Gap A check (the D07-v2 CASE 3 run is separate; see `../watchdog-d07v2-case3-2026-12-05/`).
- B17 frozen and unchanged; D07-v2 uninstalled; no waiver, install, re-freeze, gate, publication, or hardware access.
