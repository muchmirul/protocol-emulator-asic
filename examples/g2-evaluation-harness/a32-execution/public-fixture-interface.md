# A32 public focused fixture interface (authoring only)

No hidden PC/fire-driven stimulus. No private RAM writes/force.
`tb_focused.sv` top parameter IMAGE_BYTES is128 or256. Clock period50000ps,
first posedge25000ps; observer captures oldstate atposedge andpost+1ps.

CLI: +IMAGE bytehex +NIMAGE bytes +TX bytehex(ifNTX>0) +NTX count +STIM hex
+NRUN fixedRUNwindow +IV +IO +ALLOW +OD +ENTRY(logicalrow) +RXCAP +TRACE +VCD.
Inputconfiguration is set at time0 and held. `arm_tx_count=NTX` only atARM.

Public schedule: 2clear posedges; 1begin_load; NIMAGE sequentialbytewrites at
addresses0..NIMAGE-1; NTX sequentialTXwrites0..NTX-1;1seal;1arm;1start.
START globalposedge =6+NIMAGE+NTX. PostSTART elapsed0. No extra neutral edges.
Then fixed NRUN+4 clocks from public stimulus array, regardless DUT terminal.
Then16offRUN RXread clocksaddresses0..15; finishatfollowingnegedgebeforenextposedge.
Total positives =6+NIMAGE+NTX+NRUN+4+16. No outcome polling.

Stimulus file has exactly NRUN+4 hexwords indexedt0..NRUN+3, each23bits:
[22]stop,[21]begin_load,[20]image_we,[19]seal,[18]tx_we,[17]arm,[16]start,
[15:8]peer_value,[7:0]peer_oe. No commandpayloadchangeswithinRUN unlessseparateTB.
word[t] applied atnegedgefollowingcompletedRUNtick t (t0 isnegedgefollowingSTART),
so it is heldthroughnextpositiveedge RUNdecision t+1. For example P1 drivehigh
inword24 is setbetweenRUN24/25. AtRUN25 fixtureobservationregister samplesnewraw;
consumeruses OLDobservation, so firsteligibleconsumeredge readingthat high isRUN26.
The configinitialpeer values also come fromword0 low16bits at time0.

Each of8 tri wires haspullup. DUTrequestedvalue/OE andpeer value/OE driveit,
includingrealXforconflict. Fixture`observed_pins<=raw_pins` eachposedge unconditionally.
Nativecallbacks sensitivity raw/observed/pinvalue/OE/peer value/OE/running, immediate,
nodebounce. emitactualtime0baseline, includinguninitializedX. No fourstate coercion.

Passivecommonv2schema79fields plusbranch-only gate_wait_limit19/wait_reason1.
`pc` is ACTUALbytePC8 (rowlookup pc//4 iff aligned), fetch_addresssamebytePC.
`row` zeroextended32->128 only transport. `static_illegal`/`static_bounds` are raw
combinationaldecoderfacts independent evenwhen inactive; qualifyRUN+OLDheldvalid.
No extra state debugport. Allpublicload/config/RXreadfields included. Otheraliases
fetch response lane2->4, issued/assembled3->5, entryrow6->8 zeroextend; noX->0.

Long watchdogbench separate authoring: true2,000,000RUNedges, peredgeassertions,
fixedcaptureglobalwindows1..74 and1,999,990..2,000,030; globaledge_idsretain gap,
notfalseclaimfullpairedlongtrace. No alternatewatchdogparameter orforce/privatewrite.
