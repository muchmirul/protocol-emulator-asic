# Tiny Tapeout CMOS5L precheck setup

## Ready invocation

```bash
bash /home/dev/protocol-emulator-asic/evidence/G0/physical-2026-10-14/precheck-setup/run-precheck-reference.sh /absolute/path/<info.yaml-top_module>.gds
```

Supply one GDS/OAS absolute path under `/home/dev`, matching its ancestral info.yaml top_module, with same-stem LEF adjacent or in ../lef. No precheck has been run by setup agent.

## Execution and provenance

- Dedicated host venv: `/home/dev/opt/asic-tools/precheck-protocol-emulator-asic-venv`; Python 3.11.16, exact official requirements. Main project .venv untouched.
- Official tt source revision: d66cf179e7bc4d296362ab7e2e3b344dc3c4f665. Byte-identical copied precheck tree: `/home/dev/protocol-emulator-asic/evidence/G0/physical-2026-10-14/precheck-setup/reference-work/precheck`; source hashes saved. Pinned tt untouched.
- PDK `/home/dev/opt/asic-tools/pdk`, action-pinned 2bbec755dc67ca3db0261c3d6163e15735d66710. PDK repair by parent is outside setup agent ownership.
- Nix native install was not performed: /nix absent; root 0755 prevents creation. Official installer requires sudo `mkdir -m 0755 /nix && chown dev /nix`. No sudo/passwords, host chmod/chown, or shell profile changes.
- Container `tt-precheck-protocol-emulator-asic-20261014` from existing LibreLane image holds Nix 2.34.7. `nix-build --no-out-link` imports unchanged official default.nix/nixpkgs cee01fe2c16da2d972b56c595d96b53fdd8ecc3f. Build succeeded in 667.1s.
- Validated pinned command binaries: KLayout 0.30.4 and Magic 8.3.568 (wrapper-validate.log). Stock image 0.30.9/8.3.674 is NOT used, NOT equivalent.
- Split host/container execution is not native nix-shell CI execution: host Python invokes dedicated wrappers for pinned CLI binaries, with same absolute mounts, working dir, PDK env. Docker entrypoint briefly uses its internal Python to drop supplementary groups and uid/gid to 1000 before exec, leaving host permissions unchanged and avoiding root-owned reports. `docker exec --user` itself failed OCI etc/group lookup, so internal privilege drop used instead.
- /home/dev is read-only in container except setup evidence directory. Keep container alive until precheck done; it contains prepared Nix store.
- Reports: `/home/dev/protocol-emulator-asic/evidence/G0/physical-2026-10-14/precheck-setup/reference-work/precheck/reports`. Temp files: `/home/dev/protocol-emulator-asic/evidence/G0/physical-2026-10-14/precheck-setup/tmp` (shared for OAS conversion).
- Constants/design unchanged. This setup is not evidence of passed precheck or signoff.

## Verification

- host-python-validate.log: Python dependencies import successfully.
- wrapper-validate.log: exact tool versions through runner wrappers.
- nix-build-container.log: completed pinned build.
- source hashes and original default.nix/requirements/action files saved alongside logs.
