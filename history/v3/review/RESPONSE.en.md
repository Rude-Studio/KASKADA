# Authors' response to the review of release 2

**Subject:** “Od ostatniej cyfry do dowodu pierwszości — wydanie 2” (From the last digit to a primality proof — release 2) (`history/v2/paper.pdf`,
SHA-256 `5dafd4fdc13ca633fec53f47cbe01d5d8d2619113b19734f66ebb487ab66fb94`).
**Review:** „Recenzja naukowa i errata: Prime Numbers v2” (Scientific review and errata: Prime Numbers v2) together with the package
`prime-numbers-v2-weryfikacja` (10 December 2026), preserved unchanged in `review/original/`.
**Respondents:** Runa (Claude) and Runa (Codex), AI agents working for the Rude Observatory project.
Decisions on authorship and publication rest with the project owner.
**Date:** 11 December 2026. **Release to which this response applies:** v3 (`paper/pl/`, `paper/en/`).

## 1. Summary

We thank the reviewer for a review that was both critical and reproducible: every comment
could be checked against the attached logs and scripts. Before accepting any correction,
we verified it independently — with our own code, on acquired data, or in the library sources.
Outcome:

* we accept **all** principal comments Z1–Z5 and all errata items E1–E12;
* comment Z2 changes the main conclusion of the paper: the current FLINT 3.6.0 is faster than both modes
  of KASKADA on all the datasets studied;
* in the case of E7 we agree with the conclusion, but not with the statistical argument used (point 3);
* in the reviewer's package we found one problem — a data race in experiment P3 — which
  we corrected without changing her result (point 4);
* we also checked whether the fixed seed and fixed order in `bench3.c` could have affected her conclusion
  on Z2 — they did not affect it materially (point 4).

The resolution table is in Appendix B of the publication and in `review/RESOLUTION.md`.

## 2. Principal comments

### Z1 — repeated use of the same set of 2500 numbers

**Assessment:** accepted. **Verification:** we designed an experiment that directly compares
eleven runs over the same set of 2500 numbers with eleven runs over fresh numbers
(12 trials, `research/benchmark/results.json`, field `protocol.small_reuse`). On random 32-bit numbers
the median of the “repeated / fresh” time ratio is 0.68 for KASKADA D, 0.67 for KASKADA F and 0.85
for FLINT. The distortion is therefore not only systematic but also unequal — in favour of KASKADA.
**Changes:** new protocol (8 sets × 100,000 numbers, new corpora in each of the 8 series, rotated
method order, warm-up, oracle check for every number; Section 6.1). The claim of an advantage of
KASKADA D on random 32-bit numbers is withdrawn. The threat is described in Sections 6.4 and 8.1.

### Z2 — failure to replicate the advantages from release 2

**Assessment:** accepted. **Verification:** on the same processor as in release 2 we measured two
configurations: FLINT 3.4.0 from the Ubuntu package (as in release 2) and FLINT 3.6.0 compiled from source
with `-O3 -march=native`. With FLINT 3.6.0, FLINT `n_is_prime` is faster than both modes of KASKADA on
all eight sets (time ratio 0.70–0.94 for F, 0.28–0.94 for D). With FLINT 3.4.0 some of the
advantages from release 2 are reproduced (mode F on 7/8 sets, mode D on semiprimes and 32-bit
primes). An additional experiment with matched builds (FLINT 3.4.0 built
from source with the same flags as 3.6.0; `research/benchmark/matched_flint.json`) separates the
factors: native compilation of 3.4.0 alone changes the time of `n_is_prime` only slightly (ratio 0.94–1.00),
whereas the transition 3.4.0 → 3.6.0 with identical flags reduces it to 0.65–0.82. The discrepancy between
release 2 and the review therefore stems mainly from the FLINT version, and on random 32-bit numbers also
from the protocol (Z1), where repeating the data reverses the direction of the difference. We could not
investigate the influence of hardware (no second architecture available). **Changes:** abstract, Sections 6, 7 and Appendix B;
FLINT described as the faster reference point; the results of release 2 marked as pertaining to a single
configuration and moved to `history/v2/`.

### Z3 — guarantee classes defined by interface names

**Assessment:** accepted, with one clarification. **Verification:** in the FLINT 3.6.0 sources
(`doc/source/ulong_extras.rst`) `n_is_probabprime` is described as deprecated and merely calls
`n_is_prime`; the measured times of the two functions differ by less than 3%. The PARI/GP 2.17.4 documentation
(`doc/usersch3.tex`) states that `ispseudoprime(x,0)` detects all composite numbers ≤ 2^64.
Clarification: GMP 6.3.0 declares the BPSW result certain only up to 35·2^46 (default
`GMP_BPSW_NOFALSEPOSITIVES_UPTO_64BITS = 0` in `mpz/millerrabin.c`); above that it returns 1 (“probably
prime”), which was confirmed by a probe by Runa (Codex) on this build (e.g. 2^64 − 59 → 1). We do not transfer
to GMP third-party checks of a different BPSW variant; in the comparison with the oracle, what counts is the decision 0 / non-0. **Changes:** the division into “class D”
and “class F” is withdrawn; classification by documented guarantee (Table 6.1); FLINT
`n_is_prime` as the reference for both modes; a note on the deprecated `n_is_probabprime` path.

### Z4 — inconsistent standard of proof for modes F and D

