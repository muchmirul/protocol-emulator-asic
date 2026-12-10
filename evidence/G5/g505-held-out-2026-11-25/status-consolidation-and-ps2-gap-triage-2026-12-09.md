# G5.05 held-out — status consolidation and PS/2 gap triage (records-only, 2026-12-09)

**Scope:** read-only consolidation of the G5.05 record set (2026-11-25 → 2026-12-03)
and triage of the three concrete gaps from the delegated owner review (2026-12-03)
of the PS/2 static feasibility study. No HDL, no native run, no synthesis, no gate
or status change, no publication. Evidence basis tip `490b364`.

## 1. Current state of the four candidates (consolidated)

| candidate | record | status |
|---|---|---|
| 1-Wire / DS18B20 (provisional selection 2026-11-25) | `ds18b20-preflight-2026-12-02/qualified-negative-2026-12-02.md` | **qualified-negative 2026-12-02** — structural: the ≥1 µs High recovery (TREC) between back-to-back write slots needs a third electrical period the B17 2-phase PHASE pair cannot express in budget (TREC = 0 after a write0 slot) |
| Microwire (first reselection primary) | `reselection-2026-12-02/candidate-analysis.md` | **excluded 2026-12-02** — pinned reference describes it as "a strict subset of SPI: half-duplex"; distinctness insufficient under REQ-024 |
| JTAG (corrected reselection primary) | `jtag-qualification-2026-12-02.md`, `jtag-first-failure-2026-12-02/`, `jtag-rowfit-audit-2026-12-03/`, `jtag-san52-single-run-2026-12-03/`, `jtag-corrected-review-2026-12-03/` | **qualified-negative 2026-12-03** (published vector FAIL; corrected vector PASS; row-fit and corrected-review records preserved) |
| **PS/2** (fallback) | `ps2-static-feasibility-2026-12-03/` (`5b95ee3`) + `advisor-qualified-review-2026-12-03.md` | **qualified (not approved) 2026-12-03** — three concrete gaps (below); binaries A `80c9057c…` / B `7f9d9252…`, corrected schedules, draft snapshots and replay preserved unchanged |

**Current state:** no qualified held-out candidate exists; PS/2 is the only
candidate with a near-qualified static study; the tracker's *Blocked* label is
consistent with the records.

## 2. Authoritative contract points re-read 2026-12-09

Pinned `ps2-gpio.c` (Linux, provenance in `ps2-static-feasibility-2026-12-03/sources/pinned-source-provenance.json`):
- **TX (host→device), L303–341:** data bits set per clocked edge (L317–318);
  parity set per clocked edge (L322–323); **stop = release the data line
  (L325–327)** — still a clocked edge of the state machine; **ACK = a clocked bit
  the host samples (L329–334, DATA Low = ACK, High = NACK)**. The device therefore
  clocks **11 edges** for a host TX byte: 8 data + parity + stop + ACK.
- **RX (device→host), L200–248:** start-Low check (L201–206), LSB-first capture
  (L208–219), odd-parity check (L220–227), **stop-High check (L229–234)**; the
  device clocks the frame; the host's only clock activity is the ACK pulse.

Frozen B17 core `g2_c128.sv` (freeze-manifest SHA-256
`1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253`, verified
on-disk 2026-12-09):
- **L83–84:** `start_policy_bad = (((initial_value|initial_oe|open_drain) & ~drive_allow) != 0) || ((initial_value & open_drain) != 0)` —
  i.e. start state may only drive pins inside `drive_allow`, and an
  open-drain pin may only start at value 0 (Low).
- WAIT re-arm, PHASE gate/origin/sample, route-mode-2 open-drain, SHIFT src
  semantics: as verified against the frozen RTL in the study's §2/§3.
- Note: the D07-v2 candidate core (`c36a5bef…`) is **not** the frozen core — it
  adds `framed_stop` logic. G5.05 requires the identical frozen B17 RTL, so any
  corrected schedule targets the frozen core (this triage reads the frozen file).

