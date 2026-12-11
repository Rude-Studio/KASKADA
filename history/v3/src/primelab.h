/* primelab.h -- reference and "KASKADA" primality tests for 64-bit integers.
 * Everything is written for this study; no external libraries.
 * Build: gcc -O2 -march=native -fopenmp -o work/bin/primelab work/src/primelab.c
 */
#ifndef PRIMELAB_H
#define PRIMELAB_H
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef uint64_t u64;
typedef int64_t i64;
typedef unsigned __int128 u128;
typedef __int128 i128;

/* ---------------------------------------------------------------- small primes */
#define MAXSP 512
static u64 SP[MAXSP];      /* odd primes 3,5,7,... */
static u64 SPINV[MAXSP];   /* p^{-1} mod 2^64 */
static u64 SPLIM[MAXSP];   /* floor((2^64-1)/p) */
static int NSP = 0;

static u64 inv64(u64 p) { /* p odd */
    u64 x = p;             /* correct to 3 bits */
    for (int i = 0; i < 5; i++) x *= 2 - p * x;
    return x;
}
static void init_small_primes(int count) {
    NSP = 0;
    for (u64 c = 3; NSP < count && NSP < MAXSP; c += 2) {
        int ok = 1;
        for (u64 d = 3; d * d <= c; d += 2) if (c % d == 0) { ok = 0; break; }
        if (ok) { SP[NSP] = c; SPINV[NSP] = inv64(c); SPLIM[NSP] = UINT64_MAX / c; NSP++; }
    }
}

/* ---------------------------------------------------------------- Montgomery arithmetic (odd n < 2^64) */
typedef struct { u64 n, ninv, r1, r2; } mont_t;  /* ninv = n^{-1}; r1 = 2^64 mod n; r2 = 2^128 mod n */

static inline u64 redc(u128 T, const mont_t *m) {
    u64 q = (u64)T * m->ninv;
    u64 h = (u64)(((u128)q * m->n) >> 64);
    u64 t = (u64)(T >> 64);
    return t >= h ? t - h : t - h + m->n;
}
static inline u64 mmul(u64 a, u64 b, const mont_t *m) { return redc((u128)a * b, m); }
static void mont_init(mont_t *m, u64 n) {      /* cheap setup: n^{-1} and 2^64 mod n (one 64-bit division) */
    m->n = n; m->ninv = inv64(n);
    m->r1 = (0 - n) % n; m->r2 = 0;
}
static inline u64 mont_r2(mont_t *m) {         /* 2^128 mod n, computed on first use */
    if (!m->r2) m->r2 = (u64)(((u128)m->r1 * m->r1) % m->n);
    return m->r2;
}
static inline u64 madd(u64 a, u64 b, u64 n) { u64 s = a + b; return (s < a || s >= n) ? s - n : s; }
static inline u64 msub(u64 a, u64 b, u64 n) { return a >= b ? a - b : a + (n - b); }

/* ---------------------------------------------------------------- Miller-Rabin */
/* strong probable prime test to base a (a mod n != 0), n odd > 2, general base */
static int mr_base(mont_t *m, u64 a) {
    u64 n = m->n, nm1 = n - 1;
    int s = __builtin_ctzll(nm1); u64 d = nm1 >> s;
    a %= n; if (a == 0) return 1;
    u64 one = m->r1, neg = n - one;
    u64 am = mmul(a, mont_r2(m), m);
    u64 x = one, b = am;
    for (u64 e = d; e; e >>= 1) { if (e & 1) x = mmul(x, b, m); b = mmul(b, b, m); }
    if (x == one || x == neg) return 1;
    for (int i = 1; i < s; i++) { x = mmul(x, x, m); if (x == neg) return 1; if (x == one) return 0; }
    return 0;
}
/* base 2: right-to-left binary exponentiation with b = 2 (Montgomery form 2*R mod n, no R^2 needed).
 * The multiplication x*b is off the critical path (only the squarings b*b are serial). */
