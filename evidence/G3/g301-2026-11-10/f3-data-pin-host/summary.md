# f3-data-pin-host — 63/63 pass

| case | verdict | actual | problems |
|---|---|---|---|
| f3-byte-dir-nodrive-raw13 | PASS | done=0 fault=1 reason=13 |  |
| f3-byte-dir0-msb | PASS | done=1 fault=0 reason=01 |  |
| f3-byte-dir1-lsb | PASS | done=1 fault=0 reason=01 |  |
| f3-byte-lit-16row | PASS | done=1 fault=0 reason=01 |  |
| f3-byte-lit-lk1-raw13 | PASS | done=0 fault=1 reason=13 |  |
| f3-byte-lk0-collect-reject | PASS | assembler_reject |  |
| f3-byte-lk0-drive-reject | PASS | assembler_reject |  |
| f3-byte-lk0-nopush-reject | PASS | assembler_reject |  |
| f3-byte-nopush-raw13 | PASS | done=0 fault=1 reason=13 |  |
| f3-byte-pushrx-legal | PASS | done=1 fault=0 reason=01 |  |
| f3-byte-tx-16 | PASS | done=1 fault=0 reason=01 |  |
| f3-byte-tx-17th | PASS | done=0 fault=1 reason=16 |  |
| f3-calib-row1-tick | PASS | done=0 fault=1 reason=18 |  |
| f3-calib-row2-tick | PASS | done=0 fault=1 reason=18 |  |
| f3-calib-row3-tick | PASS | done=0 fault=1 reason=18 |  |
| f3-config-arm-before-seal | PASS | done=0 fault=1 reason=13 |  |
| f3-config-beginload-after-done | PASS | done=0 fault=0 reason=0 |  |
| f3-config-beginload-midrun | PASS | done=0 fault=1 reason=13 |  |
| f3-config-clear-restart | PASS | done=1 fault=0 reason=01 |  |
| f3-config-dual-cmd | PASS | done=0 fault=1 reason=13 |  |
| f3-config-imagewe-after-seal | PASS | done=0 fault=1 reason=13 |  |
| f3-config-legal-9step | PASS | done=1 fault=0 reason=01 |  |
| f3-config-start-before-seal | PASS | done=0 fault=1 reason=13 |  |
| f3-config-start-no-arm | PASS | done=0 fault=1 reason=13 |  |
| f3-config-start-policy-bad | PASS | done=0 fault=1 reason=15 |  |
| f3-config-stop-midrun | PASS | done=0 fault=0 reason=03 |  |
| f3-config-txwe-after-seal | PASS | done=0 fault=1 reason=13 |  |
| f3-drop-partial | PASS | done=1 fault=0 reason=01 |  |
| f3-gpio-all-high | PASS | done=1 fault=0 reason=01 |  |
| f3-gpio-all-low | PASS | done=1 fault=0 reason=01 |  |
| f3-gpio-release-p0 | PASS | done=1 fault=0 reason=01 |  |
| f3-gpio-release-p1 | PASS | done=1 fault=0 reason=01 |  |
| f3-gpio-release-p2 | PASS | done=1 fault=0 reason=01 |  |
| f3-gpio-release-p3 | PASS | done=1 fault=0 reason=01 |  |
| f3-gpio-release-p4 | PASS | done=1 fault=0 reason=01 |  |
| f3-gpio-release-p5 | PASS | done=1 fault=0 reason=01 |  |
| f3-gpio-release-p6 | PASS | done=1 fault=0 reason=01 |  |
| f3-gpio-release-p7 | PASS | done=1 fault=0 reason=01 |  |
| f3-phase-routecmd3-reject | PASS | assembler_reject |  |
| f3-pinpolicy-beyond-allow-spi0 | PASS | done=0 fault=1 reason=15 |  |
| f3-pinpolicy-high-on-od-i2c | PASS | done=0 fault=1 reason=15 |  |
| f3-route-active-mode0-reject | PASS | assembler_reject |  |
| f3-route-gpio-deactivates | PASS | done=1 fault=0 reason=01 |  |
| f3-route-mode1-continuous | PASS | done=1 fault=0 reason=01 |  |
| f3-route-mode2-od | PASS | done=1 fault=0 reason=01 |  |
| f3-route-mode3-reject | PASS | assembler_reject |  |
| f3-rxpush-full-17th | PASS | done=0 fault=1 reason=17 |  |
| f3-rxpush-space | PASS | done=1 fault=0 reason=01 |  |
| f3-simul-clear-fire | PASS | done=0 fault=0 reason=0 |  |
| f3-simul-end-stop | PASS | done=0 fault=0 reason=03 |  |
| f3-simul-hostcmd-fire | PASS | done=0 fault=1 reason=13 |  |
| f3-simul-reject-fire-control | PASS | done=1 fault=0 reason=01 |  |
| f3-simul-reject-fire | PASS | done=0 fault=1 reason=11 |  |
| f3-simul-stop-fire | PASS | done=0 fault=0 reason=03 |  |
| f3-simul-wait-limit-busy-same | PASS | done=0 fault=1 reason=12 |  |
| f3-simul-wait-limit-control | PASS | done=1 fault=0 reason=01 |  |
| f3-simul-wait-limit-same | PASS | done=0 fault=1 reason=11 |  |
| f3-txload-collect0 | PASS | done=1 fault=0 reason=01 |  |
| f3-txload-collect1 | PASS | done=1 fault=0 reason=01 |  |
| f3-txload-empty | PASS | done=0 fault=1 reason=16 |  |
| f3-txload-no-req | PASS | done=0 fault=1 reason=13 |  |
| f3-txreq-empty | PASS | done=0 fault=1 reason=16 |  |
| f3-txreq-nonempty | PASS | done=1 fault=0 reason=01 |  |
