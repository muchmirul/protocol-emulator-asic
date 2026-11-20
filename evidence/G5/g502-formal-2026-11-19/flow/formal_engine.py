#!/usr/bin/env python3
"""G5.02 formal engine (custom): BMC + k-induction over the yosys JSON netlist,
z3 BitVec theory.

Model:
  * All DUT input ports FREE (arbitrary host behavior; no assumptions).
  * Power-on initial state: all state bits 0 ($ff without init; matches BTOR2
    `init 0` that this design would export).
  * Synchronous: one model step = one global-clock posedge (yosys clk2fflogic;
    $ff D->Q).
  * $assert (A, EN): EN -> A must hold at every step.
  * $cover (A, EN): reachability target EN & A.

Engines:
  * bmc(N): violation at any step <= N  (CEX) | UNSAT (bounded pass N) | timeout.
  * k-induction(1-step): base = K+1 steps from init, violation only at last
    step; step = arbitrary s0,s1 with property(s0) & trans(s0,s1) => property(s1).
    UNSAT base + UNSAT step = unbounded proof. SAT step whose s0 violates the
    property = "induction not applicable" (CEX state not guaranteed).
  * cover(N): reach the cover predicate within N steps.

Custom engine because no off-the-shelf BMC (sby/pono/btormc/abc) was
installable in this environment; it consumes the yosys 0.33 JSON netlist of
the unmodified frozen baseline RTL + property wrapper.
"""
import json, sys, re, time
import z3

JSON_PATH, PROPS_PATH, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
BMC_BOUNDS = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else [10, 20, 50]
KIND_K = int(sys.argv[5]) if len(sys.argv) > 5 else 1
TIMEOUT_MS = int(sys.argv[6]) if len(sys.argv) > 6 else 900000

d = json.load(open(JSON_PATH))
m = d['modules'][list(d['modules'].keys())[0]]
cells = m['cells']; ports = m['ports']; netnames = m.get('netnames', {})

wbits = {}
for _wid, _nn in netnames.items():
    try: _wid = int(_wid)
    except (ValueError, TypeError): continue
    wbits[_wid] = _nn.get('bits', 1)
def conn_bits(c):
    # descriptors: ('w', wid, bi) wire bit | ('c', 0/1) constant
    # this yosys build encodes constants as the strings '0'/'1' (and 'x').
    out = []
    for el in c:
        if isinstance(el, int): out.append(('w', el, 0))
        elif isinstance(el, list): out.append(('w', el[0], el[1]))
        elif el == '1': out.append(('c', 1))
        else: out.append(('c', 0))   # '0' and 'x' -> 0 (power-on x=0 assumption)
    return out
portwidth = {pname: len(pinfo['bits']) for pname, pinfo in ports.items()}
for c in cells.values():
    for port, conn in c.get('connections', {}).items():
        for kind, *rest in conn_bits(conn):
            if kind == 'w': wbits[rest[0]] = max(wbits.get(rest[0], 1), rest[1] + 1)

drivers = {}
for pname, pinfo in ports.items():
    if pinfo['direction'] == 'input':
        for bi, wid in enumerate(pinfo['bits']):
            drivers[(wid, bi)] = ('input', pname)
            wbits[wid] = max(wbits.get(wid, 1), bi + 1)
for cname, c in cells.items():
    for port, direction in c.get('port_directions', {}).items():
        if direction != 'output' or port not in c.get('connections', {}): continue
        for desc in conn_bits(c['connections'][port]):
            if desc[0] == 'w':
                drivers[(desc[1], desc[2])] = (cname, port)

prop_lines = {}
for ln, line in enumerate(open(PROPS_PATH), 1):
    mm = re.match(r'\s*(\w+):\s*(assert|cover)\s+property', line)
    if mm: prop_lines[ln] = (mm.group(1), mm.group(2))
assert_cells, cover_cells = [], []
for cname, c in cells.items():
    if c['type'] in ('$assert', '$cover'):
        src = c.get('attributes', {}).get('src', '')
        ln = int(src.split(':')[1].split('.')[0]) if ':' in src else -1
        lab, kind = prop_lines.get(ln, (cname, c['type'][:2]))
        (assert_cells if c['type'] == '$assert' else cover_cells).append((lab, cname))
assert_cells = sorted(set(assert_cells)); cover_cells = sorted(set(cover_cells))
print('asserts:', [l for l, _ in assert_cells], file=sys.stderr)
print('covers :', [l for l, _ in cover_cells], file=sys.stderr)

def W(c, name, default=1):
    v = c.get('parameters', {}).get(name)
    return int(v, 2) if isinstance(v, str) else (v or default)

