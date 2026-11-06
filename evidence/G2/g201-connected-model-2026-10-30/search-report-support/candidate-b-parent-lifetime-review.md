# Parent review: B serial timing and finite delivery

Review of exact format, before executable result. AI design review, not candidate pass.

## CPHA0 last-bit control path

A two-row loop must place its decrement/exit decision on the trailing/change row,
not on the last capture if that would insert RX DATA/fetch before the final
trailing SCLK return. Generic sequence: capture row toggles leading SCLK and
shifts Observed; trailing row toggles return SCLK and may drive old Shift endpoint,
then LOOP0 branches to capture or falls through to RX store. On the final
trailing edge, driving old RX-derived endpoint would alter MOSI unnecessarily
but need not be a ninth consumption; nevertheless the requirement is no ninth
capture or TX consumption, and pin data hold must be checked explicitly. A
separate final trailing row can omit drive if the existing branch format/loop
control can select it in time; its fetch and image cost must be counted. Do not
silently introduce a per-protocol last-bit condition in the hardware.

If the final leading capture exits directly to DATA RX and only then reaches a
trailing action, two 10-tick cold fills can stretch the last half-cycle beyond
450..550ns. RX can be stored after the trailing edge; its complete old Shift
must survive until the store. The CPHA1 last trailing edge already captures bit8;
its next DATA store must use the complete old byte, then CS lag/byte gap remain
explicitly timed and are not automatic.

## One-lookahead capacity

While active row waits, known LOOP successors may prefetch without a hidden
cache. Address established at edge k, reads k+1..k+8, response assembly k+2..k+9,
earliest use k+10 is coherent. If a same-edge last-byte completion is used to
promote into occupied active slot, that would contradict old-lookahead-valid
handoff; retain explicit cold miss or checked bypass proposal. Mispredicted
input branch must cancel response tags and expose cold fill, not invoke host.

## Scope

UART/I2C per-image sizes and all fixed state need actual assembly/RTL counts.
128 bits for two rows alone is not a whole execution-state cost. No candidate
passes by a one-byte idealObserved SPI trace, but that is a useful first loaded
composition. G1 requirements and no ninth-capture rule remain unchanged.
