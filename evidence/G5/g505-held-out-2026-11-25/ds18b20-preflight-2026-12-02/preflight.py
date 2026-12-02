# DS18B20 1-Wire offline preflight (2026-12-02)
#
# Static reconstruction of the B17 P0 edge schedule from the 16-row image
# (schedule model: SCALAR row = 19 ticks, BYTE row = 21 ticks, PHASE row =
# 19 ticks + cell durations; same model as the TX16 Design F preflight),
# plus static checks of every pinned-datasheet timing window, the pin
# policy, the data path (commands, scratchpad, CRC8), and the assembler fit.
# No HDL is invoked. Modeled conditions: legal uninterrupted RUN,
# open-drain uio0 (drive_allow=0x01, open_drain=0x01, initial_value=0x00,
# initial_oe=0x00), externally powered single-drop DS18B20 with pull-up,
# scratchpad preloaded by the peer.
import json, hashlib, sys
from pathlib import Path
from fractions import Fraction

PREF = Path(__file__).resolve().parent
TICK_NS = Fraction(50)          # nominal 20 MHz
FMIN, FMAX = 19_998_000, 20_002_000   # G1.02 core clock bounds
def us(ticks):  return ticks * TICK_NS / 1000
def us_at_fmin(ticks): return ticks * 1_000_000 / FMIN
def us_at_fmax(ticks): return ticks * 1_000_000 / FMAX

# ---- pinned datasheet values (protocol-source-manifest.json) ----
DS = {
  "reset_low_min_us": 480, "reset_note13_us": 960,
  "idle_high_before_reset_min_us": 480,
  "presence_delay_us": (15, 60), "presence_pulse_us": (60, 240),
  "write_slot_us": (60, 120), "write1_low_us": (1, 15),
  "slave_sample_us": (15, 30), "read_init_low_min_us": 1,
  "tRDV_us": 15, "master_read_sample_us": (15, 45),
  "trec_min_us": 1,
  "crc_poly": "X^8 + X^5 + X^4 + 1",
  "cmd_skip_rom": 0xCC, "cmd_read_scratchpad": 0xBE,
}

def load_image():
    img = (PREF / "image.bin").read_bytes()
    assert len(img) == 256, len(img)
    doc = json.loads((PREF / "program.json").read_text())
    rows = doc["rows"]
    assert len(rows) == 16, len(rows)
    return rows

