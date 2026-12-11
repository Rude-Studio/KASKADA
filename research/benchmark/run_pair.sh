#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

if [[ $# != 3 ]]; then
    echo "usage: $0 WORK_DIR DIST_CACHE_DIR CPU" >&2
    exit 2
fi
here=$(cd -- "$(dirname -- "$0")" && pwd)
work=$(realpath -- "$1")
cache=$(realpath -- "$2")
cpu=$3
lib="$cache/extracted/usr/lib/x86_64-linux-gnu"
flint="$work/build/flint"
pari="$work/src/pari-2.17.4/Olinux-x86_64"
mpu="$work/src/Math-Prime-Util-0.75"
for index in {0..7}; do
    if ((index % 2)); then order=(native dist); else order=(dist native); fi
    for build in "${order[@]}"; do
        trials=12
        libpath="$lib"
        if [[ "$build" == native ]]; then
            trials=0
            libpath="$flint:$pari:$lib"
        fi
        LD_LIBRARY_PATH="$libpath" python3 -B "$here/run.py" "$work/bench/$build" \
            "$work/bench/full-$build" --cpu "$cpu" --mpu "$mpu" --index "$index" \
            --protocol-trials "$trials"
    done
done
