# Owner review guide (approval pending)

Start with `timing.session.json` in combined ChipSim view. It is actual recorded
HDL replay, paused on a settled edge, not a hand-generated waveform or live chip.

Press **C** to advance one settled clock edge:
- Edge1: row0 fetched; no issue/effect, pipeline empty.
- Edge2: issue=1, action OUT_IMM, p0=1; output still00/OE0.
- Edge3: p0=0,p1=1; still00/OE0. No same-edge bypass.
- Edge4: effect=1, output=A5/OE1. Exactly two cycles after issue2.

Then open `memory.session.json` (H -> Open debug recording / debug session).
- Edge4: memory idle before request.
- Edge5: READ2 accepted -> WAIT1.
- Edge6: WAIT2, no valid response.
- Edge7: RESPONSE, validA5; dst still00.
- Edge8: held validA5; no implicit consumption.
- Edge9: TAKE -> dstA5, response invalid.

All values are after the selected recorded event; marker is edge+1ns. Read the
next-edge issue controls from model old-state timing, not from a within-edge
source assignment order. `effect_valid` matters even when writing the same A5
again atedge14, so pin value alone is insufficient.

Review questions: Is this the hardware-reflecting programming style you want?
Are explicit table load/fetch/hold edges and issue-to-effect endpoints clear?
Are memory request/response/consume semantics clear? The capacities/latencies
are examples only. No approval has been recorded for this proposal yet.
