# Review verification tools for v3 and v3.1

The reviewer's verification package for v2 is preserved **unmodified** as
`review/original/prime-numbers-v2-weryfikacja.zip` (SHA-256
`bcf8894d288312dade1f982365406815f2820314d3e302cd7de390f45c3bb448`; all 30 entries of its internal
`SHA256SUMS` verify). This directory records the v3 rechecks and the v3.1 revisions. The original v3 scanner and errata script survive under `history/v3/review-tools/`.

> **Public repository (edition 3.2).** `src/indep.c`, `indep.c.diff` and
> `p3_digest_only.patch` contain the reviewer's code and are kept only in the
> internal archive (reuse of the reviewer's code not cleared, `../../INVENTORY.md`); the same
> applies to the original package in `review/original/` (`../../review/REVIEW_MATERIALS.md`). The P3 analysis below,
> the run logs in `logs/` and all authors' own tools are public.

| File | What it is |
| --- | --- |
| `src/indep.c` | Copy of the reviewer's `indep.c` with one correction in `p3()` (see below) and a sieve digest print |
| `indep.c.diff` | `diff original corrected` — the complete list of changes |
| `p3_digest_only.patch` | Patch that adds only the digest print to the reviewer's original (race kept) — the comparison variant |
| `pock_sabotage_v3.py`, `logs/pock_sabotage_v3.txt` | Authors' own sabotage test of the Pocklington verifier (erratum E12) |
| `logs/p3_v3_rerun.txt` | P3 re-run: reviewer's original (+digest, race kept) with 4 threads; corrected with 4 threads; corrected with 1 thread |
| `fg_crosscheck.c`, `reproduce_fg.py`, `test_fg.py` | Arithmetic scanner and exact archive/text validation for v3.1, with failure-gate regressions |
| `verify_errata.py` | Independent re-check of the computable errata items E3–E12 (standard library only) |
| `logs/verify_errata.txt` | Output of `verify_errata.py` on the v2 supplement |

## P3: the concurrency problem

`p3()` sieves five windows of 2^27 integers with all primes below 2^32. The sieving primes are
enumerated in parallel (OpenMP, `schedule(dynamic)`) and **every thread writes into the same five shared
window arrays**:

```c
for (U64 off = st - lo[w]; off < W; off += p) comp[w][off] = 1;   /* benign races: all writers store 1 */
```

Two threads whose primes share a multiple inside a window store to the same byte without
synchronisation. Under the C11 and OpenMP memory models this is a data race and therefore undefined
behaviour, even though every writer stores the same value; the comment "benign races" is not a
guarantee the language gives. On x86-64 a single-byte store does not disturb neighbouring bytes, so a
wrong result was unlikely in practice — but that relies on what one compiler happens to emit for one
architecture, not on the program's semantics.

Correction: the store is now `__atomic_store_n(&comp[w][off], 1, __ATOMIC_RELAXED)`. A relaxed atomic
store removes the race; the implicit barrier at the end of the parallel region orders the stores before
the counting phase. (Wall times below are descriptive single runs, not a performance comparison.)

To show that the published P3 result did not depend on the race, `p3()` now prints an FNV-1a digest of
each window's sieve array; equal 64-bit FNV digests are strong evidence of identical arrays, though not a
byte-for-byte comparison. Runs on 10 December 2026 (AMD Ryzen 5 5600H, GCC 15.2.0, `-O2 -march=native -fopenmp`):

| Build | Threads | Wall time | Digests (5 windows) | Primes per window | F / D mismatches |
| --- | --- | --- | --- | --- | --- |
| reviewer's original + digest (race kept) | 4 | 27.6 s | equal in all three rows | 3 024 312; 3 074 348; 6 052 241; 3 124 681; 3 025 633 | 0 / 0 |
| corrected | 4 | 28.6 s | equal | same | 0 / 0 |
| corrected | 1 (race-free by construction) | 80.1 s | equal | same | 0 / 0 |

Prime counts equal both the reviewer's `indep_p3.txt` and Table 5.1a of v2. Every integer of each
window is compared individually with the sieve (not only totals). **Conclusion:** the race was real at
the level of the language; on this platform and in these runs it did not change the reported result, and the
corrected tool reproduces that result without relying on undefined behaviour.

The other parallel phases (`p1`, `p2`, `p2b`) accumulate in thread-local variables and merge under
`omp critical`; `p2` writes its survivors file inside a critical section. They were reviewed and left
unchanged. `primelab.h` state used by `is_prime_kaskada*` (small-prime tables, exception table, Bloom
filter) is written only before the parallel regions.

## Reproduce

```
gcc -O2 -march=native -fopenmp -I history/v2/supplement/work/src -o /tmp/indep research/review-tools/src/indep.c -lm
# comparison variant: reviewer's original + digest only (unzip review/original/*.zip into /tmp first)
patch -o /tmp/indep_orig_digest.c /tmp/prime-numbers-v2-weryfikacja/src/indep.c research/review-tools/p3_digest_only.patch
gcc -O2 -march=native -fopenmp -I history/v2/supplement/work/src -o /tmp/indep_orig /tmp/indep_orig_digest.c -lm
OMP_NUM_THREADS=4 /tmp/indep_orig p3 history/v2/supplement/work/exp/exc32.bin
OMP_NUM_THREADS=4 /tmp/indep p3 history/v2/supplement/work/exp/exc32.bin   # ~0.7 GB RAM, ~30 s on 4 threads
OMP_NUM_THREADS=1 /tmp/indep p3 history/v2/supplement/work/exp/exc32.bin   # race-free reference, ~80 s
python3 -B research/review-tools/verify_errata.py history/v2/supplement
```
(paths relative to the package root; build outputs belong outside the package).

## Historical v3 independent scan of the Feitsma–Galway list

The original `fg_crosscheck.c` was written independently of `research/verification/scan.c` (of which only the header and input format were read). It
reads the decimal list from stdin and, for every entry, checks order and parity, runs an own base-2 strong
test and an own Miller–Rabin test with the first 12 primes (plain `unsigned __int128` remainders, no
Montgomery arithmetic), an own extra-strong Lucas test (P = 3, 4, 5, …), and the unmodified KASKADA F and D.
Result (11 December 2026, 6 OpenMP threads, ~22 s): 31,894,014 entries, 2314 below 2^32, 0 parse or order
errors, every entry passes the base-2 strong test and is shown composite by MR(12), the own Lucas test
passes none of them (largest P needed: 101), **KASKADA F and D accept none**. The archive's SHA-256 equals the
value on the mirror page and the text's MD5 equals the `.md5` member. A first run that streamed all three
archive members (including `readme.txt`) reported 6 parse errors and was discarded for that reason.

See `logs/fg_crosscheck.txt` for the historical output. Astra showed that
the v3 program also printed PASS on empty input (her original review
`logs/fg-empty.txt`). The current program includes failure gates for the
conditions this historical program omitted.

## Full v3.1 validation

Use the [reproduction guide](../../REPRODUCE.md). `reproduce_fg.py` verifies
the ZIP size and SHA-256, decompresses the one expected text member to
temporary storage, checks successful EOF, ZIP CRC, exact size, SHA-256 and
MD5, then checks the C scanner's exit status. Only the complete command
prints `verdict=PASS`. The C stage checks the decimal rows, counts and
endpoints, canonical T and both modes. Its own MR2, compositeness witnesses
from the first twelve prime bases, and extra-strong Lucas use wide division
instead of Montgomery reduction. Lucas runs on the 31,894,012 non-squares;
two perfect squares are recorded separately.

See `logs/fg_v31.log`, `logs/fg_v31_negatives.log`, `logs/api_v31.log`,
`logs/pocklington_v31.log` and `logs/errata_v31.log`. The v3.1 E6 script
computes inclusive endpoints from the starts printed by the corrected P3
tool; the run used here is the archived v3 rerun with three matching sets
of counts and digests. The largest uint64 is outside the first window and
is covered separately by the v3.1 API regression. No new P3 sieve run is
claimed for v3.1.
