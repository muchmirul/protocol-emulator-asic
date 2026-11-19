#!/usr/bin/env python3
"""G5.01 scenario generator.

Families (design.md):
  H1 reset during activity   H2 input phases / legal extremes   H3 host delays
  H4 buffer boundaries       H5 malformed requests              S1/S1b seeded
  F1/F2/F3 fault-injection negative controls (must_detect)

Oracles: build_g501.KIND_TERM (B17 reference terminals, G4.04 B17 re-verification
15/15); expected frame statuses per B17 host RTL branch audit (s4/s5/s6 patterns);
WAIT-row linearity (stretch window = X - 35, offset derived from measured
stretch-ok); peer-grid artifact (sdel 299 -> -1 tick, G4.05 A/B).
"""
import copy, json, random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_g501 as bb

G404 = Path("/home/dev/protocol-emulator-asic-qwen/evidence/G4/g404-switching-2026-11-17")
S3 = json.loads((G404 / "scenarios/s3-full-baseline.json").read_text())
OUT = HERE.parent / "scenarios"


def extract_segments():
    """Return (items_template, seg_expect) for each of the 15 s3 segments.
    Each template: pinmode .. [READRX?] peer_off STOP pin_probe STAT (trailing)."""
    items = S3["items"]
    expsegs = S3["expect"]["segments"]
    templates = []
    pos = 2  # after initial DISC, STAT
    for k, es in enumerate(expsegs):
        wt = next(i for i, it in enumerate(items) if it["type"] == "wait_terminal" and i >= pos)
        pp = next(i for i in range(wt + 1, len(items)) if items[i]["type"] == "pin_probe")
        st = next(i for i in range(pp + 1, len(items)) if items[i]["type"] == "frame" and items[i]["op"] == 1)
        templates.append((copy.deepcopy(items[pos:st + 1]), es))
        pos = st + 1
    assert pos == len(items), f"segment extraction consumed {pos}/{len(items)} items"
    return templates


SEGS = extract_segments()
BY_LABEL = {es["label"]: (t, es) for t, es in SEGS}


def frames_of(tpl):
    return [it for it in tpl if it["type"] == "frame"]


def frame_status_map(statuses, start_idx=0):
    """statuses aligned to the segment's frames (in order); returns {frame_index: status}."""
    out = {}
    for i, (it, st) in enumerate(zip(frames_of([*tpl_ref]), statuses)):
        pass
    return out


def seg_frame_indices(items, seg_start_item_pos):
    """Absolute frame index (within the full scenario) of each frame item in a segment
    placed at items[seg_start_item_pos:seg_start_item_pos+len(seg)]."""
    base = sum(1 for it in items[:seg_start_item_pos] if it["type"] == "frame")
    return [base + i for i, it in enumerate(items[seg_start_item_pos:seg_start_item_pos + len(items)]) if it["type"] == "frame"] if False else base


def build_spec(name, desc, items, peers, expect, timeout_s=900, seed=None, family=None, test_ids=None,
               claim=None, coverage_note=None, dut_mod=None):
    spec = {"name": name, "desc": desc, "items": items, "peers": peers, "expect": expect,
            "timeout_s": timeout_s, "family": family, "test_ids": test_ids or name}
    if seed is not None:
        spec["seed"] = seed
    if claim:
        spec["claim"] = claim
    if coverage_note:
        spec["coverage_note"] = coverage_note
    if dut_mod:
        spec["dut_mod"] = dut_mod
    return spec


def write(spec):
    for it in spec["items"]:
        if it["type"] == "frame" and "payload" not in it:
            it["payload"] = []
    OUT.mkdir(exist_ok=True)
    (OUT / f"{spec['name']}.json").write_text(json.dumps(spec, indent=1))
    print(f"wrote {spec['name']}.json ({len(spec['items'])} items)")


def base_expect(extra_frames=None, status_frames=None, pins=None, expect_runstarts=None):
    exp = {}
    if extra_frames:
        exp["frames"] = extra_frames
    if status_frames:
        exp["status_frames"] = status_frames
    if pins:
        exp["pins"] = pins
    if expect_runstarts is not None:
        exp["expect_runstarts"] = expect_runstarts
    return exp


# ------------------------------------------------------------------ H1
def h1_reset_midrun(prog_label, reset_delay, seg_kind, od=0, extra_wait=None):
    """load + START + (wait_running) + delay + reset_mid + wait_terminal(int, kind null)
    + full reload + clean run. Returns (items, peers, expect)."""
    tpl, es = BY_LABEL[prog_label]
    peer = es["peer"]
    # split template: leading (pinmode..START) and trailing (wait_terminal..STAT)
    wt_i = next(i for i, it in enumerate(tpl) if it["type"] == "wait_terminal")
    lead = tpl[:wt_i]
    tail = tpl[wt_i + 1:]
    int_label = "int_" + prog_label
    run2_label = "rerun_" + prog_label
    items = []
    items += [{"type": "frame", "op": 0}, {"type": "frame", "op": 1}]
    items += lead
    # peer off for the interrupted run (monitor only; keeps CAP counts clean), on for the re-run
    items.append({"type": "peer_off", "peer": peer})
    items.append({"type": "wait_running", "label": "wr_" + prog_label, "bound": 2000})
    items.append({"type": "delay", "ticks": reset_delay})
    items.append({"type": "reset_mid", "label": "rm_" + prog_label, "ticks": 8})
    items.append({"type": "wait_terminal", "label": int_label, "bound": 2000})
    # reload: full template as-is — its own pinmode+peer_on re-enable the peer AFTER pad
    # reconfiguration (s3 ordering). A peer_on inserted before pinmode captures the
    # post-reset TX-pin settling edge as a spurious byte.
    reload_items = [dict(it, label=run2_label) if it.get("type") == "wait_terminal" else it for it in tpl]
    items += reload_items
    # peers: same peer object (its capture list must hold the clean 16 for the re-run;
    # the interrupted run drives 0 complete bytes by construction (reset_delay < first-byte time))
    peers = copy.deepcopy([p for p in S3["peers"] if p.get("label") == peer])
    exp = base_expect(expect_runstarts=2)
    exp["segments"] = [
        {"label": int_label, "peer": peer, "kind": None},
        {"label": run2_label, "peer": peer, "kind": seg_kind},
    ]
    exp["status_frames"] = {"1": {"state": 1, "flags": 0}}
    return items, peers, exp


