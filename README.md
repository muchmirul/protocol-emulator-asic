![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/test/badge.svg) ![](../../workflows/fpga/badge.svg)

# js-challenge

**Review branch:** [Curated progress snapshot](review-snapshot/README.md) contains the latest selected results and hash-verified B17 sources. Historical scaffold instructions below do not describe the frozen emulator.

**Start here:** [Current project context, latest attempt and next step](PROJECT_CONTEXT.md)
· [Work log](docs/work-log.md). Read these before resuming work; current
engineering scope/authority is recorded there and in the linked live decisions.
The [current task progress mirror](docs/project-progress.md) matches Notion's
G2 task statuses and separates completed evidence from remaining development.

G2.01 bounded candidate semantics, reusable harness and all-three finite execution
review are complete. See the [completion report](evidence/G2/g201-completion-2026-11-09/completion-report.md).
G2 remains Blocked: full protocol mappings, feasibility and architecture selection
are unfinished.

This local repository is the Jane Street protocol-emulator development baseline.
The RTL is the [G0.03 counter smoke-test fixture](docs/g003-smoke-test.md).
It is not yet a protocol emulator. Earlier adder physical results do not cover
the current counter RTL. The counter now passes official CMOS5L6×4 hardening
and9/9pinned prechecks; see the [G0 completion report](docs/g0-completion-report.md).
Run `scripts/check.sh` for fast local syntax/lint/smoke checks.
See [the build baseline](docs/build-baseline.md) for rules,
confirmed capacity, pinned tools, machine details and actual test evidence.

Run local tools through `scripts/run-tool.sh` to select the isolated Python
environment and the CMOS5L PDK. The owner initially requested local-only
development, then authorized a private GitHub upload on 2026-11-06:
https://github.com/muchmirul/protocol-emulator-asic . Keep it private.
GitHub Actions is disabled; upload approval does not authorize engineering
runs, physical builds or public release. See the current context for HOLD.
Project name: `js-challenge`; local folder: `protocol-emulator-asic`.

The earlier AI-generated CPU experiment is isolated in the separate local repo
`/home/dev/protocol-emulator-asic-experiment-qwen`. This repository follows the
independent G1/G2 workflow tracked in Notion; the experiment is not candidate A.
See [the separation record](docs/workflow-separation.md).

- [Read the documentation for project](docs/info.md)

## What is Tiny Tapeout?

Tiny Tapeout is an educational project that aims to make it easier and cheaper than ever to get your digital and analog designs manufactured on a real chip.

To learn more and get started, visit https://tinytapeout.com.

## Set up your Verilog project

1. Add your Verilog files to the `src` folder.
2. Edit the [info.yaml](info.yaml) and update information about your project, paying special attention to the `source_files` and `top_module` properties. If you are upgrading an existing Tiny Tapeout project, check out our [online info.yaml migration tool](https://tinytapeout.github.io/tt-yaml-upgrade-tool/).
3. Edit [docs/info.md](docs/info.md) and add a description of your project.
4. Adapt the testbench to your design. See [test/README.md](test/README.md) for more information.

The GitHub action will automatically build the ASIC files using [LibreLane](https://www.zerotoasiccourse.com/terminology/librelane/).

## Enable GitHub actions to build the results page

- [Enabling GitHub Pages](https://tinytapeout.com/faq/#my-github-action-is-failing-on-the-pages-part)

## Resources

- [FAQ](https://tinytapeout.com/faq/)
- [Digital design lessons](https://tinytapeout.com/digital_design/)
- [Learn how semiconductors work](https://tinytapeout.com/siliwiz/)
- [Join the community](https://tinytapeout.com/discord)
- [Build your design locally](https://www.tinytapeout.com/guides/local-hardening/)

## What next?

- [Submit your design to the next shuttle](https://app.tinytapeout.com/).
- Edit [this README](README.md) and explain your design, how it works, and how to test it.
- Share your project on your social network of choice:
  - LinkedIn [#tinytapeout](https://www.linkedin.com/search/results/content/?keywords=%23tinytapeout) [@TinyTapeout](https://www.linkedin.com/company/100708654/)
  - Mastodon [#tinytapeout](https://chaos.social/tags/tinytapeout) [@matthewvenn](https://chaos.social/@matthewvenn)
  - X (formerly Twitter) [#tinytapeout](https://twitter.com/hashtag/tinytapeout) [@tinytapeout](https://twitter.com/tinytapeout)
  - Bluesky [@tinytapeout.com](https://bsky.app/profile/tinytapeout.com)
