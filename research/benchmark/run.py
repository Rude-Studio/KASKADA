"""Produce resumable, per-series raw timings and SHA-256 corpus fingerprints."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import subprocess

HERE = Path(__file__).resolve().parent
PRODUCT = HERE.parents[1]
TABLE = PRODUCT / "history/v2/supplement/work/exp/exc32.bin"
HEADER = ("protocol,series,dataset,position,method,layer,n,wall_ns,cpu_ns,"
          "accepted,mismatches,freq_start_khz,freq_end_khz,load1,cpu,seed\n")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def cpu_frequency(cpu):
    try:
        return int(Path(f"/sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_cur_freq").read_text())
    except (OSError, ValueError):
        return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mpu", type=Path)
    parser.add_argument("--cpu", default=min(os.sched_getaffinity(0)), type=int)
    parser.add_argument("--n", type=int, default=100_000)
    parser.add_argument("--series", type=int, default=8)
    parser.add_argument("--index", type=int, help="execute a single series, preserving existing ones")
    parser.add_argument("--protocol-trials", type=int, default=0)
    args = parser.parse_args()
    if args.cpu not in os.sched_getaffinity(0) or args.n <= 0 or args.series <= 0:
        parser.error("invalid CPU, corpus size or series count")
    if args.index is not None and not 0 <= args.index < args.series:
        parser.error("--index is outside the configured series range")

    args.executable = args.executable.resolve(strict=True)
    args.output = args.output.resolve()
    if args.output == PRODUCT or PRODUCT in args.output.parents:
        parser.error("use an output directory outside product/")
    args.output.mkdir(parents=True, exist_ok=True)
    corpus = args.output / "corpora"
    corpus.mkdir(exist_ok=True)
    runtime = subprocess.check_output(["ldd", args.executable], text=True)
    dependencies = {}
    for line in runtime.splitlines():
        if "=>" in line:
            name, path = line.strip().split(" => ", 1)
            path = Path(path.split(" (", 1)[0])
            if not path.is_file():
                raise SystemExit(f"cannot resolve {name}")
            dependencies[name] = digest(path)
    config = {
        "compiler_harness": subprocess.check_output(["gcc", "-dumpfullversion"], text=True).strip(),
        "kernel": platform.release(),
        "machine": platform.machine(),
        "cpu": args.cpu,
        "cpu_topology": subprocess.check_output(["lscpu"], text=True),
        "n": args.n, "series": args.series, "protocol_trials": args.protocol_trials,
        "mpu": bool(args.mpu),
        "harness_sha256": digest(args.executable),
        "dependencies_sha256": dependencies,
        "table_sha256": digest(TABLE),
        "live_versions": "see versions.log",
    }
    config_file = args.output / "environment.json"
    if config_file.exists() and json.loads(config_file.read_text()) != config:
        # lscpu includes changing current MHz; compare context-independent fields on resume.
        previous = json.loads(config_file.read_text())
        if {k: v for k, v in previous.items() if k != "cpu_topology"} != {
            k: v for k, v in config.items() if k != "cpu_topology"
        }:
            raise SystemExit("output directory holds results from a different configuration")
    if not config_file.exists():
        config_file.write_text(json.dumps(config, indent=2) + "\n")

    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    if args.mpu:
        env["PERL5LIB"] = os.pathsep.join(str((args.mpu / part).resolve())
                                         for part in ("blib/lib", "blib/arch"))
    rng = random.Random(0xD70097E443FE0112)
    manifest_rows = []
    mpu_version = None
    with (args.output / "versions.log").open("a") as log:
        for index in range(args.series):
            seed = f"{rng.getrandbits(64):016x}"
            result = args.output / f"series-{index:02}.csv"
            related = args.output / f"corpus-{index:02}.json"
            if result.exists() and related.exists():
                manifest_rows.extend(json.loads(related.read_text()))
                continue
            if args.index is not None and index != args.index:
                continue
            partial = result.with_suffix(".partial")
            with partial.open("w") as timings:
                timings.write(HEADER)
                timings.flush()
                subprocess.run([args.executable, TABLE, corpus, str(args.cpu), str(index),
                                str(args.n), seed], stdout=timings, stderr=log, check=True, env=env)
                fingerprints = []
                paths = sorted(corpus.glob(f"{index}-*.bin"))
                if len(paths) != 8:
                    raise SystemExit("expected eight generated sets")
                for path in paths:
                    dataset = path.stem.split("-", 1)[1]
                    fingerprints.append({"series": index, "dataset": dataset, "sha256": digest(path),
                                         "seed": seed, "n": args.n})
                    if not args.mpu:
                        continue
                    start = cpu_frequency(args.cpu)
                    reply = subprocess.check_output(
                        ["taskset", "-c", str(args.cpu), "perl", HERE / "mpu.pl", str(args.n), path],
                        text=True, env=env)
                    wall, cpu, accepted, errors, mpu_version = reply.strip().split(",")
                    timings.write(f"main,{index},{dataset},-1,MPU_is_prime,perl_api,{args.n},"
                                  f"{wall},{cpu},{accepted},{errors},{start},"
                                  f"{cpu_frequency(args.cpu)},{os.getloadavg()[0]:.3f},"
                                  f"{args.cpu},{seed}\n")
            related.write_text(json.dumps(fingerprints, indent=2) + "\n")
            partial.rename(result)
            manifest_rows.extend(fingerprints)
            if args.mpu:
                print(f"MPU={mpu_version} (Perl XS)", file=log, flush=True)
            print(f"series {index + 1}/{args.series} complete", flush=True)

        protocol = args.output / "protocol.csv"
        if args.protocol_trials and len(manifest_rows) == 8 * args.series and not protocol.exists():
            with protocol.with_suffix(".partial").open("w") as timings:
                timings.write(HEADER)
                timings.flush()
                subprocess.run([args.executable, TABLE, corpus, str(args.cpu),
                                str(args.protocol_trials), "0", "207eac5927ba3011"],
                               stdout=timings, stderr=log, check=True, env=env)
            protocol.with_suffix(".partial").rename(protocol)
    (args.output / "corpus_sha256.json").write_text(json.dumps(manifest_rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
