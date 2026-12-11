#!/usr/bin/env python3
"""Independent pure-Python deterministic MR oracle for uint64 corpus labels."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
# Sorenson-Webster's first-12-prime-base threshold exceeds the uint64 range.
DETERMINISTIC_BELOW = 318665857834031151167461


def is_prime_u64(n: int) -> bool:
    if n < 2:
        return False
    for p in BASES:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2
    for a in BASES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    disagreements = []
    count = 0
    max_value = 0
    with args.corpus.open(newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            n = int(row["n"])
            pari = int(row["pari_isprime_oracle"])
            flint = int(row["flint_n_is_prime_crosscheck"])
            python = int(is_prime_u64(n))
            count += 1
            max_value = max(max_value, n)
            if pari != flint or pari != python:
                disagreements.append({
                    "dataset": row["dataset"], "index": int(row["index"]), "n": n,
                    "pari": pari, "flint": flint, "python_mr12": python,
                })
    report = {
        "oracle": "pure-Python Miller-Rabin using arbitrary-precision pow and the first 12 prime bases",
        "deterministic_bound": DETERMINISTIC_BELOW,
        "maximum_corpus_value": max_value,
        "inputs_checked": count,
        "pari_flint_python_disagreements": len(disagreements),
        "disagreements": disagreements,
        "source": "Sorenson and Webster, Strong pseudoprimes to twelve prime bases, https://arxiv.org/abs/1509.00864",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("inputs_checked", "maximum_corpus_value", "pari_flint_python_disagreements")}))
    if disagreements or max_value >= DETERMINISTIC_BELOW:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
