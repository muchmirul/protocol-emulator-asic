#!/usr/bin/env python3
"""Reconcile the pinned G5.03 bench's pin-only VCD and stdout (no simulator)."""
import argparse
import hashlib
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent /
                       "lenfix-wire-boundary-proposal-2026-12-09"))
from check_boundary import verify

TOP = "tb_lenfix_boundary"
PINS = {"clk": 1, "rst_n": 1, "hv": 1, "rr": 1, "nib": 4, "uo": 8}
REQUESTS = (("DISC", "00 00 0f 1d", 56), ("STAT", "01 00 3e 2e", 42),
            ("REJ", "30 00 9a 18", 10))
HALF_PS = 25_000
MAX_BYTES = 256_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sample_edges(text):
    """Return pre-update rising-edge samples and timestamped R_READY changes."""
    parts = re.split(r"\$enddefinitions\s+\$end", text, maxsplit=1)
    require(len(parts) == 2, "missing VCD enddefinitions")
    head, body = parts
    scale = re.findall(r"\$timescale\s+(.*?)\s+\$end", head, flags=re.S)
    require(len(scale) == 1 and "".join(scale[0].split()) == "1ps", "timescale is not 1 ps")
    scopes, codes = [], {}
    for line in head.splitlines():
        parts = line.split()
        if parts[:1] == ["$scope"]:
            scopes.append(parts[2])
        elif parts[:1] == ["$upscope"]:
            require(scopes, "VCD scope underflow")
            scopes.pop()
        elif parts[:1] == ["$var"] and scopes == [TOP]:
            width, code, name = parts[2:5]
            if name in PINS:
                require(name not in codes.values() and code not in codes and int(width) == PINS[name],
                        "duplicate or wrong-width pin declaration: " + name)
                codes[code] = name
    require(not scopes and set(codes.values()) == set(PINS), "missing top-level pin declarations")
    values, updates, edges = {}, {}, []
    stamp, next_clock = None, HALF_PS
    reset_changes, rr_changes = [], []

    def flush():
        nonlocal next_clock
        if stamp is None:
            return
        new_clock = updates.get("clk", values.get("clk"))
        if stamp == 0:
            require(new_clock == 0, "clock did not initialize low")
        elif new_clock != values.get("clk"):
            require(stamp == next_clock and new_clock in (0, 1), "clock transition misaligned or unknown")
            next_clock += HALF_PS
            if new_clock == 1:
                edges.append(dict(values))
        if "rst_n" in updates and ("rst_n" not in values or updates["rst_n"] != values["rst_n"]):
            reset_changes.append((stamp, updates["rst_n"]))
        if "rr" in updates and ("rr" not in values or updates["rr"] != values["rr"]):
            rr_changes.append((stamp, updates["rr"]))
        values.update(updates)
        updates.clear()

    for line in body.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            flush()
            tick = int(line[1:])
            require((stamp is None and tick == 0) or (stamp is not None and tick > stamp),
                    "missing zero time or nonmonotonic timestamps")
            stamp = tick
        elif stamp is None and line in ("$comment Show the parameter values. $end", "$dumpall", "$end"):
            continue
        elif stamp == 0 and line in ("$dumpvars", "$end"):
            continue
        else:
            m = re.fullmatch(r"(?:([01xz])(\S+)|b([01xz]+)\s+(\S+))", line)
            require(m is not None and stamp is not None, "unsupported VCD value record")
            a, b, c, d = m.groups()
            pin = codes.get(b or d)
            if pin is None:
                continue
            bits = a or c
            require(len(bits) <= PINS[pin] and ((a is not None) == (PINS[pin] == 1)),
                    "wrong VCD encoding for " + pin)
            value = None if "x" in bits or "z" in bits else int(bits, 2)
            require(pin not in updates or updates[pin] == value, "multiple pin values at one timestamp")
            updates[pin] = value
    flush()
    require(stamp is not None and stamp < next_clock and len(edges) >= 7,
            "incomplete or missing clock trace")
    require(reset_changes == [(0, 0), (12*HALF_PS, 1)], "unexpected reset change")
    return edges, rr_changes


