"""Independent fixed C128 field packing from candidate-ac-control-formats.md.
No DUT, production assembler, next-state behavior or protocol implementation.
"""
OPS = {name:index for index,name in enumerate(("NOP","GPIO","ROUTE","LIT_LOAD","TX_REQ","TX_LOAD","DRIVE","SHIFT","RX_PUSH","DROP","CMP","CMASK","LSET","LOOP","BRANCH","TABS","TEVT","LIMITABS","LIMITEVT","TCLEAR","WAIT","END","FAULT","WCFG"))}


def record(row):
    word=(row["next"] << 120) | (row["alt"] << 116)
    kind=row["kind"]
    if kind == "BYTE":
        return word | (2 << 124) | (row["push_rx"] << 115) | (row["load_kind"] << 113) | (row["collect"] << 112) | (row["drive_after"] << 111) | (row["dir"] << 110) | (row["literal"] << 102)
    if kind == "PHASE":
        word |= (1 << 124) | (row["repeat_minus_one"] << 112) | (row["dir"] << 111) | (row["input_src"] << 107) | (row["tail_cond"] << 102) | (row["tail_invert"] << 101) | (row["exit_pin"] << 98) | (row["exit_cmd"] << 96)
        for name,offset in (("phase0",48),("phase1",0)):
            phase=row[name]
            packed=(phase["duration"] << 32) | (phase["drive_at"] << 24) | (phase["sample_at"] << 16) | (phase["pin"] << 13) | (phase["pin_cmd"] << 11) | (phase["gate"] << 8) | (phase["origin"] << 7) | (phase["sample_mode"] << 5) | (phase["stamp_gate"] << 4) | (phase["route_cmd"] << 2)
            word |= packed << offset
        return word
    if kind != "SCALAR":
        raise ValueError("unsupported field kind")
    op=row["op"]
    if op in ("NOP","TX_REQ","RX_PUSH","DROP"):
        arg=0
    elif op == "GPIO":
        arg=row["pin"] | (row["value"] << 3) | (row["oe"] << 4)
    elif op == "ROUTE":
        arg=row["pin"] | (row["mode"] << 3) | (row["active"] << 5)
    elif op == "LIT_LOAD":
        arg=row["literal"] | (row["collect"] << 8)
    elif op == "CMP":
        arg=row["cond"] | (row["invert"] << 5)
    elif op in ("END","FAULT"):
        arg=row["reason"]
    elif op == "WCFG":
        arg=row["busy_reason"] | (row["gate_wait_limit"] << 1)
    elif op == "DRIVE":
        arg=row["dir"]
    elif op == "SHIFT":
        arg=row["src"] | (row["dir"] << 4)
    else:
        raise ValueError("field encoder deliberately limited to owned resident cases: " + op)
    return word | (OPS[op] << 111) | (row["stamp"] << 110) | (arg << 90)
