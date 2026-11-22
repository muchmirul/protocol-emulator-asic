# D07 host-visible regression

One command runs ten tests using only the digital pins on `tt_um_g3_c128_256`. On candidate `27a4448`, **six failures reproduce the four known defects; four controls pass**. These are not six new defects. The process exits **1**, not 0. [Per-case logs and source hashes](baseline-run/summary.json).

From the repository root on Linux (Python 3, Icarus Verilog 12.0 and vvp on PATH):

```sh
python3 evidence/G5/d07-candidate-v1/wire-regression/run.py candidates/d07-v1/src /tmp/d07-wire-result-new
```

Use a new output directory on every run. To retest a separately authorized candidate, replace only `candidates/d07-v1/src` with its directory of seven source files. The runner compiles once, runs each case in a separate simulator process, checks all ten even after an assertion fails, and returns zero only if compilation and all ten simulations exit zero. No test drives internal registers or reads internal state. CRCs on replies are checked independently of the DUT. The wrapper, file names and packed STATUS layout are those of D07; changing that interface would require explicit review, not changing expectations just to make tests pass.

| Test(s) | Observed on v1 | Expected on a corrected compatible candidate |
|---|---|---|
| 17-byte image, entries 0 and 16 | COMMIT returned OK in both cases | Reject the incomplete record, never report a disposable load as successful. The test accepts early range rejection or a state-permitted semantic COMMIT rejection (FAULT, reason 19). For entry 16 it also accepts BAD_ENTRY. These code choices are test policy pending owner disposition. |
| Aligned image with out-of-range successor | FAULT 14, pins released, image still advertised valid | Preserve the fault reason and clear image-valid and arm. Refuse stale START. |
| Incomplete image; full image with bad image CRC | Replies/sticky errors were 07 and 08, but execution reason was 00 | Preserve specific host errors; report LOAD_INVALID (19) for both. |
| RECOVER after a completed 16-byte SPI loopback | Old read rejected, but EMPTY reported 16 TX bytes and RX capacity 16 | Old read rejected, both counts zero. |
| Four controls | All passed | Valid entry runs to END; malformed COMMIT payload does not create a semantic fault; overflow preserves the 15-byte SPI prefix and refuses the next byte; a fresh load can run after RECOVER. |

Evidence is restricted to this public digital behavior; it does not establish internal memory erasure, revoked core permission under every sequence, G1 byte-layout compatibility, pad timing, or a passing G5 gate. Use alongside the existing [directed internal checks and owner decision](../rx-overflow-prefix/owner-decision.md), not in place of them. [Static oracle review](oracle-review.md) is not an independent simulation. No RTL, product constants or frozen files changed.
