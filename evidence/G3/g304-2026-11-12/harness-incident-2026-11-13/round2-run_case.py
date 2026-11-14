#!/usr/bin/env python3
"""G3.01 single-case pipeline: assemble -> gen tb -> compile -> run -> check.

Usage: run_case.py CASE.json [OUTDIR]
Writes: OUTDIR/{program.json,image.*,tb.sv,sim.vvp,native.log,trace.vcd,verdict.json}
Exit code 0 = case verdict pass, 1 = fail or error.

expect fields (all optional): done, fault, reason ("0xNN" or list), tx, rx,
ticks (exact), ticks_max, caps (list of CAP bytes, peer), caps_count,
rxdata (list of RXREAD bytes), peer_starts, peer_stops.
Special: "assembler_reject": true -> pass iff assemble.py raises.
"""
import json, os, re, subprocess, sys, hashlib
from pathlib import Path

COMMON = Path(__file__).resolve().parent
REPO = COMMON.parents[3]
ASSEMBLER = REPO / "examples/g2-connected-model/candidate-c/assemble.py"
DUT = sorted(str(p) for p in (COMMON / "dut").glob("*.sv"))

def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def fail(outdir, name, why, detail=""):
    v = {"case": name, "pass": False, "error": why, "detail": detail}
    (outdir / "verdict.json").write_text(json.dumps(v, indent=1))
    print(f"FAIL {name}: {why} {detail[:200]}")
    sys.exit(1)

