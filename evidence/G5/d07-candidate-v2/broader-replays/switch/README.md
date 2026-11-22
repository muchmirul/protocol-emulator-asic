# D07-v2: six legacy switching fixtures

**6/6 passed in fresh native simulations** of the seven SHA-256-verified candidate files at `ffe5f64e50abe89df5508f5fe8ece600c89cee1c`. The comparison is to D07-v1, not B17. The v1 reference for s1 is `switch-s1-native.log`; s2–s6 use `g404-replay/<case>/native.log`. The unchanged archived G4.04 checker passed separately in each case.

| Fixture | Responses with good CRC | Terminals | Released-pin probes | Changed FRAME lines vs v1 |
|---|---:|---:|---:|---:|
| s1 Forward: UART → SPI → I²C | 70 | 3 | 3 | 0 |
| s2 Reverse: I²C → SPI → UART | 70 | 3 | 3 | 0 |
| s3 Full protocol sweep incl. stretch fault and recovery | 332 | 15 | 16 | 1 |
| s4 Invalid host requests then reload | 56 | 1 | 4 | 1 |
| s5 Interrupted loads and incomplete COMMIT | 41 | 1 | 5 | 1 |
| s6 Busy-run requests and second protocol | 51 | 2 | 2 | 0 |
| **Total** | **620** | **25** | **33** | **3** |

All three wire changes were expected. At s3 #243, RECOVER now reports armed TX=0 instead of 2 after the I²C stretch fault (reason 11, tick 100000). At s4 #32, RECOVER now reports armed TX/RX=0/0 instead of 16/16 after the bad start key. At s5 #15, after the incomplete COMMIT at #14, terminal reason is now LOAD_INVALID/19 instead of 00; FAULT state and sticky INCOMPLETE/07 remain intact. All other bits of these STATUS replies and **617 complete FRAME records** match v1. The only changes to internal RESPEND lines are the same fields across 41 snapshots until the next ARM or RECOVER.

**What was checked.** One DUT instance per scenario; archived request stream, protocol programs, clock, peers, timing, stimulus and expected statuses were unchanged. A scratch bench omitted its single dump line and added one passive `$display` per received frame. It records the response opcode and the two received CRC bytes; the original FRAME print records status, length and payload. Independent Python `binascii.crc_hqx(..., 0xffff)` recomputed every response CRC, checked its opcode against the request, and checked all packed request constants against the scenario. The only deliberately bad request CRC was s4 #2; its error response had a good CRC. All 2,554 ordered legacy events outside FRAME, RESPEND and the simulator's source-location footer matched v1 exactly, including every terminal, budget, peer byte and probe. The checker also compared terminal ticks, reason and TX/RX to the archived per-protocol references. These are sampled digital behavioral-peer results, not a pad-timing, exhaustive, or silicon claim.

**Reproduce.** Requires Linux with `flock`, `prlimit`, GNU `timeout`, Python 3, Git and Icarus (`iverilog`/`vvp`, tested 12.0). Set `REPO` to a local checkout containing the hash-pinned inputs and candidate commit. Run from this directory with a *new* output path. Set `LOCK` to the identical host-wide lock path across all workers. Both preparation and simulation are serial; the 20 s wall timeout begins after the lock acquisition and covers the entire per-case native job, including compilation. Each process inherits a hard and soft 512 MiB address-space limit. s3 used 19.74 s in `vvp`; a slower machine may time out, which is a non-PASS, not grounds to drop the limit.

```sh
REPO=/path/to/protocol-emulator-asic-qwen
LOCK=/tmp/d07-v2-broader-a1r232ca/native.lock   # actual shared lock for this run
python3 -B replay.py "$REPO" /tmp/new-d07-switch --lock "$LOCK"
# Recheck the captured bytes without another simulation:
python3 -B audit.py "$REPO" results
sha256sum -c manifest.sha256
```

`inputs.json` pins all seven RTL files, both original checker scripts, all six stimulus/bench pairs, all six v1 reference logs and the prior manifests. `results/summary.json` gives exact deltas and all terminal records; `results/jobs.json`, `results/environment.json` and the six case folders contain native commands, versions, statuses, hashes and full logs. `audit.log` is the successful independent audit of the six fresh captures. Native/checker runs completed before the independent script was ready, so the audit was invoked as the separate command above. There were no RTL or repository changes, alternate stimuli, timeout extensions, or hardware constant changes.
