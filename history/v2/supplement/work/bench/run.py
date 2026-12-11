#!/usr/bin/env python3
"""Build and run the local, single-threaded production-library benchmark."""
from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import resource
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEPS = ROOT / "work/deps/extracted"
LIB = DEPS / "usr/lib/x86_64-linux-gnu"
INC = DEPS / "usr/include"
OUT_DEFAULT = ROOT / "qa/evidence/benchmark"
FLAGS = ["-O3", "-march=native", "-fno-lto", "-fopenmp"]
DEB_HASHES = {
    "libgmp10 2:6.3.0+dfsg-5ubuntu2": "a9bbe9d4a4bcd5875bbd0f53e67c379bc881d1c1a80522d51dfb4b107cc31819",
    "libgmp-dev 2:6.3.0+dfsg-5ubuntu2": "b43e38f2d5ae4aa38471e1b3f90ed63e96c2ce614ffe496cdcd72f9944e87a4a",
    "libflint-dev 3.4.0-1": "23109f7bca9be54a5dc84d84ef8d0dcb02b16440d6d4c1646d13b10bc0225965",
    "libflint22 3.4.0-1": "d91e5e8cf82305748a9df32f391ccc6b2f89ec729245dccfc551b51728d4766a",
    "libpari-dev 2.17.3-1": "9f2b1cb34b8d533efc795b2622c9f5ef1ffad5de5d8fd2c201450da2495eed21",
    "libpari-gmp-tls9 2.17.3-1": "aa095b43aeeb50fd954ecf44dc6fd8f163be080016ec3329f1bb3436e2eff408",
    "libmpfr-dev 4.2.2-3": "249eb64e3eb242c2c74b253570712284ae8549a2da97943d08fbd71a6446afd8",
    "libmpfr6 4.2.2-3": "74defa71b7f81d66b103afccfce750ad356976696b40c96c846ddc956fcfe937",
    "pari-gp 2.17.3-1": "aa6cd21f3f3da37bf561c60c3997b0f6b7f2662fa8fe1854f92146ac24b8b389",
}
DEB_DETAILS = {
    "libgmp10 2:6.3.0+dfsg-5ubuntu2": ("pool/main/g/gmp/libgmp10_6.3.0+dfsg-5ubuntu2_amd64.deb", "GPL-2+ or LGPL-3+"),
    "libgmp-dev 2:6.3.0+dfsg-5ubuntu2": ("pool/main/g/gmp/libgmp-dev_6.3.0+dfsg-5ubuntu2_amd64.deb", "GPL-2+ or LGPL-3+"),
    "libflint-dev 3.4.0-1": ("pool/universe/f/flint/libflint-dev_3.4.0-1_amd64.deb", "LGPL-2.1+"),
    "libflint22 3.4.0-1": ("pool/universe/f/flint/libflint22_3.4.0-1_amd64.deb", "LGPL-2.1+"),
    "libpari-dev 2.17.3-1": ("pool/universe/p/pari/libpari-dev_2.17.3-1_amd64.deb", "GPL-2+"),
    "libpari-gmp-tls9 2.17.3-1": ("pool/universe/p/pari/libpari-gmp-tls9_2.17.3-1_amd64.deb", "GPL-2+"),
    "libmpfr-dev 4.2.2-3": ("pool/main/m/mpfr4/libmpfr-dev_4.2.2-3_amd64.deb", "LGPL-3+"),
    "libmpfr6 4.2.2-3": ("pool/main/m/mpfr4/libmpfr6_4.2.2-3_amd64.deb", "LGPL-3+"),
    "pari-gp 2.17.3-1": ("pool/universe/p/pari/pari-gp_2.17.3-1_amd64.deb", "GPL-2+"),
}


def quartile(xs: list[float], q: float) -> float:
    ys = sorted(xs)
    if len(ys) == 1:
        return ys[0]
    pos = (len(ys) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(ys) - 1)
    return ys[lo] + (ys[hi] - ys[lo]) * (pos - lo)