def main():
    # H1: reset during activity
    for name, prog, delay, kind, od in [
        ("h1-uart-midrun", "run_uart_tx", 500, "uart_tx16", 0),
        ("h1-spi-midrun", "run_spi0", 150, "spi0_16", 0),
        ("h1-i2c-midrun", "run_i2c_w100", 500, "i2c_w16_100", 0x03),
    ]:
        items, peers, exp = h1_reset_midrun(prog, delay, kind, od)
        write(build_spec(name,
            f"H1 reset during activity: {prog} interrupted mid-run (reset at +{delay} ticks, before first complete byte), "
            f"clean re-run completes at B17 reference",
            items, peers, exp, family="H1",
            test_ids=f"G5.01-H1 {prog}"))
    # H1-midload: reset after partial load (no run started), then full clean load+run
    tpl, es = BY_LABEL["run_uart_tx"]
    items = [{"type": "frame", "op": 0}, {"type": "frame", "op": 1}]
    # partial load: BEGIN + 4 of 16 WRITEs, then reset
    f = frames_of(tpl)
    items += f[:5]  # BEGIN + 4 WRITEs
    items.append({"type": "reset_mid", "label": "rm_midload", "ticks": 8})
    items.append({"type": "pin_probe", "label": "p_midload"})
    items.append({"type": "frame", "op": 1})
    # full clean load+run (whole template)
    items += copy.deepcopy(tpl)
    peers = copy.deepcopy([p for p in S3["peers"] if p.get("label") == es["peer"]])
    exp = base_expect(expect_runstarts=1)
    exp["segments"] = [{"label": es["label"], "peer": es["peer"], "kind": es["kind"]}]
    exp["status_frames"] = {"1": {"state": 1, "flags": 0}}
    write(build_spec("h1-midload", "H1 reset during load (after 4 of 16 WRITE frames): no execution started; full reload + run completes at reference",
                     items, peers, exp, family="H1", test_ids="G5.01-H1 midload"))

def frame_idx_at(items, pos):
    """0-based frame index (counting frame items) of the frame item located at items[pos]."""
    assert items[pos]["type"] == "frame"
    return sum(1 for it in items[:pos] if it["type"] == "frame")


def frames_in(items, pos0, pos1):
    """(rel_offset_within_segment, frame) pairs for frame items in items[pos0:pos1]."""
    out = []
    base = sum(1 for it in items[:pos0] if it["type"] == "frame")
    for off in range(pos0, pos1):
        if items[off]["type"] == "frame":
            out.append((base + sum(1 for it in items[pos0:off + 1] if it["type"] == "frame")
                        - sum(1 for it in items[pos0:pos0] if it["type"] == "frame"), items[off]))
    return out


