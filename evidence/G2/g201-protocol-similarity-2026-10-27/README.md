# G2.01 — protocol similarity evidence, 2026-10-27

Read [report.md](report.md) for the cross-protocol connection comparison and
measured results. Actual fixtures/manifests/runs and portable ChipSim combined
sessions: `../../../examples/g2-protocol-similarity/`.

- `check-native-traces.py`: independent parent pin decoding/timing/ownership checks.
- `independent-trace-results.json`: measured results from the selected native runs.
- `final-native-metadata.json`: complete status, source identity and capture bounds.
- `source-review.md`: independent bounded source/scope audit, findings retained.
- `review-disposition.md`: corrections and limits applied after that audit.
- `elaborated-connection-review.json`: selected native structural connection edges.
- `*-combined-final.txt`, `i2c-stretch-combined-final.png`: native combined review.
- `checks.json`, `source-manifest.json`: preservation/source/evidence identities.

Reproduce checks from the repository root (choose a fresh output):

```sh
.venv/bin/python evidence/G2/g201-protocol-similarity-2026-10-27/check-native-traces.py examples/g2-protocol-similarity /tmp/g201-recheck.json
```

Run a fresh native fixture, for example:

```sh
chipsim hdl run examples/g2-protocol-similarity/spi/mode0.project.json --out /tmp/g201-spi-mode0-fresh
chipsim --hdl-debug examples/g2-protocol-similarity/i2c-stretch.session.json
```

All failed/partial attempts remain in study `runs/`. No architecture, common
hardware, G1 pass, G2 acceptance, formal/physical or human approval is claimed.
No approved G1/active source/configuration constants changed. Work is local/private.
