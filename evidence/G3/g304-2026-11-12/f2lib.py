"""F2 case helpers: C128 row encoding (verified vs assemble.py).

word = (kind << 124) | (next_pc << 120) | (alt_pc << 116) | payload
SCALAR payload: (op << 111) | (stamp << 110) | (arg << 90); bits[89:0] must be 0.
PHASE payload: header[115:96] | phase0[95:48] | phase1[47:0]
BYTE payload: fields[115:102]; bits[101:0] must be 0.
Image bytes: little-endian 16-byte records.
"""
K_SCALAR, K_PHASE, K_BYTE = 0, 1, 2
OP = {"NOP":0,"GPIO":1,"ROUTE":2,"LIT_LOAD":3,"TX_REQ":4,"TX_LOAD":5,"DRIVE":6,
      "SHIFT":7,"RX_PUSH":8,"DROP":9,"CMP":10,"CMASK":11,"LSET":12,"LOOP":13,
      "BRANCH":14,"TABS":15,"TEVT":16,"LIMITABS":17,"LIMITEVT":18,"TCLEAR":19,
      "WAIT":20,"END":21,"FAULT":22,"WCFG":23}

def scalar_payload(op, stamp=0, arg=0):
    return (OP[op] << 111) | (stamp << 110) | (arg << 90)

def phase_word(duration, pin=0, pin_cmd=0, gate=0, origin=0, sample_mode=0,
               drive_at=255, sample_at=255, route_cmd=0, stamp_gate=0):
    return ((duration & 0xffff) << 32) | ((drive_at & 0xff) << 24) | ((sample_at & 0xff) << 16) \
         | ((pin & 7) << 13) | ((pin_cmd & 3) << 11) | ((gate & 7) << 8) | (origin << 7) \
         | ((sample_mode & 3) << 5) | (stamp_gate << 4) | ((route_cmd & 3) << 2)

def phase_payload(rm1=0, p0=0, p1=0, dir=0, input_src=0, tail_cond=0, tail_invert=0,
                  exit_pin=0, exit_cmd=0):
    header = ((rm1 & 15) << 112) | (dir << 111) | ((input_src & 15) << 107) \
           | ((tail_cond & 31) << 102) | (tail_invert << 101) \
           | ((exit_pin & 7) << 98) | ((exit_cmd & 3) << 96)
    return header | ((p0 & 0xffffffffffff) << 48) | (p1 & 0xffffffffffff)

def byte_payload(push_rx=0, load_kind=2, collect=0, drive_after=0, dir=0, literal=0):
    return ((push_rx & 1) << 115) | ((load_kind & 3) << 113) | (collect << 112) \
         | (drive_after << 111) | (dir << 110) | ((literal & 0xff) << 102)

def row_bytes(kind, next_, alt, payload):
    word = (kind << 124) | (next_ << 120) | (alt << 116) | payload
    return list(word.to_bytes(16, "little"))

def img(*rows):
    out = []
    for r in rows:
        out.extend(r)
    return out

def sc(op, next_, alt, stamp=0, arg=0):
    return row_bytes(K_SCALAR, next_, alt, scalar_payload(op, stamp, arg))

def ph(next_, alt, **kw):
    return row_bytes(K_PHASE, next_, alt, phase_payload(**kw))

def by(next_, **kw):
    return row_bytes(K_BYTE, next_, next_, byte_payload(**kw))