# ------------------------------------------------------------------ H2
def main_h2():
    # H2-all256-tx: 16 uart_tx runs, ARM tx-bytes slice k covering bytes 0..255
    tpl, es = BY_LABEL["run_uart_tx"]
    peer = es["peer"]
    items = [{"type": "frame", "op": 0}, {"type": "frame", "op": 1}]
    peers = copy.deepcopy([p for p in S3["peers"] if p.get("label") == peer])[0]
    peers["count"] = 256  # capture all 16 runs x 16 bytes
    peers = [copy.deepcopy(peers)]
    exp_seg = []
    exp_frames = {}
    exp_status = {"1": {"state": 1, "flags": 0}}
    for k in range(16):
        t = copy.deepcopy(tpl)
        lab = f"run256_{k}"
        # rename wait_terminal label
        wt_i = next(i for i, it in enumerate(t) if it["type"] == "wait_terminal")
        t[wt_i]["label"] = lab
        # replace ARM tx bytes (payload[2:18]) with slice k
        arm_i = next(i for i, it in enumerate(t) if it["type"] == "frame" and it["op"] == 0x20)
        t[arm_i]["payload"][2:18] = [16 * k + i for i in range(16)]
        items += t
        exp_seg.append({"label": lab, "peer": peer, "kind": "uart_tx16",
                        "cap_bytes": [16 * k + i for i in range(16)], "cap_offset": 16 * k})
    exp = base_expect(expect_runstarts=16)
    exp["segments"] = exp_seg
    exp["status_frames"] = exp_status
    write(build_spec("h2-all256-tx", "H2 legal extremes: all 256 byte values transmitted across 16 runs (data-value sweep); each run at reference ticks 29113",
                     items, peers, exp, family="H2", test_ids="G5.01-H2 all256-tx"))
    # H2-i2c-stretch-90000: legal maximum-class I2C stretch (90000 ticks < WAIT-row limit 100000)
    tpl, es = BY_LABEL["run_i2c_st"]
    peer = es["peer"]
    t = copy.deepcopy(tpl)
    wt = next(i for i, it in enumerate(t) if it["type"] == "wait_terminal")
    t[wt]["bound"] = 120000
    items = [{"type": "frame", "op": 0}, {"type": "frame", "op": 1}] + t
    p = copy.deepcopy(next(x for x in S3["peers"] if x.get("label") == peer))
    p["stretch_ticks"] = 90000
    exp = base_expect(expect_runstarts=1)
    exp["segments"] = [{"label": es["label"], "peer": peer, "kind": None, "term_override":
                        {"done": 1, "fault": 0, "ticks": 91021, "tx": 2, "rx": 0, "reason": "01"}}]
    exp["status_frames"] = {"1": {"state": 1, "flags": 0}}
    write(build_spec("h2-i2c-stretch-90000", "H2 legal extreme: I2C slave stretch 90000 ticks (WAIT-row limit fault at 100000; linear WAIT window = X-35, offset from measured stretch-ok exec7/commit556/window465) -> terminal 1521+89500=91021",
                     items, [p], exp, family="H2", test_ids="G5.01-H2 stretch-90000", timeout_s=600))


# ------------------------------------------------------------------ H3
def main_h3():
    # H3-slow-host: uart_tx with 200-tick delays between every load frame (host pacing)
    tpl, es = BY_LABEL["run_uart_tx"]
    peer = es["peer"]
    t = copy.deepcopy(tpl)
    items = [{"type": "frame", "op": 0}, {"type": "frame", "op": 1}]
    for it in t:
        items.append(copy.deepcopy(it))
        if it["type"] == "frame" and it["op"] in (0x10, 0x11, 0x12, 0x20):
            items.append({"type": "delay", "ticks": 200})
    peers = copy.deepcopy([p for p in S3["peers"] if p.get("label") == peer])
    exp = base_expect(expect_runstarts=1)
    exp["segments"] = [{"label": es["label"], "peer": peer, "kind": es["kind"]}]
    exp["status_frames"] = {"1": {"state": 1, "flags": 0}}
    write(build_spec("h3-slow-host", "H3 host delays: 200-tick host pacing between every load frame; run ticks unaffected (host delays are outside the execution window) -> reference terminal",
                     items, peers, exp, family="H3", test_ids="G5.01-H3 slow-host"))
    # H3-peer-pause: uart_rx with peer sdel 1000 (peer waits 700 longer than the 300 reference)
    tpl, es = BY_LABEL["run_uart_rx"]
    peer = es["peer"]
    t = copy.deepcopy(tpl)
    items = [{"type": "frame", "op": 0}, {"type": "frame", "op": 1}]
    items += t
    peers = copy.deepcopy([p for p in S3["peers"] if p.get("label") == peer])
    peers[0]["start_delay"] = 1000
    exp = base_expect(expect_runstarts=1)
    exp["segments"] = [{"label": es["label"], "peer": peer, "kind": None, "term_override":
                        {"done": 1, "fault": 0, "ticks": 28784, "tx": 0, "rx": 16, "reason": "01"}}]
    exp["status_frames"] = {"1": {"state": 1, "flags": 0}}
    write(build_spec("h3-peer-pause", "H3 host/peer delays: peer first-start delayed to sdel=1000 (reference 300); WAIT window grows by exactly +700 (continuous WAIT, G4.05 linearity) -> 28084+700=28784",
                     items, peers, exp, family="H3", test_ids="G5.01-H3 peer-pause"))
    # H3-sdel-299-300: A/B peer-grid artifact: sdel 299 -> 28083, sdel 300 -> 28084
    tpl, es = BY_LABEL["run_uart_rx"]
    peer = es["peer"]
    t1 = copy.deepcopy(tpl)
    wt = next(i for i, it in enumerate(t1) if it["type"] == "wait_terminal")
    t1[wt]["label"] = "run_rx_299"
    t2 = copy.deepcopy(tpl)
    t2[wt]["label"] = "run_rx_300"
    # second segment needs a fresh peer instance (different label) + pinmode between
    p2 = copy.deepcopy(next(p for p in S3["peers"] if p.get("label") == peer))
    p2["label"] = "uart_rx_b"
    p2["start_delay"] = 300
    p1 = copy.deepcopy(next(p for p in S3["peers"] if p.get("label") == peer))
    p1["start_delay"] = 299
    # rename peer references in t2 to the new label
    for it in t2:
        if it.get("peer") == peer:
            it["peer"] = "uart_rx_b"
    items = [{"type": "frame", "op": 0}, {"type": "frame", "op": 1}]
    items += t1
    items += t2
    exp = base_expect(expect_runstarts=2)
    exp["segments"] = [
        {"label": "run_rx_299", "peer": "uart_rx", "kind": None, "term_override":
         {"done": 1, "fault": 0, "ticks": 28083, "tx": 0, "rx": 16, "reason": "01"}},
        {"label": "run_rx_300", "peer": "uart_rx_b", "kind": None, "term_override":
         {"done": 1, "fault": 0, "ticks": 28084, "tx": 0, "rx": 16, "reason": "01"}},
    ]
    exp["status_frames"] = {"1": {"state": 1, "flags": 0}}
    write(build_spec("h3-sdel-299-300", "H3 peer-grid A/B: sdel=299 -> 28083 (G2.04 absolute-time reference), sdel=300 -> 28084 (host-stack grid, +1 artifact proven in G4.05 A/B)",
                     items, [p1, p2], exp, family="H3", test_ids="G5.01-H3 sdel A/B"))