static int mr_base2(const mont_t *m) {
    u64 n = m->n, nm1 = n - 1;
    int s = __builtin_ctzll(nm1); u64 d = nm1 >> s;
    u64 one = m->r1, neg = n - one;
    u64 x = one, b = madd(one, one, n);
    for (u64 e = d; e; e >>= 1) { if (e & 1) x = mmul(x, b, m); b = mmul(b, b, m); }
    if (x == one || x == neg) return 1;
    for (int i = 1; i < s; i++) { x = mmul(x, x, m); if (x == neg) return 1; if (x == one) return 0; }
    return 0;
}
/* alternative left-to-right variant exploiting 2x = x+x (slower on this CPU, kept for the ablation in Section 5) */
static int mr_base2_ltr(const mont_t *m) {
    u64 n = m->n, nm1 = n - 1;
    int s = __builtin_ctzll(nm1); u64 d = nm1 >> s;
    u64 one = m->r1, neg = n - one;
    u64 x = madd(one, one, n);
    int top = 63 - __builtin_clzll(d);
    for (int i = top - 1; i >= 0; i--) {
        x = mmul(x, x, m);
        if ((d >> i) & 1) x = madd(x, x, n);
    }
    if (x == one || x == neg) return 1;
    for (int i = 1; i < s; i++) { x = mmul(x, x, m); if (x == neg) return 1; if (x == one) return 0; }
    return 0;
}

/* ---------------------------------------------------------------- Jacobi, isqrt, strong Lucas (Selfridge method A) */
static int jacobi(i64 a, u64 n) { /* n odd positive */
    int t = 1; u64 aa;
    if (a < 0) { aa = (u64)(-a); if ((n & 3) == 3) t = -t; } else aa = (u64)a;
    aa %= n;
    while (aa) {
        while ((aa & 1) == 0) { aa >>= 1; u64 r = n & 7; if (r == 3 || r == 5) t = -t; }
        u64 tmp = aa; aa = n; n = tmp;
        if ((aa & 3) == 3 && (n & 3) == 3) t = -t;
        aa %= n;
    }
    return n == 1 ? t : 0;
}
static u64 isqrt64(u64 n) {
    u64 r = (u64)sqrtl((long double)n);
    while ((u128)r * r > n) r--;
    while ((u128)(r + 1) * (r + 1) <= n) r++;
    return r;
}
static inline u64 mulmod(u64 a, u64 b, u64 n) { return (u64)(((u128)a * b) % n); }
static inline u64 half_mod(u64 x, u64 n) { /* x/2 mod n, n odd, x<n */
    if (x & 1) { u128 t = (u128)x + n; return (u64)(t >> 1); }
    return x >> 1;
}
static u64 smod_signed(i64 v, u64 n) { /* v mod n in [0,n) */
    if (v >= 0) return (u64)v % n;
    u64 r = (u64)(-v) % n; return r ? n - r : 0;
}
/* strong Lucas probable prime test, parameters per Selfridge method A. n odd, not a perfect square handled outside */
static int strong_lucas(u64 n) {
    i64 D = 5;   /* 5, -7, 9, -11, 13, ... ; caller guarantees n is not a perfect square */
    for (int it = 0;; it++) {
        if (it > 500) return 2;
        int j = jacobi(D, n);
        if (j == -1) break;
        if (j == 0) return n <= (u64)(D < 0 ? -D : D) ? 2 : 0;
        D = D > 0 ? -(D + 2) : -(D - 2);
    }
    i64 Q = (1 - D) / 4;               /* P = 1 */
    u64 Dm = smod_signed(D, n), Qm = smod_signed(Q, n);
    u128 dd = (u128)n + 1; int s = 0;
    while (!(dd & 1)) { dd >>= 1; s++; }
    int bits = 0; { u128 t = dd; while (t) { bits++; t >>= 1; } }
    u64 U = 1 % n, V = 1 % n, Qk = Qm;
    for (int i = bits - 2; i >= 0; i--) {
        U = mulmod(U, V, n);
        V = msub(msub(mulmod(V, V, n), Qk, n), Qk, n);
        Qk = mulmod(Qk, Qk, n);
        if ((dd >> i) & 1) {
            u64 U2 = half_mod(madd(U, V, n), n);                         /* (P U + V)/2 */
            u64 V2 = half_mod(madd(mulmod(Dm, U, n), V, n), n);          /* (D U + P V)/2 */
            U = U2; V = V2; Qk = mulmod(Qk, Qm, n);
        }
    }
    if (U == 0 || V == 0) return 1;
    for (int r = 1; r < s; r++) {
        V = msub(msub(mulmod(V, V, n), Qk, n), Qk, n);
        Qk = mulmod(Qk, Qk, n);
        if (V == 0) return 1;
    }
    return 0;
}


