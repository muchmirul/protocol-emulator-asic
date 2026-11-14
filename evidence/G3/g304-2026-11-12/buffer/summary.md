# buffer — 13/13 pass

| case | verdict | actual | problems |
|---|---|---|---|
| b01-tx0-rx0-arm | PASS | done=1 fault=0 reason=01 |  |
| b02-tx1-req-load | PASS | done=1 fault=0 reason=01 |  |
| b03-tx16-loop | PASS | done=1 fault=0 reason=01 |  |
| b04-tx17th-req-0x16 | PASS | done=0 fault=1 reason=16 |  |
| b05-txload-no-req | PASS | done=0 fault=1 reason=13 |  |
| b06-nbit7-to-8-legal | PASS | done=1 fault=0 reason=01 |  |
| b07-nbit8-shift-0x13 | PASS | done=0 fault=1 reason=13 |  |
| b08-rx-cap0-push-0x17 | PASS | done=0 fault=1 reason=17 |  |
| b09-rx-cap1-push1 | PASS | done=1 fault=0 reason=01 |  |
| b10-rx-cap16-push16 | PASS | done=1 fault=0 reason=01 |  |
| b11-rx-cap16-push17-0x17 | PASS | done=0 fault=1 reason=17 |  |
| b12-rx-push-nbit7-0x13 | PASS | done=0 fault=1 reason=13 |  |
| b13-rx-read-after-fault | PASS | done=0 fault=1 reason=18 |  |