# ------------------------------------------------------------------ H4
def minimal(items, peers, exp, name, desc, timeout_s=300):
    write(build_spec(name, desc, items, peers, exp, family="H4", test_ids=f"G5.01-H4 {name}", timeout_s=timeout_s))


def main_h4():
    DISC = {"type": "frame", "op": 0}
    STAT = {"type": "frame", "op": 1}
    # h4-arm-noimg: ARM in EMPTY -> S_BADSTATE (4); STOP -> STOPPED
    items = [DISC, STAT,
             {"type": "frame", "op": 0x20, "payload": [0, 0]},
             {"type": "frame", "op": 0x7F},
             copy.deepcopy(STAT)]
    exp = base_expect({"2": 4}, {"1": {"state": 1, "flags": 0}, "4": {"state": 7, "flags": 0}})
    minimal(items, [], exp, "h4-arm-noimg", "H4 buffer boundary: ARM with zero image loaded (no BEGIN/WRITE) -> S_BADSTATE, no core action, no execution; STOP -> STOPPED")
    # h4-write-after-commit: valid load, then out-of-order WRITE in READY -> S_BADSTATE
    tpl, es = BY_LABEL["run_uart_tx"]
    f = frames_of(tpl)
    # BEGIN + 16 WRITE + COMMIT, then a stray WRITE, RECOVER
    stray = copy.deepcopy(f[5])
    items = [DISC, STAT] + copy.deepcopy(f[:18]) + [copy.deepcopy(stray),
             {"type": "frame", "op": 0x02}, copy.deepcopy(STAT)]
    n_frames_before_stray = 2 + 18
    exp = base_expect({str(2 + 18): 4}, {"1": {"state": 1, "flags": 0},
                                         "22": {"state": 1, "flags": 0}})
    minimal(items, [], exp, "h4-write-after-commit", "H4 buffer boundary: WRITE after COMMIT (state READY) -> S_BADSTATE (sticky set); RECOVER clears to EMPTY")
    # h4-img257: BEGIN declaring 257 bytes (> CAP 256) -> S_RANGE at BEGIN
    tpl, es = BY_LABEL["run_uart_tx"]
    f = frames_of(tpl)
    bad_begin = copy.deepcopy(f[0])
    # BEGIN payload: [0x28,0xC1,fmt, len_lo, len_hi, 0,0, crc_lo,crc_hi, allow,od,oe,val] — len at [3:5]
    n = bad_begin["payload"]
    n[3] = 257 & 0xFF
    n[4] = (257 >> 8) & 0xFF
    # recompute CRC over [op? no: over the 13 payload bytes as the frame CRC covers op+len+payload]
    raw = bytes([0x10, 13] + [b & 0xFF for b in n])
    c = bb.crc16(raw)
    n[6] = c & 0xFF
    n[7] = c >> 8
    items = [DISC, STAT, bad_begin,
             {"type": "frame", "op": 0x02}, copy.deepcopy(STAT)]
    exp = base_expect({"2": 5}, {"1": {"state": 1, "flags": 0},
                                 "4": {"state": 1, "flags": 0}})
    minimal(items, [], exp, "h4-img257", "H4 buffer boundary: image length 257 (> 256-byte CAP) -> S_RANGE rejected at BEGIN; RECOVER -> EMPTY")
    # h4-seal-zero: BEGIN + COMMIT with zero WRITEs -> S_INCOMPLETE (7) -> FAULT (B12); ARM in FAULT -> S_BADSTATE; RECOVER
    tpl, es = BY_LABEL["run_uart_tx"]
    f = frames_of(tpl)
    items = [DISC, STAT,
             copy.deepcopy(f[0]),                      # BEGIN
             {"type": "frame", "op": 0x12},            # COMMIT (zero writes)
             copy.deepcopy(STAT),
             {"type": "frame", "op": 0x20, "payload": [16, 16, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]},
             {"type": "frame", "op": 0x02},            # RECOVER
             copy.deepcopy(STAT)]
    exp = base_expect({"3": 7, "5": 4},
                      {"1": {"state": 1, "flags": 0},
                       "4": {"state": 8, "flags": 4},
                       "7": {"state": 1, "flags": 0}})
    minimal(items, [], exp, "h4-seal-zero", "H4 buffer boundary: COMMIT with zero image writes -> S_INCOMPLETE (0x07) traps to FAULT (B12); ARM in FAULT -> S_BADSTATE; RECOVER -> EMPTY (s5 pattern)")

