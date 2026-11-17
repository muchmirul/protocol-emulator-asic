# G4.04 builder synchronization

Changed only `evidence/G4/g404-switching-2026-11-17/tb/build_g404.py` in the repository.

## Changes
- s3 UART RX peer: explicit gap=0, bit=174, start_delay=300, matching authoritative timing.
- s4: use `corrupt_crc: true` without modifying BEGIN payload; preserve exact out-of-state WRITE payload; send bad START key C3/3D; observe READY flags 07; RECOVER, observe EMPTY, and load/arm anew before valid START; observe RUN flags 01. Match authoritative description and absence of timeout_s.
- s6: observe RUN flags 05 after BUSY_RUN; READRX [0,16] after STOP, before pin probe and STOPPED status.
- Preserve B class, reset-inclusive 41-frame s5, and explicit sticky-alert pin overrides.
- CLI accepts an optional output directory, so regeneration can be checked without writing authoritative JSONs.

## Validation
Command run from project root using native Python CLI:

`python3 evidence/G4/g404-switching-2026-11-17/tb/build_g404.py /tmp/g404-builder-check/`

Parsed generated JSON compared for semantic equality against all six current authoritative on-disk scenario specs: **6/6 equal** (s1, s2, s3, s4, s5, s6).

SHA-256 comparisons confirm all six authoritative JSON files unchanged. No report, checker, generator, or git changes/commands.
