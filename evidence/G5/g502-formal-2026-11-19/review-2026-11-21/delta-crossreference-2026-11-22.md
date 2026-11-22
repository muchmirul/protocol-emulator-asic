# G5.02 delta cross-reference — fetch-span and stopped-clock (evidence-only)

Recorded 2026-11-22T07:56:55Z. This is a limited cross-reference, not a new formal result. It names two findings that were parallel rather than reconciled in the five-family fallback packet:

- The fetch-span unit result in `../../g504-sensitivity-2026-11-21/fetch-span-2026-11-21/report.md` is a named unit-level bounds/span implementation check and is not evidence that integrated P-BOUNDS, RX-expected-prefix handling or arbitrary runtime fetch span are safe. Use it only as isolated sensitivity evidence.
- The stopped-clock witness in `../../g503-cdc-2026-11-21/stopped-clock-2026-11-21/report.md` remains at the user-OE boundary: it documents OE persistence and host reselect/no-reset behavior. It is not evidence for an external pad/board isolation path, an always-safe OE claim or a D07 bypass.

No new proof is made; the formal inconclusive result remains. Do not close REQ-022 on either item. The five-family packet remains the authoritative qualification of what remains unproved.