def cpu_model() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def compile_harness(binary: Path) -> list[str]:
    cc = shutil.which(os.environ.get("CC", "gcc"))
    if not cc:
        raise SystemExit("gcc not found")
    cmd = [
        cc, *FLAGS,
        f"-I{INC}", f"-I{INC / 'x86_64-linux-gnu'}", f"-L{LIB}",
        "-Wl,-rpath,$ORIGIN/../../work/deps/extracted/usr/lib/x86_64-linux-gnu",
        "-o", str(binary), str(ROOT / "work/bench/library_bench.c"),
        "-lflint", "-lpari", "-lmpfr", "-lgmp", "-lm", "-pthread",
    ]
    subprocess.run(cmd, cwd=ROOT, check=True)
    return cmd


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT_DEFAULT)
    ap.add_argument("--n", type=int, default=2500)
    ap.add_argument("--reps", type=int, default=9)
    args = ap.parse_args()
    if args.n < 1 or args.reps < 1:
        ap.error("--n and --reps must be positive")
    out = args.out if args.out.is_absolute() else ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    raw_dir = out / "raw"
    raw_dir.mkdir(exist_ok=True)
    binary = ROOT / "work/bench/library_bench"
    compile_cmd = compile_harness(binary)
    env = os.environ.copy()
    env["LD_LIBRARY_PATH"] = str(LIB)
    run_cmd = [str(binary), str(raw_dir), str(args.n), str(args.reps)]
    oracle_cmd = [
        sys.executable, str(ROOT / "work/bench/oracle_check.py"),
        "--corpus", str(raw_dir / "corpus.tsv"),
        "--out", str(out / "oracle_check.json"),
    ]
    with (out / "runner.log").open("w") as log:
        log.write("compile: " + " ".join(compile_cmd) + "\n")
        log.write("run: " + " ".join(run_cmd) + "\n")
        log.write(f"LD_LIBRARY_PATH={env['LD_LIBRARY_PATH']}\n")
        log.flush()
        load_before = os.getloadavg()
        usage_before = resource.getrusage(resource.RUSAGE_CHILDREN)
        start = time.monotonic()
        proc = subprocess.run(run_cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
        run_wall_seconds = time.monotonic() - start
        usage_after = resource.getrusage(resource.RUSAGE_CHILDREN)
        load_after = os.getloadavg()
        if proc.returncode:
            raise SystemExit(f"benchmark failed with exit code {proc.returncode}; see {out/'runner.log'}")
        log.write("independent oracle: " + " ".join(oracle_cmd) + "\n")
        log.flush()
        proc = subprocess.run(oracle_cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        if proc.returncode:
            raise SystemExit(f"oracle cross-check failed with exit code {proc.returncode}; see {out/'runner.log'}")
    rows = list(csv.DictReader((raw_dir / "raw_timings.csv").open()))
    groups: dict[tuple[str, str, str], list[dict[str, str]]] = {}
    for row in rows:
        groups.setdefault((row["algorithm"], row["dataset"], row["layer"]), []).append(row)
    ineligible = {"hard_base2_pseudoprimes", "uint64_boundaries"}
    results = []
    for (algorithm, dataset, layer), samples in sorted(groups.items()):
        ns = [float(r["ns_per_number"]) for r in samples]
        n = int(samples[0]["n"])
        median = statistics.median(ns)
        results.append({
            "algorithm": algorithm,
            "dataset": dataset,
            "layer": layer,
            "timing_eligible": dataset not in ineligible,
            "median_ns_per_number": round(median, 3),
            "min_ns_per_number": round(min(ns), 3),
            "p25_ns_per_number": round(quartile(ns, .25), 3),
            "p75_ns_per_number": round(quartile(ns, .75), 3),
            "iqr_ns_per_number": round(quartile(ns, .75) - quartile(ns, .25), 3),
            "throughput_numbers_per_second": round(1e9 / median, 2),
            "reps": len(samples),
            "n": n,
            "accepted": int(samples[0]["accepted"]),
            "oracle_mismatches": int(samples[0]["mismatches"]),
        })
    metadata = {
        "benchmark": "production-primality-v2",
        "platform": platform.platform(),
        "cpu": cpu_model(),
        "logical_cpu_count": os.cpu_count(),
        "load_average_before_run": list(load_before),
        "load_average_after_run": list(load_after),
        "cpu_affinity": sorted(os.sched_getaffinity(0)),
        "benchmark_process_wall_seconds": round(run_wall_seconds, 4),
        "benchmark_process_cpu_seconds": round(
            usage_after.ru_utime - usage_before.ru_utime
            + usage_after.ru_stime - usage_before.ru_stime, 4
        ),
        "benchmark_process_involuntary_context_switches": usage_after.ru_nivcsw - usage_before.ru_nivcsw,
        "compiler": subprocess.check_output([compile_cmd[0], "-dumpfullversion"], text=True).strip(),
        "compiler_flags": FLAGS,
        "threads": 1,
        "warmup": "one untimed pass per algorithm/dataset/layer",
        "repetitions": args.reps,
        "samples_per_dataset": args.n,
        "compiler_command": compile_cmd,
        "dependency_packages": [
            {"package_version": name, "url": "http://archive.ubuntu.com/ubuntu/" + DEB_DETAILS[name][0],
             "license": DEB_DETAILS[name][1], "sha256": sha,
             "integrity": "SHA-256 matches Ubuntu signed apt Packages metadata and downloaded .deb"}
            for name, sha in DEB_HASHES.items()
        ],
        "source_docs": {
            "GMP": "https://gmplib.org/manual/Number-Theoretic-Functions",
            "FLINT word-size": "https://flintlib.org/download/flint-3.4.0.pdf",
            "PARI/GP": "https://pari.math.u-bordeaux.fr/dochtml/html/Basic_number_theory.html",
        },
        "upstream_sources": {
            "GMP": {"version": "6.3.0", "url": "https://gmplib.org/download/gmp/gmp-6.3.0.tar.xz", "license": "GPL-2+ or LGPL-3+"},
            "FLINT": {"version": "3.4.0", "url": "https://flintlib.org/download/flint-3.4.0.tar.gz", "license": "LGPL-2.1+"},
            "PARI/GP": {"version": "2.17.3", "url": "https://pari.math.u-bordeaux.fr/pub/pari/unix/pari-2.17.3.tar.gz", "license": "GPL-2+"},
            "MPFR": {"version": "4.2.2", "url": "https://www.mpfr.org/mpfr-4.2.2/mpfr-4.2.2.tar.xz", "license": "LGPL-3+"},
        },
        "api_settings": {
            "KASKADA_D": "Mode D, 64 odd-prime divisibility filters, MR base 2 + six Sinclair bases above 2^32; exact through uint64 by the documented v1 bound.",
            "KASKADA_F": "Mode F, 64 odd-prime filters, MR base 2 + extra-strong Lucas above 2^32; probable-prime test, no mathematical determinism claim for all uint64.",
            "FLINT_n_is_prime": "3.4.0 n_is_prime(ulong), deterministic for all word-size values (uint64 on this ABI).",
            "FLINT_n_is_probabprime": "3.4.0 probable-prime word API. The 3.4.0 manual says its BPSW-based test was exhaustively checked through 2^64; retain the probable-test label because the API is not a proof interface.",
            "GMP": "6.3.0 mpz_probab_prime_p(mpz_srcptr,int); reps=24,25,32,50; result 0/1/2 mapped to composite/nonzero.",
            "PARI_ispseudoprime0": "2.17.3 gispseudoprime(GEN,0), BPSW-style probable-prime API with small-prime division through 101.",
            "PARI_isprime0": "2.17.3 gisprime(GEN,0), rigorous primality decision.",
            "layers": "kernel reuses preconverted library input objects; end_to_end includes uint64->mpz or uint64->GEN conversion. KASKADA and FLINT expose direct word APIs, so only one layer is applicable.",
            "oracle": "PARI gisprime(...,0) and FLINT n_is_prime label/cross-check all corpus values before timing; a separate pure-Python implementation of deterministic Miller-Rabin with the first 12 prime bases independently checks all labels. All benchmark functions are compared outside timed sections.",
            "independent_oracle_source": "Sorenson and Webster, Strong pseudoprimes to twelve prime bases: https://arxiv.org/abs/1509.00864",
        },
        "timing_scope": "Single-thread, same process, deterministic corpus order, wall-clock CLOCK_MONOTONIC_RAW; medians and quartile spread across repeated full passes.",
        "limitations": [
            "One machine and one benchmark session; environment may have other Studio workloads.",
            "Short fixture sets for hard pseudoprimes and boundaries are correctness probes only, excluded from speed rankings.",
            "GMP and PARI end-to-end columns include per-call input conversion but do not allocate/free one object per invocation; this reflects reusable caller-owned object APIs.",
        ],
    }
    (out / "results.json").write_text(json.dumps({
        "metadata": metadata,
        "results": results,
        "raw_timings_csv": "raw/raw_timings.csv",
        "corpus_tsv": "raw/corpus.tsv",
    }, indent=2) + "\n")
    (out / "versions.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(f"wrote {len(results)} summary rows to {out/'results.json'}")


if __name__ == "__main__":
    main()
