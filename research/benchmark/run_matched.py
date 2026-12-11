"""Compare three FLINT builds with the same driver, CPU and original corpora."""
import argparse
import csv
import hashlib
from itertools import permutations
import json
import os
from pathlib import Path
import random
import subprocess

from run import cpu_frequency
from summarize import DATASETS, DRAWS, paired, require

HERE = Path(__file__).resolve().parent
PRODUCT = HERE.parents[1]
BUILDS = ("dist34", "native34", "native36")
EXPECTED = ("3.4.0", "3.4.0", "3.6.0")
HEADER = ("series", "dataset", "position", "build", "version", "n", "wall_ns", "cpu_ns",
          "mismatches", "warm_count", "cpu", "seed", "corpus_sha256", "start_khz", "end_khz", "load1")


def checksum(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def summarize(path, library_sha256):
    with path.open() as file:
        rows = list(csv.DictReader(file))
    samples = sorted({int(row["series"]) for row in rows})
    require(samples == list(range(8)), "matched experiment needs all eight series")
    rng = random.Random(0x9B723111C415E37A)
    draws = [rng.choices(range(len(samples)), k=len(samples)) for _ in range(DRAWS)]
    data = {}
    for dataset in DATASETS:
        groups = {}
        for build, version in zip(BUILDS, EXPECTED, strict=True):
            group = [row for row in rows if row["build"] == build and row["dataset"] == dataset]
            group.sort(key=lambda r: int(r["series"]))
            require([int(r["series"]) for r in group] == samples, "bad timing pairs")
            require(all(r["version"] == version and int(r["mismatches"]) == 0 for r in group),
                    "wrong FLINT version or mismatch")
            groups[build] = [{**r, "wall_ns": int(r["wall_ns"]), "n": int(r["n"])} for r in group]
        for block in zip(*[groups[build] for build in BUILDS], strict=True):
            require(len({row["corpus_sha256"] for row in block}) == 1, "not a matched corpus")
        data[dataset] = {
            "native34_over_dist34": paired(groups["native34"], groups["dist34"], draws),
            "native36_over_native34": paired(groups["native36"], groups["native34"], draws),
            "native36_over_dist34": paired(groups["native36"], groups["dist34"], draws),
        }
    return {"series": len(samples), "measurements": len(rows),
            "element_comparisons": sum(int(row["n"]) for row in rows),
            "library_sha256": library_sha256, "datasets": data}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cpu", default=3, type=int)
    args = parser.parse_args()
    args.work = args.work.resolve(strict=True)
    args.cache = args.cache.resolve(strict=True)
    args.output = args.output.resolve()
    if args.output == PRODUCT or PRODUCT in args.output.parents:
        parser.error("output must be outside product/")
    args.output.mkdir(parents=True, exist_ok=True)
    out = args.output
    exe = out / "matched"
    lib = args.cache / "extracted/usr/lib/x86_64-linux-gnu"
    libraries = (lib / "libflint.so", args.work / "build/flint34/libflint.so",
                 args.work / "build/flint/libflint.so")
    dynamic = dict(os.environ, LD_LIBRARY_PATH=str(lib), PYTHONDONTWRITEBYTECODE="1")
    subprocess.run(["gcc", "-O3", "-march=native", "-fno-lto", "-Wall", "-Wextra",
                    HERE / "matched.c", "-ldl", "-o", exe], check=True, env=dynamic)
    raw_main = args.work / "bench/full-dist"
    fingerprints = json.loads((raw_main / "corpus_sha256.json").read_text())
    marks = {(m["series"], m["dataset"]): m for m in fingerprints}
    orders = list(permutations(range(3)))
    with (out / "timings.csv").open("w", newline="") as file:
        csvout = csv.writer(file, lineterminator="\n")
        csvout.writerow(HEADER)
        for series in range(8):
            for idx, dataset in enumerate(DATASETS):
                mark = marks[series, dataset]
                corpus = raw_main / "corpora" / f"{series}-{dataset}.bin"
                require(checksum(corpus) == mark["sha256"], "main corpus digest mismatch")
                for position, build in enumerate(orders[(series + idx) % len(orders)]):
                    start_khz = cpu_frequency(args.cpu)
                    response = subprocess.check_output(
                        ["taskset", "-c", str(args.cpu), exe, libraries[build], corpus, str(mark["n"])],
                        env=dynamic, text=True)
                    version, wall_ns, cpu_ns, errors, warm = response.strip().split(",")
                    csvout.writerow([series, dataset, position, BUILDS[build], version, mark["n"],
                                     wall_ns, cpu_ns, errors, warm, args.cpu, mark["seed"],
                                     mark["sha256"], start_khz, cpu_frequency(args.cpu),
                                     f"{os.getloadavg()[0]:.3f}"])
                    file.flush()
    hashes = {build: checksum(path) for build, path in zip(BUILDS, libraries, strict=True)}
    print(json.dumps(summarize(out / "timings.csv", hashes), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
