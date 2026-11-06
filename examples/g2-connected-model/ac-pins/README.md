# Experimental A/C persistent pin component

Model-first implementation of `candidate-ac-control-formats.md` §1 and C §3,
not an A/C controller or full host/reset implementation. The exact existing
A/C22bit GPIO/route state and16bit committed policy live here. No protocol ID,
clock, Shift endpoint, payload, scheduler or conditioning state lives here.

## State, connections, old guards, next/hold

| State | Connections / old guard | Next / hold / conflict |
|---|---|---|
| GValue8, GOE8 | run_start initial value/OE, or accepted GPIO pin/value/OE | Start initializes; GPIO changes one lane; otherwise hold. |
| RoutePin3, RouteMode2, RouteActive1 | accepted profile_write or saved-profile route_cmd; GPIO lane | Scalar profile_write stores all three. route_cmd1 attaches OLD saved profile;2 detaches. Nonhold GPIO to OLD RoutePin detaches. GPIO to that pin plus attach conflicts even if old route inactive. Duplicate detach is legal. |
| drive_allow8, open_drain8 | valid run_start metadata | Latch only at start, hold through RUN. |

All stored bits zero on synchronous fixture clear. run_start sets the checked
initial GPIO and policy; route profile/active start0. Arrays are not present.
Synchronous clear/start/cancel are fixture lifecycle events, **not** the G1
asynchronous reset/ena/release or framed START-final-nibble implementation.
OffRUN requested value/OE are0. cancel/global_veto suppress ordinary writes;
external controller must terminate running on STOP/fault to release outputs.

Current output: off-route=GValue/GOE; active mode1 route value=stored Driven,
OE=GOE[RoutePin]; mode2 value0, OE=GOE[RoutePin]&&!Driven. Continuous mux selects
stored Driven only. `serial_drive` chooses supplied `proposed_driven` for the
PRE-edge legality projection, never for actual output or a new-Shift bypass.
All actions and proposals use old state; no observation registers are added.

Input raw controls are gpio_write/pin/value/oe, profile_write/pin/mode/active,
route_cmd(0hold/1attach/2detach), serial_drive/proposed_driven and stored driven.
Profile_write represents one A/C scalar ROUTE. GPIO can accompany route_cmd
for C entry. Profile_write cannot accompany GPIO/route_cmd/serial_drive; those
would not be an encoded A/C operation. route_cmd3, reserved mode3, active mode0,
attach of saved disabled profile, or controls offRUN reject13. Profile mode1
requires a non-OD pin; mode2 requires OD, active or not. GPIO to OLD RoutePin
plus attach rejects13 before any serial/pin acceptance. Distinct-pin GPIO+
attach, GPIO+detach and duplicate detach are legal. Controller rejects illegal
multiple primary scalar controls before these component inputs.

Start requires !running, no actions, OD and initialOE subsets of allow, initial
value subset of allow and zero for every OD lane, even if OE0. Runtime proposed
OE outside allow or enabled high on OD rejects15. Illegal active profile also
rejects13. Raw guard/reason outputs do not depend on action_accept/global_veto/
cancel. Caller includes them in one acyclic pre-edge global veto covering ALL
components. Local priority is hex13 before hex15. action_accept only gates
accepted ordinary state writes; projected policy remains pre-acceptance.

Cost:38 actual declared nonarray bits = GPIO16 + route6 + policy16. No mapped
area/delay claim. Payload, image, host, counters, conditioning, safety, clock
and physical costs are elsewhere or unknown/null. Constants are only the
specified8pins, route profiles0/1/2, and G1 hex reason13/15. No G1 change.

Isolated public-control native tests are hand-derived unit checks, not loaded
A/C execution evidence or independent human certification. They preserve
four-state resolved wires and peer-low OD release; compile only before-build
frozen sources. No force/private-state writes. Full candidate controller,
armed due and C ORIGIN0 questions remain untouched.