def main():
    spec = json.load(open(sys.argv[1]))
    name = spec.get("name", Path(sys.argv[1]).stem)
    outdir = (Path(sys.argv[2]) if len(sys.argv) > 2 else Path(sys.argv[1]).parent / name).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "case.json").write_text(json.dumps(spec, indent=1))

    # 1. image
    for stale in outdir.glob("image.*"):
        stale.unlink()
    if spec.get("assembler_reject"):
        prog = {"rows": spec["rows"]}
        (outdir / "program.json").write_text(json.dumps(prog, indent=1))
        r = subprocess.run([sys.executable, str(ASSEMBLER), str(outdir / "program.json"),
                            "--capacity", "256", "--output-prefix", str(outdir / "image")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            v = {"case": name, "pass": True, "kind": "assembler_reject",
                 "assembler_error": (r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout).strip() else ""}
            (outdir / "verdict.json").write_text(json.dumps(v, indent=1))
            print(f"PASS {name}: assembler rejected as expected")
            sys.exit(0)
        fail(outdir, name, "assembler accepted a case that should be rejected")

    if spec.get("image_bytes") is not None:
        (outdir / "image.hex").write_text("\n".join(f"{b:02x}" for b in spec["image_bytes"]) + "\n")
    else:
        (outdir / "program.json").write_text(json.dumps({"rows": spec["rows"]}, indent=1))
        r = subprocess.run([sys.executable, str(ASSEMBLER), str(outdir / "program.json"),
                            "--capacity", "256", "--output-prefix", str(outdir / "image")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            fail(outdir, name, "assembler error", (r.stderr or r.stdout).strip()[-400:])

    # 2. tb
    r = subprocess.run([sys.executable, str(COMMON / "gen_tb.py"), str(outdir / "case.json"), str(outdir / "tb.sv")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        fail(outdir, name, "gen_tb error", (r.stderr or r.stdout).strip()[-400:])

    # 3. compile
    r = subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o", str(outdir / "sim.vvp"), *DUT, str(outdir / "tb.sv")],
                       capture_output=True, text=True, cwd=str(outdir))
    if r.returncode != 0:
        fail(outdir, name, "iverilog error", (r.stderr or r.stdout).strip()[-400:])

    # 4. run
    r = subprocess.run(["vvp", "sim.vvp", f"+IMAGE=image.hex"], capture_output=True, text=True,
                       cwd=str(outdir), timeout=900)
    log = (outdir / "native.log")
    log.write_text(r.stdout + ("\n[stderr]\n" + r.stderr if r.stderr else ""))
    if r.returncode != 0:
        fail(outdir, name, "vvp exit %d (see native.log)" % r.returncode, r.stdout.strip()[-300:])

    # 5. check
    m = re.search(r"TERMINAL done=(\d) fault=(\d) reason=([0-9a-f]{2}) ticks=(\d+) tx=(\d+) rx=(\d+)", r.stdout)
    if not m:
        fail(outdir, name, "no TERMINAL line in native.log")
    def parse_term(line):
        mm = re.match(r"done=(\d) fault=(\d) reason=([0-9a-f]{2}) ticks=(\d+) tx=(\d+) rx=(\d+)", line)
        return {"done": int(mm.group(1)), "fault": int(mm.group(2)), "reason": int(mm.group(3), 16),
                "ticks": int(mm.group(4)), "tx": int(mm.group(5)), "rx": int(mm.group(6))}
    act = parse_term(m.group(0)[len("TERMINAL "):])
    m2 = re.search(r"TERMINAL2 done=.*", r.stdout)
    if m2:
        act_first = parse_term(m2.group(0)[len("TERMINAL2 "):])
        act = parse_term(m2.group(0)[len("TERMINAL2 "):])
    probes = []
    for pm in re.finditer(r"PROBE \d+ done=(\d) fault=(\d) reason=([0-9a-f]{2}) running=(\d)"
                          r"(?: value=([0-9a-f]{2}) oe=([0-9a-f]{2}) raw=([01]{8}))?", r.stdout):
        d = {"done": int(pm.group(1)), "fault": int(pm.group(2)),
             "reason": int(pm.group(3), 16), "running": int(pm.group(4))}
        if pm.group(5) is not None:
            d["pin_value"] = int(pm.group(5), 16); d["pin_oe"] = int(pm.group(6), 16)
            d["raw"] = int(pm.group(7), 2)
        probes.append(d)
    pinstates = {}
    for pm in re.finditer(r"PINSTATE (\w+) value=([0-9a-f]{2}) oe=([0-9a-f]{2}) raw=([01]{8})", r.stdout):
        pinstates[pm.group(1)] = {"value": int(pm.group(2), 16), "oe": int(pm.group(3), 16),
                                  "raw": int(pm.group(4), 2)}
    caps = [int(x, 16) for x in re.findall(r"CAP \d+=([0-9a-f]{2})", r.stdout)]
    rxdata = [int(x, 16) for x in re.findall(r"RXREAD \d+=([0-9a-f]{2}) valid=\d", r.stdout)]
    pstarts = len(re.findall(r"PEER START", r.stdout))
    pstops = len(re.findall(r"PEER STOP", r.stdout))

    exp = spec.get("expect", {})
    problems = []
    def chk(key, want, got):
        if want is not None and want != got:
            problems.append(f"{key}: want {want} got {got}")
    chk("done", exp.get("done"), act["done"])
    chk("fault", exp.get("fault"), act["fault"])
    if "reason" in exp:
        want = exp["reason"]
        wants = [want] if isinstance(want, str) else want
        ok = act["reason"] in [int(w, 16) for w in wants]
        if not ok:
            problems.append(f"reason: want {wants} got {act['reason']:02x}")
    chk("tx", exp.get("tx"), act["tx"])
    chk("rx", exp.get("rx"), act["rx"])
    # pin/state expectations embedded in the top-level probe list (VCD-based
    # pin checks: each probe entry may carry pin_value/pin_oe/raw and/or
    # done/fault/running/reason expectations for that instant)
    emb = spec.get("probe")
    emb = emb if isinstance(emb, list) else ([emb] if emb else [])
    if emb:
        if len(probes) < len(emb):
            problems.append(f"probe: want {len(emb)} got {len(probes)}")
        for pe, pa in zip(emb, probes):
            for key in ("done", "fault", "running"):
                if key in pe and pe[key] != pa[key]:
                    problems.append(f"probe[{key}]: want {pe[key]} got {pa[key]}")
            if "reason" in pe:
                want_r = int(pe["reason"], 16) if isinstance(pe["reason"], str) else int(pe["reason"])
                if want_r != pa["reason"]:
                    problems.append(f"probe[reason]: want {want_r:02x} got {pa['reason']:02x}")
            for key in ("pin_value", "pin_oe", "raw"):
                if key in pe:
                    want_v = int(pe[key], 16) if isinstance(pe[key], str) else int(pe[key])
                    if want_v != pa.get(key):
                        got = pa.get(key)
                        problems.append(f"probe[{key}]: want {want_v:02x} got {None if got is None else format(got, '02x')}")
    pexp = exp.get("probe")
    pexps = [pexp] if isinstance(pexp, dict) else pexp
    if pexps:
        if len(probes) < len(pexps):
            problems.append(f"probe: want {len(pexps)} got {len(probes)}")
        else:
            for pe, pa in zip(pexps, probes):
                for key in ("done", "fault", "running"):
                    if key in pe and pe[key] != pa[key]:
                        problems.append(f"probe[{key}]: want {pe[key]} got {pa[key]}")
                if "reason" in pe:
                    want_r = int(pe["reason"], 16) if isinstance(pe["reason"], str) else int(pe["reason"])
                    if want_r != pa["reason"]:
                        problems.append(f"probe[reason]: want {want_r:02x} got {pa['reason']:02x}")
                for key in ("pin_value", "pin_oe", "raw"):
                    if key in pe:
                        want_v = int(pe[key], 16) if isinstance(pe[key], str) else int(pe[key])
                        if want_v != pa.get(key):
                            got = pa.get(key)
                            problems.append(f"probe[{key}]: want {want_v:02x} got {None if got is None else format(got, '02x')}")
    if "ticks" in exp and act["ticks"] != exp["ticks"]:
        problems.append(f"ticks: want {exp['ticks']} got {act['ticks']}")
    if "ticks_max" in exp and act["ticks"] > exp["ticks_max"]:
        problems.append(f"ticks: want <= {exp['ticks_max']} got {act['ticks']}")
    if "caps" in exp and caps != exp["caps"]:
        problems.append(f"caps: want {exp['caps']} got {caps}")
    if "caps_count" in exp and len(caps) != exp["caps_count"]:
        problems.append(f"caps_count: want {exp['caps_count']} got {len(caps)}")
    if "rxdata" in exp and rxdata != exp["rxdata"]:
        problems.append(f"rxdata: want {exp['rxdata']} got {rxdata}")
    if "peer_starts" in exp and pstarts != exp["peer_starts"]:
        problems.append(f"peer_starts: want {exp['peer_starts']} got {pstarts}")
    if "peer_stops" in exp and pstops != exp["peer_stops"]:
        problems.append(f"peer_stops: want {exp['peer_stops']} got {pstops}")
    for tag in ("pre", "term", "term2"):
        pe = exp.get("pin_" + tag)
        if pe:
            pa = pinstates.get(tag)
            if pa is None:
                problems.append(f"pin_{tag}: no PINSTATE line in native.log")
                continue
            for key in ("value", "oe", "raw"):
                if key in pe:
                    want_v = int(pe[key], 16) if isinstance(pe[key], str) else int(pe[key])
                    if want_v != pa[key]:
                        problems.append(f"pin_{tag}[{key}]: want {want_v:02x} got {pa[key]:02x}")

    v = {"case": name, "pass": not problems, "actual": act, "probes": probes, "pinstates": pinstates,
         "caps": caps, "rxdata": rxdata, "peer_starts": pstarts, "peer_stops": pstops,
         "problems": problems,
         "evidence": {"native.log": sha256(log), "trace.vcd": sha256(outdir / "trace.vcd") if (outdir / "trace.vcd").exists() else None,
                      "image.hex": sha256(outdir / "image.hex")}}
    (outdir / "verdict.json").write_text(json.dumps(v, indent=1))
    if problems:
        print(f"FAIL {name}: " + "; ".join(problems))
        sys.exit(1)
    print(f"PASS {name}: {act}")

if __name__ == "__main__":
    main()
