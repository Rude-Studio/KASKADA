/* primelab.c -- experiments for the primality paper. See usage() for subcommands. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <omp.h>
#include "primelab.h"

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static u64 rng_s[2] = {0x9E3779B97F4A7C15ULL, 0xD1B54A32D192ED03ULL};
static u64 rng(void) { /* xoroshiro128+ */
    u64 s0 = rng_s[0], s1 = rng_s[1], r = s0 + s1; s1 ^= s0;
    rng_s[0] = ((s0 << 24) | (s0 >> 40)) ^ s1 ^ (s1 << 16); rng_s[1] = (s1 << 37) | (s1 >> 27); return r;
}
static int cmp32(const void *a, const void *b) { uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b; return x < y ? -1 : x > y; }

/* ------------------------------------------------ segmented sieve ground truth */
static uint32_t *SV; static int NSV;            /* odd primes up to sqrt(limit) */
static void sieve_small(u64 limit) {
    u64 r = isqrt64(limit) + 1; char *c = calloc(r + 1, 1); SV = malloc(sizeof(uint32_t) * (r / 2 + 16)); NSV = 0;
    for (u64 i = 3; i <= r; i += 2) if (!c[i]) { SV[NSV++] = (uint32_t)i; for (u64 j = i * i; j <= r; j += 2 * i) c[j] = 1; }
    free(c);
}
/* fill comp[i] for n = lo+2i+1 (lo even), i in [0,L) */
static void seg_sieve(u64 lo, u64 L, unsigned char *comp) {
    memset(comp, 0, L); u64 hi = lo + 2 * L;
    for (int k = 0; k < NSV; k++) {
        u64 p = SV[k]; if (p * p >= hi) break;
        u64 s = p * p;
        if (s < lo + 1) { s = ((lo + 1 + p - 1) / p) * p; if (!(s & 1)) s += p; }
        for (u64 j = s; j < hi; j += 2 * p) comp[(j - lo - 1) / 2] = 1;
    }
}

