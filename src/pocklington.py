#!/usr/bin/env python3
"""Layer W4 (optional): Pocklington primality certificates for n > 2^64 (arbitrary-size Python integers).
   certify(n)  -> verified certificate dict or None (inconclusive)
   verify(c)   -> True/False, with CertificateFormatError for malformed data
Pocklington criterion: let n-1 = F*R, F > sqrt(n), gcd(F,R) may be anything. If for every prime q | F there is an
integer a_q with  a_q^(n-1) = 1 (mod n)  and  gcd(a_q^((n-1)/q) - 1, n) = 1,  then n is prime.
Usage: python3 -B src/pocklington.py   (runs the demonstration used in the paper)"""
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
    """Return candidate factors and the unfactored cofactor; primality is established during certificate verification."""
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
    """Return a verified certificate, or None if this search is inconclusive.

    Search for each witness only in 2..199 and use bounded Pollard rho
    attempts on remaining cofactors. F_goal is a historical unused argument.
    """
    if type(n) is not int:
        raise TypeError("n must be a plain int")
    if n < 2 or not bpsw(n):
        return None
    Fq, _ = factor_partial(n - 1, bpsw)
    F = 1
    for q, e in Fq.items(): F *= q ** e
    if F * F <= n: return None
    wit = {}
    for q in Fq:
        for a in range(2, min(200, n)):
            if pow(a, n - 1, n) == 1 and math.gcd(pow(a, (n - 1) // q, n) - 1, n) == 1: wit[q] = a; break
        else: return None
    sub = {}
    for q in Fq:                       # factors >= 2^64 get their own (recursive) certificate; smaller ones use the 64-bit deterministic test
        if q >= 2**64:
            cq = certify(q)
            if cq is None: return None
            sub[q] = cq
    certificate = {"n": n, "factors": Fq, "witnesses": wit, "sub": sub}
    return certificate if verify(certificate) else None


class CertificateFormatError(ValueError):
    """The input does not match the Pocklington certificate schema."""


UINT64_LIMIT = 1 << 64
FIELDS = {"n", "factors", "witnesses", "sub"}


def _certificate_nodes(certificate):
    """Check the schema and collect nodes for mathematical verification."""
    pending = [(certificate, None)]
    nodes = []
    while pending:
        node, expected_n = pending.pop()
        if type(node) is not dict or any(type(key) is not str for key in node) or node.keys() != FIELDS:
            raise CertificateFormatError("expected exactly n, factors, witnesses and sub")
        n = node["n"]
        if type(n) is not int or n < 2 or (expected_n is not None and n != expected_n):
            raise CertificateFormatError("invalid or mismatched n")
        factors, witnesses, sub = node["factors"], node["witnesses"], node["sub"]
        if any(type(mapping) is not dict for mapping in (factors, witnesses, sub)):
            raise CertificateFormatError("factors, witnesses and sub must be dictionaries")
        if not factors:
            raise CertificateFormatError("factors must be nonempty")
        for q, e in factors.items():
            if type(q) is not int or not 2 <= q < n or type(e) is not int or not 1 <= e <= n.bit_length():
                raise CertificateFormatError("invalid factor or exponent")
        if any(type(q) is not int or type(a) is not int or not 2 <= a < n
               for q, a in witnesses.items()) or witnesses.keys() != factors.keys():
            raise CertificateFormatError("expected an in-range integer witness for every factor")
        if any(type(q) is not int for q in sub) or sub.keys() != {q for q in factors if q >= UINT64_LIMIT}:
            raise CertificateFormatError("sub must contain exactly the factors at least 2**64")
        pending.extend((child, q) for q, child in sub.items())
        nodes.append((n, factors, witnesses))
    return nodes


def verify(certificate):
    """Verify a plain-dict certificate.

    Return False if the structure is valid but a mathematical check fails.
    Raise CertificateFormatError for malformed input. Unexpected failures
    propagate. Leaves use the cited uint64 Miller–Rabin result.
    """
    for n, factors, witnesses in reversed(_certificate_nodes(certificate)):
        remaining = n - 1
        for q, e in factors.items():
            # Reject enormous impossible powers before constructing them.
            if (q.bit_length() - 1) * e >= remaining.bit_length():
                return False
            remaining, remainder = divmod(remaining, q ** e)
            if remainder:
                return False
        F = (n - 1) // remaining
        if F * F <= n:
            return False
        for q, a in witnesses.items():
            if q < UINT64_LIMIT and not is_prime_u64(q):
                return False
            if pow(a, n - 1, n) != 1 or math.gcd(pow(a, (n - 1) // q, n) - 1, n) != 1:
                return False
    return True


if __name__ == "__main__":
    random.seed(20261210)
    cases = [("2^61-1 (Mersenne)", 2**61 - 1), ("2^89-1 (Mersenne)", 2**89 - 1), ("2^127-1 (Mersenne)", 2**127 - 1),
             ("2^64+13 ", 2**64 + 13), ("10^30+57", 10**30 + 57), ("composite 2^127+1", 2**127 + 1),
             ("Carmichael 561", 561), ("Fermat F5 = 641*6700417", 2**32 + 1)]
    # a Proth-like prime k*2^m+1 found by search (n-1 has a large smooth part; the generator still needs to find witnesses)
    for m in (200, 300):
        k = 1
        while True:
            k += 2; n = k * 2**m + 1
            if bpsw(n): break
        cases.append((f"{k}*2^{m}+1 (Proth-type)", n))
    for name, n in cases:
        c = certify(n)
        if c is None:
            print(f"{name:32s} bits={n.bit_length():4d}  BPSW={bpsw(n)!s:5s}  no Pocklington certificate found (inconclusive)")
        else:
            ok = verify(c)
            fs = " * ".join(f"{q}" + (f"^{e}" if e > 1 else "") for q, e in sorted(c["factors"].items())) if n.bit_length() < 140 else "(%d prime factors, largest %d bits)" % (len(c["factors"]), max(q.bit_length() for q in c["factors"]))
            print(f"{name:32s} bits={n.bit_length():4d}  BPSW=True   Pocklington certificate verified={ok}  F={fs}")
