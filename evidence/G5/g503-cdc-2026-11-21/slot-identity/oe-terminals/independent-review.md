# B17 phys-01: eight macro output-enable terminals

I read the final DEF, LEF and mapped Verilog of `tt_um_g3_c128_256` under the run named in `evidence/G5/g503-cdc-2026-11-21/slot-identity/identity.json`. Each file matched its recorded size and SHA-256. For every bit the DEF net joins the named macro pin to the same instance and cell port as mapped Verilog; the DEF component master matches the Verilog cell type. Verilog declares `output [7:0] uio_oe`; DEF and LEF mark each bit `OUTPUT`, `SIGNAL`.

| `uio_oe` bit | Instance.port | Cell type | Macro-local center (x, y), µm | Metal4 x-range, µm |
|---:|---|---|---|---|
| 0 | `_34644_.X` | `sg13cmos5l_and3_1` | (56.640, 710.140) | 56.490–56.790 |
| 1 | `_34646_.Y` | `sg13cmos5l_a21oi_1` | (52.800, 710.140) | 52.650–52.950 |
| 2 | `_34648_.Y` | `sg13cmos5l_a21oi_1` | (48.960, 710.140) | 48.810–49.110 |
| 3 | `_34650_.Y` | `sg13cmos5l_a21oi_1` | (45.120, 710.140) | 44.970–45.270 |
| 4 | `_34652_.X` | `sg13cmos5l_and3_1` | (41.280, 710.140) | 41.130–41.430 |
| 5 | `_34654_.X` | `sg13cmos5l_and3_1` | (37.440, 710.140) | 37.290–37.590 |
| 6 | `_34656_.X` | `sg13cmos5l_and3_1` | (33.600, 710.140) | 33.450–33.750 |
| 7 | `_34658_.Y` | `sg13cmos5l_a21oi_1` | (29.760, 710.140) | 29.610–29.910 |

All rectangles span y = 709.640–710.640 µm at the top edge. DEF uses 1000 DBU/µm. For each bit the `PLACED` point is the center: orientation `N` leaves local Metal4 offsets (−150, −500) to (+150, +500) DBU unchanged. Adding the placement, then dividing by 1000, reproduces every LEF rectangle exactly (LEF origin 0,0).

These are macro terminal coordinates, not package, board, or installed pad locations. They do not identify which macro is installed, establish the outer mux/pad wiring or enable polarity, or show pad drive or high impedance during power-up, reset assertion, or reset release. Logic-cell connectivity alone does not prove an OE reset value or its timing. The separate root top’s constant-zero OE is not evidence about the installed pads.
