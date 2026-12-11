/* Benchmark wrapper for the v1 KASKADA implementation and production libraries.
 * One process, one thread, same input order and compiler flags for every API.
 * Raw timings and corpus values are emitted as CSV for independent review.
 */
#define main legacy_primelab_main
#define jacobi kaskada_jacobi
#include "../src/primelab.c"
#undef jacobi
#undef main

#include <gmp.h>
#include <flint/ulong_extras.h>
#include <pari/pari.h>
#include <inttypes.h>

_Static_assert(sizeof(unsigned long) == 8 && sizeof(ulong) == 8, "harness requires a 64-bit ABI");
#define CORPUS_N 2500
#define REPS 9
#define MAXSETS 10

typedef struct { const char *name; u64 *v; int *truth; size_t n; int timing_eligible; } dataset;
typedef enum { K_D, K_F, FLINT_D, FLINT_P, GMP24, GMP25, GMP32, GMP50, PARI_P, PARI_D } algid;
typedef struct { const char *name; algid id; } algorithm;

static u64 bench_state = UINT64_C(0x243f6a8885a308d3);
static u64 splitmix64(void) {
    u64 z = (bench_state += UINT64_C(0x9e3779b97f4a7c15));
    z = (z ^ (z >> 30)) * UINT64_C(0xbf58476d1ce4e5b9);
    z = (z ^ (z >> 27)) * UINT64_C(0x94d049bb133111eb);
    return z ^ (z >> 31);
}
static u64 odd_bits(int bits) {
    u64 x = splitmix64();
    if (bits < 64) x &= (UINT64_C(1) << bits) - 1;
    return x | (UINT64_C(1) << (bits - 1)) | 1;
}
static u64 prime_bits(int bits) {
    for (;;) { u64 x = odd_bits(bits); if (n_is_prime((ulong)x)) return x; }
}
static int oracle(u64 n) {
    pari_sp av = avma;
    GEN answer = gisprime(utoipos((ulong)n), 0);
    int result = !gequal0(answer);
    avma = av;
    return result;
}
static int eval(algid id, u64 n, mpz_t *z, GEN *g) {
    switch (id) {
    case K_D: return is_prime_kaskada_d(n);
    case K_F: return is_prime_kaskada(n);
    case FLINT_D: return n_is_prime((ulong)n);
    case FLINT_P: return n_is_probabprime((ulong)n);
    case GMP24: return mpz_probab_prime_p(*z, 24) != 0;
    case GMP25: return mpz_probab_prime_p(*z, 25) != 0;
    case GMP32: return mpz_probab_prime_p(*z, 32) != 0;
    case GMP50: return mpz_probab_prime_p(*z, 50) != 0;
    case PARI_P: return !gequal0(gispseudoprime(*g, 0));
    case PARI_D: return !gequal0(gisprime(*g, 0));
    }
    return 0;
}
static int eval_e2e(algid id, u64 n, mpz_t *z) {
    if (id == GMP24 || id == GMP25 || id == GMP32 || id == GMP50) mpz_set_ui(*z, (unsigned long)n);
    if (id == PARI_P || id == PARI_D) {
        pari_sp av = avma;
        GEN x = utoipos((ulong)n);
        int answer = id == PARI_P ? !gequal0(gispseudoprime(x, 0)) : !gequal0(gisprime(x, 0));
        avma = av;
        return answer;
    }
    return eval(id, n, z, NULL);
}
static double monotonic_ns(void) {
    struct timespec t; clock_gettime(CLOCK_MONOTONIC_RAW, &t);
    return (double)t.tv_sec * 1e9 + (double)t.tv_nsec;
}
static u64 checksum;
static double measure(const algorithm *a, const dataset *d, int rep, int end_to_end,
                      mpz_t *mpz_inputs, GEN *pari_inputs, u64 *accepted, u64 *mismatches) {
    u64 yes = 0, wrong = 0;
    volatile u64 local = 0;
    double start = monotonic_ns();
    for (size_t i = 0; i < d->n; i++) {
        u64 n = d->v[i];
        int result;
        if (end_to_end) result = eval_e2e(a->id, n, &mpz_inputs[i]);
        else {
            if (a->id == PARI_P || a->id == PARI_D) {
                pari_sp av = avma;
                result = eval(a->id, n, NULL, &pari_inputs[i]);
                avma = av;
            } else result = eval(a->id, n, &mpz_inputs[i], NULL);
        }
        yes += result;
        local += (u64)result;
    }
    double elapsed = monotonic_ns() - start;
    checksum += local;
    *accepted = yes;
    (void)wrong; (void)mismatches;
    (void)rep;
    return elapsed / (double)d->n;
}
static u64 validate(const algorithm *a, const dataset *d, int end_to_end,
                    mpz_t *mpz_inputs, GEN *pari_inputs) {
    u64 wrong=0;
    for (size_t i=0;i<d->n;i++) {
        int result;
        if (end_to_end) result=eval_e2e(a->id,d->v[i],&mpz_inputs[i]);
        else if (a->id==PARI_P || a->id==PARI_D) {
            pari_sp av=avma; result=eval(a->id,d->v[i],NULL,&pari_inputs[i]); avma=av;
        } else result=eval(a->id,d->v[i],&mpz_inputs[i],NULL);
        if (result != d->truth[i]) wrong++;
    }
    return wrong;
}

