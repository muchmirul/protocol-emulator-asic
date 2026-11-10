# G2.06 — Provisional clock and memory selection (2026-11-10)

Companion to comparison.md (REQ-023) and ADR-001 draft. Provisional status:
subject to G2.07 architecture review; not a release signoff (REQ-018 release
clock support is required post-route in the official flow — satisfied here at
the screening level for C128, to be re-confirmed on the frozen G2.07 netlist).

## 1. Provisional clock selection: 20 MHz (50 ns period)

Basis:

- G1 approval decision 3 fixed 20 MHz as the temporary exploration target, with
  the actual budget to come from timing evidence.
- All G2.02/G2.03/G2.04 protocol evidence was simulated at exactly 50 ns/tick;
  every bit-exact rate claim (115,200 baud; 1 MHz SCK; 100/400 kHz SCL) is a
  20 MHz clock result.
- G2.05 physical runs used a 49.995 ns (20.002 MHz) screening constraint —
  marginally faster than 50 ns, so closure at 49.995 ns implies closure at the
  50 ns release period.
- C128 post-route STA at the 49.995 ns constraint (55-openroad-stapostpnr):
  setup WNS +15.58 ns (nom_slow), +26.43 ns (nom_typ), +32.66 ns (nom_fast);
  hold WNS +0.990 / +0.399 / +0.097 ns; zero setup/hold/cap/slew violations on
  all three corners. At the 50 ns period the setup WNS improves by a further
  +0.005 ns.

Constraint set (provisional): single clock `clk`, period 49.995 ns for
screening (50 ns for release claims), 50% duty, clock uncertainty 0.5 ns
(G2.05 config), input/output delay constraints deferred to the pad-level
characterization that is currently unavailable (REQ-020 limitation).

Corner policy: nom_typ_1p20V_25C primary; nom_slow_1p08V_125C and
nom_fast_1p32V_m40C as required supporting corners (setup on slow, hold on
fast). Exceptions: none unresolved — C128 post-route reports are clean on all
three corners; A32/B64 pre-route reports carry the flow-typical hold violations
(expected to be repaired by the same flow mechanism demonstrated on C128) and
B64 carries 11 slow-corner setup violations (recorded, not waived).

## 2. Provisional memory selection: 256-byte FF image store + 16B/16B FF data buffers

Basis:

- Capacity: every verified mapping for every candidate fits one 256-byte image
  (A32 max 240B, B64 max 176B, C128 16-row/128B-assembled programs); 16-byte
  TX/RX buffers cover the finite 1-16-byte transfer bound (G1 approval
  decision 1).
- Technology: flip-flop array, no SRAM macro. Rationale:
  - No SRAM macro is available/qualified in the current manual-PDK flow setup;
    introducing one is a macro-placement, antenna, and verification burden with
    no demonstrated benefit at 256 bytes.
    (This is an assumption recorded per G2.05 acceptance — "SRAM checks if
    used": not used, so not checked.)
  - The FF store is fully evidenced: standalone 256B FF record-fetch synthesis
    192,704 um^2 (record-fetch-20261030, 6x4); full C128 core with the store
    post-route 418,112 um^2 = 34.6% of the 8x4 core, inside the provisional 40%
    area objective, zero DRC, clean post-route STA.
  - Latency: 1-cycle read inside the fetch FSM (C128 measured 19 ticks/row
    fetch including FSM overhead at 20 MHz). No multi-cycle or asynchronous
    read assumptions.
- Rejection of alternatives:
  - 128-byte store: rejected — insufficient for the largest A32 mapping
    (240B) and for B64's 176B mappings; the 256B budget is the G1 temporary
    target and is met with margin.
  - SRAM-backed store: deferred to a G3+ optimization decision; no current area
    pressure (34.6% < 40%) and no demonstrated capability gap.

## 3. What this selection does NOT claim

- Not a release signoff: REQ-018 requires the release clock to be supported by
  post-route analysis in the official implementation flow; the C128 post-route
  evidence here is from the local LibreLane screening flow (same PDK family),
  to be re-confirmed on the frozen G2.07 architecture.
- No pad-level or silicon claims (REQ-020): clock and memory choices are
  internal; on-pad behavior depends on unavailable CMOS5L pad data.
- B64's slow-corner setup violations remain an open robustness question for that
  candidate; they do not affect the selected C128.