# ------------------------------------------------------------------ H5
def main_h5():
    DISC = {"type": "frame", "op": 0}
    STAT = {"type": "frame", "op": 1}
    RECOV = {"type": "frame", "op": 0x02}
    tpl, es = BY_LABEL["run_uart_tx"]
    f = frames_of(tpl)
    # h5-badop: unassigned opcode 0x55 -> S_BADOPEC (1), sticky; RECOVER clears
    badop = {"type": "frame", "op": 0x55, "payload": []}
    items = [DISC, STAT, badop, copy.deepcopy(STAT), RECOV, copy.deepcopy(STAT)]
    exp = base_expect({"2": 1},
                      {"1": {"state": 1, "flags": 0}, "3": {"state": 1, "flags": 4},
                       "5": {"state": 1, "flags": 0}})
    write(build_spec("h5-badop", "H5 malformed request: unassigned opcode 0x55 -> S_BADOPEC (0x01), sticky host error; RECOVER clears (s4 pattern)",
                     items, [], exp, family="H5", test_ids="G5.01-H5 badop"))
    # h5-crc8: 8 corrupted BEGIN frames (each CRC low-byte bit 0..7 flipped): first -> S_BADCRC (3)+sticky; rest -> S_BADSTATE (4, sticky blocks BEGIN)
    begins = []
    for b in range(8):
        bd = copy.deepcopy(f[0])
        bd["crc_flip_bit"] = b
        begins.append(bd)
    items = [DISC, STAT] + begins + [RECOV, copy.deepcopy(STAT)]
    # RTL frame-validation order: length -> CRC -> opcode dispatch (sticky/state checks).
    # A corrupted frame fails at CRC before the sticky check is reached, so ALL 8 return S_BADCRC.
    # frames: DISC0 STAT1 BEGIN2..9 RECOVER10 STAT11
    exp = base_expect({str(2 + i): 3 for i in range(8)},
                      {"1": {"state": 1, "flags": 0}, "11": {"state": 1, "flags": 0}})
    write(build_spec("h5-crc8", "H5 malformed request: each of the 8 CRC low-byte bit positions faulted on a BEGIN frame; first -> S_BADCRC (0x03) + sticky, subsequent -> S_BADSTATE (sticky blocks BEGIN); RECOVER clears",
                     items, [], exp, family="H5", test_ids="G5.01-H5 crc-bitflip-8"))
    # h5-badkey: valid load + ARM + START with wrong key -> S_BADKEY (0x0D); STOP -> STOPPED; clean re-run
    t = copy.deepcopy(tpl)
    wt = next(i for i, it in enumerate(t) if it["type"] == "wait_terminal")
    t[wt]["label"] = "run_badkey_rerun"
    arm_i = next(i for i, it in enumerate(t) if it["type"] == "frame" and it["op"] == 0x20)
    start_i = next(i for i, it in enumerate(t) if it["type"] == "frame" and it["op"] == 0x21)
    badstart = {"type": "frame", "op": 0x21, "payload": [0x00, 0x00]}
    items = [DISC, STAT] + copy.deepcopy(f[:19]) + [badstart,
             {"type": "frame", "op": 0x7F}, copy.deepcopy(STAT)] + t
    # indices: DISC0 STAT1 BEGIN2 WRITE3..18 COMMIT19 ARM20 START(badkey)21 STOP22 STAT23, then rerun frames 24..
    exp = base_expect({"21": 13},
                      {"1": {"state": 1, "flags": 0}, "23": {"state": 7, "flags": 0}})
    exp["expect_runstarts"] = 1
    exp["segments"] = [{"label": "run_badkey_rerun", "peer": es["peer"], "kind": es["kind"]}]
    peers = copy.deepcopy([p for p in S3["peers"] if p.get("label") == es["peer"]])
    write(build_spec("h5-badkey", "H5 malformed request: START with wrong key -> S_BADKEY (0x0D), no execution; STOP -> STOPPED; clean re-run completes at reference",
                     items, peers, exp, family="H5", test_ids="G5.01-H5 badkey"))
    # h5-afterstop: full clean run, then ARM after STOP -> S_BADSTATE (state STOPPED)
    t = copy.deepcopy(tpl)
    items = [DISC, STAT] + t + [{"type": "frame", "op": 0x20, "payload": [16, 16, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]},
                                copy.deepcopy(STAT)]
    # last frame index of template: 2 + len(frames_of(t))
    arm_after = 2 + len(frames_of(t))
    stat_after = arm_after + 1
    # the rejected ARM sets sticky (every non-OK frame does) -> final STAT flags=4 until RECOVER
    exp = base_expect({str(arm_after): 4},
                      {"1": {"state": 1, "flags": 0}, str(stat_after): {"state": 7, "flags": 4}})
    exp["expect_runstarts"] = 1
    exp["segments"] = [{"label": es["label"], "peer": es["peer"], "kind": es["kind"]}]
    peers = copy.deepcopy([p for p in S3["peers"] if p.get("label") == es["peer"]])
    write(build_spec("h5-afterstop", "H5 malformed request: ARM after STOP (state STOPPED) -> S_BADSTATE; no second execution",
                     items, peers, exp, family="H5", test_ids="G5.01-H5 afterstop"))
    # h5-doublerun: double START — second START during RUN -> S_BUSYRUN (0x0B); run completes clean
    t = copy.deepcopy(tpl)
    start_i = next(i for i, it in enumerate(t) if it["type"] == "frame" and it["op"] == 0x21)
    t.insert(start_i + 1, {"type": "frame", "op": 0x21, "payload": [0xC3, 0x3C]})
    items = [DISC, STAT] + t
    # frame index of the second START = DISC+STAT + number of template frames before the insertion point
    second_start_idx = 2 + sum(1 for it in t[:start_i + 1] if it["type"] == "frame")
    exp = base_expect({str(second_start_idx): 11}, {"1": {"state": 1, "flags": 0}})
    exp["expect_runstarts"] = 1
    exp["segments"] = [{"label": es["label"], "peer": es["peer"], "kind": es["kind"]}]
    peers = copy.deepcopy([p for p in S3["peers"] if p.get("label") == es["peer"]])
    write(build_spec("h5-doublerun", "H5 malformed request: second START while running -> S_BUSYRUN (0x0B); the run is undisturbed and completes at reference",
                     items, peers, exp, family="H5", test_ids="G5.01-H5 doublerun"))

