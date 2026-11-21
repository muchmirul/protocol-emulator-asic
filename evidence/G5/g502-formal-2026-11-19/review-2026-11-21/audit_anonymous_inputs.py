#!/usr/bin/env python3
"""Audit structural input dependencies in the G5.02 bit-vector BTOR2 export."""
import argparse
import json
from collections import defaultdict, deque
from pathlib import Path


def audit(path):
    expr = {}
    state_updates = defaultdict(list)
    sinks = {}
    anon = set()
    for line in path.read_text().splitlines():
        parts = line.partition(';')[0].split()
        if not parts:
            continue
        id_, op, *args = parts
        n = int(id_)
        if op == 'sort':
            continue
        if op in {'bad', 'output', 'cover', 'constraint'}:
            sinks[n] = (op, args[1] if len(args) > 1 else '')
            expr[n] = [abs(int(args[0]))]
        elif op in {'init', 'next'}:
            sinks[n] = (op, '')
            state_updates[int(args[1])].append(n)
            expr[n] = [abs(int(args[2]))]
        elif op in {'state', 'input', 'const'}:
            if op == 'input' and len(args) == 1:
                anon.add(n)
            expr[n] = []
        else:
            operands = args[1:2] if op in {'slice', 'uext', 'sext'} else args[1:]
            expr[n] = [abs(int(x)) for x in operands]

    def walk(roots, edges):
        queue, seen = deque(roots), {}
        while queue:
            here, prev = queue.popleft()
            if here in seen:
                continue
            seen[here] = prev
            queue.extend((x, here) for x in edges[here] if x not in seen)
        return seen

    users = defaultdict(list)
    for n, refs in expr.items():
        for ref in refs:
            assert ref in expr, (n, ref)
            users[ref].append(n)
    paths = []
    for src, dst in ((1977, 3138), (16610, 16642), (438, 3174)):
        if src not in anon or dst not in sinks:
            continue
        reached = walk([(src, None)], users)
        if dst not in reached:
            continue
        route, ptr = [], dst
        while ptr is not None:
            route.append(ptr)
            ptr = reached[ptr]
        paths.append({'sink': sinks[dst], 'path': list(reversed(route))})
    kinds = sorted({v[0] for v in sinks.values()})
    direct = {k: len(anon.intersection(walk([(n, None) for n, v in sinks.items() if v[0] == k], expr))) for k in kinds}
    closed_edges = {n: v + state_updates.get(n, []) for n, v in expr.items()}
    roots = [(n, None) for n, v in sinks.items() if v[0] in {'bad', 'output'}]
    closed = sorted(anon.intersection(walk(roots, closed_edges)))
    return {'anonymous_input_count': len(anon), 'syntactic_cone_counts': direct,
            'bad_or_output_cone_via_state_count': len(closed), 'bad_or_output_cone_via_state_inputs': closed,
            'example_direct_paths': paths,
            'scope': 'Syntactic dependency only; branches not feasibility-checked.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.model), indent=2))


if __name__ == '__main__':
    main()
