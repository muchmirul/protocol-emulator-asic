# B17 STATUS at normal completion — read-only review

**B17 can return RUN instead of DONE on two distinct dispatch edges.** On the edge that completes the core (C), its frozen response carries the old reason and ticks. On the next edge (C+1), it combines the old host state with the new core reason and final ticks. G1 requires DONE/COMPLETE and the final counts on both: `docs/interfaces.md` §5 (STATUS), `docs/reset-recovery.md` §3 (completion precedes dispatch). Live RUNNING differing from a genuinely earlier snapshot is allowed; it does not excuse either collision.

**Observed control.** `evidence/G5/g503-cdc-2026-11-21/arm-reload-backpressure/capture/edges.csv` has pre-edge and +1 ns settled rows. In the two normal runs C=6283 and 11791. Each pre-C tuple `(host state, RUNNING, done, reason, ticks)` is `(5,1,0,0,5048)`; post-C is `(5,0,1,1,5049)`; post-C+1 is `(6,0,1,1,5049)`. Consumed TX and initialized RX stay at 16. Neither edge had a STATUS dispatch. Requests 21/25 actually dispatch at C+10 (6293/11801); their accepted pad nibbles independently reconstruct the same late DONE reply below.

**Feasibility.** In independent alternatives move that valid `01 00 3e 2e` request earlier (on-wire nibbles `1 0 0 0 e 3 e 2`). Accept eight nibbles on D−7…D. Both runs have idle `H_READY=1`, no outstanding reply, and completed START response long before those windows. To compare D=C vs C+1 with the same first seven accepted edges C−7…C−1, withhold `H_VALID` for C before offering the eighth for C+1. STATUS is legal during RUN and after completion; no memory action, reset, STOP, deselect, timeout or force is involved. The earlier D=C−1 and later D=C+2 are separate controls, not consecutive requests on one link. Assume otherwise identical SPI stimulus and clock.

| D | Frozen B17 state / reason / ticks | Full B17 reply in wire-byte order (includes CRC, low byte first) | Basis |
|---|---|---|---|
| C−1 | RUN / NONE / 5047 | `81100015000000100010002184b71300000000932a` | analytical pre-completion control |
| C | RUN / NONE / 5048 | `81100015000000100010002184b8130000000090ef` | analytical: stale snapshot |
| C+1 | RUN / COMPLETE / 5049 | `81100015100000100010002184b91300000000bae4` | analytical: mixed snapshot; host remains RUN this edge, catches up at C+2 without another dispatch |
| C+2, C+10 | DONE / COMPLETE / 5049 | `81100016100000100010002184b91300000000f70c` | analytical after an unimpeded C+1 monitor; observed at C+10 only |

**Derivation.** `evidence/G5/glasgow-c3-planning/spi-loopback/sim/rtl/`: host SHA-256 `5d9b2903…`, core `1ff81bd5…`, both match the archived source hashes. `g2_c128.sv:32,367–391,410` updates terminal outputs and ticks by nonblocking assignment. `g303_nibble_host.sv:127–136,259–272,386–388,498–519,640–656` packs the pre-edge values, latches body and CRC once, and only promotes RUN to DONE on **non-dispatch** edges seeing registered `done && !running`. A reply already latched on C stays unchanged even as the monitor catches up at C+1. Ready/backpressure after dispatch cannot refresh these bytes. The immutable clean fields are flags=1, sticky reason=0, declared/accepted=256 each, and configured/used TX/RX counts=16 each. Byte 1 `10` and the bit-packed result are B17's actual format, **not** G1's byte layout; under G1's literal LEN/field layout the terminal reply would be `811100060101000001000110101010b9130000b1d7`.

This is source and saved-trace analysis, not an observed collision, test run, physical result, or gate closure. No repo, constants, or tracker changes.
