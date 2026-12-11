# Paired benchmark and protocol controls

## Results

In eight series of eight fresh corpora of 100,000 inputs per configuration, **native FLINT 3.6.0 `n_is_prime` had a lower median wall time than both KASKADA modes on all eight corpora**. The paired median FLINT/KASKADA time ratios were 0.285–0.940 versus D and 0.697–0.943 versus F. The nearest comparison was on 31×32-bit semiprimes. FLINT/D was 0.940 with a paired percentile bootstrap interval of [0.935, 0.951], and FLINT/F was 0.943 [0.940, 0.956]. These intervals describe repeatability across the eight measured series on this configuration. They do not quantify uncertainty across machines, days or compiler builds.

On the same machine with distribution FLINT 3.4.0, D was faster on two corpora (32-bit primes and 31×32-bit semiprimes), F on seven (all except random odd 32-bit). For semiprimes the FLINT/D ratio was 1.409 [1.391, 1.417]. The distribution-versus-native comparisons used identical corpora, verified by SHA-256, with alternating build order. The outcome changes on the same hardware, so a change of CPU is unnecessary to produce a reversal.

A separate matched experiment timed `n_is_prime` from FLINT 3.4.0 distribution, 3.4.0 native, and 3.6.0 native on all 64 original corpora. Each timed process loaded only one FLINT build, used the same driver and untimed warm-up, and ran on the same CPU. The two native builds used the same GCC flags, the same assembly setting, and the same GMP/MPFR dependencies. The driver varied build order over six permutations and checked every answer. There were 192 timings and 19,200,000 element-level comparisons with zero disagreements. Native 3.6.0 time was 0.649–0.816 of native 3.4.0 time (18–35% lower) across the eight sets. Native 3.4.0 time was 0.941–1.004 of distribution 3.4.0 time. For semiprimes the two contrasts were 0.667 [0.662, 0.668] and 1.002 [1.001, 1.002], respectively. For these builds and inputs the newer source release accounts for most of the measured FLINT speedup. The study does not separate individual source changes, or measure the influence of a different CPU. See `matched_flint.json` and `raw/matched.csv`.

F took less time than native PARI 2.17.4 `isprime` and `ispseudoprime(n,0)` in both layers on every corpus. Their paired kernel time ratios versus F were 1.805–3.227 and 1.800–3.213, respectively. D was slower than both PARI interfaces for 48- and 64-bit primes. It was faster on the other six measured corpora. The measured GMP 6.3.0 `mpz_probab_prime_p` classifications took more time than both KASKADA variants in both layers. GMP's public return codes and its arbitrary-precision contract differ from the KASKADA API. Increasing GMP's parameter from 25 to 50 had little effect on 32- and 48-bit primes, but raised median 64-bit prime times from 4,747 to 13,688 ns/number in the native configuration's kernel rows (same distribution GMP in both builds).

MPU 0.75 was tested with its public Perl XS `is_prime`, on the same inputs and with independent per-element checks. Its timing includes Perl array indexing, call dispatch and result storage, with native unsigned values already unpacked and module loading outside the timer. Its elapsed time ranks behind FLINT 3.6.0 and KASKADA F in each of these eight tasks. The study does not identify their underlying C kernel ratio. C `uint64_t` APIs take the same input representation in both layers, so each has one timing. For GMP and PARI, the explicit end-to-end layer includes construction of the library argument with scratch storage reuse. Input parsing, I/O, process initialization, corpus construction and validation are outside all timed loops.

## Distinguishing guarantees

