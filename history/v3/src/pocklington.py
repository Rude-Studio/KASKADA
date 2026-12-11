#!/usr/bin/env python3
"""Layer W4 (optional): Pocklington primality certificates for n > 2^64 (arbitrary-size Python integers).
   certify(n)  -> certificate dict or None   (BPSW screen, then factor part of n-1 and search witnesses)
   verify(c)   -> True/False                 (independent, uses only modular exponentiation and gcd)
Pocklington criterion: let n-1 = F*R, F > sqrt(n), gcd(F,R) may be anything. If for every prime q | F there is an
integer a_q with  a_q^(n-1) = 1 (mod n)  and  gcd(a_q^((n-1)/q) - 1, n) = 1,  then n is prime.
Usage: python3 work/src/pocklington.py   (runs the demonstration used in the paper)"""
import math, random, sys

SMALL = [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97]

def is_sprp(n, a):
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    x = pow(a, d, n)
    if x in (1, n - 1): return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1: return True
    return False

def jacobi(a, n):
    a %= n; t = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5): t = -t
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3: t = -t
        a %= n
    return t if n == 1 else 0

def extra_strong_lucas(n):
    P = 3
    while True:
        D = P * P - 4; j = jacobi(D, n)
        if j == -1: break
        if j == 0: return n == abs(D)
        P += 1
    d, s = n + 1, 0
    while d % 2 == 0: d //= 2; s += 1
    Vk, Vk1 = 2, P
    for bit in bin(d)[2:]:
        if bit == '1': Vk, Vk1 = (Vk * Vk1 - P) % n, (Vk1 * Vk1 - 2) % n
        else:          Vk, Vk1 = (Vk * Vk - 2) % n, (Vk * Vk1 - P) % n
    if Vk in (2, n - 2) and (2 * Vk1 - P * Vk) % n == 0: return True
    for _ in range(s - 1):
        if Vk == 0: return True
        Vk = (Vk * Vk - 2) % n
    return False

def bpsw(n):
    """MR base 2 + extra-strong Lucas (the same pair as KASKADA mode F, here for arbitrary n)"""
    if n < 2: return False
    for p in SMALL:
        if n == p: return True
        if n % p == 0: return False
    if not is_sprp(n, 2): return False
    r = math.isqrt(n)
    if r * r == n: return False
    return extra_strong_lucas(n)

SINCLAIR7 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
def is_prime_u64(n):
    """deterministic for n < 2^64 (seven-base Miller-Rabin set quoted from the literature, see paper)"""
    assert n < 2**64
    if n < 2: return False
    for p in SMALL:
        if n == p: return True
        if n % p == 0: return False
    return all(a % n == 0 or is_sprp(n, a % n) for a in SINCLAIR7)

def rho(n, budget=3_000_000):
    if n % 2 == 0: return 2
    for c in range(1, 30):
        x = y = 2; d = 1; steps = 0
        while d == 1 and steps < budget:
            x = (x * x + c) % n; y = (y * y + c) % n; y = (y * y + c) % n
            d = math.gcd(abs(x - y), n); steps += 1
        if 1 < d < n: return d
    return None

def factor_partial(m, prime_test, budget=300_000):
    """returns (dict of fully-certified prime factors, unfactored cofactor); factors are only used if prime_test says prime"""
    f = {}
    for p in SMALL + list(range(101, 20000, 2)):
        if p > 100 and any(p % q == 0 for q in (3, 5, 7, 11, 13)) : continue
        if m % p == 0:
            while m % p == 0: f[p] = f.get(p, 0) + 1; m //= p
    stack = [m] if m > 1 else []
    rest = 1
    while stack:
        x = stack.pop()
        if x == 1: continue
        if prime_test(x): f[x] = f.get(x, 0) + 1; continue
        d = rho(x, budget)
        if d is None: rest *= x; continue
        stack += [d, x // d]
    return f, rest

def certify(n, F_goal=None):
    """Find a Pocklington certificate for n (n-1 factored far enough). Primality of the factors q is taken from BPSW here
       Prime factors q < 2^64 are accepted by the deterministic seven-base test (cited result); factors >= 2^64 get a
       recursive certificate, so a verified certificate is a proof modulo that single cited 64-bit result."""
    if not bpsw(n): return None
    f, rest = factor_partial(n - 1, bpsw)
    Fq = dict(f)
    F = 1
    for q, e in Fq.items(): F *= q ** e
    if F * F <= n: return None
    wit = {}
    for q in Fq:
        for a in range(2, 200):
            if pow(a, n - 1, n) == 1 and math.gcd(pow(a, (n - 1) // q, n) - 1, n) == 1: wit[q] = a; break
        else: return None
    sub = {}
    for q in Fq:                       # factors >= 2^64 get their own (recursive) certificate; smaller ones use the 64-bit deterministic test
        if q >= 2**64:
            cq = certify(q)
            if cq is None: return None
            sub[q] = cq
    return {"n": n, "factors": Fq, "witnesses": wit, "sub": sub}

def verify(c):
    n = c["n"]; F = 1
    for q, e in c["factors"].items(): F *= q ** e
    if (n - 1) % F != 0 or F * F <= n: return False
    for q in c["factors"]:
        a = c["witnesses"][q]
        if pow(a, n - 1, n) != 1 or math.gcd(pow(a, (n - 1) // q, n) - 1, n) != 1: return False
        if q < 2**64:
            if not is_prime_u64(q): return False
        else:
            cq = c.get("sub", {}).get(q)
            if cq is None or cq["n"] != q or not verify(cq): return False
    return True

if __name__ == "__main__":
    random.seed(20261210)
    cases = [("2^61-1 (Mersenne)", 2**61 - 1), ("2^89-1 (Mersenne)", 2**89 - 1), ("2^127-1 (Mersenne)", 2**127 - 1),
             ("2^64+13 ", 2**64 + 13), ("10^30+57", 10**30 + 57), ("composite 2^127+1", 2**127 + 1),
             ("Carmichael 561", 561), ("Fermat F5 = 641*6700417", 2**32 + 1)]
    # a Proth-like prime k*2^m+1 found by search (n-1 has a huge smooth part, so Pocklington works at any size)
    for m in (200, 300):
        k = 1
        while True:
            k += 2; n = k * 2**m + 1
            if bpsw(n): break
        cases.append((f"{k}*2^{m}+1 (Proth-type)", n))
    for name, n in cases:
        c = certify(n)
        if c is None:
            print(f"{name:32s} bits={n.bit_length():4d}  BPSW={bpsw(n)!s:5s}  no Pocklington certificate found (composite, or n-1 not factored far enough)")
        else:
            ok = verify(c)
            fs = " * ".join(f"{q}" + (f"^{e}" if e > 1 else "") for q, e in sorted(c["factors"].items())) if n.bit_length() < 140 else "(%d prime factors, largest %d bits)" % (len(c["factors"]), max(q.bit_length() for q in c["factors"]))
            print(f"{name:32s} bits={n.bit_length():4d}  BPSW=True   Pocklington certificate verified={ok}  F={fs}")
