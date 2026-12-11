/* A fresh process loads just one FLINT library. All three builds use this driver. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static void check(int ok, const char *why) {
    if (!ok) {
        fprintf(stderr, "%s\n", why);
        exit(2);
    }
}

static uint64_t ticks(clockid_t type) {
    struct timespec time;
    check(clock_gettime(type, &time) == 0, "clock_gettime failed");
    return (uint64_t)time.tv_sec * 1000000000 + time.tv_nsec;
}

int main(int argc, char **argv) {
    check(argc == 4, "usage: matched LIBFLINT CORPUS N");
    void *lib = dlopen(argv[1], RTLD_NOW | RTLD_LOCAL);
    if (!lib) check(0, dlerror());
    int (*is_prime)(unsigned long) = (int (*)(unsigned long))dlsym(lib, "n_is_prime");
    const char *version = dlsym(lib, "flint_version");
    check(is_prime != NULL && version != NULL, "FLINT symbol unavailable");
    _Static_assert(sizeof(unsigned long) == 8, "LP64 required");

    size_t n = strtoul(argv[3], NULL, 10);
    check(n && n <= 10000000, "invalid N");
    uint64_t *values = malloc(n * sizeof *values);
    uint8_t *truth = malloc(n), *got = malloc(n);
    uint64_t warm[1024];
    check(values && truth && got, "allocation failed");
    FILE *f = fopen(argv[2], "rb");
    check(f != NULL, "cannot open corpus");
    check(fread(values, sizeof *values, n, f) == n && fread(truth, 1, n, f) == n &&
          fread(warm, sizeof *warm, 1024, f) == 1024 && fgetc(f) == EOF && !ferror(f),
          "unexpected corpus format");
    fclose(f);

    unsigned warm_count = 0;
    for (size_t i = 0; i < 1024; ++i) warm_count += is_prime(warm[i]) != 0;
    uint64_t cpu = ticks(CLOCK_THREAD_CPUTIME_ID);
    uint64_t wall = ticks(CLOCK_MONOTONIC_RAW);
    for (size_t i = 0; i < n; ++i) got[i] = is_prime(values[i]) != 0;
    uint64_t wall_ns = ticks(CLOCK_MONOTONIC_RAW) - wall;
    uint64_t cpu_ns = ticks(CLOCK_THREAD_CPUTIME_ID) - cpu;
    size_t wrong = 0;
    for (size_t i = 0; i < n; ++i) {
        if (got[i] == truth[i]) continue;
        if (wrong < 16) fprintf(stderr, "mismatch at %zu: %" PRIu64 "\n", i, values[i]);
        ++wrong;
    }
    printf("%s,%" PRIu64 ",%" PRIu64 ",%zu,%u\n", version, wall_ns, cpu_ns, wrong, warm_count);
    dlclose(lib);
    free(got);
    free(truth);
    free(values);
    return wrong != 0;
}