| Method | Basis for classification in the measured domain |
| --- | --- |
| KASKADA F/D | v3 scanned both implementations against the published complete base-2 strong pseudoprime set. Their no-false-positive conclusion depends on the external enumeration. See [verification](../verification/findings.md). |
| FLINT `n_is_prime` | Documented as exact for native words. The 3.4.0 line uses base 2 and a lookup based on Feitsma's enumeration. The current line uses selected strong-test bases and precomputed information. |
| FLINT `n_is_probabprime` | 3.4.0 documents word-size exactness. Its legacy modified BPSW includes a Fermat/Fibonacci branch, so the v3 KASKADA base-2 **strong** scan does not verify that branch. In 3.6.0 the deprecated name wraps `n_is_prime`. Its timing is retained for historical interpretation. |
| PARI `isprime` and `ispseudoprime(n,0)` | `isprime` supplies the exact primality decision. The public documentation reports exact results through 2⁶⁴ for its default MR2 and almost extra-strong Lucas combination. Its parameter sequence takes only odd P values. We cite this external result, which is not the same test as KASKADA F. |
| GMP `mpz_probab_prime_p` | Public return 0 means composite, 1 probably prime, 2 definitely prime. The harness compares nonzero returns as classifications. GMP 6.3.0 upstream uses a BPSW stage and returns 2 below 35×2⁴⁶ after passing the stage in the default build. Above that bound, passing the stage can trigger `reps-24` Miller–Rabin rounds. The name and parameter do not represent 25 or 50 fresh independent rounds on every input. |
| Math::Prime::Util `is_prime` | Documentation reports exactness for native unsigned word input, with hashed bases and an externally checked MR2 and Lucas branch. The currently exercised XS C path uses almost extra-strong Lucas for large native words. The independent v3 Lucas comparison uses its public **exact extra-strong Lucas predicate**, a separate API. |

