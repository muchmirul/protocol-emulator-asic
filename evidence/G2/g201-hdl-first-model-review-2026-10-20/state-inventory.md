# RTL state inventory (not area)

Control table 8*19=152, validity bitmap8, holding row19, active count4,
tick8, PC3, controller state3, fault code4, issue pulse/action4,
output byte/OE9, effect pulse1, output pipeline18, memory phase/address4,
response/destination16: 253 declared stored bits. Some may optimize away.
ROM constants and combinational mux/logic are not counted as state bits.
The table load/write path, decode, comparisons, priority gates, control logic,
clock/reset/physical support and actual host/validation/safety requirements are
NOT a measured mapped-area estimate. This is only this toy RTL inventory,
not a total-cost claim for a candidate. Full G1 support remains absent.