/* ------------------------------------------------ verify: exhaustive comparison with the sieve up to 2^B */
static int verify(int B, const char *outfile, int checkD) {
    u64 N = 1ULL << B; sieve_small(N); init_small_primes(KDEPTH);
    const u64 L = 1 << 22; u64 chunks = N / (2 * L); if (!chunks) chunks = 1;
    u64 last = SP[KDEPTH - 1];
    printf("verify to 2^%d, KDEPTH=%d (last sieve prime %llu), %d threads\n", B, KDEPTH, (unsigned long long)last, omp_get_max_threads());
    /* pass A: pure MR base 2 over all odd n>=3, count composites passing; collect those that pass cascade as table */
    u64 pure_ps = 0, primes = 1 /*the prime 2*/; u64 mr2_fail_on_prime = 0;
    uint32_t *tab = malloc(sizeof(uint32_t) * 200000); int nt = 0;
    double t0 = now();
    #pragma omp parallel
    {
        unsigned char *comp = malloc(L); uint32_t *loc = malloc(sizeof(uint32_t) * 100000); int nl = 0; u64 lp = 0, lps = 0, lf = 0;
        #pragma omp for schedule(dynamic)
        for (u64 c = 0; c < chunks; c++) {
            u64 lo = c * 2 * L; u64 LL = (N < 2 * L) ? N / 2 : L; seg_sieve(lo, LL, comp);
            for (u64 i = 0; i < LL; i++) {
                u64 n = lo + 2 * i + 1; if (n < 3) continue;
                mont_t m; mont_init(&m, n);
                int pass = mr_base2(&m);
                if (!comp[i]) { lp++; if (!pass) lf++; }
                else if (pass) { lps++; if (n < (1ULL << 32) && n > last * last && !cascade_hit(n)) { if (nl < 100000) loc[nl++] = (uint32_t)n; } }
            }
        }
        #pragma omp critical
        { pure_ps += lps; primes += lp; mr2_fail_on_prime += lf; for (int i = 0; i < nl; i++) tab[nt++] = loc[i]; }
        free(comp); free(loc);
    }
    qsort(tab, nt, sizeof(uint32_t), cmp32);
    printf("pass A: %.1fs  primes<=2^%d: %llu   composites passing MR2 (odd, no pre-filter): %llu   primes failing MR2: %llu\n", now() - t0, B, (unsigned long long)primes, (unsigned long long)pure_ps, (unsigned long long)mr2_fail_on_prime);
    printf("  table (composite, survives cascade, passes MR2, < 2^32): %d entries\n", nt);
    if (outfile) { FILE *f = fopen(outfile, "wb"); fwrite(tab, 4, nt, f); fclose(f); }
    exc_set(tab, nt);
    /* pass B: full KASKADA against the sieve */
    u64 mism = 0, mismD = 0, pr = 1; t0 = now();
    #pragma omp parallel
    {
        unsigned char *comp = malloc(L); u64 lm = 0, lmd = 0, lp = 0;
        #pragma omp for schedule(dynamic)
        for (u64 c = 0; c < chunks; c++) {
            u64 lo = c * 2 * L; u64 LL = (N < 2 * L) ? N / 2 : L; seg_sieve(lo, LL, comp);
            for (u64 i = 0; i < LL; i++) {
                u64 n = lo + 2 * i + 1; int truth = (n >= 3) && !comp[i]; if (n == 1) truth = 0;
                if (truth) lp++;
                if (is_prime_kaskada(n) != truth) { lm++; if (lm < 5) fprintf(stderr, "MISMATCH n=%llu truth=%d\n", (unsigned long long)n, truth); }
                if (checkD && is_prime_kaskada_d(n) != truth) { lmd++; if (lmd < 5) fprintf(stderr, "MISMATCH(D) n=%llu truth=%d\n", (unsigned long long)n, truth); }
            }
        }
        #pragma omp critical
        { mism += lm; mismD += lmd; pr += lp; }
        free(comp);
    }
    /* even numbers: only 2 is prime */
    if (!is_prime_kaskada(2) || is_prime_kaskada(0) || is_prime_kaskada(1) || is_prime_kaskada(4)) mism++;
    printf("pass B: %.1fs  KASKADA vs sieve on every integer < 2^%d: mismatches = %llu (primes counted %llu)\n", now() - t0, B, (unsigned long long)mism, (unsigned long long)pr);
    if (checkD) printf("        mode D (seven Sinclair bases) vs sieve on every integer < 2^%d: mismatches = %llu\n", B, (unsigned long long)mismD);
    return (mism + mismD) != 0;
}

/* ------------------------------------------------ selftest */
static int selftest(void) {
    init_small_primes(KDEPTH);
    int bad = 0;
    /* load table if present */
    FILE *f = fopen("work/exp/exc32.bin", "rb"); static uint32_t tab[100000]; int nt = 0;
    if (f) { nt = (int)fread(tab, 4, 100000, f); fclose(f); exc_set(tab, nt); }
    printf("exception table entries: %d\n", nt);
    for (u64 n = 0; n < 3000000; n++) {
        int t = is_prime_trial(n);
        if (is_prime_mr7_naive(n) != t || is_prime_mr7_small(n) != t || is_prime_bpsw(n) != t || is_prime_bpsw_mont(n) != t || is_prime_bpsw_xs(n) != t || is_prime_mr12(n) != t || is_prime_kaskada(n) != t || is_prime_kaskada_d(n) != t) {
            if (bad++ < 5) printf("DISAGREE n=%llu trial=%d mr7n=%d mr7s=%d bpsw=%d mr12=%d kas=%d\n", (unsigned long long)n, t, is_prime_mr7_naive(n), is_prime_mr7_small(n), is_prime_bpsw(n), is_prime_mr12(n), is_prime_kaskada(n)); }
    }
    printf("n<3e6: disagreements with trial division = %d\n", bad);
    /* famous strong pseudoprimes: composites that fool several fixed-base MR tests */
    static const u64 hard[] = {2047ULL, 1373653ULL, 25326001ULL, 3215031751ULL, 2152302898747ULL, 3474749660383ULL, 341550071728321ULL,
        3825123056546413051ULL, 1122004669633ULL, 4759123141ULL, 1000000016000000063ULL, 18446744073709551615ULL, 4294967295ULL, 561ULL, 1105ULL,
        0xFFFFFFFFFFFFFFC5ULL /* largest 64-bit prime 2^64-59 */, 4294967291ULL /* largest 32-bit prime */, 4294967297ULL /* F5 = 641*6700417 */, 18446744030759878681ULL /* (2^32-5)^2 */};
    for (unsigned i = 0; i < sizeof hard / sizeof *hard; i++) {
        u64 n = hard[i];
        if (is_prime_kaskada(n) != is_prime_kaskada_d(n)) bad++;
        printf("n=%-22llu mr2=%d mr7=%d mr12=%d bpsw=%d kas=%d\n", (unsigned long long)n,
               n > 2 && (n & 1) ? ({ mont_t m; mont_init(&m, n); mr_base2(&m); }) : -1,
               is_prime_mr7_naive(n), is_prime_mr12(n), is_prime_bpsw(n), is_prime_kaskada(n));
    }
    return bad != 0;
}


