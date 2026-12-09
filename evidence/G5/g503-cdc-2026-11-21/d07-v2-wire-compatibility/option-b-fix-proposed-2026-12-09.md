# G5.03 wire-compat — proposed option-(b) fix (exact scope) — 2026-12-09

**Status:** PROPOSED FIX (static analysis only; **not applied, not verified by re-run**). Supplements
[report.md](report.md) by pinning the exact candidate-scoped change that option (b) ("fix the length byte first")
would make, so its scope is known before the owner decides. No RTL changed, no re-run, no new grant, no install
in this record. Baseline `57c21a7` unchanged; D07-v2 candidate-scoped (not installed); no push, no C3, no
combined-attempt.

## The exact fix
- File: `candidates/d07-v2/src/g303_nibble_host.sv`, **line 410** (the response packing).
- Change: the LEN byte field `{3'b0, d_len}` becomes `{3'b0, d_len + 5'd1}` (i.e., make the on-wire LEN byte =
  result-byte count + 1, so LEN includes STATUS per [section 4](../../../../docs/interfaces.md)).
- This is a **one-line, candidate-scoped** change. It creates a new D07-v2 revision (e.g. D07-v3) and would need
  a **new grant** to apply + re-run (option (b)).

## Why it is sufficient (static analysis)
- Response layout (unchanged): op, LEN, STATUS, RESULT (d_len bytes), CRC (2); total = 5 + d_len bytes.
  Section 4 total = 4 + LEN with LEN including STATUS = 4 + (d_len + 1) = 5 + d_len. **Same total** — only the
  LEN byte value differs by 1.
- LEN byte: currently d_len (line 410); after the fix d_len + 1 (= STATUS + RESULT), matching section 4.
- CRC: d_crc = crc16(d_body, 3 + d_len) (line 411) is computed over the first 3 + d_len bytes = op, LEN, STATUS,
  RESULT. Because the LEN byte is part of d_body, changing it to d_len + 1 **auto-recomputes** the CRC over the
  new byte; the coverage set (op + LEN + STATUS + RESULT, d_len result bytes) is unchanged, so the CRC matches a
  section-4 decoder that reads LEN = d_len+1.
- Drain: rbyte < last_rbyte with the transfer keyed off d_len (lines 545-558, 514-516 CRC placement) is
  **unaffected** — it keys off d_len (result bytes), not the on-wire LEN byte.
- d_len max is 23 (DISCOVER); d_len + 1 is at most 24, no 5-bit overflow.

## Scope + cost of option (b)
- One-line RTL change to a candidate file (new revision). Requires a new grant to apply + re-run the candidate
  regression (to confirm the new replies are valid under section 4). The four local fixes the regression tests
  are unaffected (they are in other files / other paths).

## Non-claims
No fix applied, no re-run, no new grant, no install. This is a static-analysis proposal; the change must be
applied and the candidate regression re-run (under a new grant) to verify the replies become section-4-valid.
