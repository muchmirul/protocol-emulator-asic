# Independent review — shared serial state path

Date: 2026-10-30. Reviewed `shared-serial-path-proposal.md` only as a bounded experimental component. **No architecture/resource/reset-bit approval or verification pass.** G1 and the current Notion authority remain unchanged.

## Finding

The old-state equations are internally consistent. An 8-bit `Shift` plus a held `Driven` bit can preserve outgoing data while reusing consumed positions for incoming data. G1 requires concurrent SPI wire behavior, **not two distinct TX/RX shift registers**. My earlier progress message describing distinct TX/RX state as mandatory was too strong; distinct *information lifetimes and paths* are mandatory. The separate TX16/RX16 host stores remain required.

After k MSB-first captures/shifts, `Shift = TX[7-k:0] concatenated with RX[7:8-k]` (empty terms omitted). For LSB-first, `Shift = RX[k-1:0] concatenated with TX[7:k]`. The endpoint needed next remains intact until eight shifts finish. `Driven` must retain the current outgoing bit while these shifts occur. The equations for `load+drive` and `shift+drive` correctly use the **old** endpoint; neither drives the new endpoint automatically.

## Conditions that the composed model must retain

1. **Current versus next bit:** initial load, then drive at a later edge. If capture/shift follows a previous drive, the *next* drive must be a later edge to see the shifted endpoint. A same-edge shift+drive can instead present the old endpoint when that is the intended schedule; it is not a free next-bit bypass. Do not replace either case with procedural assignment-order behavior.
2. **Pin lifetime:** outgoing SPI bit may not change before its peer sample plus required hold, even if internal capture already occurred. Keep `Driven` stable through that window; include any later GPIO latch/mux/OE latency. CPHA0 first-bit setup, CPHA1 final capture, and the final return-to-CPOL edge still require separate timing proof.
3. **Whole-byte lifetime:** after the eighth capture, preserve/copy the complete `Shift` to the RX write-data path before loading the next TX byte. If RX memory has delayed consumption, define whether write data is captured on request; otherwise retain `Shift` until acceptance. A legal same-edge old-Shift RX write plus new-TX load is possible only with an explicitly connected memory write-data path and bounds guards. No such path exists in this component yet.
4. **Framing is not another data shift:** UART stop validation and I2C ninth ACK/NACK use a condition/status path and leave the byte intact. UART byte publication occurs only after valid stop. False starts clear/discard partial state. I2C receive bit count must distinguish eighth data capture from ninth ownership phase.
5. **Input lifetime:** `observed_bit` must be valid at the capture edge after the actual input path's latency. The component neither synchronizes a pin nor proves the SPI return window or Fast-I2C spike rejection. Delaying a capture does not extend the peer's bit lifetime.
6. **Conflict reaches safety before effects:** `load && shift` suppresses both local updates as written. The enclosing legality guard must also suppress all same-edge GPIO/OE, RX validity and memory effects, and cancel pending actions before trapping. A local hold with an unrelated pin update would violate the G1 before-side-effect rule.
7. **Clear is limited:** synchronous `clear_execution` is correctly not reset release. It cannot implement asynchronous reset/selection isolation, next-edge physical STOP, global watchdog or output release. Those paths remain mandatory and unimplemented. Do not treat initialized zero in a simulation as a power-up guarantee.
8. **Control lifetime:** `lsb_first`, payload and input selectors must be supplied by finite active control state at each accepted edge. Changing `lsb_first` mid-byte is not mechanically forbidden here; baseline mappings must hold it appropriately. Control fetch/storage costs are outside this component, not zero.

## Suggested bounded checks before composition

Arithmetic shift/drive checks across all old byte values, directions and input bits are appropriate. Also include all control combinations with clear dominance, eighth-shift preservation, and a sequence where `Driven` holds while `Shift` changes. A small exhaustive TX/RX byte-pair sequence check can establish the data-lifetime invariant, independently of protocol timings. Retain a negative check that expects the new endpoint on shift+drive. A component result alone cannot establish complete protocol timing, RX publication safety or G2 acceptance.

**Disposition:** no logic contradiction found by this document review. Proceeding with an isolated experiment would test a reasonable hypothesis; it is not owner selection of this component. No files in the active repository, RTL, Notion or G1 constants were changed by this review.
