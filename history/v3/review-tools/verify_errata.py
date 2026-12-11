#!/usr/bin/env python3
"""Independent re-check of the computable items of the reviewer's errata E1-E12 (Prime Numbers v2).

Written for the v3 authors' response (Rude Observatory). Uses only the Python standard library and the
v2 supplement (history/v2/supplement). Every check prints PASS/FAIL with the computed values; the exit
code is the number of failed checks.  Usage:  python3 -B verify_errata.py [path/to/v2/supplement]
"""
import csv, math, os, re, sys
from collections import defaultdict
from itertools import combinations
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
SUP = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(HERE, '..', '..', 'history', 'v2', 'supplement'))
fails = 0

def report(item, ok, text):
    global fails
    fails += not ok
    print(f"{item:4s} {'PASS' if ok else 'FAIL'}  {text}")

def is_sprp(n, a):
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    x = pow(a, d, n)
    if x in (1, n - 1): return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1: return True
    return False

def primes_upto(n):
    s = bytearray([1]) * (n + 1); s[0:2] = b'\0\0'
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]

def factor(n):                          # trial division + Pollard rho (Brent), enough for 10^18 + 1
    f = []
    for p in primes_upto(10000):
        while n % p == 0: f.append(p); n //= p
    def rho(n):
        for c in range(1, 100):
            x = y = 2; d = 1
            while d == 1:
                x = (x * x + c) % n; y = (y * y + c) % n; y = (y * y + c) % n; d = math.gcd(abs(x - y), n)
            if d != n: return d
        raise RuntimeError(n)
    def isp(n): return n > 1 and all(is_sprp(n, a) for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37) if a % n)
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if isp(m): f.append(m); continue
        d = rho(m); stack += [d, m // d]
    return sorted(f)

# E3: k(p) = least j with 10^j = +-1 (mod p); primes with k(p) <= K divide 10^(2j)-1 for some j <= K
def kp(p):
    x = 1
    for j in range(1, 10 ** 6):
        x = x * 10 % p
        if x in (1, p - 1): return j
small_k = {}
for j in range(1, 8):
    for p in set(factor(10 ** j - 1) + factor(10 ** j + 1)):
        if p not in (2, 5): small_k[p] = min(small_k.get(p, 99), kp(p))
k6 = sorted(p for p, k in small_k.items() if k == 6); k7 = sorted(p for p, k in small_k.items() if k == 7)
le5 = sorted(p for p, k in small_k.items() if k <= 5)
report('E3', le5 == [3, 7, 11, 13, 37, 41, 73, 101, 137, 271, 9091] and k6 == [9901] and k7 == [239, 4649, 909091]
       and kp(17) == 8 and kp(19) == 9,
       f"k<=5: {le5}; k=6: {k6}; k=7: {k7}; k(17)={kp(17)}, k(19)={kp(19)} -> 'all others need >= 8 digits' is false")

# E4: the 64th odd prime (KASKADA default depth k = 64)
odd = [p for p in primes_upto(400) if p > 2]
report('E4', odd[63] == 313, f"64th odd prime = {odd[63]} (label '<= 311' omits the last sieving prime)")
corpus = os.path.join(SUP, 'qa/evidence/benchmark/raw/corpus.tsv')
nf = [int(r['n']) for r in csv.DictReader(open(corpus), delimiter='\t') if r['dataset'] == 'no_factor_through_311']
report('E4', len(nf) == 2500 and not any(n % p == 0 for n in nf for p in odd[:64]) and sum(n % 317 == 0 for n in nf) > 0,
       f"no_factor set: {len(nf)} numbers, none divisible by any odd prime <= 313; divisible by 317: {sum(n % 317 == 0 for n in nf)}")

# E5: limbs.py loop structure
src = open(os.path.join(SUP, 'work/exp/limbs.py')).read()
widths = re.search(r"for w in \((\d+), (\d+), (\d+)\):\n\s+M1", src); per = re.search(r"for _ in range\((\d+)\)", src)
nums = len(widths.groups()) * int(per.group(1))
report('E5', nums == 9000 and 'tot += 2' in src, f"{len(widths.groups())} widths x {per.group(1)} = {nums} random integers, 2 rules each -> 18000 checks")

# E6: window starts in Table 5.1a / indep p3
W = 1 << 27
starts = [18446744073575333887, 9223372036787666944, 4227858432, 4611686018360279040, 18446744069347475456]
centres = [s + W // 2 if s != 2 ** 64 - 1 - W else 2 ** 64 for s in starts]
names = {2 ** 64: '2^64', 2 ** 63: '2^63', 2 ** 32: '2^32', 2 ** 62: '2^62', 2 ** 64 - 2 ** 32: '2^64-2^32'}
got = [names.get(c, hex(c)) for c in centres]
report('E6', sorted(got) == sorted(names.values()), f"window centres: {got}")

# E7: class D, random 32-bit, FLINT vs KASKADA D: exact two-sided Mann-Whitney on the 9 v2 repetitions
raw = defaultdict(list)
for r in csv.DictReader(open(os.path.join(SUP, 'qa/evidence/benchmark/raw/raw_timings.csv'))):
    if r['layer'] == 'kernel': raw[(r['algorithm'], r['dataset'])].append(float(r['ns_per_number']))
def mw_exact(a, b):
    allv = a + b; n = len(a)
    u = lambda idx: sum((allv[i] > y) + .5 * (allv[i] == y) for i in idx for y in [allv[j] for j in range(len(allv)) if j not in idx])
    u_obs = sum((x > y) + .5 * (x == y) for x in a for y in b); mu = n * len(b) / 2
    us = [u(set(c)) for c in combinations(range(len(allv)), n)]
    return sum(abs(x - mu) >= abs(u_obs - mu) - 1e-9 for x in us) / len(us)
kd, fl = raw[('KASKADA_D', 'random32_odd')], raw[('FLINT_n_is_prime', 'random32_odd')]
p32 = mw_exact(kd, fl); kdp, flp = raw[('KASKADA_D', 'prime32')], raw[('FLINT_n_is_prime', 'prime32')]
pp = mw_exact(kdp, flp)
report('E7', p32 > 0.05 and pp < 0.01,
       f"random32: median FLINT/KD = {median(fl) / median(kd):.3f}, exact MW p = {p32:.3f} (first->last KD rep {kd[0]:.1f}->{kd[-1]:.1f} ns); "
       f"prime32: ratio {median(flp) / median(kdp):.3f}, p = {pp:.4f}. Caveat: repetitions are serially correlated, p is only indicative")

# E8: R = C_MR2 / c_f
report('E8', abs(math.log10(223.1 / 0.25) - 2.95) < 0.01, f"R = 223.1/0.25 = {223.1 / 0.25:.0f}, log10 R = {math.log10(223.1 / 0.25):.2f} (~3 orders, not 2)")

# E9: Sorenson-Webster psi_12 and psi_13 are strong pseudoprimes to all first 12 / 13 prime bases
P13 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]
psi12, psi13 = 318665857834031151167461, 3317044064679887385961981
ok12 = all(is_sprp(psi12, a) for a in P13[:12]); ok13 = all(is_sprp(psi13, a) for a in P13)
hdr = open(os.path.join(SUP, 'work/src/primelab.h')).read()
report('E9', ok12 and ok13 and '3.3e24' in hdr,
       f"psi12 = {psi12} ({psi12:.3e}) passes 12 bases: {ok12}; psi13 = {psi13:.3e} passes 13 bases: {ok13}; primelab.h says 3.3e24")

# E10: Table 5.2 ratios
report('E10', round(127.0 / 79.3, 2) == 1.60 and round(117.6 / 79.3, 2) == 1.48, f"127.0/79.3 = {127.0 / 79.3:.3f}; 117.6/79.3 = {117.6 / 79.3:.3f}")

# E11: FLINT version string in the v2 harness
lb = open(os.path.join(SUP, 'work/bench/library_bench.c')).read()
report('E11', 'flint=3.4.0' in lb and 'flint_version' not in lb, "library_bench.c prints a literal 'flint=3.4.0'; flint_version is never read")

# E12: sabotage test material in the v2 supplement
files = [os.path.join(d, f) for d, _, fs in os.walk(SUP) for f in fs]
report('E12', not any('sabot' in f.lower() for f in files), f"{len(files)} files in v2 supplement, none with a sabotage script/log")

print(f"failed checks: {fails}")
sys.exit(fails)
