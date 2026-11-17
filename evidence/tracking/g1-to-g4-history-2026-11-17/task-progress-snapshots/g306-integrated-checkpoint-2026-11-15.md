# G3.06 progress log (durability)

- [x] 2026-11-15: flow project built at
      /home/dev/protocol-emulator-asic-g3-physical/g306-integrated-20261115/c128
      (tt_um_g3_c128_256 top, B15 RTL, 8x4, DIE_AREA 0 0 1724.16 710.64,
      20002000 Hz; configs at project root; LibreLane 3.1.0.dev3 pinned
      image, --manual-pdk -p ihp-sg13cmos5l; launch via owner run-tool.sh)
- [x] LibreLane CLI lessons (3.1.0.dev3): no --run-dir/--force-run-dir
      options (use --run-tag + --overwrite); run dir created relative to
      the config file directory; --manual-pdk required for ihp-sg13cmos5l
      (no volare/ciel family match); config files are positional args.
- [x] First yosys failure: g303_nibble_host.sv CRC for-loop bound not
      constant -> B15 applied (i < 31 + byte gating), G3.03 suite
      re-verified 19/19 PASS (out-b15/), G3.03 records updated.
- [x] phys-01 run: steps 1..72 complete, flow errors 0 (~3 h wall).
- [x] Results: DRC 0 (route + magic), LVS 0, antenna 0, power-grid 0;
      setup WNS +27.76/+18.90/+3.62 ns, hold WNS +0.145/+0.457/+1.022
      (fast/typ/slow), 0 setup/hold/cap violations; slew 7 (nom_slow);
      stdcell 54,534 / 835,306 um^2 = 69.1% core utilization; power
      8.42 mW; wirelength 1,969,575 um.
- [x] Pass criteria: 1a MET, 1b NOT MET (69.1% vs 40% provisional
      objective), 2a/2b MET, 2c NOT MET minor (7 slew slow), 3 MET,
      4 MET (delta table). Corrective decisions CD-1/CD-2 recorded in
      checkpoint-report.md (retire 40% objective, 8x4 fit is binding;
      slew -> G4 target). No architecture reopen.
- [x] input-manifest.json + reports/ + manifest.sha256.
- NEXT (parent): work-log update + commit; Notion G3.06 page update
  (results + CD-1/CD-2 + owner sign-off routing).
