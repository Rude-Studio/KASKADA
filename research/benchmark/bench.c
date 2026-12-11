/* One pinned worker, generated native uint64_t inputs, validation after timing. */
#define _GNU_SOURCE
#include <errno.h>
#include <inttypes.h>
#include <limits.h>
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <time.h>

#define jacobi kaskada_jacobi
#include "primelab.h"
#undef jacobi
#include "reference.h"
#include <gmp.h>
#include <pari/pari.h>

/* Stable exported word functions. Dynamic version is provided by libflint. */
extern int n_is_prime(unsigned long);
extern int n_is_probabprime(unsigned long);
extern const char flint_version[];

_Static_assert(ULONG_MAX == UINT64_MAX, "uint64 unsigned long required");

enum { KD, KF, FL, FLP, G25, G50, PARIP, PARID, METHODS };
static const char *names[METHODS] = {"D","F","FLINT_prime","FLINT_legacy","GMP25",
                                   "GMP50","PARI_pseudo","PARI_prime"};
static const char *sets[] = {"rand32","rand48","rand64","prime32","prime48","prime64",
                             "semi31x32","no_factor_le_313"};
static const unsigned balanced[METHODS] = {0, 1, 7, 2, 6, 3, 5, 4};
static uint32_t table[1937];
static uint64_t run_seed;
static volatile unsigned warm_sink;

static void check(int condition, const char *message) {
    if (!condition) {
        fprintf(stderr, "%s\n", message);
        exit(2);
    }
}

static uint64_t ticks(clockid_t clock) {
    struct timespec time;
    check(clock_gettime(clock, &time) == 0, "clock_gettime failed");
    return (uint64_t)time.tv_sec * 1000000000 + time.tv_nsec;
}

static uint64_t random_odd(word *state, int bits) {
    uint64_t mask = UINT64_MAX >> (64 - bits);
    return (splitmix(state) & mask) | (UINT64_C(1) << (bits - 1)) | 1;
}

static uint64_t random_prime(word *state, int bits) {
    for (;;) {
        uint64_t n = random_odd(state, bits);
        if (n_is_prime(n)) return n;
    }
}

static int not_sieved(uint64_t n) {
    for (unsigned j = 0; j < 64; ++j)
        if (!(n % SP[j])) return 0;
    return 1;
}

static void generate(uint64_t *v, size_t count, unsigned set, word seed) {
    const int bits[] = {32,48,64};
    for (size_t i = 0; i < count; ++i) {
        if (set < 3) v[i] = random_odd(&seed, bits[set]);
        else if (set < 6) v[i] = random_prime(&seed, bits[set - 3]);
        else if (set == 6) {
            uint64_t p = random_prime(&seed, 31);
            v[i] = p * random_prime(&seed, 32);
        } else {
            do v[i] = random_odd(&seed, 64); while (!not_sieved(v[i]));
        }
    }
}

static long pari_pseudo(GEN n) {
    return ispseudoprime(n, 0);
}

static void evaluate(unsigned alg, int e2e, size_t n, const uint64_t *values,
                     mpz_t *mpz_inputs, GEN *pari_inputs, uint8_t *outputs) {
    switch (alg) {
    case KD:
        for (size_t i = 0; i < n; ++i) outputs[i] = is_prime_kaskada_d(values[i]);
        break;
    case KF:
        for (size_t i = 0; i < n; ++i) outputs[i] = is_prime_kaskada(values[i]);
        break;
    case FL:
        for (size_t i = 0; i < n; ++i) outputs[i] = n_is_prime(values[i]) != 0;
        break;
    case FLP:
        for (size_t i = 0; i < n; ++i) outputs[i] = n_is_probabprime(values[i]) != 0;
        break;
    case G25:
    case G50: {
        int reps = alg == G25 ? 25 : 50;
        if (e2e) {
            mpz_t z;
            mpz_init(z);
            for (size_t i = 0; i < n; ++i) {
                mpz_set_ui(z, values[i]);
                outputs[i] = mpz_probab_prime_p(z, reps) != 0;
            }
            mpz_clear(z);
        } else {
            for (size_t i = 0; i < n; ++i)
                outputs[i] = mpz_probab_prime_p(mpz_inputs[i], reps) != 0;
        }
        break;
    }
    case PARIP:
    case PARID: {
        long (*test)(GEN) = alg == PARIP ? pari_pseudo : isprime;
        for (size_t i = 0; i < n; ++i) {
            pari_sp saved = avma;
            GEN value = e2e ? utoipos(values[i]) : pari_inputs[i];
            outputs[i] = test(value) != 0;
            avma = saved;
        }
        break;
    }
    }
}

static long frequency(void) {
    char path[160];
    snprintf(path, sizeof path, "/sys/devices/system/cpu/cpu%d/cpufreq/scaling_cur_freq",
             sched_getcpu());
    FILE *f = fopen(path, "r");
    long khz = 0;
    if (f) {
        if (fscanf(f, "%ld", &khz) != 1) khz = 0;
        fclose(f);
    }
    return khz;
}

