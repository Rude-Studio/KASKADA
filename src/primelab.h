#ifndef KASKADA_PRIMELAB_H
#define KASKADA_PRIMELAB_H

#include <stddef.h>
#include <stdint.h>

enum {
    KASKADA_DEPTH = 64,
    KASKADA_TABLE_WORDS = 1937,
    KASKADA_CONFIG_ERROR = -1,
    KASKADA_NOT_PRIME = 0,
    KASKADA_PRIME = 1
};

/* Return 0 on success or KASKADA_CONFIG_ERROR. Init retains no caller-owned pointer.
 * Every failed initialization invalidates the previous configuration.
 * Finish initialization before concurrent queries; exclude all queries
 * and other initializations while calling either initialization function.
 */
int kaskada_init(unsigned depth, const uint32_t *table, size_t count);
int kaskada_init_file(unsigned depth, const char *path);

enum kaskada_mode { KASKADA_MODE_F, KASKADA_MODE_D };

/* Return 0 and write a Boolean, or return KASKADA_CONFIG_ERROR without writing. */
int kaskada_classify(uint64_t n, enum kaskada_mode mode, int *out);

/* Boolean convenience functions. Invalid configuration cannot accept an input.
 * Use kaskada_classify if the caller needs to distinguish an invalid configuration.
 */
int is_prime_kaskada(uint64_t n);
int is_prime_kaskada_d(uint64_t n);

#endif