def derive_ledger(edges):
    """Derive the entire directed pin ledger independently of stdout and LEN."""
    require(len(edges) >= 12 and [e.get("rst_n") for e in edges[:11]] == [0]*6+[1]*5,
            "missing or unexpected reset and warmup edges")
    # The bench holds both host handshakes low for six reset clocks plus five
    # release clocks. Do not require H_READY during the release pipeline.
    require(all((e.get("hv"), e.get("rr")) == (0, 0) for e in edges[:11]),
            "unexpected host drive during reset or warmup")
    require(edges[11].get("hv") == 1, "first request must start at cycle 12")
    req_i, n, tail, last_request = 0, 0, 0, None
    records = []
    request_start = None
    for cycle, p in enumerate(edges[11:], 12):
        require(req_i < len(REQUESTS), "extra rising edge after final idle window")
        require(all(p.get(name) is not None for name in PINS), f"unknown sampled pin at cycle {cycle}")
        require(p["rst_n"] == 1, f"reset active again at cycle {cycle}")
        hr, rv, data = (p["uo"] >> 4) & 1, (p["uo"] >> 5) & 1, p["uo"] & 15
        if n or last_request is not None:  # pending, transferring, or idle tail
            tag, _, expected = REQUESTS[req_i]
            require(p["rr"] == 1 and p["hv"] == 0, f"{tag}: unexpected drive at cycle {cycle}")
            if rv and not hr and not tail:
                require(n < expected and cycle-last_request <= 16+n, f"{tag}: extra or late transfer")
                records.append(f"TRANSFER {tag} cycle={cycle} index={n} nibble={data:x}")
                n += 1
            elif (hr, rv, data) == (1, 0, 0):
                require(n == expected, f"{tag}: premature idle")
                tail += 1
                records.append(f"IDLE {tag} cycle={cycle} sample={tail} accepted={n}")
                if tail == 3:
                    req_i += 1
                    n, tail, last_request = 0, 0, None
            else:
                require(n == 0 and (hr, rv, data) == (0, 0, 0) and cycle-last_request < 16,
                        f"{tag}: wrong handshake, response gap or deadline")
        else:
            require(p["rr"] == 0 and (hr, rv, data) == (1, 0, 0), f"unexpected pins before request at cycle {cycle}")
            if p["hv"]:
                tag, raw, _ = REQUESTS[req_i]
                wanted = [v for b in bytes.fromhex(raw) for v in (b & 15, b >> 4)]
                if request_start is None:
                    request_start = cycle
                index = cycle-request_start
                require(index < 8 and p["nib"] == wanted[index], f"{tag}: wrong request nibble at cycle {cycle}")
                if index == 7:
                    last_request = cycle
                    records.append(f"REQUEST_END {tag} cycle={cycle}")
                    request_start = None
            else:
                require(request_start is None, "interrupted request")
    require(req_i == len(REQUESTS) and request_start is None, "incomplete response or idle tail")
    return records


def reconcile(wave, stdout):
    ledger_rows = verify(stdout)
    require(all(ok for ok, _ in ledger_rows), "§4 saved-byte check did not pass")
    edges, rr_changes = sample_edges(wave)
    witnessed = derive_ledger(edges)
    final_rise = (2*len(edges)-1)*HALF_PS
    require(rr_changes and rr_changes[-1] == (final_rise+6000, 0),
            "missing final R_READY deassertion 6 ns after last rise")
    logged = [line for line in stdout.splitlines() if line.startswith(("REQUEST_END ", "TRANSFER ", "IDLE "))]
    require(witnessed == logged, "VCD and stdout edge ledgers disagree")
    return len(witnessed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("waveform", type=Path)
    parser.add_argument("stdout", type=Path)
    args = parser.parse_args()
    try:
        blobs = []
        for path in (args.waveform, args.stdout):
            with path.open("rb") as stream:
                blob = stream.read(MAX_BYTES+1)
            require(len(blob) <= MAX_BYTES, f"oversize pinned-bench input: {path}")
            print(f"sha256 {hashlib.sha256(blob).hexdigest()}  {path}")
            blobs.append(blob.decode("ascii"))
        count = reconcile(*blobs)
    except (OSError, ValueError, IndexError) as exc:
        print(f"NOT ADJUDICATED by reconciler: {exc}")
        return 1
    print(f"PASS pin ledger reconciliation: {count} records, three directed replies only; exit receipts not checked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