/* strong Lucas test with all arithmetic in Montgomery form (same algorithm as strong_lucas) */
#define LUCAS_NOPARAM 2   /* no usable (D/n) = -1 found within the bound, or n <= |D|: caller must fall back */
static int strong_lucas_mont(mont_t *m) {
    u64 n = m->n;
    i64 D = 5;
    for (int it = 0;; it++) {
        if (it > 500) return LUCAS_NOPARAM;
        int j = jacobi(D, n);
        if (j == -1) break;
        if (j == 0) return n <= (u64)(D < 0 ? -D : D) ? LUCAS_NOPARAM : 0;   /* proper common factor => composite */
        D = D > 0 ? -(D + 2) : -(D - 2);
    }
    i64 Q = (1 - D) / 4;
    u64 r2 = mont_r2(m);
    u64 Dm = mmul(smod_signed(D, n), r2, m), Qm = mmul(smod_signed(Q, n), r2, m);
    u128 dd = (u128)n + 1; int s = 0;
    while (!(dd & 1)) { dd >>= 1; s++; }
    int bits = 0; { u128 t = dd; while (t) { bits++; t >>= 1; } }
    u64 one = m->r1, U = one, V = one, Qk = Qm;
    for (int i = bits - 2; i >= 0; i--) {
        U = mmul(U, V, m);
        V = msub(msub(mmul(V, V, m), Qk, n), Qk, n);
        Qk = mmul(Qk, Qk, m);
        if ((dd >> i) & 1) {
            u64 U2 = half_mod(madd(U, V, n), n);
            u64 V2 = half_mod(madd(mmul(Dm, U, m), V, n), n);
            U = U2; V = V2; Qk = mmul(Qk, Qm, m);
        }
    }
    if (U == 0 || V == 0) return 1;
    for (int r = 1; r < s; r++) {
        V = msub(msub(mmul(V, V, m), Qk, n), Qk, n);
        Qk = mmul(Qk, Qk, m);
        if (V == 0) return 1;
    }
    return 0;
}

/* extra-strong Lucas test (parameters P=3,4,5,..., Q=1, D=P^2-4, (D/n)=-1), Montgomery form.
 * n passes iff (U_d = 0 and V_d = +-2) or V_{d 2^r} = 0 for some 0 <= r < s-1, where n+1 = d 2^s, d odd. */
static int extra_strong_lucas_mont(mont_t *m) {
    u64 n = m->n; u64 P = 3; i64 D;
    for (;; P++) {
        if (P > 1000) return LUCAS_NOPARAM;          /* bounded search: P*P cannot overflow, D < 10^6 */
        D = (i64)(P * P) - 4;
        int j = jacobi(D, n);
        if (j == -1) break;
        if (j == 0) return n <= (u64)D ? LUCAS_NOPARAM : 0;   /* proper common factor => composite */
    }
    u64 r2 = mont_r2(m);
    u64 Pm = mmul(P % n, r2, m), two = madd(m->r1, m->r1, n), mtwo = n - two;
    u128 dd = (u128)n + 1; int s = 0;
    while (!(dd & 1)) { dd >>= 1; s++; }
    int bits = 0; { u128 t = dd; while (t) { bits++; t >>= 1; } }
    u64 Vk = two, Vk1 = Pm;                       /* (V_0, V_1) */
    for (int i = bits - 1; i >= 0; i--) {
        u64 mk = -(u64)((dd >> i) & 1);                          /* branch-free ladder step */
        u64 cross = msub(mmul(Vk, Vk1, m), Pm, n);
        u64 a = (Vk1 & mk) | (Vk & ~mk);
        u64 sq = msub(mmul(a, a, m), two, n);
        Vk = (cross & mk) | (sq & ~mk); Vk1 = (sq & mk) | (cross & ~mk);
    }
    /* now Vk = V_d, Vk1 = V_{d+1}; U_d = 0  <=>  2 V_{d+1} = P V_d */
    if (Vk == two || Vk == mtwo) { if (madd(Vk1, Vk1, n) == mmul(Pm, Vk, m)) return 1; }
    for (int r = 0; r < s - 1; r++) { if (Vk == 0) return 1; Vk = msub(mmul(Vk, Vk, m), two, n); }
    return 0;
}

