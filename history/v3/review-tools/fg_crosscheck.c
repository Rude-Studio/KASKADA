/* fg_crosscheck.c -- Claude's independent cross-check of the Feitsma-Galway scan (v3 review of task f64).
 *
 * Reads the decimal list of base-2 strong pseudoprimes below 2^64 from stdin (one per line, CRLF allowed),
 * e.g.  unzip -p 2-SPRP-2-to-64.zip | ./fg_crosscheck history/v2/supplement/work/exp/exc32.bin
 * Written independently of research/verification/scan.c. Own arithmetic: plain unsigned __int128 '%'
 * (no Montgomery), own strong test, own extra-strong Lucas (U,V recurrences, P = 3,4,5,...).
 * For every entry: strictly increasing, odd, passes own base-2 strong test, is shown composite by own
 * Miller-Rabin with the first 12 primes (deterministic below 3.18e23, Sorenson-Webster), result of own
 * extra-strong Lucas, and the verdicts of the unmodified KASKADA F and D (primelab.h, object under test).
 * Build: gcc -O2 -march=native -fopenmp -I history/v2/supplement/work/src -o fg_crosscheck fg_crosscheck.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <omp.h>
#include "primelab.h"

typedef unsigned __int128 U128; typedef uint64_t U64;
static inline U64 mm(U64 a, U64 b, U64 n) { return (U64)(((U128)a * b) % n); }
static U64 pw(U64 a, U64 e, U64 n) { U64 r = 1 % n; a %= n; while (e) { if (e & 1) r = mm(r, a, n); a = mm(a, a, n); e >>= 1; } return r; }
static int sprp(U64 n, U64 a) {                       /* n odd > 2 */
    a %= n; if (a == 0) return 1;
    U64 d = n - 1; int s = 0; while (!(d & 1)) { d >>= 1; s++; }
    U64 x = pw(a, d, n); if (x == 1 || x == n - 1) return 1;
    for (int r = 1; r < s; r++) { x = mm(x, x, n); if (x == n - 1) return 1; }
    return 0;
}
static int my_jacobi(U64 a, U64 n) { int t = 1; a %= n;
    while (a) { while (!(a & 1)) { a >>= 1; U64 r = n & 7; if (r == 3 || r == 5) t = -t; }
                U64 tmp = a; a = n; n = tmp; if ((a & 3) == 3 && (n & 3) == 3) t = -t; a %= n; }
    return n == 1 ? t : 0; }
static inline U64 addm(U64 a, U64 b, U64 n) { U128 s = (U128)a + b; return (U64)(s >= n ? s - n : s); }
static inline U64 subm(U64 a, U64 b, U64 n) { return a >= b ? a - b : (U64)((U128)a + n - b); }
/* extra-strong Lucas with Q = 1: returns 1 (passes), 0 (fails), -1 (no P <= 100000 or n | Delta).
 * U_{2k} = U_k V_k, V_{2k} = V_k^2 - 2, U_{k+1} = (P U_k + V_k)/2, V_{k+1} = (D U_k + P V_k)/2 */
