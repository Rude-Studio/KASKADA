/* Arithmetic stage of reproduce_fg.py, based on the v3 independent cross-check.
 * The runner verifies the exact ZIP and text before invoking this program.
 * This stage reports classification counters and returns nonzero on any failure.
 */
#include <inttypes.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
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
    U64 inv2 = n / 2 + 1, Pm = P % n, Dm = D % n, U = 1, V = Pm;
    for (int i = 62 - __builtin_clzll(d); i >= 0; i--) {
        U64 U2 = mm(U, V, n), V2 = subm(mm(V, V, n), 2 % n, n); U = U2; V = V2;
        if ((d >> i) & 1) { U64 Un = mm(addm(mm(Pm, U, n), V, n), inv2, n); U64 Vn = mm(addm(mm(Dm, U, n), mm(Pm, V, n), n), inv2, n); U = Un; V = Vn; }
    }
    if (U == 0 && (V == 2 || V == n - 2)) return 1;
    for (int r = 0; r < s - 1; r++) { if (V == 0) return 1; V = subm(mm(V, V, n), 2, n); }
    return 0;
}
enum { EXPECTED_ENTRIES = 31894014, EXPECTED_LOW = 2314 };
static const U64 EXPECTED_FIRST = UINT64_C(2047);
static const U64 EXPECTED_LAST = UINT64_C(18446744066047760377);

/* Require 1–20 unsigned decimal digits and a complete LF or CRLF line. */
static int parse_row(char *line, size_t capacity, U64 *value) {
    char *end = memchr(line, '\n', capacity);
    if (!end)
        return 0;
    if (end > line && end[-1] == '\r')
        --end;
    if (end == line || end - line > 20 || line[0] == '0')
        return 0;
    U64 n = 0;
    for (const char *digit = line; digit < end; ++digit) {
        if (*digit < '0' || *digit > '9')
            return 0;
        unsigned d = (unsigned)(*digit - '0');
        if (n > (UINT64_MAX - d) / 10)
            return 0;
        n = n * 10 + d;
    }
    *value = n;
    return 1;
}

static int read_rows(U64 *values) {
    U64 previous = 0;
    size_t count = 0;
    char line[24];
    for (;;) {
        memset(line, 0, sizeof line);
        if (!fgets(line, sizeof line, stdin))
            break;
        U64 n;
        if (!parse_row(line, sizeof line, &n)) {
            fprintf(stderr, "malformed decimal record at row %zu\n", count + 1);
            return 0;
        }
        if (count == EXPECTED_ENTRIES || n <= previous || n <= 2 || !(n & 1)) {
            fprintf(stderr, "unexpected count, range, parity or order at row %zu\n", count + 1);
            return 0;
        }
        values[count++] = n;
        previous = n;
    }
    if (ferror(stdin)) {
        perror("reading pseudoprime list");
        return 0;
    }
    if (count != EXPECTED_ENTRIES || values[0] != EXPECTED_FIRST || previous != EXPECTED_LAST) {
        fprintf(stderr, "unexpected entry count or endpoints: %zu records\n", count);
        return 0;
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: fg_crosscheck exc32.bin < list.txt (use reproduce_fg.py)\n");
        return 2;
    }
    if (kaskada_init_file(KASKADA_DEPTH, argv[1]) != 0) {
        fprintf(stderr, "invalid canonical exception table\n");
        return 2;
    }
    U64 *values = malloc((size_t)EXPECTED_ENTRIES * sizeof *values);
    if (!values) {
        perror("allocating pseudoprime list");
        return 2;
    }
    if (!read_rows(values)) {
        free(values);
        return 2;
    }

    U64 sanity_parameter;
    int own_ok = xsl(UINT64_C(1000000007), &sanity_parameter) == 1 &&
                 xsl(UINT64_C(18446744073709551557), &sanity_parameter) == 1 &&
                 xsl(UINT64_C(4294967311), &sanity_parameter) == 1;
    U64 not_sprp2 = 0, not_shown_composite = 0, kas_f = 0, kas_d = 0, xsl_pass = 0;
    U64 xsl_noparam = 0, below32 = 0, squares = 0, max_p = 0, differences = 0, errors = 0;
    const U64 bases[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    #pragma omp parallel for schedule(dynamic, 4096) \
        reduction(+:not_sprp2,not_shown_composite,kas_f,kas_d,xsl_pass,xsl_noparam,below32,squares,differences,errors) \
        reduction(max:max_p)
    for (size_t i = 0; i < EXPECTED_ENTRIES; ++i) {
        U64 n = values[i];
        below32 += n < (UINT64_C(1) << 32);
        int base2_ok = sprp(n, 2);
        not_sprp2 += !base2_ok;
        int composite = !base2_ok;
        for (size_t j = 1; j < sizeof bases / sizeof *bases && !composite; ++j)
            composite = !sprp(n, bases[j]);
        not_shown_composite += !composite;

        /* Correct the approximate square root before exact multiplication. */
        U64 root = (U64)sqrtl((long double)n);
        while ((U128)root * root > n)
            --root;
        while ((U128)(root + 1) * (root + 1) <= n)
            ++root;
        if (root * root == n) {
            ++squares;
        } else {
            U64 parameter;
            int result = xsl(n, &parameter);
            xsl_pass += result == 1;
            xsl_noparam += result == -1;
            if (parameter > max_p)
                max_p = parameter;
        }
        int f, d;
        if (kaskada_classify(n, KASKADA_MODE_F, &f) != 0 ||
            kaskada_classify(n, KASKADA_MODE_D, &d) != 0) {
            ++errors;
            continue;
        }
        kas_f += f == KASKADA_PRIME;
        kas_d += d == KASKADA_PRIME;
        differences += f != d;
    }
    free(values);

    printf("entries=%d first=%" PRIu64 " last=%" PRIu64 " below_2^32=%" PRIu64 " T=%d\n",
           EXPECTED_ENTRIES, EXPECTED_FIRST, EXPECTED_LAST, below32, KASKADA_TABLE_WORDS);
    printf("own_mr2_failures=%" PRIu64 " without_mr12_witness=%" PRIu64 " perfect_squares=%" PRIu64 "\n",
           not_sprp2, not_shown_composite, squares);
    printf("own_lucas_accepts=%" PRIu64 " no_lucas_parameter=%" PRIu64 " max_P=%" PRIu64 " sanity=%s\n",
           xsl_pass, xsl_noparam, max_p, own_ok ? "ok" : "FAIL");
    printf("F_accepted=%" PRIu64 " D_accepted=%" PRIu64 " F_D_differences=%" PRIu64 " config_errors=%" PRIu64 "\n",
           kas_f, kas_d, differences, errors);
    int fail = below32 != EXPECTED_LOW || squares != 2 || max_p != 101 || !own_ok ||
               not_sprp2 || not_shown_composite || xsl_pass || xsl_noparam ||
               kas_f || kas_d || differences || errors;
    if (fflush(stdout) != 0)
        return 2;
    return fail ? 1 : 0;
}
