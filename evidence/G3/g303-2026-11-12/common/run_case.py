#!/usr/bin/env python3
"""G3.03 single-case pipeline.

Modes:
  * default (G3.01 plain-host): assemble -> gen tb -> compile -> run -> check
  * "mode": "nibble": image from golden/.img (no backdoor) ->
    gen_tb_nibble -> compile nibble host + core -> vvp -> check frames,
    budgets, link events, terminal.

Usage: run_case.py CASE.json [OUTDIR]
Writes: OUTDIR/{...,tb.sv,tb_plan.json,sim.vvp,native.log,trace.vcd,verdict.json}
Exit code 0 = case verdict pass, 1 = fail or error.

nibble expect fields (all optional): done, fault, reason, tx, rx, ticks,
ticks_max, caps, caps_count, rxdata, peer_starts, peer_stops,
linkblock (list of frame idxs expected to print LINKBLOCK),
early (expected EARLY ok value, default 0).
"""
import json, os, re, subprocess, sys, hashlib
from pathlib import Path

COMMON = Path(__file__).resolve().parent
REPO = COMMON.parents[3]
ASSEMBLER = REPO / "examples/g2-connected-model/candidate-c/assemble.py"
NIBBLE_RTL = COMMON.parent / "rtl/g303_nibble_host.sv"
DUT = sorted(str(p) for p in (COMMON / "dut").glob("*.sv"))

def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def fail(outdir, name, why, detail=""):
    v = {"case": name, "pass": False, "error": why, "detail": detail}
    (outdir / "verdict.json").write_text(json.dumps(v, indent=1))
    print(f"FAIL {name}: {why} {detail[:200]}")
    sys.exit(1)

