# Current project progress

Reconciled against live Notion on November9,2026. Notion is the decision/task
authority; this is its local progress mirror. Original dated reports and failed
attempts retain their historical meaning.

| Work package | Current status | Established progress and remaining work |
| --- | --- | --- |
| [G2.01](https://www.notion.so/3f8c71b60183814089b5f88f87d82319) — semantics and harness | Done | Complete within the agreed finite scope: executable/tested A/B/C, reusable harness, observation/cost definitions, selected native coverage and evidence review. |
| [G2.02](https://www.notion.so/3f8c71b6018381848e04f4454f44ef9b) — candidate A | In progress | A10 finite cases plus actual2M watchdog and planned qualified scalar reuse. Full protocol mappings/cycle budgets and known SPI timing conflict remain. |
| [G2.03](https://www.notion.so/3f8c71b60183814ea013e8219e0cf7d3) — candidate B | In progress | Retained P20/H32/E25/S13 evidence and40 class rows; exact-source reuse verified. Full UART RX/I2C and complete baseline timing/mapping acceptance remain. |
| [G2.04](https://www.notion.so/3f8c71b6018381ce8f30c864e1a7149e) — candidate C | In progress | C29 finite cases plus actual2M watchdog; selected resident PHASE/BYTE coverage. Full mappings and known Fast-I2C descriptor-boundary conflict remain. |
| [G2.05](https://www.notion.so/3f8c71b6018381908a7becf2812f5bf2) — implementation feasibility | In progress | Existing isolated image/fetch synthesis/routing/STA remains qualified; final signoff and full candidate/system feasibility are incomplete. G2.01 added no new physical runs. |
| [G2.06](https://www.notion.so/3f8c71b6018381e3889fd0ccdb663d23) — compare/select | In progress | Dated search report plus current bounded evidence available. Comparable complete mappings, whole-system costs and selection/ADR remain unfinished. |
| [G2.07](https://www.notion.so/3f8c71b6018381958356e710552341ba) — architecture review | Blocked | G2.01 is complete; full mappings, feasibility and G2.06 comparison/selection still block architecture review. |

[G2 stage](https://www.notion.so/3f8c71b60183816898a8dad3876e1550):
**Blocked/unpassed**. No winner or final ISA/member is selected. The active ASIC
build remains the G0 counter. G0 passed its scoped flow check; G1 is the approved
provisional specification baseline, not measured candidate capability.

The [G2.01 completion report](../evidence/G2/g201-completion-2026-11-09/completion-report.md)
and [requirement dispositions](../evidence/G2/g201-completion-2026-11-09/requirement-disposition.json)
record actual coverage and named gaps. A/C short cases pass direct accepted
consumption and synchronous startup checks; both actual2M watchdogs pass their
native assertions and separately identified post-run checks. Original failed
pipeline checks remain failed. B scopes are not summed into a universal pass.
The linked ChipSim witness passes within its bounded capture/review scope.

Full UART/SPI/I2C mappings, host/framing/CRC/COMMIT, lifecycle/async reset/isolation/
recovery, conditioning/clock loss/pads, complete negative matrices and physical
PPA/signoff remain open. Global REQ-023/016/002 remain unverified. Eight cost
categories expose known state/storage and unknowns; unknown whole-system costs
are not zero. No completed-chip claim follows from G2.01.
