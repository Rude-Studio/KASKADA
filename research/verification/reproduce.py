"""Verify the Feitsma–Galway mirror ZIP, compile scan.c, and stream all rows."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent
PRODUCT = HERE.parents[1]
REFERENCE = PRODUCT / "history/v2/supplement/work"
ARCHIVE_SHA256 = "a8db0d43c9b04cb1f9d19fc9a87da779c420a6d88f6c2c7b87cde377a7e1f7fe"
TEXT_MD5 = "c9e5180ad35d4948df846a9ae0666bab"
MEMBER = "2-SPRP-2-to-64.txt"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if output == PRODUCT or PRODUCT in output.parents:
        parser.error("build and results directory must be outside product/")
    with args.archive.open("rb") as stream:
        if args.archive.stat().st_size != 203889146 or hashlib.file_digest(stream, "sha256").hexdigest() != ARCHIVE_SHA256:
            raise SystemExit("Feitsma–Galway mirror: ZIP size or SHA-256 mismatch")
    output.mkdir(parents=True, exist_ok=True)
    scanner = output / "scan"
    subprocess.run(["gcc", "-O3", "-march=native", "-Wall", "-Wextra", "-Wno-unused-function",
                    "-I", REFERENCE / "src", HERE / "scan.c", "-lm", "-o", scanner], check=True)

    digest = hashlib.md5(usedforsecurity=False)
    partial = output / "results.partial.json"
    with zipfile.ZipFile(args.archive) as source, source.open(MEMBER) as text, \
            (output / "scan.log").open("w") as log, partial.open("w") as results:
        if source.getinfo(MEMBER).file_size != 663879564:
            raise SystemExit("unexpected length of decompressed dataset")
        with subprocess.Popen([scanner, REFERENCE / "exp/exc32.bin"], stdin=subprocess.PIPE,
                              stdout=results, stderr=log) as process:
            with process.stdin as target:
                while block := text.read(1048576):
                    digest.update(block)
                    target.write(block)
            if process.wait():
                raise SystemExit(f"scan failed; see {log.name}")
    if digest.hexdigest() != TEXT_MD5:
        raise SystemExit("decompressed text MD5 differs from the companion file")
    partial.replace(output / "results.json")
    print(output / "results.json")


if __name__ == "__main__":
    main()
