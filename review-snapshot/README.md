# Jane Street ASIC — curated progress review

This is a review snapshot based on GitHub `main` at `7c7e199`. It does not include the local work history. The full engineering evidence and tracker records remain in the local working repository. The files below are a subset, not a release package or a runnable physical-design flow.

| Milestone | Recorded result and limits |
| --- | --- |
| G2 | Architecture baseline accepted on the branch's base commit. The repository's root scaffold is retained, not updated to the frozen emulator. |
| G3 | Implemented and exercised the core, loader, host interface and pin/timer behavior in recorded digital suites. G3.01 passed 176 selected cases. These records do not imply separate G3 owner acceptance. |
| G4.07 | Owner accepted the B17 hardware freeze. The frozen source identity in the local repository is `57c21a7` (`baseline-hw-v0.1`); this branch does not publish that local commit or tag. The seven files in [frozen-b17/rtl](frozen-b17/rtl) match the G4.07 freeze inventory byte for byte. No layout, constraints, fixture wiring or physical-flow outputs are supplied here. |
| G5.01 | Recorded seeded regression: 149/149 cases passed in that sweep. This is not full protocol coverage or installed-hardware verification. |
| G5.02 | Formal evidence remains inconclusive. The owner accepted the directed simulation/inspection fallback for the documented REQ-022 cases only. No Must was waived. |
| G5.03 | Open. The results below cover macro output-enable delay and example line calculations, not measured behavior at the wire. SDA/SCL observations and integration evidence tied to the installed revision remain outstanding. Host receiver study is a separate decision. |
| G5.04–G7 | Checker-sensitivity evidence exists; no new gate acceptance, held-out protocol choice, release or submission. D07-v1 and D07-v2 are uninstalled candidates and are not included here. |

## Selected engineering evidence

- [Macro output-enable timing](engineering/i2c-macro-oe-arcs.json): 84 saved B17 model points. The slow maxima are 7.15428 ns to request low and 6.79081 ns to release (both SDA); they end at the macro enable terminal. The [ideal release example](engineering/i2c-macro-oe-release-example.json) is not installed margin against the 100 ns first-threshold budget.
- [Pull-up rise calculation](engineering/i2c-pullup-rise.json): at 2,310 Ω and 100 pF, the 30–70% time is about 195.726 ns with no leakage and 202.446 ns in the constant 20 µA example. This is a model demonstrating that the static assumptions alone do not guarantee a 200 ns rise, not a hardware measurement or a standards-failure claim.
- [File checksums](SHA256SUMS): check the seven RTL sources and three JSON files with `sha256sum -c SHA256SUMS` from this directory. The RTL is a source-only reference. No tests, synthesis, external pin checks or hardware runs were performed for this export.