static int xsl(U64 n, U64 *Pout) {
    U64 P = 3, D = 0; int j = 0;
    for (; P <= 100000; P++) { D = P * P - 4; j = my_jacobi(D, n); if (j != 1) break; }
    *Pout = P; if (P > 100000) return -1;
    if (j == 0) return (D % n == 0) ? -1 : 0;          /* proper factor gcd(D, n) */
    U64 d = n / 2 + 1; int s = 0;                       /* n + 1 = 2^s d without overflow (n odd) */
    while (!(d & 1)) { d >>= 1; s++; } s++;
    U64 inv2 = (n + 1) / 2, Pm = P % n, Dm = D % n, U = 1, V = Pm;
    for (int i = 62 - __builtin_clzll(d) + 1 - 1; i >= 0; i--) {
        U64 U2 = mm(U, V, n), V2 = subm(mm(V, V, n), 2 % n, n); U = U2; V = V2;
        if ((d >> i) & 1) { U64 Un = mm(addm(mm(Pm, U, n), V, n), inv2, n); U64 Vn = mm(addm(mm(Dm, U, n), mm(Pm, V, n), n), inv2, n); U = Un; V = Vn; }
    }
    if (U == 0 && (V == 2 || V == n - 2)) return 1;
    for (int r = 0; r < s - 1; r++) { if (V == 0) return 1; V = subm(mm(V, V, n), 2, n); }
    return 0;
}
static uint32_t TAB[4096]; static int NTAB;

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: fg_crosscheck exc32.bin < list.txt\n"); return 2; }
    FILE *h = fopen(argv[1], "rb"); if (!h) { perror(argv[1]); return 2; }
    NTAB = (int)fread(TAB, 4, 4096, h); fclose(h);
    init_small_primes(64); exc_set(TAB, NTAB);
    size_t cap = 1 << 25, N = 0; U64 *v = malloc(cap * 8); char line[64]; U64 prev = 0; long bad_order = 0, bad_parse = 0;
    while (fgets(line, sizeof line, stdin)) {
        char *e; if (line[0] < '0' || line[0] > '9') { if (line[0] != '\r' && line[0] != '\n') bad_parse++; continue; }
        unsigned long long x = strtoull(line, &e, 10); if (*e != '\r' && *e != '\n' && *e != 0) bad_parse++;
        if (N && x <= prev) { bad_order++; } prev = x;
        if (N == cap) { cap *= 2; v = realloc(v, cap * 8); } v[N++] = x;
    }
    /* sanity of own Lucas on known primes: must pass */
    U64 Pq; int own_ok = xsl(1000000007ULL, &Pq) == 1 && xsl(18446744073709551557ULL, &Pq) == 1 && xsl(4294967311ULL, &Pq) == 1;
    long even = 0, not_sprp2 = 0, not_shown_composite = 0, kasF = 0, kasD = 0, xsl_pass = 0, xsl_noparam = 0, below32 = 0, squares = 0;
    U64 maxP = 0;
    const U64 B[12] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    #pragma omp parallel for schedule(dynamic, 4096) reduction(+:even,not_sprp2,not_shown_composite,kasF,kasD,xsl_pass,xsl_noparam,below32,squares) reduction(max:maxP)
    for (size_t i = 0; i < N; i++) {
        U64 n = v[i];
        if (!(n & 1)) { even++; continue; }
        if (n < (1ULL << 32)) below32++;
        if (!sprp(n, 2)) not_sprp2++;
        int comp = 0; for (int k = 0; k < 12; k++) if (!sprp(n, B[k])) { comp = 1; break; }
        if (!comp) not_shown_composite++;
        U64 r = isqrt64(n); if (r * r == n) squares++;
        else { U64 P; int x = xsl(n, &P); if (x == 1) xsl_pass++; if (x == -1) xsl_noparam++; if (P > maxP) maxP = P; }
        kasF += is_prime_kaskada(n); kasD += is_prime_kaskada_d(n);
    }
    printf("entries=%zu parse_errors=%ld order_violations=%ld first=%llu last=%llu below_2^32=%ld even=%ld\n",
           N, bad_parse, bad_order, N ? (unsigned long long)v[0] : 0ULL, N ? (unsigned long long)v[N - 1] : 0ULL, below32, even);
    printf("own base-2 strong test failures=%ld  not shown composite by own MR(12 bases)=%ld  perfect squares=%ld\n", not_sprp2, not_shown_composite, squares);
    printf("own extra-strong Lucas (P=3,4,..): passes=%ld no-parameter=%ld max P=%llu  sanity on 3 primes=%s\n", xsl_pass, xsl_noparam, (unsigned long long)maxP, own_ok ? "ok" : "FAIL");
    printf("KASKADA F accepted=%ld  KASKADA D accepted=%ld  exception table entries loaded=%d\n", kasF, kasD, NTAB);
    int fail = bad_parse || bad_order || even || not_sprp2 || not_shown_composite || kasF || kasD || !own_ok;
    printf("verdict=%s\n", fail ? "FAIL" : "PASS");
    return fail;
}