static void measure(const char *protocol, int repetition, unsigned set, unsigned position,
                    unsigned alg, int e2e, size_t n, const uint64_t *values,
                    mpz_t *mpz_inputs, GEN *pari_inputs, uint8_t *outputs, const uint8_t *oracle) {
    long khz_start = frequency();
    uint64_t cpu_start = ticks(CLOCK_THREAD_CPUTIME_ID);
    uint64_t start = ticks(CLOCK_MONOTONIC_RAW);
    evaluate(alg, e2e, n, values, mpz_inputs, pari_inputs, outputs);
    uint64_t elapsed = ticks(CLOCK_MONOTONIC_RAW) - start;
    uint64_t cpu = ticks(CLOCK_THREAD_CPUTIME_ID) - cpu_start;
    long khz_end = frequency();
    double load[3] = {0};
    getloadavg(load, 3);
    size_t accepted = 0, errors = 0;
    for (size_t i = 0; i < n; ++i) {
        accepted += outputs[i];
        if (outputs[i] != oracle[i]) {
            if (errors < 16)
                fprintf(stderr, "%s %s %s[%zu]=%" PRIu64 " got=%u expected=%u\n",
                        protocol, names[alg], sets[set], i, values[i], outputs[i], oracle[i]);
            ++errors;
        }
    }
    printf("%s,%d,%s,%u,%s,%s,%zu,%" PRIu64 ",%" PRIu64 ",%zu,%zu,%ld,%ld,%.3f,%d,%016" PRIx64 "\n",
           protocol, repetition, sets[set], position, names[alg], e2e ? "e2e" : "kernel",
           n, elapsed, cpu, accepted, errors, khz_start, khz_end, load[0], sched_getcpu(), run_seed);
    fflush(stdout);
    check(errors == 0, "algorithm disagreed with oracle");
}

static void label(unsigned set, size_t n, const uint64_t *values, uint8_t *oracle) {
    for (size_t i = 0; i < n; ++i) {
        oracle[i] = ref_prime(values[i]);
        if (set >= 3 && set <= 5) check(oracle[i], "prime generator disagreed with MR12");
        if (set == 6) check(!oracle[i], "semiprime generator produced prime");
    }
}

static void main_study(size_t n, unsigned series, const char *work) {
    uint64_t *values = malloc(n * sizeof *values);
    uint8_t *oracle = malloc(n), *outputs = malloc(n);
    mpz_t *z = malloc(n * sizeof *z);
    GEN *g = malloc(n * sizeof *g);
    check(values && oracle && outputs && z && g, "out of memory");
    for (size_t i = 0; i < n; ++i) mpz_init(z[i]);

    word stem = run_seed;
    word seeds[8];
    unsigned set_order[8] = {0,1,2,3,4,5,6,7};
    for (unsigned i = 0; i < 8; ++i) seeds[i] = splitmix(&stem);
    for (unsigned i = 7; i; --i) {
        unsigned j = splitmix(&stem) % (i + 1);
        unsigned tmp = set_order[i];
        set_order[i] = set_order[j];
        set_order[j] = tmp;
    }

    for (unsigned set_index = 0; set_index < 8; ++set_index) {
        unsigned set = set_order[set_index];
        generate(values, n, set, seeds[set]);
        label(set, n, values, oracle);
        /* Warm-up uses distinct inputs and is excluded from all timed loops. */
        enum { WARM = 1024 };
        uint64_t warm[WARM];
        generate(warm, WARM, set, seeds[set] ^ UINT64_C(0xbfeb04e30c21777a));
        /* Shared with the Perl XS measurement; only metadata and digests ship. */
        char path[4096];
        int len = snprintf(path, sizeof path, "%s/%u-%s.bin", work, series, sets[set]);
        check(len > 0 && (size_t)len < sizeof path, "corpus path too long");
        FILE *corpus = fopen(path, "wb");
        check(corpus != NULL, "cannot open corpus");
        check(fwrite(values, sizeof *values, n, corpus) == n, "corpus write failed");
        check(fwrite(oracle, 1, n, corpus) == n, "oracle write failed");
        check(fwrite(warm, sizeof *warm, WARM, corpus) == WARM, "warm-up write failed");
        check(fclose(corpus) == 0, "corpus close failed");

        pari_sp mark = avma;
        for (size_t i = 0; i < n; ++i) {
            mpz_set_ui(z[i], values[i]);
            g[i] = utoipos(values[i]);
        }
        mpz_t wz[WARM];
        GEN wg[WARM];
        uint8_t out[WARM];
        for (unsigned j = 0; j < WARM; ++j) {
            mpz_init_set_ui(wz[j], warm[j]);
            wg[j] = utoipos(warm[j]);
        }
        for (unsigned pos = 0; pos < METHODS; ++pos) {
            unsigned alg = (balanced[pos] + series + 3 * set) % METHODS;
            int two_layers = alg >= G25;
            int first = two_layers && ((series + set) & 1);
            for (int pass = 0; pass <= two_layers; ++pass) {
                int e2e = first ^ pass;
                evaluate(alg, e2e, WARM, warm, wz, wg, out);
                for (unsigned j = 0; j < WARM; ++j) warm_sink += out[j];
                measure("main", series, set, pos, alg, e2e, n,
                        values, z, g, outputs, oracle);
            }
        }
        for (unsigned j = 0; j < WARM; ++j) mpz_clear(wz[j]);
        avma = mark;
    }
    for (size_t i = 0; i < n; ++i) mpz_clear(z[i]);
    free(g);
    free(z);
    free(outputs);
    free(oracle);
    free(values);
}

