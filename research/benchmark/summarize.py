"""Validate the raw tables and construct publication statistics."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import random
from statistics import median, quantiles

DATASETS = ("rand32", "rand48", "rand64", "prime32", "prime48", "prime64",
            "semi31x32", "no_factor_le_313")
METHODS = ("D", "F", "FLINT_prime", "FLINT_legacy", "GMP25", "GMP50", "PARI_pseudo", "PARI_prime")
BIGINT = frozenset(METHODS[4:])
LAYERS = tuple((method, layer) for method in METHODS
               for layer in (("kernel", "e2e") if method in BIGINT else ("kernel",)))
DRAWS = 8192


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def read_rows(path):
    with path.open(newline="") as file:
        for record in csv.DictReader(file):
            for field in ("series", "position", "n", "wall_ns", "cpu_ns", "accepted",
                          "mismatches", "freq_start_khz", "freq_end_khz", "cpu"):
                record[field] = int(record[field])
            record["load1"] = float(record["load1"])
            require(record["mismatches"] == 0, f"mismatch in {path}")
            require(record["n"] > 0 and record["wall_ns"] > 0 and record["cpu_ns"] > 0,
                    f"invalid timing in {path}")
            require(0 <= record["accepted"] <= record["n"], f"invalid oracle count in {path}")
            yield record


def timing(row):
    return row["wall_ns"] / row["n"]


def distribution(values):
    q25, _, q75 = quantiles(values, n=4, method="inclusive")
    return {"median": median(values), "q25": q25, "q75": q75, "min": min(values), "max": max(values)}


def bootstrap(values, draws):
    estimates = sorted(median(values[i] for i in draw) for draw in draws)
    return [estimates[int(0.025 * len(estimates))], estimates[int(0.975 * len(estimates))]]


def paired(a, b, draws):
    effects = [timing(x)/timing(y) for x, y in zip(a, b, strict=True)]
    return {**distribution(effects), "ci95": bootstrap(effects, draws),
            "n_pairs": len(effects), "pairs_above_one": sum(x > 1 for x in effects)}


def study(directory):
    environment = json.loads((directory / "environment.json").read_text())
    manifest = json.loads((directory / "corpus_sha256.json").read_text())
    rows = list(read_rows(directory / "timings.csv"))
    n_series = environment["series"]
    require(n_series >= 8 and n_series % 8 == 0, "series must balance all eight positions")
    require(environment["n"] >= 100000, "main corpus too small")
    groups = defaultdict(list)
    by_corpus = defaultdict(list)
    for row in rows:
        key = row["dataset"], row["method"], row["layer"]
        groups[key].append(row)
        by_corpus[row["dataset"], row["series"]].append(row)
        require(row["protocol"] == "main" and row["cpu"] == environment["cpu"], "wrong study or CPU")
        require(row["n"] == environment["n"], "wrong corpus length")

    expected = set(LAYERS)
    if environment["mpu"]:
        expected.add(("MPU_is_prime", "perl_api"))
    marks = {(m["dataset"], m["series"]): m for m in manifest}
    keys = {(dataset, rep) for dataset in DATASETS for rep in range(n_series)}
    require(set(by_corpus) == set(marks) == keys and len(manifest) == len(keys), "incomplete corpora")
    digests = {m["sha256"] for m in manifest}
    require(len(digests) == len(keys), "repeated corpus")
    for key, block in by_corpus.items():
        require(len(block) == len(expected), "duplicate or missing methods")
        require({(r["method"], r["layer"]) for r in block} == expected, "method or layer missing")
        require(len({r["accepted"] for r in block}) == 1, "oracle counts differ")
        require({r["seed"] for r in block} == {marks[key]["seed"]}, "seed mismatch")
        require({r["position"] for r in block if r["layer"] == "kernel"} == set(range(8)),
                "invalid method order")
        require(marks[key]["n"] == environment["n"], "corpus metadata disagrees with raw times")
    for key, group in groups.items():
        group.sort(key=lambda r: r["series"])
        require(len(group) == n_series, f"missing series for {key}")
        if key[-1] == "kernel":
            require(Counter(r["position"] for r in group) == {i: n_series // 8 for i in range(8)},
                    f"unbalanced order for {key}")

    rng = random.Random(0xB00757)
    draws = [rng.choices(range(n_series), k=n_series) for _ in range(DRAWS)]
    data = {}
    for dataset in DATASETS:
        timings = {}
        for method, layer in sorted(expected):
            group = groups[dataset, method, layer]
            stats = distribution([timing(row) for row in group])
            stats["median_per_second"] = 1e9 / stats["median"]
            timings.setdefault(method, {})[layer] = stats
        comparisons = {}
        for method in METHODS[2:]:
            comparisons[method] = {}
            for layer in ("kernel", "e2e") if method in BIGINT else ("kernel",):
                lib = groups[dataset, method, layer]
                comparisons[method][layer] = {
                    mode: paired(lib, groups[dataset, mode, "kernel"], draws)
                    for mode in ("D", "F")
                }
        data[dataset] = {"timings_ns": timings, "library_over_kaskada": comparisons}

    frequencies = [row[key] for row in rows
                   for key in ("freq_start_khz", "freq_end_khz") if row[key]]
    telemetry = {
        "load1": distribution([row["load1"] for row in rows]),
        "frequency_khz": distribution(frequencies) if len(frequencies) >= 2 else None,
        "wall_over_thread_cpu": distribution([row["wall_ns"]/row["cpu_ns"] for row in rows]),
    }
    return {
        "n_per_set_per_series": environment["n"], "series": n_series,
        "measurements": len(rows), "per_element_comparisons": sum(row["n"] for row in rows),
        "mismatches": 0, "telemetry": telemetry, "datasets": data,
    }, marks


def protocol(path):
    rows = list(read_rows(path))
    small = defaultdict(dict)
    order = defaultdict(dict)
    for row in rows:
        key = row["dataset"], row["method"], row["protocol"]
        if row["protocol"] in ("repeat_small", "fresh_small"):
            require(row["n"] == 2500, "small corpus length differs")
            small[key][row["series"], row["position"]] = timing(row)
        else:
            require(row["n"] == 100000 and row["position"] in range(3), "invalid order test")
            order[key][row["series"]] = timing(row)

    small_summary = {}
    for dataset in ("rand32", "rand64"):
        small_summary[dataset] = {}
        for method in ("D", "F", "FLINT_prime"):
            repeated = small[dataset, method, "repeat_small"]
            fresh = small[dataset, method, "fresh_small"]
            require(set(repeated) == set(fresh), "unpaired small trials")
            trials = sorted({trial for trial, _ in fresh})
            require(len(trials) == 12, "small trial count differs")
            ratios = []
            for t in trials:
                ratios.append(median(repeated[t, k] for k in range(2, 11)) /
                              median(fresh[t, k] for k in range(2, 11)))
            small_summary[dataset][method] = {
                "repeated_over_fresh": distribution(ratios),
                "median_repeated_ns_by_pass": [median(repeated[t, k] for t in trials) for k in range(11)],
                "median_fresh_ns_by_pass": [median(fresh[t, k] for t in trials) for k in range(11)],
            }
    order_summary = {}
    for dataset in ("rand32", "rand64", "prime64"):
        experiments = {}
        for policy in ("fixed_fixed", "fixed_rotate", "fresh_fixed", "fresh_rotate"):
            flint = order[dataset, "FLINT_prime", policy]
            require(len(flint) == 12, "order trial count differs")
            effects = {}
            for method in ("D", "F"):
                kaskada = order[dataset, method, policy]
                require(set(flint) == set(kaskada), "unpaired order trials")
                effects[method] = distribution([flint[t] / kaskada[t] for t in sorted(flint)])
            experiments[policy] = effects
        order_summary[dataset] = experiments
    return {"small_reuse": small_summary, "seed_and_order": order_summary,
            "measurements": len(rows), "per_element_comparisons": sum(r["n"] for r in rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    args = parser.parse_args()
    dist, dist_hashes = study(args.raw / "dist")
    native, native_hashes = study(args.raw / "native")
    require(dist_hashes == native_hashes, "distributions were not tested on identical corpora")
    output = {"schema": 1, "bootstrap_draws": DRAWS, "corpora_identical_across_builds": True,
              "configs": {"dist": dist, "native": native},
              "protocol": protocol(args.raw / "dist/protocol.csv")}
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
