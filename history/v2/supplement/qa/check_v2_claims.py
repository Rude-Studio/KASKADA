#!/usr/bin/env python3
"""Checks that numerical claims hand-written in the abstract (00_front), Sec. 7 and 5.3 agree with qa/evidence/benchmark/results.json,
and that raw_timings.csv reproduces every summary row. Exit != 0 on any failure."""
import csv, json, statistics, sys, collections
from pathlib import Path
R = Path(__file__).resolve().parents[1]; B = R / "qa" / "evidence" / "benchmark"
res = json.load(open(B / "results.json"))["results"]
g = {(x["algorithm"], x["layer"], x["dataset"]): x for x in res}
S = ["random32_odd", "random48_odd", "random64_odd", "prime32", "prime48", "prime64", "semiprime64_31x32", "no_factor_through_311"]
m = lambda a, d, l="kernel": g[(a, l, d)]["median_ns_per_number"]
rat = lambda a, b, d: m(a, d) / m(b, d)
fails = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (" " + detail if detail else "")); 
    if not cond: fails.append(name)
# raw vs summary
raw = collections.defaultdict(list)
for r in csv.DictReader(open(B / "raw" / "raw_timings.csv")): raw[(r["algorithm"], r["layer"], r["dataset"])].append(float(r["ns_per_number"]))
bad = [k for k, x in g.items() if len(raw[k]) != x["reps"] or abs(statistics.median(raw[k]) - x["median_ns_per_number"]) > 0.01 or abs(min(raw[k]) - x["min_ns_per_number"]) > 0.01]
check("raw_timings.csv reproduces all %d summary rows" % len(g), not bad, str(bad[:3]))
check("zero oracle mismatches", sum(x["oracle_mismatches"] for x in res) == 0)
# claims in text (abstract, 7.2)
p64 = 1 / rat("FLINT_n_is_prime", "KASKADA_D", "prime64")
check("KASKADA D ~2.3x slower than FLINT on prime64 (text: 2,3)", 2.2 <= p64 <= 2.4, f"{p64:.2f}")
nf = sum(1 for d in S if rat("FLINT_n_is_prime", "KASKADA_D", d) < 0.95)
check("FLINT significantly faster than D on >=5/8 sets", nf >= 5, str(nf))
xf = [rat("FLINT_n_is_prime", "KASKADA_F", d) for d in S]
check("F vs deterministic FLINT within 1.06-1.45x (text: 6-45%)", 1.055 <= min(xf) and max(xf) <= 1.46, f"{min(xf):.2f}-{max(xf):.2f}")
lo = min(min(rat(a, "KASKADA_F", d) for d in S) for a in ("FLINT_n_is_probabprime", "GMP_reps25", "PARI_ispseudoprime0"))
hi = max(max(rat(a, "KASKADA_F", d) for d in S) for a in ("FLINT_n_is_probabprime", "GMP_reps25", "PARI_ispseudoprime0"))
check("F faster than GMP25/PARI pseudo/FLINT probab: 1.4-16x (text)", 1.35 <= lo <= 1.45 and 15.5 <= hi <= 16.5, f"{lo:.2f}-{hi:.2f}")
semi = rat("FLINT_n_is_prime", "KASKADA_D", "semiprime64_31x32")
check("D beats FLINT on semiprimes (>1.05)", semi > 1.05, f"{semi:.2f}")
r32 = [rat("FLINT_n_is_prime", "KASKADA_D", d) for d in ("random32_odd", "prime32")]
check("D ~8% faster than FLINT on random32/prime32 (text: 8 %)", all(1.07 <= x <= 1.09 for x in r32), str([round(x, 2) for x in r32]))
sys.exit(1 if fails else 0)
