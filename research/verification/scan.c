/* Compile against the unchanged v2 primelab.h. Read the verified text from stdin. */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include "primelab.h"
#include "reference.h"

static uint32_t exceptions[1937];

static int initialize(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) return 0;
    for (unsigned i = 0; i < sizeof exceptions / sizeof *exceptions; ++i) {
        unsigned char bytes[4];
        if (fread(bytes, 1, 4, f) != 4) {
            fclose(f);
            return 0;
        }
        exceptions[i] = (uint32_t)bytes[3] << 24 | (uint32_t)bytes[2] << 16 |
                        (uint32_t)bytes[1] << 8 | bytes[0];
        if (i && exceptions[i] <= exceptions[i - 1]) {
            fclose(f);
            return 0;
        }
    }
    int ok = fgetc(f) == EOF && !ferror(f);
    fclose(f);
    init_small_primes(MAXSP);
    exc_set(exceptions, sizeof exceptions / sizeof *exceptions);
    return ok;
}

static int arithmetic(void) {
    word state = UINT64_C(0x543a43bfcdf18253);
    const word edge[] = {3,5,313,UINT64_C(0xffffffff),UINT64_C(0x100000001),
                         UINT64_C(0x7fffffffffffffff),UINT64_C(0x8000000000000001),
                         UINT64_MAX-2,UINT64_MAX};
    for (unsigned i = 0; i < 250000; ++i) {
        unsigned k = i % (sizeof edge / sizeof *edge);
        word n = (i % 2) ? edge[k] : (splitmix(&state) | 3);
        word a = i % 3 ? splitmix(&state) % n : n - 1;
        word b = i % 5 ? splitmix(&state) % n : n - 1;
        mont_t m;
        mont_init(&m, n);
        word r = mmul(a, b, &m);
        u128 sum = (u128)a + b;
        word square = isqrt64(n);
        if (r >= n || ref_mul(r, m.r1, n) != ref_mul(a, b, n) ||
            m.r1 != ((u128)1 << 64) % n || n * m.ninv != 1 ||
            mont_r2(&m) != ref_mul(m.r1, m.r1, n) ||
            madd(a, b, n) != sum % n || msub(a, b, n) != ((u128)a + n - b) % n ||
            ref_mul(half_mod(a, n), 2, n) != a || (u128)square * square > n ||
            (u128)(square + 1) * (square + 1) <= n || mr_base2(&m) != ref_mr(n, 2)) {
            fprintf(stderr, "arithmetic mismatch at %" PRIu64 " (trial %u)\n", n, i);
            return 0;
        }
        unsigned j = i % MAXSP;
        if ((a * SPINV[j] <= SPLIM[j]) != (a % SP[j] == 0)) return 0;
    }
    return 1;
}

static int compare_modes(word n) {
    int want = ref_prime(n);
    if (is_prime_kaskada(n) == want && is_prime_kaskada_d(n) == want) return 1;
    fprintf(stderr, "boundary mismatch at %" PRIu64 "\n", n);
    return 0;
}

static int boundaries(void) {
    const word edges[] = {0, 313, 313 * 313, 317 * 317, UINT64_C(1)<<32,
        UINT64_C(1)<<62, UINT64_C(1)<<63, UINT64_MAX - UINT32_MAX, UINT64_MAX};
    for (size_t j = 0; j < sizeof edges / sizeof *edges; ++j) {
        word edge = edges[j];
        word first = edge > 2048 ? edge - 2048 : 0;
        word last = edge < UINT64_MAX - 2048 ? edge + 2048 : UINT64_MAX;
        for (word n = first;; ++n) {
            if (!compare_modes(n)) return 0;
            if (n == last) break;
        }
    }
    for (word j = UINT32_MAX - 4095; j <= UINT32_MAX; ++j)
        if (!compare_modes(j*j-1) || !compare_modes(j*j) || !compare_modes(j*j+1)) return 0;
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 2 || !initialize(argv[1])) {
        fprintf(stderr, "usage: scan PATH_TO_EXC32_BIN < verified-list.txt\n");
        return 2;
    }
    if (!arithmetic() || !boundaries()) return 1;
    char line[64];
    word previous = 0, rows = 0, low = 0, low_surviving = 0, high_lucas = 0,
         high_square = 0, fallback = 0, f_pass = 0, d_pass = 0, ref_errors = 0;
    while (fgets(line, sizeof line, stdin)) {
        char *end;
        errno = 0;
        word n = strtoull(line, &end, 10);
        if (*end == '\r') ++end;
        if (errno || *end != '\n' || end[1] || line[0] < '1' || line[0] > '9' ||
            n <= previous || n < 3 || !(n & 1)) {
            fprintf(stderr, "invalid line after %" PRIu64 " rows\n", rows);
            return 2;
        }
        previous = n;
        ++rows;
        if (!ref_mr(n, 2) || ref_prime(n)) {
            ++ref_errors;
            fprintf(stderr, "unexpected reference status: %" PRIu64 "\n", n);
        }
        int f_passed = is_prime_kaskada(n);
        int d_passed = is_prime_kaskada_d(n);
        if (f_passed || d_passed)
            fprintf(stderr, "accepted: value=%" PRIu64 " F=%d D=%d\n", n, f_passed, d_passed);
        f_pass += f_passed;
        d_pass += d_passed;
        if (n < (UINT64_C(1)<<32)) {
            ++low;
            if (!cascade_hit(n)) {
                if (low_surviving >= sizeof exceptions / sizeof *exceptions ||
                    exceptions[low_surviving] != n) {
                    fprintf(stderr, "exception table mismatch at %" PRIu64 "\n", n);
                    return 1;
                }
                ++low_surviving;
            }
        } else if (!cascade_hit(n)) {
            word root = isqrt64(n);
            if (root * root == n) ++high_square;
            else {
                mont_t m;
                mont_init(&m, n);
                high_lucas++;
                fallback += extra_strong_lucas_mont(&m) == LUCAS_NOPARAM;
            }
        }
        if (rows % 1000000 == 0) fprintf(stderr, "scanned %" PRIu64 "\n", rows);
    }
    printf("{\n"
           "  \"rows\": %" PRIu64 ",\n"
           "  \"last\": \"%" PRIu64 "\",\n"
           "  \"below_2_32\": %" PRIu64 ",\n"
           "  \"exception_table_entries\": %" PRIu64 ",\n"
           "  \"high_lucas_inputs\": %" PRIu64 ",\n"
           "  \"high_square_inputs\": %" PRIu64 ",\n"
           "  \"high_lucas_fallback\": %" PRIu64 ",\n"
           "  \"accepted_f\": %" PRIu64 ",\n"
           "  \"accepted_d\": %" PRIu64 ",\n"
           "  \"reference_errors\": %" PRIu64 ",\n"
           "  \"arithmetic_trials\": 250000,\n"
           "  \"boundary_and_square_checks\": true\n}\n",
           rows, previous, low, low_surviving, high_lucas, high_square, fallback,
           f_pass, d_pass, ref_errors);
    return ferror(stdin) || rows != 31894014 || low_surviving != 1937 ||
           f_pass || d_pass || ref_errors;
}
