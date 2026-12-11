#include <inttypes.h>
#include <stdio.h>
#include "primelab.h"

int main(void) {
    u64 n;
    while (scanf("%" SCNu64, &n) == 1) {
        if (n <= 1000000 || !(n & 1)) return 2;
        u64 root = isqrt64(n);
        mont_t m;
        mont_init(&m, n);
        printf("%d\n", root * root == n ? 0 : extra_strong_lucas_mont(&m));
    }
    return ferror(stdin);
}
