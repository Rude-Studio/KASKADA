"""Compare the C ladder, independent companion matrix, and public MPU XS."""
import argparse
import collections
import json
import math
import os
import random
import subprocess
from pathlib import Path


def select_p(n):
    for p in range(3, 1001):
        a, b = p*p - 4, n
        sign = 1
        while a:
            while not a & 1:
                a //= 2
                if b % 8 in (3, 5):
                    sign = -sign
            if a % 4 == b % 4 == 3:
                sign = -sign
            a, b = b % a, a
        if b != 1:
            return 0
        if sign == -1:
            return p
    return -1


def matrix_product(a, b, n):
    return tuple(
        (a[2*r] * b[c] + a[2*r+1] * b[c+2]) % n
        for r in range(2) for c in range(2)
    )


def independent(n):
    if math.isqrt(n)**2 == n:
        return 0
    p = select_p(n)
    if p <= 0:
        return 0 if p == 0 else 2
    d = n+1
    s = (d & -d).bit_length() - 1
    d >>= s
    # T^d maps [U_1, U_0] to [U_{d+1}, U_d].
    # det(T)=1, and tr(T^k)=V_k, so no ladder identities are needed.
    matrix = (p, -1, 1, 0)
    power = (1, 0, 0, 1)
    while d:
        if d & 1:
            power = matrix_product(power, matrix, n)
        matrix = matrix_product(matrix, matrix, n)
        d >>= 1
    v = (power[0] + power[3]) % n
    if not power[2] and v in (2, n-2):
        return 1
    for _ in range(s-1):
        if not (power[0] + power[3]) % n:
            return 1
        power = matrix_product(power, power, n)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe", type=Path)
    parser.add_argument("mpu_root", type=Path)
    args = parser.parse_args()
    rng = random.Random(0x53904DF1)
    values = [rng.getrandbits(b) | (1 << (b-1)) | 1
              for b in (32, 48, 64) for _ in range(2048)]
    values.extend(n for edge in (2**32, 2**62, 2**63, 2**64 - 2**32, 2**64)
                  for n in range(edge-1024, min(edge+1024, 2**64)) if n & 1)
    values.extend(j*j for j in range(2**32 - 511, 2**32, 2))
    values.extend((4294967291, 18446744073709551557, 341550071728321, 3825123056546413051))
    inputs = "".join(f"{n}\n" for n in values)
    expected = [independent(n) for n in values]
    observed = subprocess.run([str(args.probe.resolve())], input=inputs, text=True,
                              capture_output=True, check=True).stdout.splitlines()
    perl = r'''
use Math::Prime::Util qw(prime_get_config is_extra_strong_lucas_pseudoprime);
die "64-bit XS unavailable" unless prime_get_config()->{xs} && prime_get_config()->{maxbits} == 64;
print "$Math::Prime::Util::VERSION\n";
while (<STDIN>) { chomp; print (is_extra_strong_lucas_pseudoprime($_) ? "1\n" : "0\n"); }
'''
    env = dict(os.environ, PERL5LIB=os.pathsep.join(str(args.mpu_root / p) for p in ("blib/lib", "blib/arch")))
    mpu = subprocess.run(["perl", "-e", perl], input=inputs, text=True,
                         capture_output=True, check=True, env=env).stdout.splitlines()
    failures = [(n, a, b, c) for n, a, b, c in zip(values, expected, observed, mpu[1:], strict=True)
                if str(a) != b or str(a) != c]
    print(json.dumps({"n": len(values), "mpu_version": mpu[0],
                      "reference": dict(collections.Counter(expected)), "mismatches": failures}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
