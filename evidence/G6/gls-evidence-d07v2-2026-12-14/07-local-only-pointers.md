# Bulky LOCAL-ONLY data — pointers + sha256 (stays under gitignored `runs/`)

`runs/` is gitignored (repo `.gitignore` line 7: `runs`). The full run tree
`runs/gls-d07v2-20261214/attempt1/` (57 files) is NOT committed. This directory
(curated subset) carries the small verdict/log/harness files; everything else
remains local-only, identified here by path + size + sha256 so the coordinator
can track-pin and re-verify. Captured 2026-12-15 (read-only); raw capture:
`04-harness/run-dir-file-inventory-20261215.txt`.

Base path for all entries below:
`/home/dev/protocol-emulator-asic-qwen/runs/gls-d07v2-20261214/attempt1/`

**Waveforms/VCDs: NONE exist in the run dir** (searched `*.vcd`, `*.fst` — zero
files). Recorded as absent, not omitted.

## Files >= 20 KB (bulky; not copied here)

| path | bytes | sha256 |
|---|---|---|
| `out/probe_dbg.vvp` | 48,837,977 | `7436904a5d0572b15b07639fe8ec5d85ab8b4950966d9eaeb4bd7ce741f7a612` |
| `out/probe.vvp` | 48,837,632 | `7a5ef8372ff35f98f56afa66289e59459a82457031449bbaf93914a587145491` |
| `out/gls_accept.vvp` | 46,960,780 | `5d2ff908e540ebe54bff05eca1acb547aa053260f776eb8756dd6c59bd8b90fc` |
| `out/cone3.vvp` | 46,884,124 | `219bae3e6bbc147dd318b79a7fd16240ca9fcf872deeef0c9d05a8d428a8e671` |
| `out/cone2.vvp` | 46,877,835 | `f99eda209a82080346b86c37b3a495b7efe58e81455c9c3747667ce1e3c4f982` |
| `out/cone.vvp` | 46,877,699 | `e5e9672dacf14535257935fb89de62ee19e0031bb093f637f01212b42e0d2a87` |
| `out/probe2.vvp` | 46,799,507 | `bcc6c58384bdf0f06e009f50b8ad458058055692c96a9a195c2eeb4890f79921` |
| `out/probe3.vvp` | 46,798,272 | `7f4b671ff114140929290341047ec1e2453e2602c92d41eee38190328e1ccc41` |
| `out/speed.vvp` | 46,797,545 | `6757d218c3c7f269a329bd7d2e726c7bc2548172be250c677c3fe02e282712fc` |
| `out/probe5.vvp` | 46,793,488 | `cc452f67a945a5a97b36e5b4c07b8ffe4824baed034147442917f7d1255d554b` |
| `out/mini.vvp` | 46,791,842 | `bc95dc134b25d58a09209846df93a646d840e0dc92ce68a9029b6a0b35a9e6bb` |
| `rtl_control/rtl_accept.vvp` | 486,729 | `b18fa8d78c49dc7d755897836573b117b8089216c2677012d9fbb88357ffddba` |
| `harness/sg13cmos5l_stdcell_func.v` | 84,268 | `c19d0c01993f96cfcf0237880a56ef13e05337db84b39cc45c6c9196217a882f` |
| `harness/sg13cmos5l_stdcell.v` | 83,886 | `b0adbc84c8f78feb01c3d8d9d55e9818ee6502347d336f3a1f846e6a5d64e0a2` |
| `out/cone3-run.log` | 74,248 | `0c7870c431bad2820fa07601520767e10d73ebdb8dc7aef1d7fe860bc02bcd41` |
| `harness/tb_cone2.sv` | 74,095 | `f9fd8132bc81ee0f278aa644ca7ac71ec2353d70610ef3735259772c0359c747` |
| `harness/tb_cone.sv` | 74,007 | `6689344c0996daf2663f4bce566d62565a0f972875a0e0ae64fbca19993f6255` |
| `out/cell.vvp` | 73,329 | `5b2567ab7fbc8923c81019e1c3a0cba68c14b88272ed6407039767618488daa4` |
| `harness/tb_cone3.sv` | 71,923 | `53c5c5d7de90d8df8142ad4bbf32492d5dc607d8b780576b4b1cea16867470f4` |
| `out/probe-compile.log` | 38,858 | `d8ae5df2e94b5cb257eef62d879fce797d8955d35a5a441addbde2ac04138699` |
| `cone_ff_leaves.json` | 35,635 | `85f4ff321a4db6cb42e7a9ec643a94b3c92ced75f74022c254cbf03799a57f77` |
| `out/cone2-run.log` | 29,293 | `bd15871d2e723640c370420d915be39bd2fe9ead5fb0e3b8f8e5776eeeea874f` |
| `out/cone-run.log` | 29,273 | `6cc6e1eab02462577f2a14f9baa8c4553c0f06fd1557bad34101afe12aa70957` |
| `rtl_control/g303_nibble_host.sv` | 27,290 | `89adb9de0a4b06205a419a6d18447e4efdb6a177172aeb5e2734e851bc2335cf` |
| `harness/sg13cmos5l_stdcell_func.diff` | 27,238 | `cff7b818d8517ee2e63488e0183471254c399ffd3f9ca2fabd1c5d4fb128bf11` |
| `harness/tb_gls.sv` | 23,767 | `e7fa0d04893304044ef0d1390fa7734efdd1ea2c0dec34b14e6a1b87665854fd` |
| `rtl_control/tb.sv` | 23,588 | `a8ffa3ccb8508c376aba0318eeeef8a99b4659dd997e263f2ae2bb94ac6e935a` |
| `rtl_control/g2_c128.sv` | 21,722 | `c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79` |