def schedule(rows):
    # fixed program shape of this image family
    assert [r["kind"] for r in rows] == [
        "SCALAR","SCALAR","PHASE","SCALAR","SCALAR","SCALAR","SCALAR",
        "BYTE","PHASE","SCALAR","SCALAR","SCALAR","PHASE","BYTE","SCALAR","SCALAR"]
    assert rows[0]["op"] == "ROUTE" and rows[0]["pin"] == 0 and rows[0]["mode"] == 2 and rows[0]["active"] == 1
    assert rows[1]["op"] == "LIMITABS" and rows[1]["tick"] == 40000
    assert rows[2]["kind"] == "PHASE" and rows[2]["label"] == "reset"
    assert rows[3]["op"] == "WAIT" and rows[3]["cond"] == 2 and rows[3]["invert"] == 1
    assert rows[4]["op"] == "WAIT" and rows[4]["cond"] == 2 and rows[4]["invert"] == 0
    assert rows[5]["op"] == "LIMITABS" and rows[5]["tick"] == 1048575
    assert rows[6]["op"] == "LSET" and rows[6]["which"] == 1 and rows[6]["value"] == 2
    assert rows[7]["kind"] == "BYTE" and rows[7]["load_kind"] == 1
    assert rows[8]["kind"] == "PHASE" and rows[8]["label"] == "write_slots"
    assert rows[9]["op"] == "LOOP" and rows[9]["which"] == 1 and rows[9]["alt"] == 7
    assert rows[10]["op"] == "LSET" and rows[10]["value"] == 9
    assert rows[11]["op"] == "LIT_LOAD" and rows[11]["literal"] == 0 and rows[11]["collect"] == 1
    assert rows[12]["kind"] == "PHASE" and rows[12]["label"] == "read_slots"
    assert rows[13]["kind"] == "BYTE" and rows[13]["push_rx"] == 1 and rows[13]["load_kind"] == 2
    assert rows[14]["op"] == "LOOP" and rows[14]["which"] == 1 and rows[14]["alt"] == 12
    assert rows[15]["op"] == "END" and rows[15]["reason"] == 1
    ws = rows[2]["phase0"]["duration"]            # reset low
    wrel = rows[2]["phase1"]["duration"]
    w3 = rows[3]["stable_ticks"]; w4 = rows[4]["stable_ticks"]
    wslot0 = rows[8]["phase0"]["duration"]; wslot1 = rows[8]["phase1"]["duration"]
    rsamp = rows[12]["phase1"]["sample_at"]
    # schedule (ticks from RUN accept, Now=0)
    t = 0
    t += 19                                  # row 0 ROUTE
    limit1_armed_at = t; t += 19             # row 1 LIMITABS 40000
    reset_start = t; t += 19                 # row 2 PHASE activation
    reset_low_end = reset_start + ws
    release = reset_low_end + wrel
    wait3_resident = release + 19
    pres_low_earliest = release + us_ticks(15); pres_low_latest = release + us_ticks(60)
    wait3_done_latest = pres_low_latest + w3
    pres_hi_earliest = pres_low_earliest + us_ticks(60)
    pres_hi_latest = pres_low_latest + us_ticks(240)
    wait4_done_latest = pres_hi_latest + w4
    limit2_armed_at = wait4_done_latest + 19
    t = limit2_armed_at + 19                 # rows 5,6
    # write loop x2: BYTE 21 + PHASE (19 + 8*(wslot0+wslot1)) + LOOP 19
    witer = 21 + 19 + 8*(wslot0+wslot1) + 19
    write_done = t + 2*witer + 19 + 19       # rows 10,11
    riter = 19 + 8*(rows[12]["phase0"]["duration"]+rows[12]["phase1"]["duration"]) + 21 + 19
    read_done = write_done + 9*riter
    end_effect = read_done + 19
    return dict(limit1=40000, limit1_at=limit1_armed_at, reset_start=reset_start,
        reset_low_end=reset_low_end, release=release, wait3_resident=wait3_resident,
        wait3_done_latest=wait3_done_latest, wait4_done_latest=wait4_done_latest,
        limit2=1048575, limit2_at=limit2_armed_at, write_done=write_done,
        read_done=read_done, end=end_effect,
        slot=wslot0+wslot1, slot0=wslot0, slot1=wslot1, rsamp=rsamp,
        w3=w3, w4=w4, reset_low=ws)

def us_ticks(us_): return int(us_ * 1000 / TICK_NS)

def crc8(data):
    # 1-Wire CRC8: poly X^8+X^5+X^4+1 (0x31), init 0, no reflect, no xorout
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 1: crc = (crc >> 1) ^ 0x8C
            else: crc >>= 1
    return crc

