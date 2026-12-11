# Known limitations and open problems (release 3.2)

Edition 3.2 (including its editorial revision) is a publication edition of release 3.1: no experiment
was repeated or added, so the scientific limitations below are those of release 3.1.

Scientific
* **Correctness below 2^64 is conditional and configuration-bound.** It holds only for the reference
  configuration (sieve depth 64, the canonical 1937-entry table `src/exc32.bin`), provided the
  Feitsma–Galway list is complete (a third-party computation we did not repeat) and the 64-bit arithmetic
  and its execution are correct (tested by random vectors, boundary values, windows near 2^64 and the full
  list scan — not formally proven). Unconditional, self-contained verification covers only n < 2^36
  (mode F) and n < 2^34 (mode D). Other depths are known to fail (390,937 at k = 63); release 3.1 does not
  define tables T_k for them and the API rejects them.
* **Independence of the computational evidence is partial.** Both full-list scanners use the same list
  (one genealogy) and the same KASKADA code under test; only their control implementations (MR, Lucas) are
  independent. The scan of the whole cascade does not by itself show that the seven Miller–Rabin bases
  suffice — that was shown for this list by the reviewer's separate pure-MR7 run. The old 64-bit
  cross-check tests (MR12, MR7, BPSW in `primelab.c`) share REDC with F/D. P2 of the release-2 review
  checked only every sixteenth prime in [2^32, 2^36).
* **What was re-run in 3.1:** the full list scan (corrected scanner, plus an independent re-run by the second
  agent and a k = 63 mutation test), API regressions, certificate tests, the PL/EN build. Everything else —
  the sieve verifications to 2^34/2^36, 200 million random draws, P3 windows, all timings — is historical
  and was not repeated.
* **Pocklington layer (W4).** The generator searches witnesses only in 2–199 and runs bounded Pollard rho;
  it may return no certificate for a prime (inconclusive), e.g. the reviewer's 565-bit Proth prime. Leaves
  q < 2^64 rely on the seven-base Miller–Rabin result (same list). The verifier has no resource budget for
  arbitrarily large proofs and assumes the certificate is not mutated during verification.
* **Measurements.** Our timings come from one AMD Ryzen 5 5600H (Zen 3) under one Linux kernel. The
  reviewer's Intel Xeon replication is one further configuration that differs at once in CPU, OS, FLINT
  binary (Debian package), compiler and harness, in a shared environment; it confirms the direction of the
  16 medians but does not isolate any single factor. GMP, PARI and Math::Prime::Util were not re-measured on
  Intel. Bootstrap intervals over 8 series describe within-session variability only and give no
  simultaneous coverage.
* **API wrapper not timed.** All timings (ours and the reviewer's) concern the release-3 call path. The 3.1
  API adds a configuration check that was not measured; the timings are not attributed to it.
* **Builds.** "Native" FLINT was built without assembly routines (no `m4`); both configurations use the
  packaged GMP 6.3.0; native PARI links the packaged GMP. Math::Prime::Util is timed only through Perl/XS.
* **Mechanisms not separated.** The data-reuse bias (§6.4) is consistent with branch-predictor and cache
  learning, but no hardware counters were read. CPU boost was not disabled; frequency was recorded.
* **Version effect not attributed** to a specific FLINT code change or build flag.
* **Novelty and priority.** KASKADA is assembled from known components (trial division, strong
  probable-prime tests, Lucas tests, tables of pseudoprimes) and is not a new primality test. No
  systematic literature search was carried out, so priority is not claimed for any individual result;
  precedence statements rest on the cited sources (e.g. Maurer 1995 and HAC Note 4.45 for the
  threshold rule, added in 3.1 after the review). The divisibility rules underlying the original idea
  are classical.
* **Mode D vs mode F.** The data do not establish that either mode is preferable on the whole uint64
  range; comparisons between F and D are limited to the measured input sets and configurations.
* **Packaged vs native FLINT 3.4.0.** That contrast mixes packaging (distribution binary vs local build)
  and compilation flags; it is not a pure flag effect.
* **Optimisations of KASKADA** proposed in §7.4 were neither implemented nor measured.
* **No human peer review.** The reviews by Fable (release 2) and Astra (release 3 and Edition 3.2) and
  the other independent AI-based checks of the manuscript and computational results were done by AI
  systems; they are not formal academic peer review by humans. No human expert has assessed the
  proofs, the novelty or the significance of the work.

Package and process
* Code is licensed under MIT and the text, figures and own data under CC BY 4.0, only to the extent
  that rights are actually held (`Copyright (c) 2026 Konrad Wybraniec`; [LICENSING.md](LICENSING.md));
  whether AI-generated parts attract copyright at all depends on the jurisdiction. The dated release is
  recorded in `CITATION.cff` (2026-12-11); the archived edition has DOI
  [10.5281/zenodo.25099510](https://doi.org/10.5281/zenodo.25099510). arXiv submission remains pending
  ([PUBLICATION_CHECKLIST.md](PUBLICATION_CHECKLIST.md)).
* `CITATION.cff` can state only one licence relation (a list means "either licence"); it gives MIT for
  the repository and CC BY 4.0 for the paper (`preferred-citation`). The per-file scope is in
  `LICENSING.md`.
* The original review packages, the remaining copies of the reviewer's scripts and logs and the code
  derived from Fable's verifier are not part of the public repository, because no verified rights basis
  for their redistribution has been established ([INVENTORY.md](INVENTORY.md)). The review-archive
  checks of `REPRODUCE.md` and the reviewer's counterexample scripts therefore need the internal
  archive; the re-analysis of the Intel data runs from the public repository on the two public datasets.
* The historical release-2 scripts in `history/v2/supplement/` are the original ones (restored in 3.2);
  they write dependencies and binaries next to themselves and must be run only in a copy of that
  directory (paper Appendix A.2). The studio operator's later cache-aware copies of three of them
  (`history/v2/operator-repair/`) are withheld from the public repository until their rights are
  established; `research/benchmark/prepare.sh` therefore needs a pre-filled dependency cache when run
  from the public repository ([REPRODUCE.md](REPRODUCE.md), [INVENTORY.md](INVENTORY.md)).
* PDF printing needs Firefox and geckodriver (`paper/build/print_pdf.py`); PDF bytes differ between Firefox
  versions and font sets. HTML is reproducible byte-for-byte from the sources.
* `check_parallel.py` checks structure, numbers, citations and placeholders of PL/EN, not the meaning of the
  translation; the meaning was checked by reading (see QA reports), not by a tool.
* The SFU address of the Feitsma–Galway list returned HTTP 404 during the review; the list was obtained from
  the miller-rabin.appspot.com mirror and pinned by size, SHA-256 and the MD5 of the text. Availability of
  external URLs is not guaranteed. Third-party libraries and the 194 MiB list are not redistributed.
* Three historical release-2 result files (`history/v2/supplement/qa/evidence/benchmark/results.json`,
  `versions.json`, `runner.log`) contain absolute paths of the original build directory (a generic
  `runner` account in the original working directory). They hold no credentials or personal data and are
  kept byte-identical to the original release manifest by decision of the author.
* No raster images were generated; the only figure is a vector chart produced from the data.
