# G5.01 red-team evolution (pi-durateam)

Mutate **stimulus.json** only. score.py (fixed) renders it into a G5.01
scenario, runs it against the B17 host DUT on Icarus, and scores the number of
DISTINCT oracle branches observed: distinct host-frame status codes, DUT
states, run-terminal reasons, and 10 event flags. Max score ~31.

## stimulus.json schema
`{"ops": [...]}` — 1..40 entries. Each entry is one of:
- `{"op": 0-255, "payload": [0..255 x 0..8]}` — host frame. Known opcodes:
  0=DISC, 1=STAT, 2=RECOVER, 16=BEGIN, 17=WRITE, 18=COMMIT, 32=ARM,
  33=START, 34=READRX, 127=STOP. Unknown opcode -> S_BADOPEC(1).
  BEGIN payload = 13-byte header; WRITE payload = 18-byte row; ARM payload =
  18 bytes; START payload = [key_hi, key_lo] (e.g. [195,60] valid, [0,0] bad).
- `{"op": N, "payload": [...], "crc": "bad", "crc_bit": 0-7}` — corrupt the
  CRC (status S_BADCRC=3, checked before sticky).
- `{"reset": true}` — assert reset for 8 ticks mid-stream.
- `{"delay": ticks}` — idle delay.

## DUT behavior oracle (B17) — branches to hunt
- Status codes: 0 OK, 1 BADOPEC, 2 BADLEN, 3 BADCRC, 4 BADSTATE, 5 RANGE,
  7 INCOMPLETE, 11 BUSYRUN, 13 BADKEY.
- Every non-OK frame sets sticky; RECOVER and STOP clear it.
- COMMIT with accepted != declared_len (or bad image) -> S_INCOMPLETE(7) and
  the DUT traps to FAULT (state 8) until RECOVER/STOP.
- START while running -> BUSYRUN(11); START with bad key from ARMED ->
  BADKEY(13); START/READRX/COMMIT from wrong state -> BADSTATE(4).
- A valid program run (16 WRITE rows + COMMIT + ARM + valid-key START) runs to
  a WAITEND terminal (reason 01) and RUNSTART; a WAIT-limit fault terminates
  at ticks=100000 reason 11.
- A full valid uart run is ~29,000 ticks (~15 s of vvp time) — avoid several
  in one candidate (evaluation timeout).

## How to reach new branches (structural hints)
- Status codes fire per frame: unknown op -> 1; READRX/ARM/WRITE with wrong len from EMPTY -> 2;
  crc:"bad" -> 3 (even when sticky); START/COMMIT from wrong state -> 4; IMG-257 header -> 5;
  COMMIT with accepted != declared rows -> 7; double START (second while running) -> 11;
  bad-key START from ARMED (valid image) -> 13.
- A CLEAN stream (no non-OK frame before it) is required for the FAULT trap: BEGIN + 16 WRITE
  rows + COMMIT (image valid), then a second short load BEGIN + few WRITEs + COMMIT -> 7 and
  FAULT (state 8). Non-OK frames set sticky and make later BEGIN/WRITE return 4.
- A full valid run (BEGIN + 16 WRITE + COMMIT + ARM + valid-key START [195,60]) adds
  RUNSTART, armed=1, image_valid=1, WAITEND (run_terminated + a nonzero reason).
- A {"reset":true} entry adds the reset_mid event.
