#include "primelab.h"

#include <stdio.h>

/* Use the exact v3 arithmetic and cascade in one implementation unit. */
#define is_prime_kaskada reference_f
#define is_prime_kaskada_d reference_d
#include "../history/v3/src/primelab.h"
#undef is_prime_kaskada
#undef is_prime_kaskada_d

static const uint32_t canonical_table[] = {
#include "exc32.inc"
};
_Static_assert(sizeof canonical_table / sizeof *canonical_table == KASKADA_TABLE_WORDS,
               "wrong canonical table size");

static int ready;

int kaskada_init(unsigned depth, const uint32_t *table, size_t count) {
    ready = 0;
    if (depth != KASKADA_DEPTH || !table || count != KASKADA_TABLE_WORDS)
        return KASKADA_CONFIG_ERROR;
    if (memcmp(table, canonical_table, sizeof canonical_table) != 0)
        return KASKADA_CONFIG_ERROR;

    init_small_primes(KASKADA_DEPTH);
    /* The canonical copy has static lifetime and cannot be changed by callers. */
    exc_set(canonical_table, KASKADA_TABLE_WORDS);
    ready = 1;
    return 0;
}

int kaskada_init_file(unsigned depth, const char *path) {
    uint32_t table[KASKADA_TABLE_WORDS];
    unsigned char bytes[4];
    ready = 0;
    if (depth != KASKADA_DEPTH || !path)
        return KASKADA_CONFIG_ERROR;

    FILE *stream = fopen(path, "rb");
    if (!stream)
        return KASKADA_CONFIG_ERROR;

    size_t count = 0;
    while (count < KASKADA_TABLE_WORDS && fread(bytes, 1, sizeof bytes, stream) == sizeof bytes) {
        table[count++] = (uint32_t)bytes[0] | ((uint32_t)bytes[1] << 8) |
                         ((uint32_t)bytes[2] << 16) | ((uint32_t)bytes[3] << 24);
    }
    int valid_end = count == KASKADA_TABLE_WORDS && fgetc(stream) == EOF && !ferror(stream);
    int close_status = fclose(stream);
    if (!valid_end || close_status != 0)
        return KASKADA_CONFIG_ERROR;

    return kaskada_init(depth, table, count);
}

int kaskada_classify(uint64_t n, enum kaskada_mode mode, int *out) {
    if (!ready || !out || (mode != KASKADA_MODE_F && mode != KASKADA_MODE_D))
        return KASKADA_CONFIG_ERROR;
    *out = mode == KASKADA_MODE_F ? reference_f(n) : reference_d(n);
    return 0;
}

int is_prime_kaskada(uint64_t n) {
    int result = KASKADA_NOT_PRIME;
    kaskada_classify(n, KASKADA_MODE_F, &result);
    return result;
}

int is_prime_kaskada_d(uint64_t n) {
    int result = KASKADA_NOT_PRIME;
    kaskada_classify(n, KASKADA_MODE_D, &result);
    return result;
}
