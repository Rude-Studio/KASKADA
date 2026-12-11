#!/usr/bin/env python3
"""Build and run the checked C API and file-loader regressions."""
import argparse
import hashlib
from pathlib import Path
import re
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
PRODUCT = HERE.parent
CORE_SHA256 = "18bfe339f74dc713420fff6b6913368f0e034788ac44d150d31f39e551b36559"
TABLE_SHA256 = "b389bcc2d90fa2154f1cccbeaae1d0db58107f12d2e727c71e14caa8f786423c"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    if work == PRODUCT or PRODUCT in work.parents:
        parser.error("work directory must be outside the product")
    work.mkdir(parents=True, exist_ok=True)
    table = HERE / "exc32.bin"
    data = table.read_bytes()
    core = PRODUCT / "history/v3/src/primelab.h"
    if hashlib.sha256(core.read_bytes()).hexdigest() != CORE_SHA256:
        raise AssertionError("archived v3 header changed")
    if hashlib.sha256(data).hexdigest() != TABLE_SHA256:
        raise AssertionError("canonical archive table changed")
    embedded = tuple(map(int, re.findall(r"(\d+)u", (HERE / "exc32.inc").read_text())))
    decoded = struct.unpack("<1937I", data)
    if embedded != decoded or tuple(sorted(set(decoded))) != decoded:
        raise AssertionError("embedded table differs from sorted little-endian fixture")
    print(f"v3 header SHA-256={CORE_SHA256}", flush=True)
    print(f"table SHA-256={TABLE_SHA256}; {len(decoded)} ordered values; exact embedded match", flush=True)

    with tempfile.TemporaryDirectory(prefix="api-", dir=work) as temporary:
        temporary = Path(temporary)
        invalid = {
            "missing": None,
            "empty": b"",
            "short_word": data[:-1],
            "short_table": data[:-4],
            "trailing": data + b"\x00",
            "swapped": data[4:8] + data[:4] + data[8:],
            "changed_sorted": struct.pack("<I", decoded[0] + 1) + data[4:],
            "big_endian": struct.pack(">1937I", *decoded),
        }
        paths = []
        for name, blob in invalid.items():
            path = temporary / name
            paths.append(path)
            if blob is not None:
                path.write_bytes(blob)
        print(f"invalid files in order: {', '.join(invalid)}", flush=True)

        build = ["gcc", "-O3", "-std=c11", "-Wall", "-Wextra", "-Werror",
                 "-Wno-unused-function", HERE / "kaskada.c"]
        test = temporary / "test_api"
        subprocess.run([*build, HERE / "test_api.c", "-lm", "-o", test], check=True)
        subprocess.run([test, table, *paths], check=True)
        example = temporary / "example"
        subprocess.run([*build, HERE / "example.c", "-lm", "-o", example], check=True)
        for n, expected in ((2, "prime"), (514447, "not prime"),
                            (18446744073709551557, "prime"), (2**64 - 1, "not prime")):
            result = subprocess.run([example, table, str(n)], capture_output=True, text=True, check=True)
            if result.stdout != f"F: {expected}; D: {expected}\n":
                raise AssertionError(result.stdout)
            print(f"example {n} rc=0: {result.stdout.strip()}")
        for path, number in ((paths[-1], "2"), (table, str(2**64))):
            result = subprocess.run([example, path, number], capture_output=True, text=True)
            if result.returncode != 2 or result.stdout:
                raise AssertionError(result)
            print(f"example rc=2: {result.stderr.strip()}")


if __name__ == "__main__":
    main()