## 3. Triage of the three qualified gaps

**Gap 1 — A clocking not source-conformant.** Structural to the A v2 schedule:
the DUT (host) clocked the device→host frame and the modeled "host ACK pulse"
(A row 10) was not the real ACK transaction. Per the pinned RX path the *device*
clocks the frame and the host only (a) samples on clock edges and (b) drives the
single ACK clock pulse after the stop. **Fixable by reworking A to
WAIT-based clock-following** (DUT never drives CLK during the data frame):
start-Low check → 8 × [WAIT CLK Low, WAIT CLK High, SHIFT src=observed[1] dir=1
(LSB-first)] → RX_PUSH → parity bit → WAIT DATA High (stop, L229–234) → host ACK
pulse (CLK Low 100–200 µs, release) → END. Structural estimate **15–16 rows**
(within the 16-row cap; exact count in the rework phase). In-run parity
self-check remains the disclosed B17 architectural limit (parity verifiable by
the host after the run), unchanged.

**Gap 2 — B stop / clock-qualified ACK not verified.** The saved peer clocks
only nine edges and invents an ACK after DATA release. Per the pinned TX path
the device clocks 8 data + parity + stop + ACK (11 edges); the host releases the
line on the stop edge and samples the ACK on the ACK edge. **Fixable at
schedule level** for the selected byte 0xFF (parity = 1, so the parity wire
state *is* released-High and the stop edge needs no new drive): 8-bit loop
body → LIT_LOAD parity after the 8th rising edge (before the parity rising the
device samples) → one PHASE row [gate=2 stop rising][one device period][sample
DATA→flag F at the ACK rising][1 t] → BRANCH F==1 (ACK) : FAULT. Structural
estimate **15 rows** (within cap). The peer model must be extended to 11 clocked
edges with the ACK value driven by the peer.

**Gap 3 — B initial setup rejected / model mismatch.** **Confirmed as a report
error.** Reported `initial_value=0x02, initial_oe=0x02` fails `start_policy_bad`
on both clauses (open-drain-High start drive; and the start bit must be Low
anyway). The correct setup `initial_value=0x00, initial_oe=0x02,
drive_allow=0x02, open_drain=0x02` passes both clauses and produces the implicit
start (DATA driven Low at run start, per the pinned TX contract). The replay
model already used exactly this setup (per the review's own account), so the
modeled behavior was conformant and the report table misstated the setup. Fix =
correct the reported setup field to the value the model used.

## 4. Conclusion and owner decision points

All three gaps are fixable at the static (paper-only) level; none requires an
RTL change; both corrected schedules fit the 16-row envelope structurally
(A ≈ 15–16, B ≈ 15). PS/2 is the only remaining candidate in the scored pool
(the other three are excluded or qualified-negative).

1. **Authorize the corrected PS/2 static rework** — paper-only: corrected A/B
   schedules, peer extended to 11 clocked edges, model replay re-run, all six
   review properties re-verified against the frozen RTL + pinned contract.
   Under the 2026-11-25 blanket authorization of the G5.05 selection task;
   consistent with the review's "not advanced to HDL/native on this evidence".
2. **Ratify the held-out protocol selection** — owner decision per G4.07-D5.
   PS/2 (distinct, organizer-named, both directions) is the standing
   recommendation; if the owner prefers otherwise, no other candidate in the
   scored pool remains viable.
3. **If the rework is declined or fails:** the options are a REQ-028 stretch
   protocol (USB low-speed / 10 Mbit Ethernet — both already excluded as
   outside the 16-row envelope), a requirement redefinition, or a G5.05
   waiver — each with a direct G5.07 clause-2 consequence (no held-out result
   to check against the freeze).

## 5. Non-claims

Records-only. No HDL, native run, synthesis, STA, hardware, gate/status change,
or publication. The corrected row estimates are structural (from the verified
frozen-RTL semantics and the pinned contract), not an assembled image; the
rework phase must assemble the image, confirm the row/tick budget and re-run
the model replay before any "pass" claim.
