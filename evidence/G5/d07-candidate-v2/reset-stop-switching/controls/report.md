# Reset, deselect and STOP on the local D07-v2 candidate

Three unchanged D07-v1 benches passed on all seven hash-verified D07-v2 sources (`ffe5f64`). All transcripts, including simulation finish times, matched the v1 references after removing only the host-specific path preceding each testbench line number. These are digital simulations of the wrapper, not installed pad or silicon tests.

- `reset_tb`: four stopped-clock reset/deselect sequences started with P0 driven. During a 1,000 ns pause with zero clock edges, OE went to zero. Reselection without a valid selected reset did not resume the old run. After a valid selected reset the host was ready and EMPTY on edge 3; a fresh load and START drove again.
- `edge_tb`: the first sampled physical STOP suppressed drive; the partial indication persisted, and ready returned after the first sampled low. This does not claim asynchronous physical STOP.
- `stop_tb`: all eight groups passed, including a loader write, pending START, GPIO update, receive-byte commit, END and overflow, malformed framed STOP and a valid framed STOP. At a collision, physical STOP won over overflow (reason 03); valid framed STOP returned OK but left the new overflow fault (17). No disabled guard or modified DUT was used.

From this directory run `python3 -B run.py /tmp/new-v2-stop-controls` (fresh output path). [Results and source/bench hashes](captures/results.json), [stopped-clock transcript](captures/reset_tb-run.log), [first-edge STOP](captures/edge_tb-run.log), [eight groups](captures/stop_tb-run.log). Separate native invocations, 20 s / 512 MiB, 20 MHz. No clock, watchdog, pad mapping or other design constant changed, and no gate or new freeze is implied.