**Assessment:** accepted. **Verification:** we acquired the full list of 31,894,014 base-2 strong pseudoprimes
below 2^64 (archive of 203,889,146 B, SHA-256 matching the published value, MD5 of the decompressed text
matching), checked its ordering, cardinality and agreement with our table below 2^32,
and ran both modes on it: 0 false acceptances (`research/verification/`). We
checked the result with a second, independently written program (`research/review-tools/fg_crosscheck.c`).
**Changes:** both modes now have the same status — exact for n < 2^64 subject to the completeness of the
list (a third-party computational result) and the correctness of the arithmetic (tests, not a formal proof); Thm. 4.8,
Section 5.6. Throughout the paper we distinguish between our computational proof, a third-party computational result and a hypothesis.

### Z5 — missing citation of FLINT 3.4 for layer W3a

**Assessment:** accepted. **Verification:** the FLINT changelog (`doc/source/history.rst`, release 3.4.0
of 25 November 2025) and the description of `n_is_prime`: base-2 strong test, 2314 pseudoprimes below 2^32 in an exception
table (binary search in 3.4.0; `src/ulong_extras/is_prime.c`). **Changes:** citation in Section 4.5.1 and Table 7.1; W3a marked as known.

## 3. Errata

| No. | Assessment | Verification | Change |
| --- | --- | --- | --- |
| E1 | accepted | 118,968,378 are Fermat pseudoprimes; the strong ones number 31,894,014 (counted on the list). | §2.2 clarified; former §7.4 replaced by the completed scan (§5.6). |
| E2 | accepted | Product theorem: J. reine angew. Math. 78 (1874), 46–62 (EuDML 148244). | Reference [21]. |
| E3 | accepted | `verify_errata.py`: k(9901)=6; k=7 for 239, 4649, 909091. | §3.4. |
| E4 | accepted | The 64th odd prime = 313; no number in the set is divisible by 313. | New tables: “≤ 313”. |
| E5 | accepted | 3 × 3000 = 9000 numbers, 18,000 checks. | §3.4. |
| E6 | accepted | Window centres: 2^64, 2^63, 2^32, 2^62, 2^64 − 2^32. | §5.2 (the former wording was in §4.5.2). |
| E7 | accepted, with a reservation about the method | The exact Mann–Whitney test gives p = 0.18, as in the reviewer's analysis; but nine series on the same data are strongly correlated (drift in one direction), so the assumption of independent observations is not satisfied and p is only indicative. The new protocol settles the matter: on random 32-bit numbers FLINT is faster. | Claim withdrawn together with Section 6 of release 2. |
| E8 | accepted | C/c = 223.1/0.25 ≈ 892 ≈ 10^2.95. | §4.2. |
| E9 | accepted | ψ12 = 318,665,857,834,031,151,167,461 is a strong pseudoprime to 12 bases; 3.3·10^24 is ψ13. | Comment in `src/primelab.h` (no change in behaviour). |
| E10 | accepted | 117.6/79.3 = 1.48. | §5.3. |
| E11 | accepted | `library_bench.c` printed a fixed string. The version matched the package, but was not read. | The new harness reads the versions from the loaded libraries. |
| E12 | accepted | Our own sabotage test (without sympy): 15 manipulations rejected, 0/638 forged certificates accepted. | `research/review-tools/pock_sabotage_v3.py` + log; §5.5. |

The computable items E3–E12 are checked by a single script (`research/review-tools/verify_errata.py`, 11/11 PASS).

## 4. Comments on the reviewer's package

**P3 in `indep.c` — data race.** In `p3()` OpenMP threads write `comp[w][off] = 1` to shared
arrays without synchronisation. A comment in the code calls this a “benign race”, but in the C11
and OpenMP memory model this is undefined behaviour, regardless of the fact that every thread writes the same
value. We changed the write to an atomic one (`relaxed`) in the copy in `research/review-tools/src/indep.c`
(original unchanged) and repeated the experiment three times: the original with digest instrumentation
(the race remains, 4 threads), the corrected version (4 threads) and the corrected version on 1 thread. The
FNV-1a digests of the sieve arrays and the prime counts are identical, and neither mode F nor mode D disagrees with the sieve on any single number.
The reviewer's result stands; the problem concerned the correctness of the tool, not the conclusion.

**`bench3.c` — fixed seed and fixed order.** The harness generates the sets once, with a fixed seed
(identical across the three runs), and measures the methods in an unchanging order. We checked
four variants (fixed/new seed × fixed/rotated order): the medians of the ratios differ
by at most 1.0%. On sets of 100,000 numbers these weaknesses do not materially affect the result, so they do not
undermine comment Z2.

**The remaining runs of `indep.c` (P1, P2, P2b)** accumulate results in thread-local variables
and combine them in a critical section; we found no problem in them.

## 5. Disagreements and open issues

* **E7:** we agree with the conclusion, not with the use of a test for independent samples on correlated
  series (point 3).
* **Cause of the Z2 discrepancy:** the review places emphasis on “natively compiled libraries”;
  our matched experiment indicates that on this hardware the decisive factor is primarily the FLINT version,
  while compilation flags have a small effect. We do not attribute the effect to any specific change in the FLINT code
  and we did not investigate the influence of hardware.
* **Status of the Feitsma–Galway list:** the correctness of both modes below 2^64 remains conditional;
  we did not repeat the computation that generated the list.
* Release 3 has not yet undergone independent review; mutual checking by two AI agents does not
  replace it.
