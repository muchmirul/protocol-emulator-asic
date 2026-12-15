# Third-party terms — IHP SG13CMOS5L PDK cell models

- Source: IHP Open PDK (`sg13cmos5l`), pinned in the local manufacturing cache by
  `/home/dev/.cache/chipsim/manufacturing/0bb747d594079d6c104c8407a8fc3c4624d527e6e3b76267959cf11c688b991e/pdk/ihp-sg13cmos5l/SOURCES`
  -> `IHP-Open-PDK 2bbec755dc67ca3db0261c3d6163e15735d66710`.
- License: Apache License 2.0. License file (not copied here; referenced by
  path + hash):
  `/home/dev/.cache/chipsim/manufacturing/0bb747d594079d6c104c8407a8fc3c4624d527e6e3b76267959cf11c688b991e/pdk/LICENSE`
  (11,357 bytes, sha256 `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4`).
  Per-file headers in the verilog models read "Copyright 2024 IHP PDK Authors"
  with the Apache-2.0 boilerplate (e.g. `libs.ref/sg13cmos5l_stdcell/verilog/sg13cmos5l_stdcell.v`,
  sha256 `b0adbc84c8f78feb01c3d8d9d55e9818ee6502347d336f3a1f846e6a5d64e0a2`).
- Files derived from the PDK that appear in THIS directory:
  `04-harness/sg13cmos5l_stdcell_func.v` (mechanical derivative, disclosed diff)
  and `04-harness/sg13cmos5l_stdcell_func.diff`. They carry the same Apache-2.0
  provenance as the stock models.
- Stock PDK verilog files were NOT copied into this directory (identities pinned
  by hash in `01-verdicts/input-manifest.json`: stdcell.v `b0adbc84...`,
  udp.v `5491a3ed...`); they remain in the local cache / run dir.
- Statement: redistribution of the PDK cell models (stock or the disclosed
  functional variant) beyond the submission package follows the IHP PDK terms
  (Apache-2.0, per the LICENSE file above). No long license text is quoted here.
- iverilog/vvp are GPL-2.0-or-later (per their `-V` output, captured in
  `04-harness/toolchain-versions.txt`); only version strings are referenced, no
  iverilog code is redistributed.
