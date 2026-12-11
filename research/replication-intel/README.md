# External replication on Intel Xeon (Astra, 11 Dec 2026)

This directory holds an **external** timing replication made by the reviewer
Astra during her review of KASKADA v3, and the v3.1 team's independent
re-analysis of her raw data. It is kept separate from the v3 team's own
measurements in `../benchmark/`. Absolute times from the two machines are
**not** pooled or compared directly.

The repository includes two byte-identical inputs from Astra's replication:
`astra/results/intel.csv` (measurements) and `astra/results/reanalysis.json`
(reference statistics). The independent `reanalyze_intel.py` reproduces the
reported point estimates offline and compares them with `reanalysis_v31.json`.
The original review ZIP and its scripts and logs remain in the internal archive.
See [review provenance and rights](../../review/REVIEW_MATERIALS.md).

## Provenance

| Item | Origin |
|---|---|
| `astra/results/intel.csv` | Astra's raw timings, 192 rows, copied byte-for-byte from her review ZIP (`KASKADA_v3_recenzja.zip`, SHA-256 `ea053389f2c9e5a11c38345efed6d5c6ff0776ca54742cfe713a286b327fc1b2`). |
| `astra/results/reanalysis.json` | Astra's own aggregation (`statistics_review.py`, NumPy bootstrap, seed 20261211, 65 536 draws). |
| `astra/scripts/bench_three.{c,py}` | Her harness: three functions called through a pointer, order permuted per batch, CPU pinned. |
| `astra/scripts/corpus.c`, `corpora.py` | Her independent reconstruction of the 64 v3 corpora (all 64 SHA-256 fingerprints matched, `astra/logs/corpora.txt`). |
| `astra/scripts/statistics_review.py`, `astra/logs/*.txt` | Her aggregation script, environment log and printed summary. |
| `astra/SHA256SUMS.subset` | The matching lines of her review manifest; `sha256sum -c` from `astra/` verifies the copies. |

The complete original review package is preserved unmodified in the internal
archive as `../../review/original/KASKADA_v3_recenzja.zip` (SHA-256 above). The
two selected numerical files are available for public reproduction. The other
copies in `astra/` are archival and stay internal. The subset manifest describes
the complete internal set; the public root manifest covers the two selected copies.

## Methodology (as reported by Astra)

Intel Xeon Platinum 8573C, Debian 13 x86-64 in a **shared** environment,
Linux 6.18.64, GCC 14.2.0, KASKADA compiled `-O3 -march=native -fno-lto`
against the **v3** header `src/primelab.h`, FLINT 3.6.0 from the Debian
binary package `libflint24 3.6.0-3` (not the team's native build). Logical
CPU 3; 8 series; in each series the eight datasets are visited in a shuffled
order and the three functions (F, D, FLINT `n_is_prime`) in one of six
permuted orders; 1024 warm-up calls per function; 100 000 numbers per batch;
every output byte is compared with the corpus label outside the timed loop.
Timing: `CLOCK_MONOTONIC_RAW` (wall) and `CLOCK_THREAD_CPUTIME_ID`.

## Independent re-analysis (v3.1)

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B research/replication-intel/reanalyze_intel.py            # check only
PYTHONDONTWRITEBYTECODE=1 python3 -B research/replication-intel/reanalyze_intel.py --out /tmp/r.json  # write elsewhere
```

`reanalyze_intel.py` uses only the Python standard library and does not
import Astra's code. It checks the full 8×8×3 batch grid, positions and zero
mismatches, recomputes the paired per-series ratios FLINT/F and FLINT/D from
wall and CPU clocks, and compares median, minimum, maximum and win counts with
`reanalysis.json` (tolerance 1e-12). By default it writes nothing and checks that
the recomputed result is byte-identical to the recorded `reanalysis_v31.json`;
`--out PATH` writes the result to PATH instead.

Result of the run recorded for v3.1: 192 batches, 19 200 000 classifications,
0 mismatches, 6 distinct method orders, **0 differences** from Astra's values.

| Dataset | FLINT/F median (series FLINT faster) | FLINT/D median (series) |
|---|---:|---:|
| rand32 | 0.768 (8/8) | 0.825 (8/8) |
| rand48 | 0.751 (8/8) | 0.489 (8/8) |
| rand64 | 0.872 (7/8) | 0.569 (8/8) |
| prime32 | 0.788 (8/8) | 0.819 (7/8) |
| prime48 | 0.692 (7/8) | 0.306 (8/8) |
| prime64 | 0.768 (8/8) | 0.310 (8/8) |
| semi31x32 | 0.909 (6/8) | 0.880 (7/8) |
| no_factor_le_313 | 0.843 (7/8) | 0.529 (8/8) |

Ranges of medians: FLINT/F 0.692–0.909, FLINT/D 0.306–0.880; FLINT is faster
by median on 8/8 datasets in both modes. CPU-time ratios agree in direction
with wall-time ratios for all 16 cells.

## Limitations

* One machine, one session, shared environment; individual series vary
  considerably (single-series ratios from 0.23 to 2.20, e.g. one semi31x32
  series where D was faster). Medians, not single series, carry the result,
  and only for this configuration.
* Platform, FLINT binary (Debian package vs native build), compiler and
  harness (`bench_three.c` vs the v3 `bench.c`) all differ from the v3 AMD
  study. Differences between the two machines therefore cannot be attributed
  to the CPU alone, and absolute nanoseconds are not comparable.
* Only F, D and FLINT 3.6.0 were timed; GMP, PARI and Math::Prime::Util were
  not re-measured on Intel.
* The percentile bootstrap over 8 series (Astra's) describes within-session
  variability; it does not capture day-to-day or cross-platform variation and
  gives no simultaneous coverage across the 16 comparisons.
* The measured path is the **v3** API (`init_small_primes(64)` + `exc_set`).
  v3.1 changes the public API wrapper (see `src/README.md`); these are
  historical timings of the v3 code and are not attributed to the v3.1 API.
