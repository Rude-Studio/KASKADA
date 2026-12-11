#!/bin/sh
# Reproduces the exhaustive / large-scale evidence (about 20 min on 12 threads). Run from the workspace root.
set -e
mkdir -p work/bin work/exp qa/evidence
gcc -O2 -march=native -fopenmp -Wall -o work/bin/primelab work/src/primelab.c -lm
work/bin/primelab selftest        > qa/evidence/selftest.txt 2>&1   # exit status != 0 stops the script (set -e)
work/bin/primelab verify 32 work/exp/exc32.bin d > qa/evidence/verify32.txt 2>&1
work/bin/primelab scan64          > qa/evidence/scan64.txt 2>&1
work/bin/primelab verify 34 work/exp/exc32_chk34.bin d > qa/evidence/verify34_modeD.txt 2>&1
work/bin/primelab verify 36 work/exp/exc32_chk.bin > qa/evidence/verify36.txt 2>&1
cmp work/exp/exc32.bin work/exp/exc32_chk.bin && echo "table identical in both runs" >> qa/evidence/verify36.txt
# timing evidence (run on an otherwise idle machine, single thread)
work/bin/primelab bench > qa/evidence/bench.txt 2>&1
work/bin/primelab depth > qa/evidence/depth.txt 2>&1
python3 work/exp/ratios.py > qa/evidence/bench_ratios.txt