/* ---------------------------------------------------------------- reference tests */
static int is_prime_trial(u64 n) {
    if (n < 2) return 0;
    if (n < 4) return 1;
    if (!(n & 1)) return 0;
    for (u64 d = 3; d <= n / d; d += 2) if (n % d == 0) return 0;
    return 1;
}
static const u64 SINCLAIR7[7] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022ULL};
static const u64 FIRST12[12] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};

/* the six Sinclair bases other than 2 (base 2 is always done first): deterministic fallback / mode D for n < 2^64 */
static int mr7_rest(mont_t *m) {
    for (int i = 1; i < 7; i++) { u64 a = SINCLAIR7[i] % m->n; if (a == 0) continue; if (!mr_base(m, a)) return 0; }
    return 1;
}
/* trial division by 2..37 with compile-time constant divisors (the compiler turns n % c into multiplications):
 * this is the fair "library-style" prefilter used by the baselines */
#define TRY(c) if (n == c) { *res = 1; return 1; } if (n % c == 0) { *res = 0; return 1; }
static inline int small_pre(u64 n, int *res) {
    if (n < 2) { *res = 0; return 1; }
    TRY(2) TRY(3) TRY(5) TRY(7) TRY(11) TRY(13) TRY(17) TRY(19) TRY(23) TRY(29) TRY(31) TRY(37)
    return 0;
}
/* A: Miller-Rabin with 7 Sinclair bases, no pre-filter except n even / tiny */
static int is_prime_mr7_naive(u64 n) {
    if (n < 2) return 0;
    if (n < 4) return 1;
    if (!(n & 1)) return 0;
    mont_t m; mont_init(&m, n);
    for (int i = 0; i < 7; i++) { u64 a = SINCLAIR7[i] % n; if (a == 0) continue; if (!mr_base(&m, a)) return 0; }
    return 1;
}
/* B: MR7 behind trial division by the 12 smallest primes (what libraries typically do) */
static int is_prime_mr7_small(u64 n) {
    int r; if (small_pre(n, &r)) return r;
    mont_t m; mont_init(&m, n);
    for (int i = 0; i < 7; i++) { u64 a = SINCLAIR7[i] % n; if (a == 0) continue; if (!mr_base(&m, a)) return 0; }
    return 1;
}
/* C: Baillie-PSW behind the same small trial division */
static int is_prime_bpsw(u64 n) {
    int r; if (small_pre(n, &r)) return r;
    mont_t m; mont_init(&m, n);
    if (!mr_base2(&m)) return 0;
    u64 s = isqrt64(n); if (s * s == n) return 0;
    { int r = strong_lucas(n); return r == 2 ? mr7_rest(&m) : r; }
}
/* C': Baillie-PSW, Montgomery Lucas, same small trial division (fair baseline for the cascade) */
static int is_prime_bpsw_mont(u64 n) {
    int r; if (small_pre(n, &r)) return r;
    mont_t m; mont_init(&m, n);
    if (!mr_base2(&m)) return 0;
    u64 s = isqrt64(n); if (s * s == n) return 0;
    { int r = strong_lucas_mont(&m); return r == 2 ? mr7_rest(&m) : r; }
}
/* C'': BPSW with the extra-strong Lucas test, same small trial division */
static int is_prime_bpsw_xs(u64 n) {
    int r; if (small_pre(n, &r)) return r;
    mont_t m; mont_init(&m, n);
    if (!mr_base2(&m)) return 0;
    u64 s = isqrt64(n); if (s * s == n) return 0;
    { int r = extra_strong_lucas_mont(&m); return r == 2 ? mr7_rest(&m) : r; }
}
/* D: deterministic MR with first 12 primes (valid n < 318665857834031151167461 ~ 3.19e23 [Sorenson-Webster psi_12], so all 64-bit; v3 erratum E9: v2 said 3.3e24, which is psi_13) */
static int is_prime_mr12(u64 n) {
    int r; if (small_pre(n, &r)) return r;
    mont_t m; mont_init(&m, n);
    for (int i = 0; i < 12; i++) if (!mr_base(&m, FIRST12[i])) return 0;
    return 1;
}

