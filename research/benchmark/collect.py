"""Export raw CSV and metadata after an entire paired benchmark run."""
import argparse
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work_bench", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for build in ("dist", "native"):
        source = args.work_bench / f"full-{build}"
        output = args.output / build
        output.mkdir(exist_ok=True)
        for name in ("environment.json", "corpus_sha256.json", "versions.log"):
            shutil.copyfile(source / name, output / name)
        with (output / "timings.csv").open("w") as merged:
            for index in range(8):
                with (source / f"series-{index:02}.csv").open() as series:
                    header = series.readline()
                    if not index:
                        merged.write(header)
                    shutil.copyfileobj(series, merged)
    shutil.copyfile(args.work_bench / "full-dist/protocol.csv", args.output / "dist/protocol.csv")


if __name__ == "__main__":
    main()
