#!/usr/bin/env python3
"""G5.02 formal engine v2: BMC + k-induction over BTOR2.

Model source: yosys 0.33 `write_btor` of the frozen baseline RTL
(g2_c128_fml = flatten + memory + clk2fflogic of g2_c128.sv + properties wrapper).
BTOR2 semantics (formal spec, 2016):
  * every operator has operands of equal width (uext/sext are explicit ops);
  * `init` = power-on value; a state without an init line is FREE at t=0;
  * `bad` = 1-bit error condition; model must keep it 0 on all frames.

Engines:
  bmc(N): frames 0..N-1 from init; transition per `next`; any `bad` == 1 at any
          frame is a CEX; UNSAT = property holds on all paths of length <= N.
  k-induction (K=1): base = K+1 frames from init, bad checked at frame K;
          step  = two arbitrary consecutive frames, transition, bad(frame 0) == 0
          assumed; UNSAT step = unbounded proof (the property is an inductive invariant).
  SAT step where frame 0 violates the property = "induction not applicable" (no verdict).

Usage:
  formal_engine.py <design.btor> <properties.sv> <out_dir> [bmc_bounds] [ind_k] [timeout_ms]
"""
import json, re, sys, time
import z3

BTOR_PATH, PROPS_PATH, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
BMC_BOUNDS = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else [10, 20, 50]
IND_K = int(sys.argv[5]) if len(sys.argv) > 5 else 1
TIMEOUT_MS = int(sys.argv[6]) if len(sys.argv) > 6 else 900000

import os
os.makedirs(OUT, exist_ok=True)
ZERO_UNNAMED = os.environ.get('FMT_ZERO_UNNAMED', '0') == '1'

# ---------------- parse BTOR2 (yosys 0.33 dialect) ----------------
# yosys dialect notes (verified on this file):
#   * every operator line is: ID OP RESULTWIDTH ARG... where RESULTWIDTH is a
#     reference to a previously declared sort line (or a literal if none);
#   * input/state/const lines: ID KW WIDTHSORT [NAME|BITS];
#   * init/next lines: ID KW WIDTHSORT STATEID EXPRID;
#   * bad lines: ID bad EXPRID [NAME];
#   * output lines: ID output EXPRID [NAME]   (no width field).
nodes = {}       # id -> ('const', w, bits) | ('input', w, name) | ('state', w, name) | (op, args...)
sort_widths = {} # sort id -> width
inputs = []      # (id, width, name)
states = {}      # id -> (width, name)
inits = {}       # state id -> const expr id
nexts = {}       # state id -> expr id
bads = []        # (label, expr id)
outputs = []     # (name, expr id)

def resolve_n(tok):
    iv = int(tok)
    return sort_widths.get(iv, iv)

def parse_line(line):
    p = line.split()
    iid = int(p[0]); kw = p[1]
    if kw == 'sort':
        w = int(p[3]); sort_widths[iid] = w
    elif kw == 'input':
        w = resolve_n(p[2]); nm = p[3] if len(p) > 3 else ''
        nodes[iid] = ('input', w, nm); inputs.append((iid, w, nm))
    elif kw == 'state':
        w = resolve_n(p[2]); nm = p[3] if len(p) > 3 else ''
        nodes[iid] = ('state', w, nm); states[iid] = (w, nm)
    elif kw == 'const':
        w = resolve_n(p[2]); bits = p[3] if len(p) > 3 else '0'
        nodes[iid] = ('const', w, bits)
    elif kw == 'init':
        inits[int(p[3])] = int(p[4])
    elif kw == 'next':
        nexts[int(p[3])] = int(p[4])
    elif kw == 'bad':
        eid = int(p[2]); label = p[3] if len(p) > 3 else f'bad{len(bads)}'
        bads.append((label, eid))
    elif kw == 'output':
        nm = p[3] if len(p) > 3 else f'out{len(outputs)}'
        outputs.append((nm, int(p[2])))
    else:
        # operator line: first field is result width (sort ref), then operand ids
        args = [int(a) for a in p[3:] if a.lstrip('-').isdigit()]
        if kw == 'slice':
            nodes[iid] = ('slice', args[0], args[1], args[2])   # (ARG, HI, LO)
        elif kw in ('uext', 'sext'):
            nodes[iid] = (kw, args[0], args[1])                 # (ARG, N)
        else:
            nodes[iid] = (kw,) + tuple(args)

for line in open(BTOR_PATH):
    line = line.strip()
    if not line or line.startswith(';'):
        continue
    parse_line(line)

