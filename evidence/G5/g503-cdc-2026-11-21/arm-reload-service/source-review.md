# B17 full-reload ARM_DATA oracle — static RTL, not a measurement

`T` is the rising edge sampling the final request nibble (`disp_edge`). A transfer uses **pre-edge** VALID and READY. “After” means settled after nonblocking assignments on that edge. Assume `ena/rst_n` high, no STOP/link block, legal committed 256-byte image, idle core and a valid 18-byte ARM payload (K=16, RX ≤16). Select `A_ARMR` by using DONE or READY with a **nonzero previous** `core_tx_count`; the current K alone does not select reload. References below are to `evidence/G5/glasgow-c3-planning/spi-loopback/sim/rtl/`; `host` = `g303_nibble_host.sv`.

| Event | Host register asserted after T+ | Core samples at T+ |
|---|---:|---:|
| BEGIN_LOAD | 1 | 2 |
| IMAGE_WE, addresses 0…255 | 2…257 | 3…258 |
| TX_WE, addresses 0…15 | 258…273 | 259…274 |
| SEAL | 274 | 275 |
| ARM, count 16 | 275 | 276 |

`action_done` goes low after T and high **after T+276** (first sampled high T+277). Its assertion coincides with effective core arm, not arm issue or completion of the response. There is no return handshake from the core to `action_done`. Dispatch, pulse defaults and action loop: host:336–348,415–417,498–526,554–556,586–609. Host `armed` is set at dispatch; core `armed` is separate.

* **R_READY always high.** `R_VALID` rises after T, first sampled/first transfer **T+1**. LEN=0 yields 5 response bytes. The first 8 nibbles (through CRC_LO) transfer T+1…8. At `rbyte=4`, CRC_HI is withheld: `R_VALID=0` sampled T+9…276 inclusive. CRC_HI low/high nibbles transfer **T+277, +278**. H_READY rises **after +278**; first sample/earliest next request acceptance **+279**, not +278. This is from the actual nibble mux/advance logic, not the byte-order comment. See host:127–136,227–229,386–388,498–515,536–552,653–656.
* **R_READY low from dispatch.** Same first sampled `R_VALID` (+1), same internal timeline; first nibble remains offered, H_READY remains low, and no response transfers. If first sampled ready-high edge is T+D with 277≤D≤65536 (before link block) and it stays high, all 10 nibbles transfer D…D+9, H_READY rises after D+9; next request can transfer at D+10. Example: low through +276, then high → last +286, next +287. If only CRC_HI is backpressured after eight early transfers, those two remaining transfers instead need two ready-high edges after +276. No fixed service bound for response drain under arbitrary backpressure. With R_READY held low *forever* from dispatch the no-progress timer blocks the link after +65536; R_VALID drops, not a response transfer or H_READY release (host:448–464).

**Endpoint checks.** `tt_um_g3_c128_256.v:20` chooses 256. Host:97–116,124,195–202,293–295,336–348,511–513,586–609: 10-bit `a_i/a_len` and 5-bit `a_txk` hold 256, 16 and all sum/compare endpoints through 275. At i=256 the image address expression `a_i[7:0] - 8'd1` wraps 0 to 255 (including the shadow read). TX index `armr_t=i-256-1` selects 0…15 for i=257…272; source bytes 2…17 fit `pvec[8*23-1:0]`. Seal is i=273, arm i=274, done i=275. `g2_c128.sv:81–97,151–161,171–176,367–389`; `g2_record_fetch.sv:44–49,63–68,115–141`; `g2_ac_serial_payload.sv:21,34,49–54,91–94,132–138`: begin clears prior arm and TX count, opens loading; ascending image writes take the 9-bit count to 256 (nonzero and 16-byte aligned, legal seal). Ascending TX writes while loading take a 5-bit count from 0 to 16; with seal accepted one edge before arm, executable_valid and matching TX count satisfy the core arm guards. These are success-path checks, not an assumption that every host OK means the core accepted.
