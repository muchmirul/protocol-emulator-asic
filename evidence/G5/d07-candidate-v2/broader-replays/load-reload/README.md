# D07-v2 load, entry, COMMIT, and two-session SPI recovery

**25/25 directed simulations passed; 6/6 compiles passed.** Inputs are the seven candidate files in `candidates/d07-v2/src` from `ffe5f64e50abe89df5508f5fe8ece600c89cee1c`. Their SHA-256 hashes were checked against `evidence/G5/d07-candidate-v2/candidate-source-sha256.json`. This is a local digital result, not a physical result or promotion. No RTL, protocol constants, repository files or old fixtures were changed.

| Checks | Result |
|---|---|
| Strict immediate rejection from fresh EMPTY | Length/entry `0/0`, `17/0`, `17/16`, `257/0` each returned RANGE/05 from BEGIN; `32/32`, `32/15` each returned BAD_ENTRY/09. In each trial 94 rising edges from before BEGIN through STATUS showed no load metadata change, no shadow write enable, no core commands, fetch, RUN or OE. CRC-checked STATUS showed EMPTY, expected sticky, no execution reason or counts. |
| Last complete entry | `16/0`, `32/16`, `256/240`: 16 byte addresses in order starting at the selected entry, exactly one accepted fetch, 19 RUN cycles, no OE, DONE/01. |
| Original V1 image and write | Four image cases: legacy reject-code checks, row-16 positive END, address fault/14, legal GPIO control. Extra byte beyond a 256-byte image returned RANGE, no core WE, unchanged first/last storage sentinels. Case 4 of the V1 image bench intentionally not run: its late-reject expectation is not the v2 contract. |
| COMMIT priority (7 cases) | CRC/length/state rejected with `03/02/04`, no 19. Incomplete + wrong image CRC gave 07, while complete + wrong image CRC gave 08; each had matching sticky, FAULT/19, no grant or work. Clean COMMIT led to ARM/START→END/01. Prior sticky 02 gave 04 without overwriting 02 or generating 19. |
| Clean recovery (2 cases) | After cap-15 FAULT/17 and cap-16 DONE/01, RECOVER OK, packed EMPTY with zero counts; subsequent old READ_RX got 04, no result bytes or read strobe. |
| Fresh TX after clean RECOVER (2 cases) | Each trial had a single reset, then two full 256-byte uploads of the same SPI instruction image. Old TX was `00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d d2`. Old RX returned the first 15 bytes in the FAULT trial or all 16 in the DONE trial. RECOVER gave exactly STATUS `0x1`, no host/core grant or valid counts. No second reset or intervening sticky poisoning request. Following a fresh BEGIN, 256 core image writes, COMMIT, ARM with new TX, and START, both trials returned `60 61 62 63 64 65 66 67 68 69 6a 6b 6c 6d 6e 6f` on READ_RX, with 16 ordered commits, 16 RAM reads and DONE/01. No old byte occurs anywhere in the new set. |

**Provenance.** The first four bench entries in `results/manifest.json` point to the original V1 tests; no porting edits. `wire_helpers.svh` copies the pad wiring, saved request frames, and independent CRC and nibble tasks from the V1 `rx-overflow-prefix/clean-recovery/clean_recovery_tb.sv`; its saved SPI image and frame provenance traces to V1 `stop_tb.sv`. `strict_image_tb.sv` uses the legal END-row encoding from v2 `address-bounds/bounds_tb.sv`, with row addresses, lengths, frame CRCs and image CRC generated in the bench. `fresh_tx_tb.sv` reuses the V1 SPI pad loopback (P1 MOSI to P2 MISO). Both new benches drive only pads. Internal controls, counts and data are passive samples; there is no forced state, RAM initialization, erasure requirement or SPI peer timing claim. STATUS uses the candidate's packed layout.

**Reproduce** (Python 3, Icarus, Linux flock and address-space limits). Run from this directory, or copy the four runner/bench files together. Pass a fresh output directory, not retained results. Use the same lock path as any concurrent native verification work.

```sh
python3 -B run.py "$REPO" "$NEW_OUTPUT" --lock "$SHARED_NATIVE_LOCK"
```

The runner serializes every Icarus compile and `vvp` invocation with an exclusive flock, 20 s timeout, and 512 MiB `RLIMIT_AS`. The original lock was `/tmp/d07-v2-broader-a1r232ca/native.lock`. The complete command line, source/bench/runner hashes, exit codes and log hashes are in `results/manifest.json`. All compile and simulation logs are retained, including empty compile logs. **No failing native attempts or timeouts.** Broader address/prefix checks, STOP/reset/switching checks and release decisions are outside this report.