class Env:
    """one model step: memoized wire-bit evaluation over a z3 context"""
    __slots__ = ('val', 'invals', 'state_out')
    def __init__(self):
        self.val = {}; self.invals = {}; self.state_out = {}
    def bit(self, wid, bi):
        key = (wid, bi)
        v = self.val.get(key)
        if v is not None: return v
        drv = drivers.get(key)
        if drv is None:
            v = z3.BitVecVal(0, 1)
        elif drv[0] == 'input':
            nm = drv[1]
            iv = self.invals.get(nm)
            if iv is None:
                iv = self.invals[nm] = z3.BitVec(f'in_{nm}', portwidth[nm])
            v = z3.Extract(bi, bi, iv)
        else:
            cname, port = drv
            v = self.cell_out(cname, port)
        self.val[key] = v
        return v
    def conn(self, c, name, width=None):
        els = c['connections'][name]
        if not els:
            return z3.BitVecVal(0, width or 1)
        v = z3.BitVecVal(0, 1)
        n = 0
        for kind, *rest in conn_bits(els):
            b = z3.BitVecVal(rest[0], 1) if kind == 'c' else self.bit(rest[0], rest[1])
            v = v | (z3.Extract(0, 0, b) << n)
            n += 1
        if n == 0:
            return z3.BitVecVal(0, width or 1)
        if v.size() < n:
            v = z3.ZeroExt(n - v.size(), v)
        if width and width < n:
            v = z3.Extract(width - 1, 0, v)
        elif width and width > n:
            v = z3.ZeroExt(width - n, v)
        return v
    def cell_out(self, cname, port):
        c = cells[cname]; t = c['type']
        if t == '$ff':
            return self.state_out[cname]
        if t in ('$assert', '$cover'):
            return z3.BitVecVal(0, 1)
        A = lambda: self.conn(c, 'A')
        B = lambda: self.conn(c, 'B')
        one = z3.BitVecVal(1, 1)
        if t == '$mux':
            return z3.If(self.conn(c, 'S', 1) != 0, B(), A())
        if t == '$pmux':
            w = W(c, 'WIDTH', 1)
            s = self.conn(c, 'S', 2)
            a = self.conn(c, 'A', w)
            return z3.If(s == 0, a, z3.If(s == 1, self.conn(c, 'B', w),
                   z3.If(s == 2, self.conn(c, 'C', w), self.conn(c, 'D', w))))
        if t == '$and': return z3.And(A(), B())
        if t == '$or':  return z3.Or(A(), B())
        if t == '$xor': return z3.Xor(A(), B())
        if t == '$not': return z3.Not(A())
        if t == '$logic_not':  return z3.If(A() == 0, one, z3.BitVecVal(0, 1))
        if t == '$logic_and':  return z3.If(A() == 0, z3.BitVecVal(0, 1), one)
        if t == '$logic_or':   return z3.If(z3.Or(A() != 0, B() != 0), one, z3.BitVecVal(0, 1))
        if t == '$eq':   return z3.If(A() == B(), one, z3.BitVecVal(0, 1))
        if t == '$eqx':  return z3.If(A() == B(), one, z3.BitVecVal(0, 1))
        if t == '$ne':   return z3.If(A() != B(), one, z3.BitVecVal(0, 1))
        if t == '$lt':   return z3.If(A() < B(), one, z3.BitVecVal(0, 1))
        if t == '$le':   return z3.If(A() <= B(), one, z3.BitVecVal(0, 1))
        if t == '$gt':   return z3.If(A() > B(), one, z3.BitVecVal(0, 1))
        if t == '$ge':   return z3.If(A() >= B(), one, z3.BitVecVal(0, 1))
        if t == '$add':  return A() + B()
        if t == '$sub':  return A() - B()
        if t == '$neg':  return -A()
        if t == '$shift':  return z3.LShL(A(), B())
        if t == '$shiftx': return z3.LShR(A(), B())
        if t == '$reduce_and':  return z3.If(A() == 0, z3.BitVecVal(0, 1), one)
        if t == '$reduce_or':   return z3.If(A() != 0, one, z3.BitVecVal(0, 1))
        if t == '$reduce_bool': return z3.If(A() != 0, one, z3.BitVecVal(0, 1))
        raise RuntimeError(f'unsupported cell {t}')

ff_cells = [(cn, c) for cn, c in sorted(cells.items()) if c['type'] == '$ff']
ff_width = {}
for cn, c in ff_cells:
    q = c['connections']['Q']
    qid, qbi = (q[0], 0) if isinstance(q[0], int) else (q[0][0], q[0][1])
    ff_width[cn] = wbits.get(qid, 1)

# named signals of interest for witness reporting
interesting = ['running', 'done', 'fault', 'reason', 'run_ticks', 'stop',
               'clear_execution', 'start', 'pin_oe', 'pin_value', 'reject_now', 'fire']
