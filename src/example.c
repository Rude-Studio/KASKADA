#include "primelab.h"

#include <errno.h>
#include <inttypes.h>
#include <stdio.h>

int main(int argc, char **argv) {
    if (argc != 3 || argv[2][0] < '0' || argv[2][0] > '9') {
        fprintf(stderr, "usage: %s exc32.bin UINT64\n", argv[0]);
        return 2;
    }
    char *end;
    errno = 0;
    uintmax_t input = strtoumax(argv[2], &end, 10);
    if (errno || *end || input > UINT64_MAX) {
        fprintf(stderr, "invalid uint64 value\n");
        return 2;
    }
    if (kaskada_init_file(KASKADA_DEPTH, argv[1]) != 0) {
        fprintf(stderr, "configuration error: expected the canonical little-endian exc32.bin\n");
        return 2;
    }
    int f, d;
    if (kaskada_classify((uint64_t)input, KASKADA_MODE_F, &f) != 0 ||
        kaskada_classify((uint64_t)input, KASKADA_MODE_D, &d) != 0)
        return 2;
    printf("F: %s; D: %s\n", f == KASKADA_PRIME ? "prime" : "not prime",
           d == KASKADA_PRIME ? "prime" : "not prime");
    return 0;
}