## Files < 20 KB (full inventory for completeness; small verdict/harness files among these are copied into this directory)

| path | bytes | sha256 |
|---|---|---|
| `harness/sg13cmos5l_udp_init0.v` | 13,144 | `ea97a5b84070b8f60401312a2c853f1d2cde9ce12ba4f8befbf88f04923161f8` |
| `harness/sg13cmos5l_udp.v` | 13,046 | `5491a3edf7468792b5222e7abe057e0583a407c01b2086d4fd44a55b6cf88055` |
| `rtl_control/g2_record_fetch.sv` | 7,564 | `b06f115ea22895b3866c1ac9104e7158f7fcb5a288d924b05df04a94c5512cc7` |
| `rtl_control/g2_ac_serial_payload.sv` | 7,231 | `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84` |
| `report.md` | 6,504 | `1991b623fd07bc9a9ce09f7ad40ca397a6e46107410e0b070a4eb6e134e7c7be` |
| `rtl_control/g2_ac_scalar_decode.sv` | 6,488 | `a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4` |
| `rtl_control/g2_ac_pins.sv` | 5,006 | `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4` |
| `verdicts.json` | 2,522 | `8ba61cb1b8bce7c6b2fdd64a329b99f16d1e3e42ed567c21a958452b77e870e4` |
| `gls-run.sh` | 1,940 | `696c2dc6b99423c02d035dec0f0647bf08e32a1a455b34c4101844843f823fcd` |
| `input-manifest.json` | 1,915 | `73d880a6898059cfa0a34cce28a20f5d9153d7de21e8978ff0f16e13a453232a` |
| `out/gls_accept-run.log` | 1,904 | `c9ebcd5da69fa1c5ec61ae15cf5b7b56adf9f7d43c04847b1db0702c821ef000` |
| `harness/tb_probe_dbg.sv` | 1,584 | `60663c635f047c92a32dafda15b7e0af211e3abb9bfd2dc647c0396d2e601d29` |
| `harness/tb_probe.sv` | 1,402 | `72c3e59e1162a3b87bf905bfa64330b0c1b3561b6f207cee361e17b66a98b45e` |
| `harness/xmon_gls.sv` | 1,299 | `af1fa1d4f6041b4774de72f5211c994b427eaefd007a584e1c90b5ee9393bec6` |
| `harness/tb_probe_dbg3.sv` | 1,296 | `a8dd496c8e3fef360a7247980a6ccea9c2c3caf6282d5b52c31735fd17276746` |
| `rtl_control/tt_um_g3_c128_256.v` | 1,132 | `d205a9e07bcdcb10cbcb5b8ca8a1858bf57e0c98105be934d1c06a2e6b26a751` |
| `harness/tb_cell.sv` | 972 | `ea77aa6dbcf1d13034d10cce3b97860dbf94441d2d38ea8cf53c614a8105b81b` |
| `harness/tb_probe_dbg2.sv` | 971 | `900ac759c190bbffd978a90438997265584af4cf50fe2df6b505ea5db188b27e` |
| `harness/tb_probe_dbg4.sv` | 925 | `039254fa43915c95b04d43104706d982e241666fbc256379ae976f9df0dff4b1` |
| `rtl_control/manifest.json` | 732 | `12668bf748aab59cfe4c1b1bd9c8bc165664ea8eb1271ba78adaeeea65e69c83` |
| `harness/tb_mini.sv` | 638 | `88b312985e7f5a3c121cba7604e90a88c8ef119fd4847938688d031450d233a9` |
| `harness/tb_speed.sv` | 581 | `e1b938a2245523a582a86cc656207ccfb42a5ac3fd297f30607efc91de9d55bd` |
| `harness/tb_gls.diff` | 497 | `ce3a62fdb81f4a2c68320554bdfccd2e28d3951a42e4d0d310401e79cfe452a4` |
| `out/probe-run.log` | 343 | `4e490ab532fe013fedac6ea7de4ebbba429249ea288364fa62bcfb233f6c098e` |
| `rtl_control/results.xml` | 328 | `20e266a255f7f5e6a7e0f5ceee0db568c516b6cc61809292540351e68abbbe73` |
| `harness/tb_dep.sv` | 287 | `4ea78c793947d2da48caaaaffc9f962e203f847738e55e18933e1c8718247fb2` |
| `rtl_control/rtl_accept-run.log` | 274 | `f6954da767ccd3a0ee4b3c08623c89a1e6527bd921ed818bb5909b0ff0f4036b` |
| `harness/tb_cell2.sv` | 207 | `1ed368afa85c363aa3dbf063475be4588353a20aaa10e0f83cab70a062dc81ef` |
| `out/results.xml` | 143 | `a2f5bf8c7e85dca798fe5beff50bc5d693d59d16d838033a893b29672d615d37` |

## Retrieval / verification

- Verify any local file: `cd <base> && sha256sum <path>` and compare against the
  table (or `04-harness/run-dir-file-inventory-20261215.txt`).
- The bulky items that matter most for the negative result:
  - `out/gls_accept-run.log` (the T1 FAIL + abort log — ALSO copied verbatim here),
  - `out/cone3-run.log` + `harness/tb_cone3.sv` + `cone_ff_leaves.json` (X root-cause
    cone analysis: 129 un-reset datapath FF bits),
  - `out/cone-run.log`, `out/cone2-run.log` (earlier cone iterations),
  - `out/*.vvp` (compiled sim images; largest, regenerable via `gls-run.sh`).
