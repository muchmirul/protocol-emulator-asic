# pins — 5/9 pass

| case | verdict | actual | problems |
|---|---|---|---|
| p01-reset-released | PASS | done=0 fault=0 reason=0 |  |
| p02-run-entry-rt0 | PASS | done=1 fault=0 reason=01 |  |
| p03-run-entry-rt1 | PASS | done=1 fault=0 reason=01 |  |
| p04-pre-run-policy-0x15 | PASS | done=0 fault=1 reason=15 |  |
| p05-fault-route-mode1 | FAIL | done=0 fault=1 reason=18 | probe: want 2 got 1 |
| p06-fault-route-mode2 | FAIL | done=0 fault=1 reason=18 | probe: want 2 got 1 |
| p07-gpio-allhigh-fault | FAIL | done=0 fault=1 reason=18 | probe: want 2 got 1 |
| p08-gpio-mixed-fault | FAIL | done=0 fault=1 reason=18 | probe: want 2 got 1; probe[pin_oe]: want 0f got ff; probe[raw]: want ff got 0f |
| p09-rerun-noresidue | PASS | done=1 fault=0 reason=01 |  |
