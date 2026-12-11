#!/usr/bin/env python3
"""Verify the exact Feitsma–Galway ZIP and run the v3.1 cross-check."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile
import zlib

HERE = Path(__file__).resolve().parent
PRODUCT = HERE.parents[1]
ARCHIVE_SIZE = 203889146
ARCHIVE_SHA256 = "a8db0d43c9b04cb1f9d19fc9a87da779c420a6d88f6c2c7b87cde377a7e1f7fe"
MEMBER = "2-SPRP-2-to-64.txt"
TEXT_SIZE = 663879564
TEXT_SHA256 = "3bf87f9a7fb5f64d0635534bdaee2b1e494f76d85596dcca678dc13e91cd6302"
TEXT_MD5 = "c9e5180ad35d4948df846a9ae0666bab"


def decompress_member(source, target, info):
    """Read through EOF, including zipfile's CRC check, and check the raw bytes."""
    if info.file_size != TEXT_SIZE:
        raise ValueError(f"unexpected decompressed member size: {info.file_size}")
    sha = hashlib.sha256()
    md5 = hashlib.md5(usedforsecurity=False)
    size = 0
    with source.open(info) as member:
        while block := member.read(1024 * 1024):
            size += len(block)
            if size > TEXT_SIZE:
                raise ValueError("decompressed member exceeds expected size")
            sha.update(block)
            md5.update(block)
            target.write(block)
    if size != TEXT_SIZE or sha.hexdigest() != TEXT_SHA256 or md5.hexdigest() != TEXT_MD5:
        raise ValueError("decompressed text size, SHA-256 or MD5 mismatch")


def reproduce(archive, work, table):
    with archive.open("rb") as stream:
        if stream.seek(0, 2) != ARCHIVE_SIZE:
            raise ValueError("ZIP size mismatch")
        stream.seek(0)
        if hashlib.file_digest(stream, "sha256").hexdigest() != ARCHIVE_SHA256:
            raise ValueError("ZIP SHA-256 mismatch")
        work.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="fg-", dir=work) as temporary:
            temporary = Path(temporary)
            scanner = temporary / "fg_crosscheck"
            with tempfile.TemporaryFile(dir=temporary) as text:
                with zipfile.ZipFile(stream) as source:
                    decompress_member(source, text, source.getinfo(MEMBER))
                print(f"ZIP bytes={ARCHIVE_SIZE} SHA-256={ARCHIVE_SHA256}", flush=True)
                print(f"text bytes={TEXT_SIZE} SHA-256={TEXT_SHA256} MD5={TEXT_MD5}", flush=True)
                subprocess.run([
                    "gcc", "-O3", "-std=c11", "-Wall", "-Wextra", "-Werror",
                    "-Wno-unused-function", "-fopenmp", "-I", PRODUCT / "src",
                    HERE / "fg_crosscheck.c", PRODUCT / "src/kaskada.c", "-lm", "-o", scanner,
                ], check=True)
                text.seek(0)
                subprocess.run([scanner, table], stdin=text, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("--table", type=Path, default=PRODUCT / "src/exc32.bin")
    args = parser.parse_args()
    work = args.work.resolve()
    if work == PRODUCT or PRODUCT in work.parents:
        parser.error("build and temporary directory must be outside product/")
    try:
        reproduce(args.archive, work, args.table)
    except subprocess.CalledProcessError as error:
        print(f"FG scan failed: {Path(error.cmd[0]).name} exit status {error.returncode}", file=sys.stderr)
        return 1
    except (OSError, EOFError, ValueError, KeyError, zipfile.BadZipFile, zlib.error) as error:
        print(f"FG scan failed: {error}", file=sys.stderr)
        return 1
    print("verdict=PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