static void protocol_study(unsigned repeats) {
    enum { BATCH = 2500, PASSES = 11, COUNT = BATCH * PASSES };
    uint64_t *v = malloc(COUNT * sizeof *v);
    uint8_t *truth = malloc(COUNT), outputs[100000];
    uint64_t *order_values = malloc(100000 * sizeof *order_values);
    uint8_t *order_truth = malloc(100000);
    check(v && truth && order_values && order_truth, "out of memory");
    const unsigned selected[] = {0,2,5};
    for (unsigned rep = 0; rep < repeats; ++rep) {
        for (unsigned j = 0; j < sizeof selected / sizeof *selected; ++j) {
            unsigned set = selected[j];
            if (set < 3) {
                generate(v, COUNT, set, run_seed + (rep * 3 + j) * UINT64_C(0x10bfc3));
                label(set, COUNT, v, truth);
                for (unsigned pos = 0; pos < 3; ++pos) {
                    unsigned alg = (pos + rep) % 3;
                    for (unsigned pass = 0; pass < 2; ++pass) {
                        unsigned fresh = (rep + pass) % 2;
                        for (unsigned k = 0; k < PASSES; ++k) {
                            unsigned offset = fresh ? k * BATCH : 0;
                            measure(fresh ? "fresh_small" : "repeat_small", rep, set, k, alg,
                                    0, BATCH, v + offset, NULL, NULL, outputs, truth + offset);
                        }
                    }
                }
            }
            /* Cross fixed vs varying seed and fixed vs rotating algorithm position.
             * Each condition gets a warm-up (first 1024 entries) on these inputs. */
            for (unsigned k = 0; k < 4; ++k) {
                unsigned condition = (k + rep) % 4;
                int fresh = condition & 1, rotate = condition & 2;
                word seed = run_seed + set * UINT64_C(0xaeaf13);
                if (fresh) {
                    word state = seed + (rep + 1) * UINT64_C(0xb86ce519);
                    seed = splitmix(&state);
                }
                generate(order_values, 100000, set, seed);
                label(set, 100000, order_values, order_truth);
                const char *protocol[] = {"fixed_fixed", "fresh_fixed", "fixed_rotate", "fresh_rotate"};
                for (unsigned pos = 0; pos < 3; ++pos) {
                    unsigned alg = rotate ? (pos + rep) % 3 : pos;
                    evaluate(alg, 0, 1024, order_values, NULL, NULL, outputs);
                    for (int i = 0; i < 1024; ++i) warm_sink += outputs[i];
                    measure(protocol[condition], rep, set, pos, alg, 0, 100000,
                            order_values, NULL, NULL, outputs, order_truth);
                }
            }
        }
    }
    free(order_truth);
    free(order_values);
    free(truth);
    free(v);
}

int main(int argc, char **argv) {
    check(argc == 7, "usage: bench EXC32 WORK CPU SERIES N SEED_HEX (N=0 for protocol study)");
    int cpu = atoi(argv[3]);
    check(cpu >= 0 && cpu < CPU_SETSIZE, "invalid CPU");
    cpu_set_t mask;
    CPU_ZERO(&mask);
    CPU_SET(cpu, &mask);
    check(sched_setaffinity(0, sizeof mask, &mask) == 0, "cannot pin CPU");
    unsigned series = strtoul(argv[4], NULL, 10);
    size_t n = strtoul(argv[5], NULL, 10);
    run_seed = strtoull(argv[6], NULL, 16);

    FILE *f = fopen(argv[1], "rb");
    check(f && fread(table, sizeof *table, 1937, f) == 1937 && fgetc(f) == EOF,
          "cannot read exc32.bin");
    fclose(f);
    init_small_primes(MAXSP);
    exc_set(table, 1937);
    pari_init(128 * 1024 * 1024UL, 500000);
    char *version = GENtostr(pari_version());
    fprintf(stderr, "FLINT=%s GMP=%s PARI=%s gcc=%s cpu=%d series=%u n=%zu seed=%016" PRIx64 "\n",
            flint_version, gmp_version, version, __VERSION__, cpu, series, n, run_seed);
    pari_free(version);
    if (n) main_study(n, series, argv[2]);
    else protocol_study(series);
    pari_close();
}