def assemble_image(spec, outdir):
    for stale in outdir.glob("image.*"):
        stale.unlink()
    if spec.get("image_bytes") is not None:
        (outdir / "image.hex").write_text("\n".join(f"{b:02x}" for b in spec["image_bytes"]) + "\n")
    else:
        (outdir / "program.json").write_text(json.dumps({"rows": spec["rows"]}, indent=1))
        r = subprocess.run([sys.executable, str(ASSEMBLER), str(outdir / "program.json"),
                            "--capacity", "256", "--output-prefix", str(outdir / "image")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            return None, r.stderr or r.stdout

def run_nibble(spec, name, outdir):
    # 1. image: golden file (repo-relative or absolute) or assembler from rows
    img_path = None
    if spec.get("image_file"):
        p = Path(spec["image_file"])
        p = p if p.is_absolute() else REPO / p
        if not p.exists():
            fail(outdir, name, "image_file missing", str(p))
        img_path = p
        (outdir / "image.img").write_bytes(p.read_bytes())
    else:
        ok, err = assemble_image(spec, outdir)
        if ok is None:
            fail(outdir, name, "assembler error", err.strip()[-400:])
        img_path = outdir / "image.img"
    spec2 = dict(spec)
    spec2["image_file"] = str(img_path)
    (outdir / "case.json").write_text(json.dumps(spec2, indent=1))

    # 2. tb
    r = subprocess.run([sys.executable, str(COMMON / "gen_tb_nibble.py"),
                        str(outdir / "case.json"), str(outdir / "tb.sv"),
                        str(outdir / "tb_plan.json")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        fail(outdir, name, "gen_tb_nibble error", (r.stderr or r.stdout).strip()[-400:])
    plan = json.load(open(outdir / "tb_plan.json"))

    # 3. compile (nibble host contains the frozen core)
    r = subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o", str(outdir / "sim.vvp"),
                        str(NIBBLE_RTL), *DUT, str(outdir / "tb.sv")],
                       capture_output=True, text=True, cwd=str(outdir))
    if r.returncode != 0:
        fail(outdir, name, "iverilog error", (r.stderr or r.stdout).strip()[-400:])

    # 4. run (no +IMAGE: host-interface loading only)
    r = subprocess.run(["vvp", "sim.vvp"], capture_output=True, text=True,
                       cwd=str(outdir), timeout=900)
    log = outdir / "native.log"
    log.write_text(r.stdout + ("\n[stderr]\n" + r.stderr if r.stderr else ""))
    if r.returncode != 0:
        fail(outdir, name, "vvp exit %d (see native.log)" % r.returncode, r.stdout.strip()[-300:])
    out = r.stdout

    exp = spec.get("expect", {})
    problems = []
    fr = plan["frames"]
    NO_RESP = {"no_response", "midstop", "hold"}
    expected_resp_idx = [f["idx"] for f in fr if not (set(f["flags"]) & NO_RESP)]

    # reset phasing: H_READY low before edges 1..3, high before edge 4
    m = re.search(r"RESETPHASE (\d) (\d) (\d) (\d)", out)
    if not m or m.group(0).replace("RESETPHASE ", "") != "0 0 0 1":
        problems.append(f"RESETPHASE: want 0 0 0 1 got {m.group(0) if m else 'missing'}")

    # responses
    resp_lines = re.findall(
        r"RESP f=(\d+) op=([0-9a-f]{2}) len=(\d+) status=([0-9a-f]{2}) "
        r"crcok=(\d) lenok=(\d) statok=(\d) budget=(\d+)", out)
    if len(resp_lines) != len(expected_resp_idx):
        problems.append(f"RESP count: want {len(expected_resp_idx)} got {len(resp_lines)}")
    budget_skipped = set()
    for j, f in enumerate(fr):
        if "early" in f["flags"] and j > 0:
            budget_skipped.add(fr[j - 1]["idx"])   # drained late after the probe
    for rl, want in zip(resp_lines, expected_resp_idx):
        fidx, op, rlen, status, crcok, lenok, statok, budget = rl
        fidx = int(fidx); budget = int(budget)
        if fidx != want:
            problems.append(f"RESP order: got f={fidx} want f={want}")
            continue
        if crcok != "1":
            problems.append(f"RESP f={fidx}: response CRC mismatch")
        if lenok != "1":
            problems.append(f"RESP f={fidx}: len {rlen} want {fr[fidx]['exp_len']}")
        if statok != "1":
            problems.append(f"RESP f={fidx}: status 0x{status} want 0x{fr[fidx]['exp_status']:02x}")
        if fidx not in budget_skipped and budget > fr[fidx]["budget"]:
            problems.append(f"RESP f={fidx}: budget {budget} > {fr[fidx]['budget']}")

    # link events
    lb = [int(x) for x in re.findall(r"LINKBLOCK f=(\d+)", out)]
    la = [int(x) for x in re.findall(r"LINKALIVE f=(\d+)", out)]
    want_lb = exp.get("linkblock", [f["idx"] for f in fr if "no_response" in f["flags"] or "hold" in f["flags"]])
    if lb != want_lb:
        problems.append(f"LINKBLOCK: want {want_lb} got {lb}")
    if la:
        problems.append(f"LINKALIVE unexpected: {la}")
    early = re.findall(r"EARLY f=(\d+) ok=(\d)", out)
    want_early = [f["idx"] for f in fr if "early" in f["flags"]]
    got_early = [int(a) for a, _ in early]
    if got_early != want_early:
        problems.append(f"EARLY frames: want {want_early} got {got_early}")
    else:
        want_ok = exp.get("early", 0)
        for a, b in early:
            if int(b) != want_ok:
                problems.append(f"EARLY f={a}: ok={b} want {want_ok}")
    mid = [int(x) for x in re.findall(r"MIDSTOP f=(\d+)", out)]
    want_mid = [f["idx"] for f in fr if "midstop" in f["flags"]]
    if mid != want_mid:
        problems.append(f"MIDSTOP: want {want_mid} got {mid}")

    # DISCOVER / STATUS payload checks
    for line in re.findall(r"DISC_OK (\d)", out):
        if line != "1":
            problems.append("DISC_OK: DISCOVER payload mismatch")
            break
    for line in re.findall(r"STAT_OK (\d)", out):
        if line != "1":
            problems.append("STAT_OK: STATUS payload mismatch")
            break

    # terminal
    m = re.search(r"TERMINAL done=(\d) fault=(\d) reason=([0-9a-f]{2}) ticks=(\d+) tx=(\d+) rx=(\d+)", out)
    if not m:
        fail(outdir, name, "no TERMINAL line in native.log")
    act = {"done": int(m.group(1)), "fault": int(m.group(2)), "reason": int(m.group(3), 16),
           "ticks": int(m.group(4)), "tx": int(m.group(5)), "rx": int(m.group(6))}
    def chk(key, want, got):
        if want is not None and want != got:
            problems.append(f"{key}: want {want} got {got}")
    chk("done", exp.get("done"), act["done"])
    chk("fault", exp.get("fault"), act["fault"])
    if "reason" in exp:
        want = exp["reason"]
        wants = [want] if isinstance(want, str) else want
        if act["reason"] not in [int(w, 16) for w in wants]:
            problems.append(f"reason: want {wants} got {act['reason']:02x}")
    chk("tx", exp.get("tx"), act["tx"])
    chk("rx", exp.get("rx"), act["rx"])
    if "ticks" in exp and act["ticks"] != exp["ticks"]:
        problems.append(f"ticks: want {exp['ticks']} got {act['ticks']}")
    if "ticks_max" in exp and act["ticks"] > exp["ticks_max"]:
        problems.append(f"ticks: want <= {exp['ticks_max']} got {act['ticks']}")
    caps = [int(x, 16) for x in re.findall(r"CAP \d+=([0-9a-f]{2})", out)]
    if "caps" in exp and caps != exp["caps"]:
        problems.append(f"caps: want {exp['caps']} got {caps}")
    if "caps_count" in exp and len(caps) != exp["caps_count"]:
        problems.append(f"caps_count: want {exp['caps_count']} got {len(caps)}")
    rxdata = [int(x, 16) for x in re.findall(r"RXREAD \d+=([0-9a-f]{2})", out)]
    if "rxdata" in exp and rxdata != exp["rxdata"]:
        problems.append(f"rxdata: want {exp['rxdata']} got {rxdata}")
    pstarts = len(re.findall(r"PEER START", out))
    pstops = len(re.findall(r"PEER STOP", out))
    if "peer_starts" in exp and pstarts != exp["peer_starts"]:
        problems.append(f"peer_starts: want {exp['peer_starts']} got {pstarts}")
    if "peer_stops" in exp and pstops != exp["peer_stops"]:
        problems.append(f"peer_stops: want {exp['peer_stops']} got {pstops}")

    v = {"case": name, "pass": not problems, "mode": "nibble", "actual": act,
         "responses": len(resp_lines), "linkblock": lb, "caps": caps,
         "rxdata": rxdata, "peer_starts": pstarts, "peer_stops": pstops,
         "problems": problems,
         "evidence": {"native.log": sha256(log),
                      "trace.vcd": sha256(outdir / "trace.vcd") if (outdir / "trace.vcd").exists() else None,
                      "image.img": sha256(outdir / "image.img") if (outdir / "image.img").exists() else None}}
    (outdir / "verdict.json").write_text(json.dumps(v, indent=1))
    if problems:
        print(f"FAIL {name}: " + "; ".join(problems))
        sys.exit(1)
    print(f"PASS {name}: {act}")

def main():
    spec = json.load(open(sys.argv[1]))
    name = spec.get("name", Path(sys.argv[1]).stem)
    outdir = (Path(sys.argv[2]) if len(sys.argv) > 2 else Path(sys.argv[1]).parent / name).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    if spec.get("mode") == "nibble":
        run_nibble(spec, name, outdir)
        return

    (outdir / "case.json").write_text(json.dumps(spec, indent=1))

    # 1. image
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

    ok, err = assemble_image(spec, outdir)
    if ok is None:
        fail(outdir, name, "assembler error", err.strip()[-400:])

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
    probes = []
    for pm in re.finditer(r"PROBE \d+ done=(\d) fault=(\d) reason=([0-9a-f]{2}) running=(\d)", r.stdout):
        probes.append({"done": int(pm.group(1)), "fault": int(pm.group(2)),
                       "reason": int(pm.group(3), 16), "running": int(pm.group(4))})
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

    v = {"case": name, "pass": not problems, "actual": act, "probes": probes,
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