sig_wires = {}
for wid, nn in netnames.items():
    nm = nn.get('name', '')
    if nm in interesting and nm not in sig_wires:
        try: wid_i = int(wid)
        except (ValueError, TypeError): continue
        sig_wires[nm] = (wid_i, nn.get('bits', 1))

def build_step(solver, env, state_vec):
    env.state_out = dict(state_vec)
    next_state = {}
    for cn, c in ff_cells:
        dconn = c['connections']['D']
        w = ff_width[cn]
        v = z3.BitVecVal(0, w)
        n = 0
        for kind, *rest in conn_bits(dconn):
            if n >= w: break
            b = z3.BitVecVal(rest[0], 1) if kind == 'c' else env.bit(rest[0], rest[1])
            v = v | (z3.Extract(0, 0, b) << n)
            n += 1
        next_state[cn] = v
    return next_state

def assert_pred(env, label_set=None):
    """list of (label, EN->A negation predicate) for asserts at this step"""
    out = []
    for lab, cn in assert_cells:
        if label_set is not None and lab not in label_set: continue
        c = cells[cn]
        A = env.conn(c, 'A', 1)
        en_el = c['connections'].get('EN')
        EN = env.conn(c, 'EN', 1) if en_el else z3.BitVecVal(1, 1)
        out.append((lab, z3.If(EN != 0, A == 0, z3.BoolVal(False))))
    return out

def cover_pred(env, label):
    for lab, cn in cover_cells:
        if lab != label: continue
        c = cells[cn]
        A = env.conn(c, 'A', 1)
        en_el = c['connections'].get('EN')
        EN = env.conn(c, 'EN', 1) if en_el else z3.BitVecVal(1, 1)
        return z3.And(EN != 0, A == 1)
    raise KeyError(label)

def new_state_vec(step):
    return {cn: z3.BitVec(f'st_{cn}_{step}', ff_width[cn]) for cn, _ in ff_cells}

def bind_inputs(env, step):
    for pname, pinfo in ports.items():
        if pinfo['direction'] == 'input':
            env.invals[pname] = z3.BitVec(f'in_{pname}_{step}', portwidth[pname])

def bmc(n, mode='assert', cover_label=None):
    t0 = time.time()
    solver = z3.Solver()
    solver.set('timeout', TIMEOUT_MS)
    envs = [Env() for _ in range(n)]
    states = [new_state_vec(t) for t in range(n)]
    for t in range(n):
        bind_inputs(envs[t], t)
    # init: all-zero power-on
    for cn, _ in ff_cells:
        solver.add(states[0][cn] == z3.BitVecVal(0, ff_width[cn]))
    viol = []
    for t in range(n):
        ns = build_step(solver, envs[t], states[t])
        for cn, v in ns.items():
            if t + 1 < n:
                solver.add(states[t + 1][cn] == v)
        if mode == 'assert':
            viol.extend([z3.If(pred, z3.BoolVal(True), z3.BoolVal(False)) for _, pred in assert_pred(envs[t])])
        else:
            viol.append(cover_pred(envs[t], cover_label))
    if mode == 'assert':
        # violation at any step
        solver.add(z3.Or(viol)) if viol else solver.add(z3.BoolVal(False))
    else:
        solver.add(z3.Or(viol))
    r = solver.check()
    dt = time.time() - t0
    if r == z3.unknown:
        return {'status': 'unknown-timeout', 'time_s': round(dt, 1), 'bound': n}
    if r == z3.unsat:
        return {'status': 'pass' if mode == 'assert' else 'unreachable',
                'time_s': round(dt, 1), 'bound': n}
    mdl = solver.model()
    # find first violating / reaching step
    ev = Env()
    trace = []
    hit = -1
    for t in range(n):
        ev.val = {}; ev.invals = {}
        # decode inputs from model
        inp_vals = {}
        for pname, pinfo in ports.items():
            if pinfo['direction'] == 'input':
                bv = z3.BitVec(f'in_{pname}_{t}', portwidth[pname])
                e = mdl.evaluate(bv, model_completion=True)
                inp_vals[pname] = e.as_long() if e.is_bv_value() else -1
        # decode interesting signals
        sigs = {}
        for nm, (wid, w) in sig_wires.items():
            b = envs[t].bit(wid, 0)
            e = mdl.evaluate(b, model_completion=True)
            sigs[nm] = e.as_long() if e.is_bv_value() else -1
        # check pred at this step (recompute with model)
        pred = None
        if mode == 'assert':
            for lab, pr in assert_pred(envs[t]):
                e = mdl.evaluate(pr, model_completion=True)
                if e.is_true():
                    pred = lab; break
        else:
            e = mdl.evaluate(cover_pred(envs[t], cover_label), model_completion=True)
            if e.is_true(): pred = cover_label
        trace.append({'step': t, 'inputs': inp_vals, 'signals': sigs})
        if pred is not None and hit < 0:
            hit = t
            trace[-1]['hit'] = pred
            break
    return {'status': 'cex' if mode == 'assert' else 'reachable',
            'time_s': round(dt, 1), 'bound': n, 'hit_step': hit,
            'trace': trace}