/* ------------------------------------------------ benchmarks */
typedef int (*testfn)(u64);
static volatile u64 sink;
static double time_set(testfn f, const u64 *v, int n, int reps, u64 *count) {
    double best = 1e99; u64 c = 0;
    for (int r = 0; r < reps; r++) {
        c = 0; double t = now();
        for (int i = 0; i < n; i++) c += f(v[i]);
        t = now() - t; if (t < best) best = t;
    }
    sink = c; if (count) *count = c; return best / n * 1e9;
}
static u64 rand_odd_bits(int bits) { u64 x = rng(); if (bits < 64) x &= (1ULL << bits) - 1; x |= 1ULL << (bits - 1); return x | 1; }
static int is_prime_ref(u64 n) { return is_prime_mr12(n); }
static u64 rand_prime_bits(int bits) { for (;;) { u64 x = rand_odd_bits(bits); if (is_prime_ref(x)) return x; } }
static int kas0(u64 n) { return is_prime_kaskada(n); }
static void load_table(void) {
    static uint32_t tab[100000]; int nt = 0; FILE *f = fopen("work/exp/exc32.bin", "rb");
    if (!f) { fprintf(stderr, "run `primelab verify 32 work/exp/exc32.bin` first\n"); exit(3); }
    nt = (int)fread(tab, 4, 100000, f); fclose(f); exc_set(tab, nt);
}
static int bench(int N) {
    init_small_primes(MAXSP); load_table(); KDEPTH = 64;
    struct { const char *name; u64 *v; int n; } sets[5]; int ns = 0;
    u64 *v;
    v = malloc(8 * N); for (int i = 0; i < N; i++) v[i] = rand_odd_bits(64); sets[ns++] = (typeof(sets[0])){"random odd 64-bit (mixed)", v, N};
    v = malloc(8 * N); for (int i = 0; i < N; i++) v[i] = rand_prime_bits(64); sets[ns++] = (typeof(sets[0])){"random 64-bit primes", v, N};
    v = malloc(8 * N); for (int i = 0; i < N; i++) v[i] = rand_prime_bits(32) * rand_prime_bits(32); sets[ns++] = (typeof(sets[0])){"semiprimes p*q, p,q ~32 bit", v, N};
    v = malloc(8 * N); for (int i = 0; i < N; i++) v[i] = rand_odd_bits(32); sets[ns++] = (typeof(sets[0])){"random odd 32-bit (mixed)", v, N};
    v = malloc(8 * N); for (int i = 0; i < N; i++) v[i] = rand_odd_bits(48); sets[ns++] = (typeof(sets[0])){"random odd 48-bit (mixed)", v, N};
    struct { const char *name; testfn f; } algs[] = {
        {"MR 7 bases, no prefilter", is_prime_mr7_naive}, {"MR 7 bases + trial by 12 primes", is_prime_mr7_small},
        {"MR 12 bases + trial by 12 primes", is_prime_mr12}, {"Baillie-PSW + trial by 12 primes", is_prime_bpsw}, {"BPSW, Montgomery Lucas + trial by 12", is_prime_bpsw_mont}, {"BPSW, extra-strong Lucas + trial by 12", is_prime_bpsw_xs}, {"KASKADA (depth 64)", kas0}, {"KASKADA mode D (depth 64)", is_prime_kaskada_d}};
    (void)mr_base2_ltr;
    printf("ns per number (best of 3), N=%d per set\n", N);
    printf("%-34s", "algorithm \\ input set"); for (int s = 0; s < ns; s++) printf(" | %-28s", sets[s].name); printf("\n");
    for (unsigned a = 0; a < sizeof algs / sizeof *algs; a++) {
        printf("%-34s", algs[a].name);
        for (int s = 0; s < ns; s++) { u64 c; double t = time_set(algs[a].f, sets[s].v, sets[s].n, 3, &c); printf(" | %9.1f ns (%7llu pr)   ", t, (unsigned long long)c); }
        printf("\n");
    }
    /* trial division on the 32/48-bit sets only (too slow for 64-bit primes) */
    { printf("%-34s", "trial division (odd divisors)");
      for (int s = 0; s < ns; s++) { if (s == 0 || s == 1 || s == 2) { printf(" | %-28s", "(skipped: too slow)"); continue; }
        int n = sets[s].n > 20000 ? 20000 : sets[s].n; u64 c; double t = time_set(is_prime_trial, sets[s].v, n, 1, &c); printf(" | %9.1f ns (%7llu pr)   ", t, (unsigned long long)c); }
      printf("   [20000 numbers]\n"); }
    /* agreement */
    for (int s = 0; s < ns; s++) { u64 d = 0; for (int i = 0; i < sets[s].n; i++) { int a = is_prime_ref(sets[s].v[i]); if (a != is_prime_kaskada(sets[s].v[i]) || a != is_prime_bpsw(sets[s].v[i]) || a != is_prime_mr7_naive(sets[s].v[i])) d++; } printf("agreement set %d (%s): disagreements = %llu\n", s, sets[s].name, (unsigned long long)d); }
    return 0;
}
/* sweep of the cascade depth + cost-model calibration */
static int depth_sweep(int N) {
    init_small_primes(MAXSP); load_table();
    u64 *mix = malloc(8 * N), *pri = malloc(8 * N), *hc = malloc(8 * N), *nofac = malloc(8 * N);
    for (int i = 0; i < N; i++) { mix[i] = rand_odd_bits(64); pri[i] = rand_prime_bits(64); hc[i] = rand_prime_bits(32) * rand_prime_bits(32); }
    /* random odd 64-bit numbers with no prime factor below SP[MAXSP-1], for measuring full-cascade step cost */
    int kk = 0; KDEPTH = MAXSP; while (kk < N) { u64 x = rand_odd_bits(64); if (!cascade_hit(x)) nofac[kk++] = x; }
    /* c_f: time of one divisibility step = time(cascade over all 512 primes on numbers with no small factor)/512 */
    double tcasc = 1e99;
    for (int r = 0; r < 5; r++) { u64 c = 0; double t = now(); for (int i = 0; i < N; i++) c += cascade_hit(nofac[i]); t = now() - t; if (t < tcasc) tcasc = t; sink = c; }
    double cf = tcasc / N * 1e9 / MAXSP;
    /* C_MR2: Montgomery setup + base-2 SPRP on 64-bit primes */
    double tmr = 1e99;
    for (int r = 0; r < 5; r++) { u64 c = 0; double t = now(); for (int i = 0; i < N; i++) { mont_t m; mont_init(&m, pri[i]); c += mr_base2(&m); } t = now() - t; if (t < tmr) tmr = t; sink = c; }
    double cmr = tmr / N * 1e9;
    double tmr2 = 1e99, tmr3 = 1e99;   /* ablation: left-to-right variant, and both variants on semiprimes (composite inputs) */
    for (int r = 0; r < 5; r++) { u64 c = 0; double t = now(); for (int i = 0; i < N; i++) { mont_t m; mont_init(&m, pri[i]); c += mr_base2_ltr(&m); } t = now() - t; if (t < tmr2) tmr2 = t; sink = c; }
    for (int r = 0; r < 5; r++) { u64 c = 0; double t = now(); for (int i = 0; i < N; i++) { mont_t m; mont_init(&m, hc[i]); c += mr_base2(&m); } t = now() - t; if (t < tmr3) tmr3 = t; sink = c; }
    double tmr4 = 1e99;
    for (int r = 0; r < 5; r++) { u64 c = 0; double t = now(); for (int i = 0; i < N; i++) { mont_t m; mont_init(&m, hc[i]); c += mr_base2_ltr(&m); } t = now() - t; if (t < tmr4) tmr4 = t; sink = c; }
    printf("ablation (base-2 test incl. setup): primes: right-to-left %.1f ns, left-to-right with doubling %.1f ns; semiprimes: right-to-left %.1f ns, left-to-right %.1f ns\n", cmr, tmr2 / N * 1e9, tmr3 / N * 1e9, tmr4 / N * 1e9);
    printf("calibration: c_f (one multiplicative divisibility test) = %.3f ns;  C_MR2 (Montgomery init + base-2 SPRP, 64-bit) = %.1f ns;  ratio R = C_MR2/c_f = %.0f\n", cf, cmr, cmr / cf);
    /* extra-strong Lucas cost on primes, and prime share of the mixed set */
    double tl = 1e99;
    for (int r = 0; r < 5; r++) { u64 c = 0; double t = now(); for (int i = 0; i < N; i++) { mont_t m; mont_init(&m, pri[i]); c += extra_strong_lucas_mont(&m); } t = now() - t; if (t < tl) tl = t; sink = c; }
    double L = tl / N * 1e9; u64 npr = 0; for (int i = 0; i < N; i++) npr += is_prime_mr12(mix[i]); double pi_ = (double)npr / N;
    printf("extra-strong Lucas on 64-bit primes (incl. setup): L = %.1f ns;  prime share of mixed set: pi = %.4f\n", L, pi_);
    printf("model: E_k = c_f * sum_{j<=k} s_{j-1} + s_k * C_MR2 + pi * L   (s_j = prod_{i<=j}(1-1/p_i) over odd primes)\n");
    printf("depth k | last prime | measured mixed (ns) | model mixed (ns) | measured primes (ns) | measured semiprimes (ns)\n");
    int ks[] = {0, 1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512};
    for (unsigned a = 0; a < sizeof ks / sizeof *ks; a++) {
        KDEPTH = ks[a];
        double t1 = time_set(kas0, mix, N, 7, NULL), t2 = time_set(kas0, pri, N, 7, NULL), t3 = time_set(kas0, hc, N, 7, NULL);
        double sj = 1.0, sum = 0.0; for (int j = 0; j < ks[a]; j++) { sum += sj; sj *= 1.0 - 1.0 / SP[j]; }
        double model = cf * sum + sj * cmr + pi_ * L;
        printf("%5d | %5llu | %9.2f | %9.2f | %9.2f | %9.2f\n", ks[a], (unsigned long long)(ks[a] ? SP[ks[a] - 1] : 2), t1, model, t2, t3);
    }
    return 0;
}