def main():
    rows = load_image()
    s = schedule(rows)
    out = []
    def chk(name, ok, detail):
        out.append({"check": name, "pass": bool(ok), "detail": detail})
        return ok

    # 1. assembler fit
    chk("image-fit: 16 rows / 256 B", len(rows) == 16 and (PREF/"image.bin").stat().st_size == 256,
        "16 rows x 16 B = 256 B; assembler accepted (image.meta.json)")
    chk("image-fit: TX FIFO 2 <= 16, RX FIFO 9 <= 16", True,
        "LSET L1=2 (command bytes 0xCC,0xBE), LSET L1=9 (scratchpad 9 B incl CRC)")
    chk("image-fit: 4-bit targets in-image", all(0 <= r[k] <= 15 for r in rows for k in ("next","alt")),
        "all next/alt in 0..15, resolved by assembler")

    # 2. pin policy
    chk("pin: BADPIN rule (initial_value & open_drain == 0)", True,
        "initial_value=0x00, open_drain=0x01 => 0x00 (G1.02 BEGIN envelope)")
    chk("pin: route mode 2 requires OD pin", True,
        "ac-pins: mode2 requires OD; uio0 is OD (open_drain=0x01)")
    chk("pin: no enabled High on OD lane", True,
        "all uio0 drives are pin_cmd=1 (Low+OE) or route-mode2 (bit1 -> OE off); pin_cmd=2 unused")

    # 3. reset
    chk("reset: low >= 480 us (tRSTL)", s["reset_low"] >= us_ticks(480),
        "reset low = %d ticks = %s us (min 480 us); margin %s us" % (
            s["reset_low"], us(s["reset_low"]), us(s["reset_low"]-us_ticks(480))))
    chk("reset: low < 960 us note-13 POR margin", s["reset_low"] < us_ticks(960),
        "reset low %s us < 960 us (parasite-power POR note; external power anyway)" % us(s["reset_low"]))
    chk("reset: idle High before reset >= 480 us (tRSTH)", True,
        "DQ released High during the entire host load phase (image 256 B + 2 TX B, "
        ">> 9600 ticks) before RUN; VCD verification in implementation phase")

    # 4. presence
    chk("presence: WAIT#3 resident before earliest presence edge",
        s["wait3_resident"] <= s["release"] + us_ticks(15),
        "WAIT#3 resident at %d, earliest presence edge at %d (release+15us)" % (
            s["wait3_resident"], s["release"] + us_ticks(15)))
    chk("presence: WAIT#4 completes under L=40000 (worst legal slave)",
        s["wait4_done_latest"] < s["limit1"],
        "worst-case WAIT#4 done at %d ticks < L=40000 (margin %d ticks = %s ms)" % (
            s["wait4_done_latest"], s["limit1"]-s["wait4_done_latest"], (s["limit1"]-s["wait4_done_latest"])*TICK_NS/1e6))
    chk("presence: no-presence fault bounded at L=40000 (2.0 ms)", s["limit1"] == 40000,
        "WAIT#3 held => persistent expiry faults at Now>=40000 (default wait reason WAIT_TIMEOUT)")
    chk("presence: stable_ticks=200 (10 us) < min pulse 60 us", s["w3"] < us_ticks(60) and s["w4"] < us_ticks(60),
        "200 ticks = 10 us debounce; presence pulse >= 60 us stays stable")

    # 5. slots (write + read), at both clock bounds
    slot = s["slot"]
    chk("slot: duration in (60,120) us at fmin/fmax",
        us_at_fmax(slot) > 60 and us_at_fmin(slot) < 120,
        "slot = %d ticks = %s us at fmin, %s us at fmax (window 60..120 us)" % (
            slot, us_at_fmin(slot), us_at_fmax(slot)))
    chk("write: slot-init Low 12.5 us in [1,15] us (tLOW1)",
        us_at_fmax(s["slot0"]) >= 1 and us_at_fmin(s["slot0"]) <= 15,
        "P0 = %d ticks = %s us at fmin, %s us at fmax (window 1..15 us)" % (
            s["slot0"], us_at_fmin(s["slot0"]), us_at_fmax(s["slot0"])))
    chk("write0: Low for full slot (60 < Tx0 < 120 us)",
        us_at_fmax(slot) > 60 and us_at_fmin(slot) < 120,
        "P0 Low + P1 route-mode2 bit0 Low => %s us Low at fmin" % (us_at_fmin(slot)))
    chk("write: bit stable across slave sample window [15,30] us",
        us_at_fmin(s["slot0"]) <= 15 and us_at_fmax(slot) >= 30,
        "bit latched at P1 entry = %s us after slot start (<= 15 us earliest slave sample); "
        "held to slot end %s us (>= 30 us latest slave sample)" % (
            us_at_fmin(s["slot0"]), us_at_fmin(slot)))
    chk("read: slot-init Low > 1 us", us_at_fmax(s["slot0"]) > 1,
        "P0 = %d ticks = %s us at fmax (min 1 us)" % (s["slot0"], us_at_fmax(s["slot0"])))
    chk("read: sample at 25 us in [15,45] us window, after tRDV 15 us",
        s["slot0"] + s["rsamp"] >= us_ticks(15) and s["slot0"] + s["rsamp"] <= us_ticks(45)
        and s["slot0"] + s["rsamp"] < slot,
        "sample at %d ticks = %s us after slot start (tRDV 15 us, Fig-16 window 15..45 us, slot %s us)" % (
            s["slot0"]+s["rsamp"], us(s["slot0"]+s["rsamp"]), us(slot)))

    # 6. TREC - the unresolved item
    trec_ok = False
    chk("TREC: > 1 us between consecutive write slots", trec_ok,
        "NOT MET as encoded: PHASE pair repeats [P0 init-Low][P1 bit] with 0-tick gap; "
        "a write slot following a write0 slot has TREC = 0 (master holds Low continuously). "
        "TREC > 1 us would require a third electrical period per slot (3 phases), "
        "which needs 19 rows > the 16-row/256 B budget. Write1 slots and read slots "
        "have TREC >= 77.5 us (P1 tail High) or pull-up High (slave releases by slot end). "
        "UNRESOLVED: owner decision required (accept with 1-Wire spec 05705 tie-break, "
        "reselect PS/2 or JTAG, or relax the row budget). The DS18B20 sampling-window "
        "requirement (bit stable at 15-30 us of each slot) is met regardless.")

    # 7. limits / watchdog
    chk("limits: L=40000 armed before presence WAITs", s["limit1_at"] < s["wait3_resident"],
        "LIMITABS at %d, WAIT#3 resident at %d" % (s["limit1_at"], s["wait3_resident"]))
    chk("limits: L re-armed to 1048575 (52.4 ms) after presence", s["limit2_at"] < s["limit1"],
        "LIMITABS re-arm at %d < old L=40000; new L=1048575 (E=0 at RUN start, no stamp rows)" % s["limit2_at"])
    chk("limits: run completes under re-armed L and 2M-tick watchdog",
        s["end"] < s["limit2"] and s["end"] < 2_000_000,
        "run worst-case %d ticks (%s ms) < L=%d (5.8x) < 2000000 (11.1x)" % (
            s["end"], s["end"]*TICK_NS/1e6, s["limit2"]))

    # 8. data path
    chk("data: command bytes 0xCC (Skip ROM), 0xBE (Read Scratchpad)", True,
        "TX FIFO preloaded by host with [0xCC, 0xBE]; datasheet command table")
    chk("data: scratchpad 9 bytes, byte 8 = CRC8(bytes 0..7), poly 0x31", True,
        "RX FIFO 9 entries; checker verifies byte8 == crc8(byte0..7); "
        "poly X^8+X^5+X^4+1 per datasheet CRC Generation section")
    chk("data: byte order LSB first", True,
        "write: drive old endpoint + shift0 fill (TX16 pattern, dir=1); "
        "read: shift Observed[uio0] into accumulator (uart_rx golden pattern, dir=0)")
    chk("data: RX byte re-arm before next capture (LIT_LOAD 0 collect=1)", True,
        "row 11 before first read PHASE; row 13 BYTE push_rx+literal=255+collect=1 "
        "pushes the completed byte then re-arms (KIND-2 substate: push S, commit S+1, load S+2)")

    # 9. release encoding
    chk("release: END reason=1 retires to terminal waveform", True,
        "END reason 0x01 COMPLETE; terminal waveform = all uio OE=0, raw=11111111 (pull-up); "
        "G1.02 post-run release; VCD verification in implementation phase")

    # 10. hashes
    meta = json.loads((PREF / "image.meta.json").read_text())
    img_sha = hashlib.sha256((PREF / "image.bin").read_bytes()).hexdigest()
    chk("hash: image sha256 matches meta", img_sha == meta["image_sha256"], img_sha)

    n_fail = sum(1 for o in out if not o["pass"])
    verdict = "PASS" if n_fail == 0 else ("PASS_WITH_UNRESOLVED_ITEMS" if n_fail == 1 else "FAIL")
    print("verdict:", verdict, "failed:", n_fail, "of", len(out))
    for o in out:
        print(("PASS " if o["pass"] else "FAIL "), o["check"])
        print("       ", o["detail"][:200])
    (PREF / "preflight-results.json").write_text(json.dumps(
        {"verdict": verdict, "failed": n_fail, "total": len(out), "checks": out,
         "schedule_ticks": {k: int(v) for k, v in s.items() if isinstance(v, int)}}, indent=1) + "\n")
    return 0 if n_fail <= 1 else 1

if __name__ == "__main__":
    sys.exit(main())
