#!/usr/bin/env bash
# Build the one additional FLINT configuration used for the matched-version control.
set -euo pipefail
if [[ $# != 2 ]]; then
    echo "usage: $0 WORK_DIR DIST_CACHE_DIR" >&2
    exit 2
fi
here=$(cd -- "$(dirname -- "$0")" && pwd)
product=$(cd "$here/../.." && pwd)
work=$(realpath -m -- "$1")
cache=$(realpath -m -- "$2")
for directory in "$work" "$cache"; do
    case "$directory/" in "$product/"*) echo "Use workspace directories outside the product." >&2; exit 2;; esac
done
dist="$cache/extracted/usr"
lib="$dist/lib/x86_64-linux-gnu"
mkdir -p "$work"/{downloads,src,build/flint34}
cd "$work/downloads"
archive=flint-3.4.0.tar.gz
if [[ ! -e "$archive" ]]; then
    curl -fsSL --retry 2 --connect-timeout 15 --max-time 120 \
        "https://github.com/flintlib/flint/releases/download/v3.4.0/$archive" -o "$archive.part"
    mv "$archive.part" "$archive"
fi
printf '%s  %s\n' 9497679804dead926e3affeb8d4c58739d1c7684d60c2c12827550d28e454a33 "$archive" | sha256sum -c
if [[ ! -d "$work/src/flint-3.4.0" ]]; then
    tar -xf "$archive" -C "$work/src"
fi
cd "$work/build/flint34"
export LD_LIBRARY_PATH="$lib"
if [[ ! -e Makefile ]]; then
    CFLAGS='-O3 -march=native -fno-lto' "$work/src/flint-3.4.0/configure" \
        --disable-static --disable-assembly \
        --with-gmp-include="$dist/include/x86_64-linux-gnu" --with-gmp-lib="$lib" \
        --with-mpfr-include="$dist/include" --with-mpfr-lib="$lib"
fi
make -j3 library
