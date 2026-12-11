# Resolution of the review comments / Rozstrzygnięcie uwag recenzji

Full reasoning: `RESPONSE.en.md` / `RESPONSE.pl.md`; in the paper: Appendix B (PL: Dodatek B).
Verdicts: **A** = accepted after our own check (przyjęta po własnym sprawdzeniu); **A\*** = accepted with a
reservation about the argument (przyjęta z zastrzeżeniem metody); **own** = our own finding (uwaga własna).

| No. | Verdict | Our evidence | Change in release 3 | Where |
| --- | --- | --- | --- | --- |
| Z1 | A | Reuse experiment: repeated/fresh time ratio on random 32-bit = 0.68 (KASKADA D), 0.67 (F), 0.85 (FLINT); FLINT/D ratio 0.904 fresh vs 1.132 repeated, 12/12 trials each | New protocol; 8 % claim withdrawn | paper §6.1, §6.4; `research/benchmark/results.json` (`protocol.small_reuse`) |
| Z2 | A | FLINT 3.6.0 native faster than both modes on 8/8 sets; matched builds: version effect 0.65–0.82, build effect 0.94–1.00; `bench3.c` seed/order effect ≤ 1.0 % | Abstract, §6, §7 rewritten | §6.3–6.5; `matched_flint.json` |
| Z3 | A | FLINT 3.6.0 docs: `n_is_probabprime` obsolete wrapper (times equal within 3 %); PARI docs: all composites ≤ 2^64 detected; GMP certain only up to 35·2^46 (probe) | Classes D/F withdrawn; Table 6.1 by guarantee | §6.2 |
| Z4 | A | Full list scanned twice (Codex `scan.c`, Claude `fg_crosscheck.c`): 0 acceptances by F and D | One standard for F and D; own proof / third-party result / hypothesis distinguished | §4.5.2, Thm 4.8, §5.6 |
| Z5 | A | FLINT history and 3.4.0 source: base-2 test + 2314-entry exception table below 2^32 | FLINT 3.4 cited; W3a marked known | §4.5.1, Table 7.1 |
| E1 | A | 118,968,378 Fermat vs 31,894,014 strong (counted on the list) | Clarified | §2.2, §5.6 |
| E2 | A | J. reine angew. Math. 78 (1874) 46–62 | Reference [21] | References |
| E3 | A | k(9901) = 6; k = 7 for 239, 4649, 909091 (`verify_errata.py`) | Sentence corrected | §3.4 |
| E4 | A | 64th odd prime = 313 | “≤ 313” in new tables | §6 |
| E5 | A | 3 × 3000 = 9000 numbers, 18,000 checks | Corrected | §3.4 |
| E6 | A | Window centres incl. 2^64 − 2^32 | Fifth boundary added | §5.2 |
| E7 | A\* | Exact Mann–Whitney p = 0.18 reproduced, but repetitions are serially correlated, so p is only indicative; new protocol decides | Claim withdrawn | §6 |
| E8 | A | C/c ≈ 892 ≈ 10^2.95 | Corrected | §4.2 |
| E9 | A | ψ12 = 318665857834031151167461 passes 12 bases; 3.3e24 is ψ13 | Comment fixed, no functional change | `src/primelab.h`, `src/E9.diff` |
| E10 | A | 117.6 / 79.3 = 1.48 | Added | §5.3 |
| E11 | A | Literal string in `library_bench.c` | Versions read from loaded libraries | `research/benchmark/raw/*/versions.log` |
| E12 | A | Own sabotage test: 0 of 638 forged certificates accepted, 15 tamperings rejected | Script and log added | §5.5; `research/review-tools/` |
| P3 | own | Data race (UB) in the reviewer's `indep.c` `p3()`; fixed copy; 3 runs with equal digests, 0 mismatches | Corrected tool; original untouched | §5.7; `research/review-tools/` |
| bench3 | own | Fixed seed and fixed order tested: ≤ 1.0 % effect at 100,000 numbers | Reviewer's Z2 conclusion stands | §6.4 |