- [FLINT 3.4.0 legacy source](https://github.com/flintlib/flint/blob/v3.4.0/src/ulong_extras/is_probabprime.c)
- [FLINT 3.6.0 documentation](https://flintlib.org/download/flint-3.6.0.pdf)
- [PARI/GP 2.17.4 guide](https://pari.math.u-bordeaux.fr/pub/pari/manuals/2.17.4/users.pdf)
- [GMP 6.3.0 manual](https://gmplib.org/manual/Number-Theoretic-Functions.html)
- [Math::Prime::Util 0.75 release and source](https://metacpan.org/release/DANAJ/Math-Prime-Util-0.75)

## Workloads and safeguards

- `rand32`, `rand48`, `rand64` draw uniform odd numbers within their bit widths with SplitMix64. `prime32`, `prime48`, `prime64` condition the corresponding draws on `n_is_prime`. The accepted inputs are checked by independent MR12. `semi31x32` multiplies independently drawn 31- and 32-bit primes, with the smaller factor drawn first. The product has 62 or 63 bits. `no_factor_le_313` conditions 64-bit odd draws on having no divisor among odd primes through 313. These workloads are controlled synthetic distributions.
- The eight series use distinct published seeds. All C methods in a series get the same inputs in the same order. A cyclic Williams sequence balances the eight C methods over positions and immediate predecessors within each set. The eight datasets are shuffled within each series. The kernel/E2E order alternates. MPU runs separately over the same files after the C trial. Its order is fixed at that boundary, so it is interpreted separately.
- Each main measurement has a separate untimed warm-up of 1,024 inputs from another deterministic stream for that dataset. The full answer vector is written in the timed loop and compared outside the timer with division-based MR12. Main study: 832 timings per build, 83,200,000 element-level comparisons per build, zero disagreements. The larger figures count repeated evaluations of an input by different methods and layers. There are 6,400,000 generated entries per build before counting repetitions.
- In the kernel layer, native values, preconverted `mpz_t` values and preconverted `GEN` values are buffered before timing. The C E2E layer uses a single reusable GMP integer per batch, and PARI converts each integer on its stack and restores the pointer. The two layers can differ in cache footprint. Their time difference is not a pure estimate of conversion cost. C wall time uses `CLOCK_MONOTONIC_RAW`, and the harness also records thread CPU time.
- The machine was a Ryzen 5 5600H. The worker was pinned to logical CPU 3. No agent ran a concurrent heavy experiment or build during the measured interval. Background load was observed rather than controlled. The sampled CPU frequency varied roughly 3.47–4.24 GHz across the two studies and the one-minute load ranged from 1.38 to 2.55. Main-study wall-to-CPU ratios were tightly centered around 1. The endpoint samples cannot establish the exact frequency during a batch. We did not record cache misses, branch misses, power-state transitions or SMT sibling activity at measurement resolution.
- Each report cell includes median, quartiles, extrema and median throughput. Paired effects are the median of within-series library/KASKADA time ratios. The interval is a percentile bootstrap with 8,192 fixed-seed resamples of the eight series. This is exploratory small-sample uncertainty, without between-host replication or simultaneous coverage over many comparisons. The raw per-series values allow a different uncertainty model.

## Controls of the reviewer's protocol

`bench3.c` initializes its generator with one fixed seed, generates each set once, then performs an untimed warm-up and multiple timed passes over that **same** set. Running it with a different pass count keeps the corpus fixed. Methods run in blocks in fixed order. Equality of acceptance totals alone cannot identify swapped false positives and false negatives. These are limitations of the original evidence. Its broad FLINT 3.6.0 result did replicate in v3 under a stronger protocol.

1. For 32- and 64-bit odd random inputs in the distribution configuration, 12 trials reused 2,500 inputs for 11 passes or used fresh 2,500-input sets each pass. The first pass of each pair used the same values. The reported within-trial statistic uses passes 3–11 (1-based), as in v2. In rand32, repeated/fresh time was 0.678 for D, 0.672 for F and 0.848 for FLINT. In rand64 the ratios were 0.909, 0.848 and 0.925. In each of the 12 rand32 trials, FLINT was faster than D and F on fresh batches and slower on repeated batches. The paired median FLINT/D ratio moved from 0.904 to 1.132. This contrast does not separately identify the predictor and cache contributions.
2. On rand32, rand64 and prime64 with 100,000 elements, a second control crossed fixed/varying seed and fixed/rotating order for D, F and FLINT 3.4.0. Twelve trials per condition kept the algorithms' inputs matched and varied the order of conditions. Across the four conditions the FLINT/F medians were 0.899–0.901 (rand32), 1.166–1.176 (rand64), and 1.044–1.045 (prime64). The observed comparisons did not reverse. This is a local sensitivity test, not a reconstruction of all eight configurations in the original `bench3.c`. The large set alone does not prove independence from cache and predictor history.

The tested filter and exception table remain useful as compact educational examples of inverse-based divisibility and of a finite enumeration turning one modular test into an exact decision on a bounded range. A practical case for evaluating F is a native-word application whose existing API would repeatedly construct GMP or PARI arguments. For a new C application already linked against current FLINT, these results support testing its native API first. One promising experiment is runtime depth control based on independently specified input distributions, with the current depth 64 and frozen table kept as a baseline. No prefilter tuning or new application claims were validated here.

## Reproduction and build provenance

Start in the root of the public repository or the full package. Use Bash, GCC, GNU Make, Python 3.11 or newer, Perl with XS build tools and the Ubuntu x86-64 package-download toolchain (`apt-get` and `dpkg-deb`). The configured Ubuntu package sources must offer the exact versions named in the original fetcher. A different distribution or repository snapshot may lack them.

Run the blocks below in order in the same Bash session. Continue to the next block only after the current block succeeds. The first block creates a fresh directory beside the package, copies the original release-2 fetcher and its checksum list there, and downloads, verifies and extracts the pinned packages locally. It installs nothing. The cache's extracted FLINT library lets `prepare.sh` skip the branch that requires the [withheld operator-repair scripts](../../INVENTORY.md). The build script checks the cached package hashes again and checks the upstream source archives before compiling.

```bash
export PYTHONDONTWRITEBYTECODE=1
P="$(pwd -P)" &&
B="$(mktemp -d "$(dirname "$P")/kaskada-bench.XXXXXXXX")" &&
FETCH="$B/v2-fetch" &&
V3="$B/v3" &&
DIST="$FETCH/work/deps" &&
V2_BENCH="$P/history/v2/supplement/work/bench" &&
mkdir -p "$FETCH/work/bench" &&
cp "$V2_BENCH/fetch_deps.sh" "$V2_BENCH/SHA256SUMS" "$FETCH/work/bench/" &&
sh "$FETCH/work/bench/fetch_deps.sh" &&
bash "$P/research/benchmark/prepare.sh" "$V3" "$DIST"
```

The paired run requires a quiet test window and a CPU ID in the process's allowed affinity. The example uses 3, as in the actual run.

```bash
CPU=3
bash "$P/research/benchmark/run_pair.sh" "$V3" "$DIST" "$CPU" &&
python3 -B "$P/research/benchmark/collect.py" "$V3/bench" "$B/v3-raw" &&
python3 -B "$P/research/benchmark/summarize.py" "$B/v3-raw" > "$B/v3-results.json"
```

`raw/*/versions.log` records versions read from loaded objects. The raw environment records SHA-256 of resolved C dynamic libraries. Inputs are regenerated from the machine-independent SplitMix64 seeds and the given prime-selection rule. The checked fingerprints are in `raw/*/corpus_sha256.json`. Each binary corpus consists of N little-endian uint64 values, N one-byte oracle labels, then 1,024 warm-up uint64 values. The raw CSV records every measured batch. The product contains source, dependency pins, raw timing tables and exact corpus fingerprints. Generated corpora and build artifacts remain in the local work directory.

| Build | Origin and flags |
| --- | --- |
| C harness, both builds | GCC 15.2.0, `-O3 -march=native -fno-lto`; unchanged primality code from v2. |
| Distribution | Ubuntu packages pinned by the v2 SHA-256 list. Loaded FLINT 3.4.0, GMP 6.3.0, PARI 2.17.3 and MPFR 4.2.2. |
| Native | Official source FLINT 3.6.0 and PARI 2.17.4, both built with `-O3 -march=native -fno-lto`. FLINT assembly files disabled because GNU m4 was unavailable. PARI used `-std=gnu11`, the pthread/TLS build and the same GMP/MPFR distribution libraries. |
| GMP native attempt | Upstream GMP 6.3.0 configure failed its long-long probe on GCC 15's default C dialect. The environment also lacked m4 needed for upstream assembly routines. Both measured builds use the identical distro binary. |
| MPU | CPAN Math::Prime::Util 0.75, local Perl 5.40 XS build, actual compiler flags from Perl's build configuration included `-O2 -g`. `Math::Prime::Util::GMP` was not used. |

To reproduce the separate version control after the paired run, build the additional official FLINT 3.4.0 release at the same native settings and use the exact generated corpora.

```bash
bash "$P/research/benchmark/prepare_matched.sh" "$V3" "$DIST" &&
python3 -B "$P/research/benchmark/run_matched.py" "$V3" "$DIST" "$B/v3-matched" --cpu "$CPU" \
    > "$B/v3-matched-results.json"
```

Download checks are pinned in `source-sha256.txt` and the archived Ubuntu `SHA256SUMS`. Dependencies are used locally and not bundled. Consult the license texts in the upstream distributions (FLINT and MPFR LGPL, PARI GPL, GMP dual GPL/LGPL, MPU under Perl's terms). Rebuilding on a different CPU or with a different distro release can change wall times or package availability. Main-study correctness and corpus equality are separately checked when reusing the pinned versions.

The return-code probe uses the same pinned GMP as the main study. For each of `reps=25` and `reps=50`, GMP returned `2` for two tested primes below the published threshold, `1` for the largest uint64 prime, and `0` for both tested composites. To repeat it from the package root after preparing dependencies:

```bash
dist="$DIST/extracted/usr"
lib="$dist/lib/x86_64-linux-gnu"
gcc -O2 -Wall -Wextra -I "$dist/include/x86_64-linux-gnu" \
    "$P/research/benchmark/gmp_return_probe.c" -L "$lib" -Wl,-rpath,"$lib" -lgmp \
    -o "$V3/bench/gmp-return" &&
"$V3/bench/gmp-return"
```

The recorded output is in `raw/gmp-return-codes.txt`.
