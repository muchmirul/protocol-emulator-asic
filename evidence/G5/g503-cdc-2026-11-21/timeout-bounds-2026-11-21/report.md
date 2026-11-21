# G5.03 follow-up — Host timeout and core watchdog evidence

**G503-20261121-host-timeout-boundary · 2026-11-21T03:45:07Z · OPEN.** Frozen B17 `57c21a7`; no RTL, constants, product artifacts or gate dispositions changed. Baseline inputs verified against the committed freeze manifest: all seven active sources matched. This is digital simulation and source review under a running ideal clock. It does not qualify the package, external controller timing, or silicon.

## Host no-progress edge (new integrated replay)

`g303_nibble_host.sv:449–462`: an accepted request or response nibble has priority and zeros `np_cnt`. For a partial frame or an active response without acceptance, on eligible edge k (counting after the last acceptance or dispatch) the previous count is k−1. The saturating check at 65,535 therefore blocks the link at exactly edge 65,536, not edge 65,535. An idle link is not eligible. At 20 MHz this is 3.2768 ms nominal. The host must meet setup/hold and the clock must continue; time outside clocked operation is not bounded.

| Directed test | Observed |
|---|---|
| No request or response | Idle ready held after 65,537 extra edges. |
| Partial DISCOVER request | Ready at +65,535; a nibble accepted at +65,536 takes precedence. With no further acceptance, the parser blocks at +65,536 from that nibble and ignores attempted traffic. Physical STOP restores framing; a new DISCOVER successfully completes. |
| DISCOVER response under full backpressure | Valid at +65,535; response nibble accepted at +65,536 resets timer. With no further acceptance, the link blocks at +65,536 from that nibble. |
| Successful START response, last nibble withheld | START_PENDING through +65,535; on +65,536 link blocks, state goes to STOPPED, image/arm invalidated, and RUN/OE remain low. Late response acceptance cannot restart it. The same loaded image with a drained response enters RUN and drives P0. |

See [bench](tb_timeout.sv), [replay](timeout-replay.log), and [source receipt](source-receipt.json). Checks sample after nonblocking updates, use both the B17 top-level handshake and selected internal states, and do not force internal state. The bench generates legal request CRCs; it does not independently verify response CRC. It does not cover all opcodes, pause durations during variable action-engine service, or arbitrary simultaneous reset/STOP. Restoring framing with STOP is not evidence for same-edge OE during a running program; D07 stays open.

### Offline reproduction (Icarus 12.0, Python 3.12)

From the repo root, with the original frozen sources present at the paths in the freeze manifest; `scratch` must be an empty or disposable directory:

```sh
scratch=$(mktemp -d)
case_dir=evidence/G5/g503-cdc-2026-11-21/timeout-bounds-2026-11-21
python3 -B "$case_dir/run_timeout.py" "$scratch" > "$scratch/sources.txt"
timeout 15s prlimit --as=536870912 -- iverilog -g2012 -s tb_timeout \
  -I "$scratch" -o "$scratch/tb_timeout.vvp" "$case_dir/tb_timeout.sv" $(cat "$scratch/sources.txt")
timeout 20s prlimit --as=536870912 -- vvp "$scratch/tb_timeout.vvp"
```

## Core RUN watchdog (qualified legacy evidence)

**G503-20261121-watchdog-lineage.** The five C128 source SHA-256 values in the G2 native C watchdog attempt exactly match the B17 core/fetch/decode/payload/pin closure. Its producer manifest SHA-256 matches the later G2 v10 validator's binding. The retained native run reports 2,000,000 RUN edges and no earlier terminal. The accepted v10 independent check joined the full clock/public VCD calendar and 325 paired landmarks; its every-RUN-edge state assertions are the native producer's receipts, not independent full-state checking. The retained safety supplement places terminal at tick 2,000,000 with no accepted lower-priority work on that edge. The initial VCD rejection and later legacy-case selection failure remain in the historical G2 record. No old waveform or test was regenerated here.

The RTL gives a corresponding core-local argument: `run_ticks` initializes to zero at `start_accept`; `Now=run_ticks+1` on subsequent RUN edges. The 2,000,000 compare is before 21-bit wrap, with reason `0x10`; `clear_execution` and core STOP remain higher priority, reject precedes END (`g2_c128.sv:361–395`). This inherits the G2 witness for the identical core, not a full B17 boundary replay or forced END-versus-watchdog test, and says nothing about pad clocks or undocumented host promises. See the source receipt for the precise G2 paths/hashes.

**Still open:** integrated full watchdog and same-edge collision witness if needed; crossing assumptions; workload/peer bounds (including fixture-specific I²C stretch/acquisition versus the 22,000-edge project target); D07 reset/deselect/STOP and ready timing. No G5.03 closure requested.
