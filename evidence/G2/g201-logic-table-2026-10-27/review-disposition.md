# Static review disposition — logic table v0.1

Separate read-only AI static review found one medium, narrow table-closure gap:
CPHA=0's final leading sample needs a trailing return edge even when there is no
next TX bit. The old S2 required a next bit and S4 required final trailing already
complete; S4 prose acknowledged the requirement but did not supply an action row.

Accepted and corrected in docs/g2-logic-table-draft.md:
- S2 now explicitly means an ordinary current-byte data-launch edge.
- S3 branches to S3R after CPHA=0's eighth sample, or directly to S4 for CPHA=1.
- New S3R returns SCLK to CPOL on the scheduled final trailing edge, retaining
  MOSI hold, without another TX consumption/launch or a ninth capture. It preserves
  existing half-cycle and CS-lag constraints. Then S4 can finish the byte.

Parent checked the exact final rows: modes0/2 now terminate sample8→return→finish;
modes1/3 terminate trailing sample8→finish. This is a document-path inspection,
not an HDL trace or executable correctness/timing test. No hardware capability,
operation latency, constant, storage count or new approved semantics is selected.
The reviewer found no other material contradiction or unsupported approval; this
is bounded AI source review, not exhaustive proof or independent human review.

Source workers' open points retained: true input age/min–max/timestamp/capture
paths; I2C SDA-high wait/end/free-time placement; UART false-start/sample method,
strict/inclusive deadline/reason mapping and TX consumption; final byte-store
versus terminal priority; completion-edge mutator eligibility. They are explicit
unknowns, not pass claims or default implementations.

Formatting check initially found four table separators with one extra column.
Only separators were corrected; initial failure retained in the full artifact
folder. A too-short exact edit was rejected without modifying the file; widened
unique snippets succeeded. Parent also made I2C physical-fall tVD origin and
completion of every ninth clock before SDA-role changes explicit. No existing
requirement or numerical value was weakened.