/* ------------------------------------------------ large-scale cross-checks at 64 bits */
static int agree_all(u64 n) { /* returns 1 if KASKADA, MR12 (12 prime bases), MR7 (Sinclair) and BPSW-strong agree */
    int a = is_prime_kaskada(n), b = is_prime_mr12(n), c = is_prime_mr7_naive(n), d = is_prime_bpsw_mont(n), e = is_prime_kaskada_d(n);
    return a == b && b == c && c == d && d == e;
}
static int scan64(void) {
    init_small_primes(MAXSP); load_table(); KDEPTH = 64;
    u64 bad = 0, tot = 0, primes = 0;
    /* (a) 2*10^8 uniformly random odd 64-bit integers, per-thread generators */
    #pragma omp parallel reduction(+:bad,tot,primes)
    {
        u64 s0 = 0x1234567ULL + 977ULL * omp_get_thread_num(), s1 = 0x9E3779B97F4A7C15ULL ^ (s0 * 0xBF58476D1CE4E5B9ULL);
        #pragma omp for schedule(static)
        for (long i = 0; i < 200000000L; i++) {
            u64 s = s0 ^ (s0 << 23); s0 = s1; u64 r = s ^ (s >> 17) ^ s1 ^ (s1 >> 26); s1 = r; u64 n = (r + s0) | 1;
            tot++; if (!agree_all(n)) { bad++; fprintf(stderr, "DISAGREE %llu\n", (unsigned long long)n); } else primes += is_prime_kaskada(n);
        }
    }
    printf("(a) random odd 64-bit: %llu numbers (%llu prime), disagreements = %llu\n", (unsigned long long)tot, (unsigned long long)primes, (unsigned long long)bad);
    /* (b) dense windows at boundaries where overflow bugs hide */
    u64 centres[] = {0xFFFFFFFFFFFFFFFFULL, 1ULL << 63, 1ULL << 32, (1ULL << 62), 0xFFFFFFFF00000000ULL};
    for (int c = 0; c < 5; c++) {
        u64 lo = centres[c] >= (1ULL << 26) + 2 ? centres[c] - (1ULL << 26) : 3; if (c == 0) lo = 0xFFFFFFFFFFFFFFFFULL - (1ULL << 27);
        u64 w = 1ULL << 27; u64 b2 = 0, pc = 0;
        #pragma omp parallel for reduction(+:b2,pc) schedule(static)
        for (long i = 0; i < (long)w; i++) { u64 n = lo + (u64)i; if (n < lo) continue; if (!agree_all(n)) b2++; else pc += is_prime_kaskada(n); }
        printf("(b) window of 2^27 consecutive integers starting at %llu: primes %llu, disagreements = %llu\n", (unsigned long long)lo, (unsigned long long)pc, (unsigned long long)b2); bad += b2;
    }
    /* (c) structured composites: squares and products of two random primes of different sizes, Carmichael numbers of Chernick form */
    u64 b3 = 0, t3 = 0;
    u64 s0 = 88172645463325252ULL; 
    for (int i = 0; i < 4000000; i++) {
        s0 ^= s0 << 13; s0 ^= s0 >> 7; s0 ^= s0 << 17; int pb = 3 + (int)(s0 % 60);
        u64 p = 0; for (;;) { s0 ^= s0 << 13; s0 ^= s0 >> 7; s0 ^= s0 << 17; p = (s0 >> (64 - pb)) | 1 | (1ULL << (pb - 1)); if (is_prime_mr12(p)) break; }
        int qb = 64 - pb - (int)(s0 % 3); if (qb < 2) qb = 2; if (qb > 64 - pb) qb = 64 - pb;
        u64 q = 0; for (;;) { s0 ^= s0 << 13; s0 ^= s0 >> 7; s0 ^= s0 << 17; q = (s0 >> (64 - qb)) | 1 | (1ULL << (qb - 1)); if (q > 1 && is_prime_mr12(q)) break; }
        u128 prod = (u128)p * q; if (prod >> 64) continue;
        u64 n = (u64)prod; t3++; if (is_prime_kaskada(n) || !agree_all(n)) b3++;
        u128 sq = (u128)p * p; if (!(sq >> 64)) { t3++; if (is_prime_kaskada((u64)sq)) b3++; }
    }
    for (u64 k = 1; k < 3000000; k++) {   /* Chernick: (6k+1)(12k+1)(18k+1) */
        u64 a = 6 * k + 1, b = 12 * k + 1, c = 18 * k + 1; u128 n = (u128)a * b; n *= c; if (n >> 64) break;
        if (is_prime_trial(a) && is_prime_trial(b) && is_prime_trial(c)) { t3++; if (is_prime_kaskada((u64)n) || !agree_all((u64)n)) b3++; }
    }
    printf("(c) structured composites (squares, semiprimes of mixed sizes, Chernick Carmichael numbers): %llu tested, wrongly accepted/disagreements = %llu\n", (unsigned long long)t3, (unsigned long long)b3);
    return (bad + b3) != 0;
}

static void usage(void) {
    fprintf(stderr, "primelab selftest | verify B [out.bin] | (more in later sections)\n");
}

int main(int argc, char **argv) {
    if (argc < 2) { usage(); return 2; }
    if (!strcmp(argv[1], "selftest")) return selftest();
    if (!strcmp(argv[1], "verify")) return verify(argc > 2 ? atoi(argv[2]) : 32, argc > 3 ? argv[3] : NULL, argc > 4 && !strcmp(argv[4], "d"));
    if (!strcmp(argv[1], "bench")) return bench(argc > 2 ? atoi(argv[2]) : 200000);
    if (!strcmp(argv[1], "scan64")) return scan64();
    if (!strcmp(argv[1], "depth")) return depth_sweep(argc > 2 ? atoi(argv[2]) : 200000);
    usage(); return 2;
}
