# A compact3 independent derivation disclosure

Authoring inputs read: A/three-composition-public-inputs-only.json (SHA256
e330064166624d9e0e3506559ccdb61eb7e0dd5f284c4f82dfd119efc61a0eb3) and only
the three public program sources it binds. No worker `*-expected.json`, focused
checker, expanded trace, VCD, or diagnostic result was read for this derivation.

The implementer has already run 19 unauthorized expanded native attempts, including
18 distinct cases and one failed timer attempt. Root never authorized them and
they are not acceptance eligible. The implementer inputs may have been tuned
before the independent worker saw them. This is an outcome-blind independent
rederivation from public program fields, schedule and approved contracts; it is
NOT before-observation registration for the old diagnostics. New exact cases may
only run after complete independent freeze and explicit root GO. The old attempts
stay immutable and cannot retroactively gain acceptance.

Manual flow derivation: WCFG7, LIMIT14. WAIT oldheld from21. Peer changeafter24 is
rawsample25 and old-observed26 (firstmatch), lowafter26 firstold28 (false reset),
highafter28 firstold30 (retry). Stable2 completes32, E stays30. Seven-tick next
records act39,46,53(taken),60,67,74. Eight SHIFT/LOOP pairs act81/88 through179/186;
oldsourceP1=1 producesFF. RX_PUSH193 snapshotsFF; automaticcommit194 writesprefix0
and clearscollect. DROP200 cannot deleteprefix; CMP207 givesF0; BRANCH214 falls
through; NOP221 stampsE; TCLEAR228 disarmsL; END02 at235. STAMP is not onEND,
so E remains221 but run_ticks commits235. Read only prefix0validFF afterterminal.

Manual timer derivation: NOP7 stampsE7; WCFG14 selectsBUS_BUSY+limit50; TABS21
armsD45; TCLEAR28 bypasses due and clearsit; TABS35 armsD60. GPIO coldheld42 stalls
until60 and stampsE60; TEVT67 setsD100 fromoldE. NOP coldheld74 stalls until100,
stampsE100. LIMITABS107 setsL200; WCFG114 samebusyreason updateslimit80 without
changingL; LIMITEVT121 replacesLwitholdE100+150=250. TCLEAR128 clearsL; END01 at135.
E stays100, run_ticks commits135. No pending payload traffic or RXprefix.

Manual fault derivation: single rawheldFAULT18 at7 assertscurrentreject and
terminatesfault18/run_ticks7. PublicSTOP at8 is later thanfirstterminal andcannot
replaceit. IllegalARM at9 rejects offRUN butcannotclearorreplacefirstterminal.
Timebase50000ps andfirstposedge25000ps are publicTB scheduling assumptions, not
physical qualification. Two prior synchronousclear edges are notasync reset proof.
