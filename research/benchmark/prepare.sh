#!/usr/bin/env bash
# Build the two measured configurations locally. No dependency is installed.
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
mkdir -p "$work"/{downloads,src,build/flint,bench}
v2="$product/history/v2/supplement"
if [[ ! -e "$cache/extracted/usr/lib/x86_64-linux-gnu/libflint.so" ]]; then
    # The v2 supplement holds the original fetch_deps.sh, which writes next to itself.
    # Run the operator's cache-aware copy from a scratch tree outside the product.
    fetcher="$work/v2-fetch"
    mkdir -p "$fetcher/work/bench"
    cp "$v2/work/bench/SHA256SUMS" "$product/history/v2/operator-repair/work/bench/fetch_deps.sh" \
        "$fetcher/work/bench/"
    KASKADA_CACHE_DIR="$cache" sh "$fetcher/work/bench/fetch_deps.sh"
fi
(cd "$cache/packages" && sha256sum -c "$v2/work/bench/SHA256SUMS")

cd "$work/downloads"
fetch() {
    local name=$1 url=$2
    if [[ ! -e "$name" ]]; then
        curl --fail --location --retry 2 --connect-timeout 15 --max-time 120 \
            -o "$name.part" "$url"
        mv "$name.part" "$name"
    fi
}
fetch flint-3.6.0.tar.gz https://github.com/flintlib/flint/releases/download/v3.6.0/flint-3.6.0.tar.gz
fetch pari-2.17.4.tar.gz https://pari.math.u-bordeaux.fr/pub/pari/unix/pari-2.17.4.tar.gz
fetch Math-Prime-Util-0.75.tar.gz https://cpan.metacpan.org/authors/id/D/DA/DANAJ/Math-Prime-Util-0.75.tar.gz
sha256sum -c "$here/source-sha256.txt"
for path in flint-3.6.0 pari-2.17.4 Math-Prime-Util-0.75; do
    if [[ ! -d "$work/src/$path" ]]; then
        tar -xf "$path.tar.gz" -C "$work/src"
    fi
done

dist="$cache/extracted/usr"
lib="$dist/lib/x86_64-linux-gnu"
flint="$work/build/flint"
pari_src="$work/src/pari-2.17.4"
pari="$pari_src/Olinux-x86_64"
mpu="$work/src/Math-Prime-Util-0.75"
(
    cd "$flint"
    export LD_LIBRARY_PATH="$lib"
    if [[ ! -e Makefile ]]; then
        CFLAGS='-O3 -march=native -fno-lto' "$work/src/flint-3.6.0/configure" \
            --disable-static --disable-assembly \
            --with-gmp-include="$dist/include/x86_64-linux-gnu" --with-gmp-lib="$lib" \
            --with-mpfr-include="$dist/include" --with-mpfr-lib="$lib"
    fi
    make -j2 library
)
(
    cd "$pari_src"
    export LD_LIBRARY_PATH="$lib"
    if [[ ! -e "$pari/Makefile" ]]; then
        CFLAGS='-O3 -march=native -fno-lto -std=gnu11' sh ./Configure \
            --with-gmp-include="$dist/include/x86_64-linux-gnu" --with-gmp-lib="$lib" \
            --without-readline --graphic=none --mt=pthread
    fi
    make -j2 gp
)
(
    cd "$mpu"
    if [[ ! -e Makefile ]]; then
        CFLAGS='-O3 -march=native -fno-lto' perl Makefile.PL
    fi
    make -j1
)

compile() {
    local name=$1
    shift
    gcc -O3 -march=native -fno-lto -Wall -Wextra -Wno-unused-function \
        -I "$v2/work/src" -I "$here/../verification" -I "$dist/include/x86_64-linux-gnu" \
        "$here/bench.c" "$@" -L "$lib" -lflint -lpari -lgmp -lm -o "$work/bench/$name"
}
compile dist -Wl,-rpath,"$lib"
compile native -L "$flint" -L "$pari" -Wl,-rpath,"$flint:$pari:$lib"
