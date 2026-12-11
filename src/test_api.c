#include "primelab.h"

#include <stdio.h>
#include <stdlib.h>

/* Historical code is included only to reproduce both counterexamples and
 * compare exact outputs. It has separate state in this translation unit.
 */
#define is_prime_kaskada v3_f
#define is_prime_kaskada_d v3_d
#include "../history/v3/src/primelab.h"
#undef is_prime_kaskada
#undef is_prime_kaskada_d
#include "../research/verification/reference.h"

#define CHECK(condition) do { \
    if (!(condition)) { fprintf(stderr, "line %d: %s\n", __LINE__, #condition); return 1; } \
} while (0)

static int safe_error(u64 n) {
    int sentinel = 42;
    return kaskada_classify(n, KASKADA_MODE_F, &sentinel) == KASKADA_CONFIG_ERROR &&
           kaskada_classify(n, KASKADA_MODE_D, &sentinel) == KASKADA_CONFIG_ERROR &&
           sentinel == 42 && !is_prime_kaskada(n) && !is_prime_kaskada_d(n);
}

static int match(u64 n) {
    int f, d;
    return kaskada_classify(n, KASKADA_MODE_F, &f) == 0 &&
           kaskada_classify(n, KASKADA_MODE_D, &d) == 0 &&
           f == v3_f(n) && d == v3_d(n) && f == ref_prime(n) && d == f &&
           is_prime_kaskada(n) == f && is_prime_kaskada_d(n) == d;
}

int main(int argc, char **argv) {
    CHECK(argc >= 2);
    FILE *stream = fopen(argv[1], "rb");
    CHECK(stream);
    static uint32_t table[KASKADA_TABLE_WORDS];
    for (size_t i = 0; i < KASKADA_TABLE_WORDS; ++i) {
        uint32_t word = 0;
        for (int j = 0; j < 4; ++j) {
            int byte = fgetc(stream);
            CHECK(byte != EOF);
            word |= (uint32_t)byte << (8 * j);
        }
        table[i] = word;
    }
    CHECK(fgetc(stream) == EOF && !ferror(stream));
    CHECK(fclose(stream) == 0);

    init_small_primes(64);
    KDEPTH = 63;
    exc_set(table, KASKADA_TABLE_WORDS);
    CHECK(390937 == 313 * 1249 && v3_f(390937) == 1 && v3_d(390937) == 1);
    KDEPTH = 64;
    exc_set(NULL, 0);
    CHECK(514447 == 359 * 1433 && v3_f(514447) == 1 && v3_d(514447) == 1);
    printf("v3: 390937 at k=63 and 514447 without T accepted by both modes (reproduced)\n");

    CHECK(safe_error(0) && safe_error(2) && safe_error(390937) && safe_error(514447));
    unsigned bad_depths[] = {0, 1, 32, 63, 65, 512, (unsigned)-1};
    for (size_t i = 0; i < sizeof bad_depths / sizeof *bad_depths; ++i) {
        CHECK(kaskada_init(bad_depths[i], table, KASKADA_TABLE_WORDS) == KASKADA_CONFIG_ERROR);
        CHECK(safe_error(390937));
    }
    CHECK(kaskada_init(KASKADA_DEPTH, NULL, KASKADA_TABLE_WORDS) == KASKADA_CONFIG_ERROR);
    CHECK(kaskada_init(KASKADA_DEPTH, table, KASKADA_TABLE_WORDS - 1) == KASKADA_CONFIG_ERROR);
    CHECK(kaskada_init(KASKADA_DEPTH, table, KASKADA_TABLE_WORDS + 1) == KASKADA_CONFIG_ERROR);
    CHECK(kaskada_init(KASKADA_DEPTH, table, 0) == KASKADA_CONFIG_ERROR);
    CHECK(safe_error(514447));

    uint32_t saved = table[0];
    CHECK(kaskada_init(KASKADA_DEPTH, table, KASKADA_TABLE_WORDS) == 0);
    table[0] = table[1];
    CHECK(is_prime_kaskada(saved) == 0 && is_prime_kaskada_d(saved) == 0);
    table[1] = saved;
    CHECK(kaskada_init(KASKADA_DEPTH, table, KASKADA_TABLE_WORDS) == KASKADA_CONFIG_ERROR);
    CHECK(safe_error(514447));
    table[1] = table[0];
    table[0] = saved + 1;
    CHECK(table[0] < table[1]);
    CHECK(kaskada_init(KASKADA_DEPTH, table, KASKADA_TABLE_WORDS) == KASKADA_CONFIG_ERROR);
    CHECK(safe_error(514447));
    table[0] = saved;

    for (int i = 2; i < argc; ++i) {
        CHECK(kaskada_init_file(KASKADA_DEPTH, argv[1]) == 0);
        CHECK(kaskada_init_file(KASKADA_DEPTH, argv[i]) == KASKADA_CONFIG_ERROR);
        CHECK(safe_error(514447));
        printf("invalid table file %d: rejected and active configuration invalidated\n", i - 1);
    }
    CHECK(kaskada_init_file(63, argv[1]) == KASKADA_CONFIG_ERROR);
    CHECK(kaskada_init_file(KASKADA_DEPTH, NULL) == KASKADA_CONFIG_ERROR);
    CHECK(kaskada_init_file(KASKADA_DEPTH, argv[1]) == 0);
    int unchanged = 42;
    CHECK(kaskada_classify(2, (enum kaskada_mode)42, &unchanged) == KASKADA_CONFIG_ERROR);
    CHECK(unchanged == 42 && kaskada_classify(2, KASKADA_MODE_F, NULL) == KASKADA_CONFIG_ERROR);
    CHECK(is_prime_kaskada(2) == 1 && is_prime_kaskada_d(2) == 1);
    CHECK(!is_prime_kaskada(390937) && !is_prime_kaskada_d(390937));
    CHECK(!is_prime_kaskada(514447) && !is_prime_kaskada_d(514447));

    exc_set(table, KASKADA_TABLE_WORDS);
    const u64 edges[] = {0, 1, 2, 3, 4, 313, 313 * 313, 390937, 514447,
                         UINT64_C(4294967291), UINT64_C(4294967295), UINT64_C(4294967296),
                         UINT64_C(4294967297), UINT64_C(4294967311),
                         UINT64_C(18446744065119617025), UINT64_C(18446744073709551557),
                         UINT64_MAX - 1, UINT64_MAX};
    for (size_t i = 0; i < sizeof edges / sizeof *edges; ++i)
        CHECK(match(edges[i]));
    for (u64 n = 0; n < 100000; ++n)
        CHECK(match(n));
    for (size_t i = 0; i < KASKADA_TABLE_WORDS; ++i)
        CHECK(match(table[i]));
    u64 random_state = UINT64_C(20261211);
    for (size_t i = 0; i < 100000; ++i)
        CHECK(match(splitmix(&random_state)));
    puts("v3.1: invalid init is fail-closed in both modes; explicit status preserves output on error");
    puts("v3.1, v3 and independent division-based MR12 agree: 18 edges, 100000 small, 1937 T, 100000 seeded uint64");
    return 0;
}