/* ---------------------------------------------------------------- KASKADA */
/* tunable depth: number of odd primes used in the multiplicative divisibility cascade */
static int KDEPTH = 64;
/* table of composite numbers < 2^32 that pass layer 2 (filled by loader, see below) */
static const uint32_t *EXC = 0; static int NEXC = 0;
static uint64_t EXCBLOOM[1024];  /* 65536-bit filter */
static inline uint32_t exc_hash(uint32_t x) { return (x * 2654435761u) >> 16; }
static void exc_set(const uint32_t *t, int n) {
    EXC = t; NEXC = n; memset(EXCBLOOM, 0, sizeof EXCBLOOM);
    for (int i = 0; i < n; i++) { uint32_t h = exc_hash(t[i]); EXCBLOOM[h >> 6] |= 1ULL << (h & 63); }
}
static int exc_contains(uint32_t x) {
    uint32_t h = exc_hash(x);
    if (!((EXCBLOOM[h >> 6] >> (h & 63)) & 1)) return 0;
    int lo = 0, hi = NEXC - 1;
    while (lo <= hi) { int mid = (lo + hi) >> 1; if (EXC[mid] == x) return 1; if (EXC[mid] < x) lo = mid + 1; else hi = mid - 1; }
    return 0;
}
/* layer 1 only: 1 = n has a prime factor among 2,3,...,SP[KDEPTH-1] and n differs from it */
static inline int cascade_hit(u64 n) {
    if (!(n & 1)) return 1;
    for (int i = 0; i < KDEPTH; i++) {
        if (n * SPINV[i] <= SPLIM[i]) return n != SP[i];
    }
    return 0;
}
/* Full KASKADA. layers: 0 trivial, 1 cascade, 2 MR base 2, 3 (n<2^32: exception table; else mode F: extra-strong Lucas,
 * mode D: the remaining six Sinclair bases). A missing Lucas parameter (never observed) falls back to mode D. */
#define MODE_F 0
#define MODE_D 1
static inline int kaskada_mode(u64 n, int mode) {
    if (n < 2) return 0;
    if (n == 2) return 1;
    if (!(n & 1)) return 0;
    for (int i = 0; i < KDEPTH; i++) {
        if (n * SPINV[i] <= SPLIM[i]) return n == SP[i];
    }
    /* here n has no prime factor <= SP[KDEPTH-1]; if n <= SP^2 it's prime */
    u64 last = KDEPTH ? SP[KDEPTH - 1] : 2;
    if (n <= last * last) return 1;
    mont_t m; mont_init(&m, n);
    if (!mr_base2(&m)) return 0;
    if (n < (1ULL << 32)) return !exc_contains((uint32_t)n);
    u64 s = isqrt64(n); if (s * s == n) return 0;
    if (mode == MODE_D) return mr7_rest(&m);
    int r = extra_strong_lucas_mont(&m);
    return r == LUCAS_NOPARAM ? mr7_rest(&m) : r;
}
static int is_prime_kaskada(u64 n) { return kaskada_mode(n, MODE_F); }
static int is_prime_kaskada_d(u64 n) { return kaskada_mode(n, MODE_D); }
#endif