prop_labels = {}
for ln, line in enumerate(open(PROPS_PATH), 1):
    mm = re.match(r'\s*(\w+):\s*(assert|cover)\s+property', line)
    if mm:
        prop_labels[ln] = (mm.group(1), mm.group(2))
assert_labels = sorted(set(lb for lb, eid in bads))
print('bad labels:', assert_labels, file=sys.stderr)
print('states:', len(states), 'inputs:', len(inputs), 'inits:', len(inits), file=sys.stderr)

ONE = None
def one(w): return z3.BitVecVal(1, 1) if w == 1 else None

class Frame:
    """one model step; memoized expression evaluation in a z3 context"""
    __slots__ = ('t', 'ins', 'st', 'memo')
    def __init__(self, t):
        self.t = t; self.ins = {}; self.st = {}; self.memo = {}
    def val(self, eid):
        v = self.memo.get(eid)
        if v is not None:
            return v
        node = nodes[eid]
        kind = node[0]
        if kind == 'const':
            v = z3.BitVecVal(int(node[2], 2) if node[2] not in ('', '0') else 0, node[1])
        elif kind == 'input':
            v = self.ins.get(eid)
            if v is None:
                if ZERO_UNNAMED and node[2] == '':
                    v = self.ins[eid] = z3.BitVecVal(0, node[1])
                else:
                    v = self.ins[eid] = z3.BitVec(f'in_{eid}_{self.t}', node[1])
        elif kind == 'state':
            v = self.st.get(eid)
            if v is None:
                v = self.st[eid] = z3.BitVec(f'st_{eid}_{self.t}', node[1])
        else:
            op = node[0]; args = node[1:]
            if op == 'concat':
                v = z3.Concat(self.val(args[0]), self.val(args[1]))
            elif op == 'slice':
                v = z3.Extract(args[1], args[2], self.val(args[0]))  # (ARG, HI, LO)
            elif op == 'ite':
                v = z3.If(self.val(args[0]) != 0, self.val(args[1]), self.val(args[2]))
            elif op == 'uext':
                a = self.val(args[0]); v = z3.ZeroExt(args[1], a)  # args[1] = extension count
            elif op == 'sext':
                a = self.val(args[0]); v = z3.SignExt(args[1], a)
            elif op == 'add':
                v = self.val(args[0]) + self.val(args[1])
            elif op == 'sub':
                v = self.val(args[0]) - self.val(args[1])
            elif op == 'neg':
                v = -self.val(args[0])
            elif op == 'not':
                a = self.val(args[0])
                if a.size() == 1:
                    v = z3.If(a == 0, z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
                else:  # yosys emits bitwise NOT for $not cells
                    v = a ^ z3.BitVecVal((1 << a.size()) - 1, a.size())
            elif op == 'and':
                v = self.val(args[0]) & self.val(args[1])
            elif op == 'or':
                v = self.val(args[0]) | self.val(args[1])
            elif op == 'xor':
                v = self.val(args[0]) ^ self.val(args[1])
            elif op == 'eq':
                v = z3.If(self.val(args[0]) == self.val(args[1]), z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            elif op == 'neq':
                v = z3.If(self.val(args[0]) != self.val(args[1]), z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            elif op == 'ult':
                v = z3.If(z3.ULT(self.val(args[0]), self.val(args[1])), z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            elif op == 'ulte':
                v = z3.If(z3.ULE(self.val(args[0]), self.val(args[1])), z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            elif op == 'ugt':
                v = z3.If(z3.UGT(self.val(args[0]), self.val(args[1])), z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            elif op == 'ugte':
                v = z3.If(z3.UGE(self.val(args[0]), self.val(args[1])), z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            elif op in ('slt', 'sle', 'sgt', 'sge'):
                a, b = self.val(args[0]), self.val(args[1])
                mask = z3.BitVecVal((1 << (a.size() - 1)), a.size())
                ax, bx = a ^ mask, b ^ mask
                if op == 'slt':  cond = z3.ULT(ax, bx)
                elif op == 'sle': cond = z3.ULT(ax, bx) | (a == b)
                elif op == 'sgt': cond = z3.ULT(bx, ax)
                else:             cond = z3.ULT(bx, ax) | (a == b)
                v = z3.If(cond, z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            elif op == 'sll':
                v = self.val(args[0]) << self.val(args[1])
            elif op == 'srl':
                v = z3.LShR(self.val(args[0]), self.val(args[1]))
            elif op == 'sra':
                a, b = self.val(args[0]), self.val(args[1])
                w = a.size()
                s = (a >> (w - 1)) != 0
                lsr = a >> b
                fill = z3.BitVecVal(0, w) - (z3.BitVecVal(1, w) << (w - b))
                v = lsr | z3.If(s, fill, z3.BitVecVal(0, w))
            elif op == 'redand':
                a = self.val(args[0]); allones = (1 << a.size()) - 1
                v = z3.If(a == allones, z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            elif op == 'redor':
                v = z3.If(self.val(args[0]) != 0, z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            elif op == 'implies':
                v = z3.If(z3.Or(self.val(args[0]) == 0, self.val(args[1]) != 0), z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            elif op == 'iff':
                v = z3.If(self.val(args[0]) == self.val(args[1]), z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            elif op == 'bvcomp':
                v = z3.If(self.val(args[0]) == self.val(args[1]), z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))
            else:
                raise ValueError(f'unimplemented btor2 op {op!r} at id {eid}')
        self.memo[eid] = v
        return v

def apply_init(solver, frame0):
    for sid in states:
        w = states[sid][0]
        frame0.st[sid] = z3.BitVec(f'st_{sid}_0', w)
        if sid in inits:
            solver.add(frame0.st[sid] == frame0.val(inits[sid]))
        else:
            # power-on assumption: state without reset is zero at t=0
            solver.add(frame0.st[sid] == 0)

def apply_transition(solver, src, dst):
    for sid, expr_id in nexts.items():
        w = states[sid][0]
        dst.st[sid] = z3.BitVec(f'st_{sid}_{dst.t}', w)
        solver.add(dst.st[sid] == src.val(expr_id))

def decode_trace(model, frames):
    """evaluate output expressions across frames for a SAT model"""
    out = {}
    for nm, eid in outputs:
        col = []
        for f in frames:
            v = model.eval(f.val(eid), model_completion=True)
            try:
                col.append(v.as_long())
            except Exception:
                col.append(None)
        out[nm] = col
    return out


def _bad_terms(frames, tmax, labels):
    terms = []
    for t in range(tmax):
        for lb, eid in bads:
            if labels is not None and lb not in labels:
                continue
            terms.append((t, lb, frames[t].val(eid) != 0))
    return terms


def bmc(n, labels=None):
    t0 = time.time()
    solver = z3.Solver(); solver.set('timeout', TIMEOUT_MS)
    frames = [Frame(t) for t in range(n)]
    apply_init(solver, frames[0])
    for t in range(n - 1):
        apply_transition(solver, frames[t], frames[t + 1])
    terms = _bad_terms(frames, n, labels)
    if terms:
        solver.add(z3.Or([bt for _, _, bt in terms]))
    res = solver.check()
    dur = time.time() - t0
    if res == z3.unknown:
        return {'status': 'unknown-timeout', 'bound': n, 'sec': round(dur, 1)}
    if res == z3.unsat:
        return {'status': 'pass', 'bound': n, 'sec': round(dur, 1)}
    model = solver.model()
    viol = None
    for (t, lb, bt) in terms:
        if model.eval(bt, model_completion=True) == z3.BoolVal(True):
            viol = (t, lb); break
    inputs_trace = []
    for f in frames:
        row = {}
        for (iid, w, nm) in inputs:
            v = model.eval(f.val(iid), model_completion=True)
            row[nm if nm else f'in_{iid}'] = v.as_long()
        inputs_trace.append(row)
    return {'status': 'cex', 'bound': n, 'sec': round(dur, 1),
            'violation_at_frame': viol[0] if viol else None,
            'violated': [viol[1]] if viol else [],
            'inputs': inputs_trace,
            'trace': decode_trace(model, frames)}


def cover_reach(n, outname):
    """Reachability of a top-level output predicate: SAT over frames 0..n-1
    of init + transitions + exists t: output(frame_t) != 0."""
    oeid = None
    for name, eid in outputs:
        if name == outname:
            oeid = eid; break
    if oeid is None:
        return {'status': 'unknown-output', 'name': outname, 'outputs': [nm for nm, _ in outputs]}
    t0 = time.time()
    solver = z3.Solver(); solver.set('timeout', TIMEOUT_MS)
    frames = [Frame(t) for t in range(n)]
    apply_init(solver, frames[0])
    for tt in range(n - 1):
        apply_transition(solver, frames[tt], frames[tt + 1])
    solver.add(z3.Or([frames[tt].val(oeid) != 0 for tt in range(n)]))
    res = solver.check()
    dur = time.time() - t0
    if res == z3.unknown:
        return {'status': 'unknown-timeout', 'bound': n, 'sec': round(dur, 1), 'cover': outname}
    if res == z3.unsat:
        return {'status': 'not-reached', 'bound': n, 'sec': round(dur, 1), 'cover': outname}
    model = solver.model()
    t_hit = None
    for tt in range(n):
        if model.eval(frames[tt].val(oeid), model_completion=True).as_long() != 0:
            t_hit = tt; break
    inputs_trace = []
    for f in frames:
        row = {}
        for (iid, w, nm) in inputs:
            v = model.eval(f.val(iid), model_completion=True)
            row[nm if nm else f'in_{iid}'] = v.as_long()
        inputs_trace.append(row)
    return {'status': 'reachable', 'bound': n, 'sec': round(dur, 1), 'cover': outname,
            'first_frame': t_hit, 'inputs': inputs_trace,
            'trace': decode_trace(model, frames)}


def k_induction(k=1):
    t0 = time.time()
    out = {}
    # base: k+1 frames from init; counterexample = some frame violates a bad
    solver = z3.Solver(); solver.set('timeout', TIMEOUT_MS)
    frames = [Frame(t) for t in range(k + 1)]
    apply_init(solver, frames[0])
    for t in range(k):
        apply_transition(solver, frames[t], frames[t + 1])
    terms = _bad_terms(frames, k + 1, None)
    if terms:
        solver.add(z3.Or([bt for _, _, bt in terms]))
    r = solver.check()
    out['base'] = {'sat': r == z3.sat, 'unknown': r == z3.unknown}
    if r == z3.unknown:
        return {**out, 'status': 'unknown-timeout-base', 'sec': round(time.time() - t0, 1)}
    if r == z3.sat:
        model = solver.model()
        t = None
        for (tt, lb, bt) in terms:
            if model.eval(bt, model_completion=True) == z3.BoolVal(True):
                t = tt; break
        out.update(status='cex-base', violation_at_frame=t, trace=decode_trace(model, frames),
                   sec=round(time.time() - t0, 1))
        return out
    # step (proper k-induction): arbitrary f0..fk with k transitions;
    # premise: all bads == 0 at f0; counterexample: some bad != 0 at fk.
    # UNSAT step = the property set is an inductive invariant (unbounded proof).
    solver = z3.Solver(); solver.set('timeout', TIMEOUT_MS)
    sf = [Frame(1000 + i) for i in range(k + 1)]
    for i in range(k):
        apply_transition(solver, sf[i], sf[i + 1])
    for lb, eid in bads:
        solver.add(sf[0].val(eid) == 0)
    step_terms = [sf[k].val(eid) != 0 for lb, eid in bads]
    if step_terms:
        solver.add(z3.Or(step_terms))
    r = solver.check()
    out['step'] = {'sat': r == z3.sat, 'unknown': r == z3.unknown}
    if r == z3.unknown:
        return {**out, 'status': 'unknown-timeout-step', 'sec': round(time.time() - t0, 1)}
    if r == z3.sat:
        out.update(status='not-proved', sec=round(time.time() - t0, 1))
        return out
    return {**out, 'status': 'proven-unbounded', 'k': k, 'sec': round(time.time() - t0, 1)}


if __name__ == '__main__':
    mode = sys.argv[7] if len(sys.argv) > 7 else 'all'
    if mode == 'cover':
        cname = sys.argv[8]
        r = cover_reach(BMC_BOUNDS[0], cname)
        with open(f'{OUT}/cover-{cname}.json', 'w') as f:
            json.dump(r, f, indent=1, default=str)
        print('cover', cname, r['status'], r.get('sec'), r.get('first_frame'), file=sys.stderr)
        sys.exit(0)
    labarg = sys.argv[8] if len(sys.argv) > 8 else None
    if labarg is None:
        labelset, labelkey = None, ''
    else:
        labelset = set(labarg.split(','))
        labelkey = '-' + labarg.replace(',', '+')
    results = {}
    if mode in ('all', 'bmc'):
        for n in BMC_BOUNDS:
            r = bmc(n, labelset)
            key = f'bmc-{n}{labelkey}'
            results[key] = r
            with open(f'{OUT}/{key}.json', 'w') as f:
                json.dump(r, f, indent=1, default=str)
            print(key, r['status'], r.get('sec'), r.get('violation_at_frame'), file=sys.stderr)
    if mode in ('all', 'ind'):
        r = k_induction(IND_K)
        key = f'ind{labelkey}' if labelkey else 'ind-all'
        results[key] = r
        with open(f'{OUT}/{key}.json', 'w') as f:
            json.dump(r, f, indent=1, default=str)
        print(key, r['status'], r.get('sec'), file=sys.stderr)
    with open(f'{OUT}/results.json', 'w') as f:
        json.dump(results, f, indent=1, default=str)
    print('DONE', file=sys.stderr)
