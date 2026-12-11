#!/usr/bin/env python3
"""Experiments for Section 3 (pattern atlas). Pure Python 3, no third-party packages.
Usage: python3 work/exp/patterns.py > qa/evidence/patterns.txt"""
import math, random, json
from math import gcd, log, exp

def primes_upto(n):
    s = bytearray([1]) * (n + 1); s[0:2] = b"\x00\x00"
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i*i::i] = bytearray(len(s[i*i::i]))
    return [i for i in range(n + 1) if s[i]]

def order(b, p):
    k, x = 1, b % p
    while x != 1: x = x * b % p; k += 1
    return k

def block_rule(p, base=10):
    """smallest k and sign s in {+1,-1} with base^k = s (mod p); p prime not dividing base"""
    x = 1
    for k in range(1, p):
        x = x * base % p
        if x == 1: return k, +1
        if x == p - 1: return k, -1

def apply_rule(n, p, k, s, base=10):
    B = base ** k; tot = 0; sign = 1
    while n:
        n, r = divmod(n, B); tot += sign * r
        if s < 0: sign = -sign
    return tot % p == 0

print("== 1. Last-digit filter (base 10) ==")
dig = [d for d in range(10) if gcd(d, 10) == 1]
print("last digits that survive:", dig, " density among all integers: %d/10 = 0.4" % len(dig))
N = 10**7
print("measured: prime count <= 10^7 =", len(primes_upto(N)), "; primes with last digit not in {1,3,7,9} (excluding 2,5):",
      sum(1 for p in primes_upto(N) if p not in (2, 5) and p % 10 not in (1, 3, 7, 9)))

print("\n== 2. Wheels (base-M residue = 'last digit in base M') ==")
print("modulus M | surviving residues phi(M) | density phi(M)/M | rejected share")
prim = 1
rows = []
for p in (2, 3, 5, 7, 11, 13, 17, 19, 23):
    prim *= p
    ph = sum(1 for r in range(prim) if gcd(r, prim) == 1) if prim <= 10**6 else None
    if ph is None:
        ph = 1
        for q in (2,3,5,7,11,13,17,19,23)[:(2,3,5,7,11,13,17,19,23).index(p)+1]: ph *= q - 1
    dens = ph / prim
    rows.append((prim, ph, dens))
    print(f"{prim:>10} | {ph:>10} | {dens:.6f} | {100*(1-dens):.2f}%")
print("residues mod 30 coprime to 30:", [r for r in range(30) if gcd(r, 30) == 1])
print("every prime >3 is = +-1 (mod 6):", all(p % 6 in (1, 5) for p in primes_upto(10**6) if p > 3))

print("\n== 3. Block rules: n = sum a_i B^i, B = 10^k, B = s (mod p) => n = sum s^i a_i (mod p) ==")
print("p | k | sign | meaning")
P = primes_upto(2000)
tab = []
for p in P:
    if p in (2, 5): continue
    k, s = block_rule(p)
    tab.append((p, k, s, order(10, p)))
for p, k, s, o in tab[:25]:
    print(f"{p:>5} | {k:>3} | {'+' if s > 0 else '-'} | 10^{k} = {'+1' if s > 0 else '-1'} mod {p}; ord_{p}(10)={o}")
# exhaustive verification
bad = 0; checked = 0
for p, k, s, o in tab[:60]:
    for n in range(1, 200000):
        if apply_rule(n, p, k, s) != (n % p == 0): bad += 1
        checked += 1
print(f"exhaustive check: first 60 primes (3..281, excl. 2,5), all n<200000: {checked} cases, violations = {bad}")
random.seed(12345); bad2 = 0; cnt = 0
for p, k, s, o in tab[:120]:
    for _ in range(300):
        n = random.getrandbits(random.choice((64, 256, 1024)))
        # force a multiple of p half of the time
        if _ % 2: n = n - n % p
        cnt += 1
        if apply_rule(n, p, k, s) != (n % p == 0): bad2 += 1
print(f"random big integers (64/256/1024 bit), 120 primes: {cnt} cases, violations = {bad2}")
# classic special cases
named = {3: "digit sum", 7: "alt. sum of 3-digit blocks (1001=7*11*13)", 11: "alt. digit sum", 13: "alt. sum of 3-digit blocks",
         37: "sum of 3-digit blocks (999=27*37)", 41: "sum of 5-digit blocks (99999=9*41*271)", 101: "alt. sum of 2-digit blocks", 73: "alt. sum of 4-digit blocks (10001=73*137)", 137: "alt. sum of 4-digit blocks", 271: "sum of 5-digit blocks"}
print("known named rules reproduced by the generator:", {p: (block_rule(p)) for p in named})
# primes sharing a block rule
from collections import defaultdict
grp = defaultdict(list)
for p, k, s, o in tab:
    if p < 1000: grp[(k, s)].append(p)
print("rule classes (k,sign) -> primes below 1000 sharing the same block rule (first 12 classes):")
for key in sorted(grp, key=lambda t: (t[0], -t[1]))[:12]:
    print(" ", key, grp[key])
json.dump([{"p": p, "k": k, "sign": s, "ord": o} for p, k, s, o in tab if p < 200], open("work/exp/block_rules_lt200.json", "w"))

print("\n== 4. Survivor density of the sieve to y vs Mertens ==")
gamma = 0.5772156649015329
print("y | prod_{p<=y}(1-1/p) | e^-gamma/ln y | measured share of integers in [1,10^7] with no prime factor <= y")
Pm = primes_upto(10**3)
M = 10**7
for y in (3, 5, 7, 11, 13, 29, 97, 293, 997):
    prod = 1.0
    for p in Pm:
        if p <= y: prod *= 1 - 1 / p
    sv = bytearray([1]) * (M + 1)
    for p in Pm:
        if p <= y: sv[p::p] = bytearray(len(sv[p::p]))
    meas = (sum(sv[1:]) / M)   # includes n=1 (no prime factor) and the primes p>y themselves
    print(f"{y:>4} | {prod:.5f} | {exp(-gamma)/log(y):.5f} | {meas:.5f}")

print("\n== 5. Expected number of cascade steps for a random odd integer (early exit) ==")
print("depth k (odd primes 3..) | expected divisibility tests E_k = sum_{j<=k} prod_{i<j}(1-1/p_i) | survivor share s_k among odd n")
odd = primes_upto(5000)[1:]
for k in (0, 1, 3, 5, 10, 20, 40, 60, 100, 200, 400):
    s = 1.0; E = 0.0
    # odd n: first step reached w.p. 1; prime p_j reached w.p. prod_{i<j}(1-1/p_i)
    for j in range(k):
        E += s; s *= 1 - 1 / odd[j]
    print(f"{k:>5} (last p = {odd[k-1] if k else '-':>5}) | {E:.3f} | {s:.5f}")
