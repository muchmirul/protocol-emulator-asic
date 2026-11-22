# D07 candidate: G4.04 switching and recovery matrix

Candidate `27a4448` passes the six archived G4.04 scenarios on the unchanged B17 scenario checker (evidence only). This replay adds **five cases, 550 host frames and 22 run terminals**; s1 is prior evidence on the same candidate, not a new run. All seven candidate files matched the recorded SHA-256s. No RTL, test expectations, hardware constants or frozen evidence changed.

| Case | Frames | Run terminals | Result |
|---|---:|---:|---|
| s1 Forward: UART → SPI → I²C | 70 | 3 | Prior PASS ([log](../switch-s1-native.log)) |
| s2 Reverse: I²C → SPI → UART | 70 | 3 | [PASS](s2-reverse-sweep/check.log) |
| s3 Full sweep incl. bus stretch fault and recovery | 332 | 15 | [PASS](s3-full-baseline/check.log) |
| s4 Invalid requests, bad key, clean reload | 56 | 1 | [PASS](s4-invalid-requests/check.log) |
| s5 Reset or STOP during load, incomplete commit, clean reload | 41 | 1 | [PASS](s5-interrupted-loads/check.log) |
| s6 Busy commands during a run, readback and second run | 51 | 2 | [PASS](s6-busy-run/check.log) |
| **Combined** | **620** | **25** | **6/6, zero response CRC failures** |

The six archives are the B17 version, not the earlier B16 matrix. Checks include per-frame status and budget, terminal reason/ticks/TX/RX, selected peer bytes and STATUS snapshots. To check what a PASS alone might miss, we compared all 620 normalized `FRAME` log records with their B17 counterparts. 592 matched exactly. The other 28 are STATUS responses; their differences fall only in terminal reason and sticky-error reason. The candidate records HOST_STOP (03) instead of the prior END reason after STOP; clearing a sticky error now also zeros its reason. Some replies differ in both fields. No other response bits changed in these records. [Manifest](run-artifacts.json) lists every delta, exact hashes, commands and exit codes.

Each simulation used one host-module instance with clocked behavioral peers. Icarus 12.0, nominal 50 ns clock; 20 s and 512 MiB per invocation, serial. Scratch benches differed only by removal of one waveform-dump line. No candidate waveform or external-pad timing check is claimed. The unchanged checker read the full native log. The selected G5.01 adversarial fixtures and remaining exceptional/bounds tests are distinct work; no implication of exhaustive coverage, mapped timing, G4/G5 acceptance or promotion. No tag or remote changes.