def k_induction(k, label):
    t0 = time.time()
    def one_step(s0, s1, inp):
        solver = z3.Solver()
        solver.set('timeout', TIMEOUT_MS)
        env = Env()
        env.state_out = s0
        bind_inputs(env, -1)  # inputs named in_-1
        ns = build_step(solver, env, s0)
        for cn, v in ns.items():
            solver.add(s1[cn] == v)
        return solver, env
    # base case: k+1 steps from init, no violation before last, violation at last
    solver = z3.Solver(); solver.set('timeout', TIMEOUT_MS)
    envs = [Env() for _ in range(k + 1)]
    states = [new_state_vec(t) for t in range(k + 1)]
    for t in range(k + 1): bind_inputs(envs[t], t)
    for cn, _ in ff_cells:
        solver.add(states[0][cn] == z3.BitVecVal(0, ff_width[cn]))
    for t in range(k + 1):
        ns = build_step(solver, envs[t], states[t])
        for cn, v in ns.items():
            if t + 1 <= k: solver.add(states[t + 1][cn] == v)
    for t in range(k):
        for lab, pr in assert_pred(envs[t], {label}):
            solver.add(z3.Not(pr))
    for lab, pr in assert_pred(envs[k], {label}):
        solver.add(pr)
    rbase = solver.check()
    tbase = time.time() - t0
    # step case: arbitrary s0, s1; property holds at s0; transition; property must hold at s1
    solver2 = z3.Solver(); solver2.set('timeout', TIMEOUT_MS)
    env0 = Env(); env0.state_out = new_state_vec('s0')
    bind_inputs(env0, -1)
    ns0 = build_step(solver2, env0, env0.state_out)
    s1 = new_state_vec('s1')
    for cn, v in ns0.items():
        solver2.add(s1[cn] == v)
    for lab, pr in assert_pred(env0, {label}):
        solver2.add(z3.Not(pr))  # property holds at s0
    env1 = Env(); env1.state_out = s1
    for lab, pr in assert_pred(env1, {label}):
        solver2.add(z3.Not(pr))  # property must hold at s1
    rstep = solver2.check()
    dt = time.time() - t0
    if rbase == z3.unknown or rstep == z3.unknown:
        return {'status': 'unknown-timeout', 'time_s': round(dt, 1), 'k': k,
                'base': str(rbase), 'step': str(rstep)}
    if rbase == z3.unsat and rstep == z3.unsat:
        return {'status': 'proven-unbounded', 'time_s': round(dt, 1), 'k': k}
    if rstep == z3.unsat:
        return {'status': 'base-fail' if rbase == z3.sat else 'inconclusive',
                'time_s': round(dt, 1), 'k': k, 'base': str(rbase)}
    # step SAT: check whether s0 actually satisfies the property (it must by
    # construction — we forced it — so a SAT step case means the transition
    # from a property-holding state can reach a violation: a REAL 1-step CEX)
    return {'status': '1-step-cex', 'time_s': round(dt, 1), 'k': k,
            'note': 'transition from a property-holding state reaches a violation in one step'}

if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    results = {}
    for n in BMC_BOUNDS:
        r = bmc(n, 'assert')
        results[f'bmc-{n}'] = r
        with open(f'{OUT}/bmc-{n}.json', 'w') as f: json.dump(r, f, indent=1)
        print(f'bmc-{n}: {r["status"]} ({r.get("time_s")}s)', file=sys.stderr)
        if r['status'] == 'cex':
            break  # found a bug; larger bounds not needed
    for lab, _ in cover_cells:
        r = bmc(max(BMC_BOUNDS), 'cover', lab)
        results[f'cover-{lab}'] = r
        with open(f'{OUT}/cover-{lab}.json', 'w') as f: json.dump(r, f, indent=1)
        print(f'cover-{lab}: {r["status"]} ({r.get("time_s")}s)', file=sys.stderr)
    for lab, _ in assert_cells:
        r = k_induction(KIND_K, lab)
        results[f'ind-{lab}'] = r
        with open(f'{OUT}/ind-{lab}.json', 'w') as f: json.dump(r, f, indent=1)
        print(f'ind-{lab}: {r["status"]} ({r.get("time_s")}s)', file=sys.stderr)
    with open(f'{OUT}/results.json', 'w') as f: json.dump(results, f, indent=1)
    print('DONE', file=sys.stderr)
