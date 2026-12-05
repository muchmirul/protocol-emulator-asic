# G5.04 Gap A — clock-stretch check (REQ-011/016), first batch: legacy absolute-timeout characterization

Date (UTC): 2026-12-05
Authority: owner "solve it" (2026-12-04); in-flight record `0e380c6`. Envelope: 20 s wall /
512 MiB per native invocation (`flock -n` + `timeout -k 5 20` + `ulimit -v 524288`), per
recorded scope (advisor scope decision 2026-12-05: no limit changes). No RTL/freeze change,
no gate change, no publication.

## Disposition (advisor review, 2026-12-05)

Per the G5 worker handoff, Gap A requires an **independent per-wait counter oracle: exact
22,000-edge expiry** (release-relative), with legal NACK recovery and combined/stretch
timing under qualified pad assumptions; "the retained absolute timeout is not a per-wait
bound." The advisor independently reviewed this first batch (2026-12-05) and ruled it
**legacy absolute-timeout control/characterization, not Gap A acceptance**:

- 6/6 RTL hashes independently matched to frozen B17; staged scenario inputs matched
  (only VCD destination changed); both generated benches and checker verdicts replay
  byte-for-byte on copies, without HDL.
- GA1 saved VCD cross-check: SCL controller OE[0] drops at 79,925 ns while the peer
  still holds SCL low; ALERT rises and RUNNING drops at 5,053,075 ns — exactly 99,463
  periods at 50 ns, consistent with WAITEND reason 0x11 at absolute RUN tick 100,000.
- GA2 is a control for the legacy image, not an in-bound control for 22,000.

The release-relative 22,000-edge per-wait expiry check **remains in flight under
`0e380c6`** (no duplicate job, no new grant). First outcomes below are preserved
unchanged as local records.

## First batch (first attempt per scenario is the record; no retries)

| scenario | image | stretch | result |
|---|---|---|---|
| GA1 `ga1-stretch-timeout-200000` | retained 208 B/13-row h2 image (LIMITABS 100000) | 200000 (> absolute limit) | PASS — checker-asserted fault |
| GA2 `ga2-control-h2-stretch-legal-90000` | retained h2 image (byte-identical to git HEAD) | 90000 (legal) | PASS — normal completion |

GA1 WAITEND (recorded): `run wt=100002 running=0 done=0 fault=1 ticks=100000 tx=1 rx=0
reason=11` — byte-for-byte the G4.03 `s7-i2c-stretch-to` recorded WAITEND and the
G4.05 `recon-i2c-stretch-to` EXACT terminal (100000). Checker: 21 frames, 1 run,
0 bad CRC, 0 errors; post-STOP pins released (oe=0), alert latched (1).
GA2 WAITEND (recorded): `done=1 fault=0 ticks=91021 tx=2 rx=0 reason=01` — identical to
the retained h2-i2c-stretch-90000 recorded expectation.

Both sims fit the envelope with margin (7.73 s / 6.50 s wall; compile rc 0).

## Provenance

- RTL: 6 B17 files under `evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/`,
  6/6 SHA-256 match the G4.07 freeze manifest (`provenance.json`).
- Checker: canonical `tb/check_g501.py` (named independent checker), SHA-256 in
  `provenance.json`.
- Scenarios: `scenarios/ga1-stretch-timeout-200000.json` (SHA-256 in `provenance.json`);
  GA2 ran the retained G5.01 scenario byte-identical to git HEAD (verified).
- First-attempt outputs: `attempt-1/<scenario>/` (scenario.json, tb.sv, sim.vvp,
  compile.log/stderr, native.log/stderr, trace.vcd, verdict.json, run-record.txt).
- Batch: `batch-summary.json` (per-phase rc/wall).

## Explicit limits of this batch

- Characterizes the retained image's **absolute** LIMITABS 100000 timeout on frozen B17;
  it does not establish the 22,000-edge per-wait (release-relative) bound (Gap A
  acceptance).
- NACK recovery, combined/stretch timing under qualified pad assumptions, and
  assembly-specific electrical (SDA/SCL voltage-crossing) timing are out of scope here
  (G5.03 holds the electrical-timing evidence question).
- No G5.01 acceptance content; no G6/G7.06 content.

## Next (in flight under 0e380c6)

Release-relative 22,000-edge per-wait expiry check: image variant with the 22,000 bound
at the SCL-release wait, out-of-bound stretch (fault asserted at exactly entry + 22,000,
reason 0x11) plus an in-bound stretch < 22,000 (normal completion, no spurious expiry);
oracle pins exact image, phase entry, OE release, sampled SCL, and terminal fault.