# ------------------------------------------------------------------ F variants (negative controls)
def main_f():
    DISC = {"type": "frame", "op": 0}
    STAT = {"type": "frame", "op": 1}
    tpl, es = BY_LABEL["run_uart_rx"]
    peer = es["peer"]
    f = frames_of(tpl)
    # F1-clean: standard uart_rx run (peer phase_shift=0)
    t = copy.deepcopy(tpl)
    items = [DISC, STAT] + t
    p = copy.deepcopy(next(x for x in S3["peers"] if x.get("label") == peer))
    p["phase_shift"] = 0
    exp = base_expect(expect_runstarts=1)
    exp["segments"] = [{"label": es["label"], "peer": peer, "kind": es["kind"]}]
    exp["status_frames"] = {"1": {"state": 1, "flags": 0}}
    write(build_spec("f1-clean", "F1 negative control (clean twin): peer drives on-nominal grid; run completes at reference 28084",
                     items, [p], exp, family="F1", test_ids="G5.01-F1 clean"))
    # F1-shift: data-bit phase shifted +100 ticks from byte 8 (DUT samples at bit center, tick 87/174 -> samples cross into adjacent bits -> corrupted bytes -> READRX mismatch / fault)
    t = copy.deepcopy(tpl)
    wt = next(i for i, it in enumerate(t) if it["type"] == "wait_terminal")
    t[wt]["label"] = "run_f1shift"
    items = [DISC, STAT] + t
    p = copy.deepcopy(next(x for x in S3["peers"] if x.get("label") == peer))
    p["phase_shift"] = 100
    p["shift_byte"] = 8
    exp = base_expect(expect_runstarts=1)
    exp["must_detect"] = ["run_f1shift"]
    exp["segments"] = [{"label": "run_f1shift", "peer": peer, "kind": es["kind"]}]
    exp["status_frames"] = {"1": {"state": 1, "flags": 0}}
    write(build_spec("f1-shift", "F1 FAULT INJECTION (must be detected): peer data-bit phase shifted +100 ticks from byte 8 (start edge stays on grid — DUT locks to it; data-bit edges move vs the sample point) -> corrupted rx bytes; clean twin f1-clean passes",
                     items, [p], exp, family="F1", test_ids="G5.01-F1 shift",
                     claim="negative control: the suite must NOT pass with corrupted samples"))
    # F2-clean: zero-write COMMIT -> S_INCOMPLETE (7) traps to FAULT (B12): state 8, sticky; RECOVER clears
    items = [DISC, STAT,
             copy.deepcopy(f[0]),            # BEGIN (uart_tx template, declared len 16)
             {"type": "frame", "op": 0x12},  # COMMIT with zero writes
             copy.deepcopy(STAT),
             {"type": "frame", "op": 0x02},  # RECOVER
             copy.deepcopy(STAT)]
    exp = base_expect({"3": 7},
                      {"1": {"state": 1, "flags": 0},
                       "4": {"state": 8, "flags": 4},
                       "6": {"state": 1, "flags": 0}})
    exp["expect_runstarts"] = 0
    write(build_spec("f2-clean", "F2 negative control (clean twin): COMMIT with zero image writes -> S_INCOMPLETE (0x07) traps to FAULT (B12); RECOVER -> EMPTY",
                     items, [], exp, family="F2", test_ids="G5.01-F2 clean"))
    # F2-mut: mutated DUT (B12 trap removed) — same stimulus, COMMIT failure does NOT trap: state stays ST_LOAD(2) -> status mismatch vs clean expectation (must be detected)
    exp = base_expect({"3": 7},
                      {"1": {"state": 1, "flags": 0},
                       "4": {"state": 8, "flags": 4},
                       "6": {"state": 1, "flags": 0}})
    exp["expect_runstarts"] = 0
    exp["must_detect"] = ["f2-mut"]
    write(build_spec("f2-mut", "F2 FAULT INJECTION (must be detected): DUT copy with the B12 COMMIT-failure trap removed — zero-write COMMIT returns S_INCOMPLETE but the state stays ST_LOAD (2) instead of FAULT (8); clean twin f2-clean traps. Expectations encode clean behavior; any checker error = detected.",
                     items, [], exp, family="F2", test_ids="G5.01-F2 mut", dut_mod="g303_nibble_host_f2",
                     claim="negative control: the suite must NOT pass with the B12 COMMIT-failure trap removed"))
    # F3-clean: basic uart_tx run
    tplt, tple = BY_LABEL["run_uart_tx"]
    t = copy.deepcopy(tplt)
    items = [DISC, STAT] + t
    p = copy.deepcopy(next(x for x in S3["peers"] if x.get("label") == tple["peer"]))
    exp = base_expect(expect_runstarts=1)
    exp["segments"] = [{"label": tple["label"], "peer": tple["peer"], "kind": tple["kind"]}]
    exp["status_frames"] = {"1": {"state": 1, "flags": 0}}
    write(build_spec("f3-clean", "F3 negative control (clean twin): START dispatches to the start branch; run completes at reference 29113",
                     items, [p], exp, family="F3", test_ids="G5.01-F3 clean"))
    # F3-mut: mutated DUT — OP_START dispatches to the OP_ARM branch. Expectations encode CLEAN behavior
    # (START S_OK, run completes at reference 29113); the mutated DUT rejects START (S_BADLEN 0x02) and never
    # runs -> frame + terminal errors = detected.
    t = copy.deepcopy(tplt)
    wt = next(i for i, it in enumerate(t) if it["type"] == "wait_terminal")
    t[wt]["label"] = "run_f3mut"
    items = [DISC, STAT] + t
    p = copy.deepcopy(next(x for x in S3["peers"] if x.get("label") == tple["peer"]))
    idx = 0
    start_idx = None
    for it in items:
        if it["type"] == "frame":
            if it["op"] == 0x21 and start_idx is None:
                start_idx = idx
            idx += 1
    exp = base_expect(expect_runstarts=1)
    exp["must_detect"] = ["run_f3mut"]
    exp["segments"] = [{"label": "run_f3mut", "peer": tple["peer"], "kind": tple["kind"]}]
    exp["status_frames"] = {"1": {"state": 1, "flags": 0}}
    write(build_spec("f3-mut", "F3 FAULT INJECTION (must be detected): DUT copy with OP_START dispatched to the OP_ARM branch — START frame rejected (S_BADLEN 0x02), no execution; expectations encode clean behavior (START S_OK, run at reference 29113); any checker error = detected. Clean twin f3-clean passes the same expectations.",
                     items, [p], exp, family="F3", test_ids="G5.01-F3 mut", dut_mod="g303_nibble_host_f3",
                     claim="negative control: the suite must NOT pass with a wrong branch target in the host opcode dispatch"))
