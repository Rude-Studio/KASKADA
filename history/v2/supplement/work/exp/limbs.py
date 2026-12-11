#!/usr/bin/env python3
"""Factorisations of 2^w -/+ 1 (block rules in base 2^w) + verification that limb-sum rules work on random big integers."""
import random, math
def is_prime(n):
    if n < 2: return False
    for p in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53):
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True
def rho(n):
    if n % 2 == 0: return 2
    while True:
        c = random.randrange(1, n); x = y = random.randrange(2, n); d = 1
        while d == 1:
            x = (x * x + c) % n; y = (y * y + c) % n; y = (y * y + c) % n
            d = math.gcd(abs(x - y), n)
        if d != n: return d
def factor(n, out=None):
    out = {} if out is None else out
    if n == 1: return out
    if is_prime(n): out[n] = out.get(n, 0) + 1; return out
    for p in (2,3,5,7,11,13):
        if n % p == 0:
            while n % p == 0: out[p] = out.get(p, 0) + 1; n //= p
            return factor(n, out)
    d = rho(n); factor(d, out); factor(n // d, out); return out
random.seed(1)
print("w | 2^w-1 = ... | 2^w+1 = ...")
for w in (8, 16, 24, 32, 48, 64):
    a = factor(2**w - 1); b = factor(2**w + 1)
    fa = " * ".join(f"{p}" + (f"^{e}" if e > 1 else "") for p, e in sorted(a.items()))
    fb = " * ".join(f"{p}" + (f"^{e}" if e > 1 else "") for p, e in sorted(b.items()))
    assert math.prod(p**e for p, e in a.items()) == 2**w - 1 and math.prod(p**e for p, e in b.items()) == 2**w + 1
    assert all(is_prime(p) for p in list(a) + list(b))
    print(f"{w} | {fa} | {fb}")
# limb-sum / alternating-limb-sum rules on random big integers
def limbs(n, w):
    out = []; m = (1 << w) - 1
    while n: out.append(n & m); n >>= w
    return out
bad = 0; tot = 0
for w in (16, 32, 64):
    M1 = (1 << w) - 1; M2 = (1 << w) + 1
    for _ in range(3000):
        n = random.getrandbits(random.choice((100, 500, 3000)))
        L = limbs(n, w)
        r1 = sum(L) % M1                       # n mod (2^w-1)
        r2 = sum(((-1) ** i) * x for i, x in enumerate(L)) % M2   # n mod (2^w+1)
        tot += 2
        bad += (r1 != n % M1) + (r2 != n % M2)
print(f"limb-sum rules: {tot} random big integers (100/500/3000 bits), w in 16,32,64: violations = {bad}")
