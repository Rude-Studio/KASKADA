#ifndef V3_REFERENCE_H
#define V3_REFERENCE_H
#include <stdint.h>

typedef uint64_t word;

/* Independent arithmetic: native wide division, left-to-right powering.
 * Sorenson–Webster bounds the first-12-prime-base test above UINT64_MAX. */
static inline word ref_mul(word a, word b, word n) {
    return (__uint128_t)a * b % n;
}

static inline int ref_mr(word n, word a) {
    word d = n - 1;
    unsigned s = __builtin_ctzll(d);
    d >>= s;
    word x = 1;
    for (int bit = 63 - __builtin_clzll(d); bit >= 0; --bit) {
        x = ref_mul(x, x, n);
        if ((d >> bit) & 1) x = ref_mul(x, a, n);
    }
    if (x == 1 || x == n - 1) return 1;
    for (unsigned r = 1; r < s; ++r) {
        x = ref_mul(x, x, n);
        if (x == n - 1) return 1;
        if (x == 1) return 0;
    }
    return 0;
}

static inline int ref_prime(word n) {
    static const word bases[] = {2,3,5,7,11,13,17,19,23,29,31,37};
    if (n < 2) return 0;
    for (unsigned i = 0; i < sizeof bases / sizeof *bases; ++i)
        if (!(n % bases[i])) return n == bases[i];
    for (unsigned i = 0; i < sizeof bases / sizeof *bases; ++i)
        if (!ref_mr(n, bases[i])) return 0;
    return 1;
}

static inline word splitmix(word *state) {
    word z = (*state += UINT64_C(0x9e3779b97f4a7c15));
    z = (z ^ (z >> 30)) * UINT64_C(0xbf58476d1ce4e5b9);
    z = (z ^ (z >> 27)) * UINT64_C(0x94d049bb133111eb);
    return z ^ (z >> 31);
}
#endif