# ------------------------------------------------------------------ S1 / S1b (seeded)
def assemble(items_list_of_segments, expect_segs):
    pass


def gen_s1(seed):
    """Full 15-segment s3 sequence with random inter-program delay/reset insertions."""
    rng = random.Random(seed)
    items = [{"type": "frame", "op": 0}, {"type": "frame", "op": 1}]
    for k in range(len(SEGS)):
        tpl, es = SEGS[k]
        items += copy.deepcopy(tpl)
        if k < len(SEGS) - 1:
            r = rng.random()
            if r < 0.60:
                items.append({"type": "delay", "ticks": rng.choice([0, 50, 100, 200, 500])})
            elif r < 0.80:
                items.append({"type": "reset_mid", "label": f"rs_{k}", "ticks": 8})
            else:
                items.append({"type": "delay", "ticks": rng.choice([0, 50, 100, 200])})
                items.append({"type": "delay", "ticks": 0})
                items.append({"type": "reset_mid", "label": f"rs_{k}", "ticks": 8})
    exp = base_expect(expect_runstarts=15)
    exp["segments"] = [dict(es) for _, es in SEGS]
    exp["status_frames"] = dict(S3["expect"]["status_frames"])
    exp["pins"] = dict(S3["expect"].get("pins", {}))
    spec = build_spec(f"s1-{seed}", "S1 seeded: full 15-program switching sequence with seeded random inter-program delays/legal resets; every run at B17 reference terminal",
                      items, S3["peers"], exp, seed=seed, family="S1",
                      test_ids=f"G5.01-S1 seed {seed}", timeout_s=1800)
    write(spec)


