#!/usr/bin/env python3
"""Exercise the failure gates of the v3.1 scan without the 194 MiB download."""
import argparse
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import zipfile

import reproduce_fg as fg


def require_failure(result, content):
    if result.returncode <= 0 or "verdict=PASS" in result.stdout or content not in result.stderr:
        raise AssertionError((result.args, result.returncode, result.stdout, result.stderr))
    print(f"rc={result.returncode}: {result.stderr.strip()}")


def verify_decompression_guards():
    canonical = b"2047\r\n3277\r\n"
    modified = b"2047\r\n3279\r\n"
    with patch.multiple(fg, TEXT_SIZE=len(canonical), TEXT_SHA256=hashlib.sha256(canonical).hexdigest(),
                        TEXT_MD5=hashlib.md5(canonical, usedforsecurity=False).hexdigest()):
        for contents, corrupt in ((canonical, False), (modified, False), (canonical, True)):
            archive = io.BytesIO()
            # STORED keeps this small fixture's member location deterministic.
            with zipfile.ZipFile(archive, "w") as source:
                source.writestr(fg.MEMBER, contents)
            raw = archive.getvalue()
            if corrupt:
                raw = raw.replace(canonical, modified, 1)
            with zipfile.ZipFile(io.BytesIO(raw)) as source:
                information = source.getinfo(fg.MEMBER)
                try:
                    fg.decompress_member(source, io.BytesIO(), information)
                except zipfile.BadZipFile as error:
                    if not corrupt or "CRC" not in str(error):
                        raise
                    print(f"CRC failure detected: {error}")
                except ValueError as error:
                    if contents == canonical or "mismatch" not in str(error):
                        raise
                    print(f"same-length text modification rejected: {error}")
                else:
                    if contents != canonical or corrupt:
                        raise AssertionError("bad fixture accepted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--archive", type=Path, help="optionally run public runner with a valid ZIP and invalid T")
    args = parser.parse_args()
    work = args.work.resolve()
    if work == fg.PRODUCT or fg.PRODUCT in work.parents:
        parser.error("work directory must be outside the product")
    work.mkdir(parents=True, exist_ok=True)
    table = fg.PRODUCT / "src/exc32.bin"
    with tempfile.TemporaryDirectory(prefix="fg-negatives-", dir=work) as temporary:
        temporary = Path(temporary)
        scanner = temporary / "fg_crosscheck"
        subprocess.run(["gcc", "-O3", "-std=c11", "-Wall", "-Wextra", "-Werror",
                        "-Wno-unused-function", "-fopenmp", "-I", fg.PRODUCT / "src",
                        fg.HERE / "fg_crosscheck.c", fg.PRODUCT / "src/kaskada.c",
                        "-lm", "-o", scanner], check=True)
        for label, payload, expected in (
            ("empty", b"", "0 records"),
            ("truncated lineset", b"2047\r\n3277\r\n", "2 records"),
            ("unterminated", b"2047", "malformed decimal record"),
            ("embedded NUL", b"2047\0\n", "malformed decimal record"),
            ("trailing garbage after CR", b"2047\rjunk\n", "malformed decimal record"),
            ("overflow", b"18446744073709551616\n", "malformed decimal record"),
            ("overlong", b"1111111111111111111111111\n", "malformed decimal record"),
            ("blank", b"\r\n", "malformed decimal record"),
            ("signed", b"+2047\n", "malformed decimal record"),
            ("duplicate", b"2047\n2047\n", "parity or order"),
            ("descending", b"3277\n2047\n", "parity or order"),
            ("even", b"2048\n", "parity or order"),
        ):
            print(f"{label}:", end=" ")
            result = subprocess.run([scanner, table], input=payload, capture_output=True)
            result.stdout, result.stderr = result.stdout.decode(), result.stderr.decode()
            require_failure(result, expected)
        directory = os.open(temporary, os.O_RDONLY)
        try:
            require_failure(subprocess.run([scanner, table], stdin=directory, text=True, capture_output=True),
                            "reading pseudoprime list")
        finally:
            os.close(directory)

        bad_table = temporary / "bad-table"
        data = table.read_bytes()
        bad_table.write_bytes(bytes([data[0] ^ 1]) + data[1:])
        require_failure(subprocess.run([scanner, bad_table], input="", text=True, capture_output=True),
                        "invalid canonical exception table")

        bad_archive = temporary / "bad.zip"
        bad_archive.write_bytes(b"PK")
        command = [sys.executable, "-B", fg.HERE / "reproduce_fg.py"]
        require_failure(subprocess.run([*command, bad_archive, temporary], capture_output=True, text=True),
                        "ZIP size mismatch")
        with bad_archive.open("r+b") as stream:
            stream.truncate(fg.ARCHIVE_SIZE)
        require_failure(subprocess.run([*command, bad_archive, temporary], capture_output=True, text=True),
                        "ZIP SHA-256 mismatch")
        if args.archive is not None:
            require_failure(subprocess.run([*command, args.archive, temporary, "--table", bad_table],
                                           capture_output=True, text=True), "fg_crosscheck exit status 2")
        verify_decompression_guards()
    print("FG failure gates: all expected failures observed")


if __name__ == "__main__":
    main()