static void fill_sets(dataset *s, int n) {
    s[0] = (dataset){ "random32_odd", calloc((size_t)n, 8), NULL, (size_t)n, 1 };
    s[1] = (dataset){ "random48_odd", calloc((size_t)n, 8), NULL, (size_t)n, 1 };
    s[2] = (dataset){ "random64_odd", calloc((size_t)n, 8), NULL, (size_t)n, 1 };
    s[3] = (dataset){ "prime32", calloc((size_t)n, 8), NULL, (size_t)n, 1 };
    s[4] = (dataset){ "prime48", calloc((size_t)n, 8), NULL, (size_t)n, 1 };
    s[5] = (dataset){ "prime64", calloc((size_t)n, 8), NULL, (size_t)n, 1 };
    s[6] = (dataset){ "semiprime64_31x32", calloc((size_t)n, 8), NULL, (size_t)n, 1 };
    s[7] = (dataset){ "no_factor_through_311", calloc((size_t)n, 8), NULL, (size_t)n, 1 };
    s[8] = (dataset){ "hard_base2_pseudoprimes", NULL, NULL, 0, 0 };
    s[9] = (dataset){ "uint64_boundaries", calloc(8192, 8), NULL, 0, 0 };
    for (int i = 0; i < n; i++) {
        s[0].v[i] = odd_bits(32); s[1].v[i] = odd_bits(48); s[2].v[i] = odd_bits(64);
        s[3].v[i] = prime_bits(32); s[4].v[i] = prime_bits(48); s[5].v[i] = prime_bits(64);
        u64 p = prime_bits(31), q = prime_bits(32); s[6].v[i] = p * q;
        for (;;) { u64 x = odd_bits(64); if (!cascade_hit(x)) { s[7].v[i] = x; break; } }
    }
    static const u64 candidates[] = {
        2047, 1373653, 25326001, 3215031751ULL, 2152302898747ULL,
        3474749660383ULL, 341550071728321ULL, 3825123056546413051ULL,
        1122004669633ULL, 4759123141ULL, 1000000016000000063ULL,
        4294967295ULL, 4294967297ULL, 18446744073709551615ULL,
        18446744030759878681ULL
    };
    s[8].n = sizeof(candidates) / sizeof(candidates[0]);
    s[8].v = malloc(s[8].n * 8); memcpy(s[8].v, candidates, s[8].n * 8);
    u64 centers[] = { UINT64_C(1)<<32, UINT64_C(1)<<63, UINT64_MAX - 512, UINT64_C(1)<<62 };
    for (size_t c = 0; c < sizeof(centers)/sizeof(centers[0]); c++) {
        for (int d = -512; d < 512; d++) {
            u64 x = d < 0 ? centers[c] - (u64)(-d) : centers[c] + (u64)d;
            s[9].v[s[9].n++] = x;
        }
    }
    static const u64 edges[] = {
        0,1,2,3,4,5,UINT64_MAX,UINT64_MAX-1,UINT64_MAX-58,
        UINT32_MAX,UINT32_MAX+UINT64_C(1),(UINT64_C(1)<<63)-1,
        UINT64_C(1)<<63,(UINT64_C(1)<<63)+1,(UINT64_C(1)<<32)-1,
        (UINT64_C(1)<<32),(UINT64_C(1)<<32)+1
    };
    for(size_t i=0;i<sizeof(edges)/sizeof(edges[0]);i++) s[9].v[s[9].n++]=edges[i];
    for (int si=0;si<MAXSETS;si++) {
        s[si].truth = malloc(s[si].n * sizeof(int));
        for (size_t i=0;i<s[si].n;i++) s[si].truth[i] = oracle(s[si].v[i]);
    }
}
static void print_cpu(void) {
    FILE *f = fopen("/proc/cpuinfo", "r"); char line[512];
    if (f) { while (fgets(line, sizeof(line), f)) if (!strncmp(line,"model name",10)) { fprintf(stderr,"cpu=%s", strchr(line,':')+2); break; } fclose(f); }
    double load[3] = {0}; getloadavg(load, 3);
    fprintf(stderr,"compiler=%s flags=-O3 -march=native -fno-lto threads=1 loadavg=%.2f,%.2f,%.2f gmp=%s pari=%s flint=3.4.0\n",
            __VERSION__, load[0], load[1], load[2], gmp_version, PARIVERSION);
}
int main(int argc, char **argv) {
    const char *outdir = argc > 1 ? argv[1] : "work/bench/raw";
    int n = argc > 2 ? atoi(argv[2]) : CORPUS_N;
    int reps = argc > 3 ? atoi(argv[3]) : REPS;
    char path[512];
    init_small_primes(MAXSP); KDEPTH = 64; load_table();
    pari_init(64UL * 1024UL * 1024UL, 500000);
    dataset sets[MAXSETS]; fill_sets(sets, n);
    algorithm algs[] = {
        {"KASKADA_D",K_D},{"KASKADA_F",K_F},{"FLINT_n_is_prime",FLINT_D},
        {"FLINT_n_is_probabprime",FLINT_P},{"GMP_reps24",GMP24},{"GMP_reps25",GMP25},
        {"GMP_reps32",GMP32},{"GMP_reps50",GMP50},{"PARI_ispseudoprime0",PARI_P},{"PARI_isprime0",PARI_D}
    };
    size_t na = sizeof(algs)/sizeof(algs[0]);
    snprintf(path,sizeof(path),"%s/corpus.tsv",outdir); FILE *corpus=fopen(path,"w");
    if (!corpus) { perror(path); return 2; }
    fprintf(corpus,"dataset\tindex\tn\tpari_isprime_oracle\tflint_n_is_prime_crosscheck\n");
    for (int si=0;si<MAXSETS;si++) for(size_t i=0;i<sets[si].n;i++) {
        int ftruth=n_is_prime((ulong)sets[si].v[i]);
        if (ftruth != sets[si].truth[i]) {
            fprintf(stderr,"ORACLE DISAGREEMENT %s[%zu]=%" PRIu64 " PARI=%d FLINT=%d\n",
                    sets[si].name,i,sets[si].v[i],sets[si].truth[i],ftruth);
            return 4;
        }
        fprintf(corpus,"%s\t%zu\t%" PRIu64 "\t%d\t%d\n",
                sets[si].name,i,sets[si].v[i],sets[si].truth[i],ftruth);
    }
    fclose(corpus);
    snprintf(path,sizeof(path),"%s/raw_timings.csv",outdir); FILE *raw=fopen(path,"w");
    if (!raw) { perror(path); return 2; }
    fprintf(raw,"algorithm,dataset,layer,rep,n,ns_per_number,accepted,mismatches\n");
    print_cpu();
    size_t maxn = n > 8192 ? (size_t)n : 8192;
    mpz_t *mpzs = malloc(maxn*sizeof(mpz_t)); GEN *gens = malloc(maxn*sizeof(GEN));
    for (size_t i=0;i<maxn;i++) mpz_init(mpzs[i]);
    for (int si=0;si<MAXSETS;si++) {
        dataset *d=&sets[si];
        pari_sp inputs_mark = avma;
        for(size_t i=0;i<d->n;i++) {
            mpz_set_ui(mpzs[i],(unsigned long)d->v[i]);
            gens[i]=utoipos((ulong)d->v[i]);
        }
        for (size_t ai=0;ai<na;ai++) for (int layer=0;layer<2;layer++) {
            if (layer==1 && (algs[ai].id==K_D || algs[ai].id==K_F || algs[ai].id==FLINT_D || algs[ai].id==FLINT_P)) continue;
            u64 yes=0,bad=validate(&algs[ai],d,layer,&mpzs[0],gens);
            if (bad) fprintf(stderr,"validation_mismatch %s %s layer=%d count=%" PRIu64 "\n",algs[ai].name,d->name,layer,bad);
            (void)measure(&algs[ai],d,-1,layer,&mpzs[0],gens,&yes,&bad);
            for (int r=0;r<reps;r++) {
                double ns=measure(&algs[ai],d,r,layer,&mpzs[0],gens,&yes,&bad);
                fprintf(raw,"%s,%s,%s,%d,%zu,%.3f,%" PRIu64 ",%" PRIu64 "\n",algs[ai].name,d->name,layer?"end_to_end":"kernel",r,d->n,ns,yes,bad);
            }
            fflush(raw);
        }
        avma = inputs_mark;
    }
    fclose(raw);
    for (size_t i=0;i<maxn;i++) mpz_clear(mpzs[i]);
    free(mpzs); free(gens);
    for (int i=0;i<MAXSETS;i++) { free(sets[i].v); free(sets[i].truth); }
    pari_close();
    fprintf(stderr,"checksum=%" PRIu64 "\n",checksum);
    return 0;
}
