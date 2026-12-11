#!/usr/bin/env python3
"""Speed-up ratios computed from qa/evidence/bench.txt (ns per number). Usage: python3 work/exp/ratios.py > qa/evidence/bench_ratios.txt"""
import re
rows = {}
for ln in open("qa/evidence/bench.txt"):
    if "|" in ln and "ns" in ln and not ln.startswith("trial") and not ln.startswith("algorithm"):
        name, *cells = [c.strip() for c in ln.split("|")]
        rows[name] = [float(re.match(r"([\d.]+) ns", c).group(1)) for c in cells[:5] if re.match(r"([\d.]+) ns", c)]
sets = ["mixed 64-bit", "primes 64-bit", "semiprimes 32x32", "mixed 32-bit", "mixed 48-bit"]
k = rows["KASKADA (depth 64)"]
print("speed-up of KASKADA (depth 64) = time(other) / time(KASKADA); >1 means KASKADA is faster")
print(f"{'baseline':40s}" + "".join(f"{s:>18s}" for s in sets))
for name, v in rows.items():
    if name.startswith("KASKADA"): continue
    print(f"{name:40s}" + "".join(f"{a / b:18.2f}" for a, b in zip(v, k)))