def malformed_segment(tpl, es, mtype):
    """Return (items, {frame_index_offset_in_segment: status}) for one malformed segment."""
    f = frames_of(tpl)
    if mtype == "A":  # bad opcode at BEGIN
        it = {"type": "frame", "op": 0x55, "payload": []}
        items = [copy.deepcopy(f[0])]
        # replace BEGIN frame
        items = [it] + copy.deepcopy(f[1:17]) + [copy.deepcopy(f[17]),  # COMMIT
           {"type": "frame", "op": 0x20, "payload": [16, 16, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]},
           {"type": "frame", "op": 0x21, "payload": [0xC3, 0x3C]},
           {"type": "frame", "op": 0x7F}]
        # pinmode + peer_on prefix from template
        pre = [copy.deepcopy(it2) for it2 in tpl if it2["type"] in ("pinmode", "peer_on")]
        post = [next(it2 for it2 in tpl if it2["type"] == "pin_probe"),
                {"type": "frame", "op": 1}]
        # oracle-driven walk (template layouts differ: i2c_sto has RECOV in prefix,
        # i2c_st has STOP in prefix); no accepted BEGIN/START here, so state is never RUN/SPEND
        statuses = {}
        for off, it2 in enumerate(items):
            op = it2["op"]
            if op == 0x55:   statuses[off] = 1  # BADOPEC sets sticky
            elif op == 0x7F: statuses[off] = 0  # OP_STOP always S_OK, clears sticky
            elif op == 0x02: statuses[off] = 0  # RECOV S_OK (not from RUN/SPEND), clears sticky
            else:            statuses[off] = 4  # WRITE/COMMIT/ARM/START rejected
        return pre + items + post, statuses
    if mtype == "B":  # bad key at START
        pre = [copy.deepcopy(it2) for it2 in tpl if it2["type"] in ("pinmode", "peer_on")]
        # core = BEGIN..ARM: template-specific (16-write templates: ARM at 18; i2c stretch: ARM at 15)
        start_i = next(i for i, it2 in enumerate(f) if it2["op"] == 0x21)
        arm_i = max(i for i in range(start_i) if f[i]["op"] == 0x20)
        n_core = arm_i + 1  # badkey START offset = number of BEGIN..ARM frames
        core = copy.deepcopy(f[:n_core])  # BEGIN..ARM
        core = core + [{"type": "frame", "op": 0x21, "payload": [0x00, 0x00]},
                       {"type": "frame", "op": 0x7F}]
        post = [next(it2 for it2 in tpl if it2["type"] == "pin_probe"),
                {"type": "frame", "op": 1}]
        return pre + core + post, {n_core: 13}  # badkey START right after ARM
    if mtype == "C":  # double START
        t = copy.deepcopy(tpl)
        start_i = next(i for i, it in enumerate(t) if it["type"] == "frame" and it["op"] == 0x21)
        t.insert(start_i + 1, {"type": "frame", "op": 0x21, "payload": [0xC3, 0x3C]})
        return t, {sum(1 for it in t[:start_i + 1] if it["type"] == "frame"): 11}


def gen_s1b(seed):
    """Full 15-sequence; one random segment replaced by a malformed variant + reset + clean re-run (A/B) or double-START (C)."""
    rng = random.Random(seed)
    mtype = rng.choice(["A", "B", "C"])
    k = rng.randrange(len(SEGS))
    tpl, es = SEGS[k]
    items = [{"type": "frame", "op": 0}, {"type": "frame", "op": 1}]
    exp_seg = []
    exp_frames = {}
    exp_status = {"1": {"state": 1, "flags": 0}}
    runstarts = 15
    for j in range(len(SEGS)):
        tj, esj = SEGS[j]
        if j == k:
            seg_items, statuses = malformed_segment(tj, esj, mtype)
            base = sum(1 for it in items if it["type"] == "frame")
            off = 0
            for it in seg_items:
                if it["type"] == "frame":
                    if off in statuses:
                        exp_frames[str(base + off)] = statuses[off]
                    off += 1
            items += seg_items
            if mtype in ("A", "B"):
                # trailing STAT after STOP: state STOPPED(7) flags 0; then reset + clean re-run.
                # seg_items already includes its own trailing STAT (post) => it is the LAST frame appended.
                stat_idx = sum(1 for it in items if it["type"] == "frame") - 1
                exp_status[str(stat_idx)] = {"state": 7, "flags": 0}
                items.append({"type": "reset_mid", "label": f"rs_bad_{k}", "ticks": 8})
                t2 = copy.deepcopy(tj)
                wt = next(i for i, it in enumerate(t2) if it["type"] == "wait_terminal")
                t2[wt]["label"] = f"rerun_{k}"
                items += t2
                exp_seg.append({"label": f"rerun_{k}", "peer": esj["peer"], "kind": esj["kind"]})
            else:
                # BUSYRUN (11) sets sticky -> a subsequent READRX frame in the same segment is rejected: S_BADSTATE
                if mtype == "C":
                    base = sum(1 for it in items[:len(items) - len(seg_items)] if it["type"] == "frame")
                    off = 0
                    for it in seg_items:
                        if it["type"] == "frame":
                            if it["op"] == 0x22:  # READRX
                                exp_frames[str(base + off)] = 4
                            off += 1
                exp_seg.append(dict(esj))
        else:
            items += copy.deepcopy(tj)
            exp_seg.append(dict(esj))
    exp = base_expect(expect_runstarts=runstarts)
    exp["segments"] = exp_seg
    exp["frames"] = exp_frames
    exp["status_frames"] = exp_status
    exp["pins"] = dict(S3["expect"].get("pins", {}))
    spec = build_spec(f"s1b-{seed}", f"S1b seeded: one malformed element (type {mtype}, segment {k}: {es['label']}) in the 15-program stream; {'reset + clean re-run at reference' if mtype in ('A','B') else 'BUSYRUN rejection, run undisturbed'}",
                      items, S3["peers"], exp, seed=seed, family="S1b",
                      test_ids=f"G5.01-S1b seed {seed} type {mtype} seg {k}", timeout_s=1800)
    write(spec)


def main_driver():
    main_h2()
    main_h3()
    main_h4()
    main_h5()
    main_f()
    for seed in range(20261119, 20261119 + 100):
        gen_s1(seed)
    for seed in range(20261119 + 100, 20261119 + 125):
        gen_s1b(seed)
    seeds = {"S1": list(range(20261119, 20261119 + 100)),
             "S1b": list(range(20261119 + 100, 20261119 + 125))}
    (OUT / "seeds.json").write_text(json.dumps(seeds, indent=1))
    print(f"total scenarios: {len(list(OUT.glob('*.json'))) - 1}")


if __name__ == "__main__":
    # H1 family (module-level main already defined earlier)
    main()
    main_driver()
