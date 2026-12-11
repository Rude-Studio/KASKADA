/* Validate the return-code distinction of the exact GMP loaded for v3. */
#include <gmp.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    _Static_assert(ULONG_MAX == 18446744073709551615UL, "requires LP64");
    const unsigned long n[] = {4294967291UL, 281474976710597UL, 18446744073709551557UL,
                               18446744073709551615UL, 3825123056546413051UL};
    const int want[] = {2, 2, 1, 0, 0};
    mpz_t z;
    mpz_init(z);
    printf("loaded GMP=%s\n", gmp_version);
    for (size_t i = 0; i < sizeof n / sizeof *n; ++i) {
        mpz_set_ui(z, n[i]);
        int r25 = mpz_probab_prime_p(z, 25);
        int r50 = mpz_probab_prime_p(z, 50);
        printf("%lu reps=25:%d reps=50:%d\n", n[i], r25, r50);
        if (r25 != want[i] || r50 != want[i]) {
            mpz_clear(z);
            return EXIT_FAILURE;
        }
    }
    mpz_clear(z);
    return EXIT_SUCCESS;
}
