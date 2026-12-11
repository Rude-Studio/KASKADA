#!/bin/sh
set -eu
PROJECT_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
cd "$PROJECT_ROOT"
sh work/bench/fetch_deps.sh
python3 work/bench/run.py --out qa/evidence/benchmark "$@"
