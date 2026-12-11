#!/usr/bin/env python3
"""Sabotage test of the Pocklington verifier (paper v3, Sec. 5.5; answers erratum E12).

Authors' own script, written independently of the reviewer's pock_sabotage.py (which needs sympy).
Standard library only. A tampered certificate must be rejected by verify(); a forged certificate for a
composite number must never verify. Exit code = number of unexpected outcomes.
Usage: python3 -B pock_sabotage_v3.py [path/to/pocklington.py]
"""
import copy, importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'history', 'v2', 'supplement', 'work', 'src', 'pocklington.py')
spec = importlib.util.spec_from_file_location('pock', PATH); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
bad = 0

def expect(label, got, want):
    global bad
    ok = (got == want); bad += not ok
    print(f"{'OK ' if ok else 'BAD'} {label}: verify -> {got} (expected {want})")

def full_factor(n):
    f, d = {}, 2
    while d * d <= n:
        while n % d == 0: f[d] = f.get(d, 0) + 1; n //= d
        d += 1 if d == 2 else 2
        if d > 10 ** 6: break
    if n > 1:
        if n >= 10 ** 12 and not m.bpsw(n):       # leftover composite: use the module's partial factoriser
            g, rest = m.factor_partial(n, m.bpsw)
            for q, e in g.items(): f[q] = f.get(q, 0) + e
            if rest > 1: f[rest] = f.get(rest, 0) + 1
        else: f[n] = f.get(n, 0) + 1
    return f

for label, n in [('2^61-1', 2 ** 61 - 1), ('2^89-1', 2 ** 89 - 1), ('2^127-1', 2 ** 127 - 1)]:
    c = m.certify(n)
    expect(f'{label}: genuine certificate', m.verify(c), True)
    q = max(c['factors'])
    t = copy.deepcopy(c); t['witnesses'][q] = 1; expect(f'{label}: witness of largest q replaced by 1', m.verify(t), False)
    t = copy.deepcopy(c); t['n'] = n + 2; expect(f'{label}: n replaced by n+2', m.verify(t), False)
    t = copy.deepcopy(c); e = t['factors'].pop(q); w = t['witnesses'].pop(q); t['factors'][3 * q] = e; t['witnesses'][3 * q] = w
    expect(f'{label}: largest q replaced by composite 3q', m.verify(t), False)
    t = copy.deepcopy(c); t['factors'] = {2: t['factors'].get(2, 1)}; t['witnesses'] = {2: c['witnesses'][2]}
    expect(f'{label}: factored part reduced to a power of 2 (F <= sqrt n)', m.verify(t), False)
    t = copy.deepcopy(c); t['factors'][q] += 1; expect(f'{label}: exponent of q increased (F does not divide n-1)', m.verify(t), False)

tried = accepted = 0
composites = [561, 1105, 1729, 2047, 3215031751, 341550071728321, 3825123056546413051, 2 ** 32 + 1, 1093 ** 2, 3511 ** 2, 2 ** 67 - 1]
for n in composites:
    f = full_factor(n - 1)
    for a in range(2, 60):
        tried += 1
        try: accepted += bool(m.verify({'n': n, 'factors': dict(f), 'witnesses': {q: a for q in f}, 'sub': {}}))
        except Exception: pass
bad += accepted != 0
print(f"{'OK ' if accepted == 0 else 'BAD'} forged certificates for {len(composites)} composites (all witnesses 2..59): accepted {accepted} of {tried}")
print(f"unexpected outcomes: {bad}")
sys.exit(bad)
