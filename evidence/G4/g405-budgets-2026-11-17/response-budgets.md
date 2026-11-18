# G4.05 response budgets — per-frame host response latency vs contract budgets

Date: 2026-11-18. Source: all `BUDGET` lines in the G4.01-G4.04 native logs (host-stack TBs). The TB monitor waits for `rvalid` after the final frame nibble: `cyc` = additional clock edges waited beyond the first one; `ok=1` iff `cyc <= lim`.

## Contract budgets (response_budget_cycles)

| class | budget | opcodes | assignment rule (gen_tb) |
|---|---|---|---|
| default | 16 | DISC(0x00), STAT(0x01), RECOVER(0x02), BEGIN(0x10), ARM(0x20), START(0x21), READRX(0x22), STOP(0x7F) | `lim = 16` |
| write_image | 256 | WRITE(0x11) | `lim = 256 if op == 0x11` |
| commit | 512 | COMMIT(0x12) | `lim = 512 if op == 0x12` |

## Results (all 3188 frames, G4.01-G4.04, all scenarios incl. fault/recovery paths)

- frames checked: **3188**, violations: **0**, frames with cyc > 0: **0**
- measured response latency: **0 additional clock edges** for every frame — the host response (`rvalid`) is already valid on the first clock edge after the final frame nibble. The margin is therefore at least the full budget of the class (16 / 256 / 512) plus the uncounted first edge.

| class | frames | max cyc | min cyc | opcodes observed |
|---|---|---|---|---|
| 16 | 702 | 0 | 0 | DISC(35), STAT(50), RECOVER(6), BEGIN(151), ARM(149), START(148), READRX(109), 0x55(1), STOP(53) |
| 256 | 2338 | 0 | 0 | WRITE(2338) |
| 512 | 148 | 0 | 0 | COMMIT(148) |

Per-WP counts: G4.01 886, G4.02 1448, G4.03 234, G4.04 620. Every BUDGET line carries ok=1; the per-frame budget check is part of the G4.01-G4.04 checkers (a nonzero sim exit on budget violation fails the scenario).

## Cross-check: budget assignment vs scenario opcodes

All 3188 BUDGET records were cross-checked against the scenario frame opcode at the same frame index: **0 mismatches** (lim in log == class assigned by the opcode). One class-16 frame carries op 0x55 (undefined opcode, G4.04 s4 invalid-request test — by design rejected by the host).

## Watchdog / short-wait / host-gap headroom

| constant | value | measured worst case | headroom |
|---|---|---|---|
| run_watchdog | 2,000,000 | 100,000 (i2c-stretch-to, by-design WAIT-limit fault); 29,113 (longest successful run, uart-tx) | 20x / 68.7x |
| short_wait_scl | 22,000 | max WAIT spin in successful programs: 464 (i2c-stretch-ok SCL-stretch wait); 381 (uart-rx start wait) | 47x+ |
| host_no_progress | 65,536 | max host frame transfer: 20 B WRITE frame = 40 nibbles x 4 t + framing < 200 t | 300x+ |

Constants from the G4.05 scope plan baseline (Notion contract constants); measured worst cases from the 15-program fire timelines (fire-timelines.json) and G4.01-G4.04 logs.