# Changelog

Edition 3.2 is dated 11 December 2026. Dates of earlier internal releases are working dates,
not public release dates ([PUBLICATION_CHECKLIST.md](PUBLICATION_CHECKLIST.md)).

## Edition 3.2 — Zenodo archive and ORCID metadata, 11 December 2026

* Published the public Zenodo archive, edition DOI [10.5281/zenodo.25099510](https://doi.org/10.5281/zenodo.25099510)
  (all versions: [10.5281/zenodo.25099509](https://doi.org/10.5281/zenodo.25099509)), and recorded the author ORCID
  [0009-0008-2713-3328](https://orcid.org/0009-0008-2713-3328). Updated the README, citation metadata,
  publication checklist, limitations and repository manifest on the main branch. The tag v3.2,
  archived PDFs, scientific content, source code, datasets and historical archives remain unchanged.
  arXiv submission is pending.

## Edition 3.2 — release metadata, 11 December 2026

* Recorded the release date in both citation entries, linked the GitHub release, and updated the
  publication checklist and status wording. The reviewed scientific content, source code, historical
  archives, datasets and licence texts are unchanged. DOI and arXiv identifier remain pending.

## Edition 3.2 — publication-ready package

Final packaging for publication on the basis of the author's decisions; no new experiment and no
change to any scientific result, algorithm, proof or numerical finding. Edition number unchanged. The
package was prepared for publication before the release-metadata update above. Every packaging change, with its reason and rights basis:

* **Authorship, responsibility and contact** (author's decision). The author accepts responsibility
  for the final scientific content including AI-assisted contributions; contact
  konrad.wybraniec@gmail.com, GitHub Issues preferred. Title pages (PL/EN), `README.md`,
  `CONTRIBUTIONS.md`, `AI_PARTICIPATION.md`, `CITATION.cff` (author `email`). The absence of
  independent human peer review is stated explicitly.
* **Copyright and licences** (author's decision). `LICENSE`: the placeholder is replaced by
  `Copyright (c) 2026 Konrad Wybraniec`; `LICENSING.md`, `THIRD_PARTY.md` and the paper's licence
  notice state that the licences apply only to the extent of rights actually held, that Rude Studio is
  the imprint and not a separate rights holder, and that third-party and withheld material is not
  covered.
* **Repository and publication sequence** (author's decision). Repository address
  <https://github.com/Rude-Studio/KASKADA> in the README, the paper and `CITATION.cff`
  (`repository-code`); the preparation-stage package left `date-released`, DOI and
  arXiv ID unset. The release date was added in the subsequent metadata update above. `PUBLICATION_CHECKLIST.md` now separates decided and
  implemented items, steps pending execution (GitHub → Zenodo → arXiv) and open questions.
* **Operator-repair scripts withheld** (author's decision; rights not established).
  `history/v2/operator-repair/` (the three scripts and their record) is removed from the public tree
  and kept unchanged in the internal archive; the original release-2 scripts stay public and
  byte-identical (52/52). New public `INVENTORY.md` lists every withheld file with its SHA-256;
  `REPRODUCE.md` explains how to fill the benchmark dependency cache with the original fetcher.
  `release/make_public.py` now also refuses any public file or (nested) ZIP member whose content equals
  a withheld file.
* **AI review materials** (author's conditional approval, subject to rights). Both original packages
  were audited member by member (provenance, content, licences, privacy;
  `review/REVIEW_MATERIALS.md`, `review/REVIEW_MEMBERS.tsv`). Both ZIP files remain withheld,
  unchanged; three factual datasets are newly public, byte-identical to their members:
  `review/evidence/fable-v2/indep_p2_survivors.txt`,
  `research/replication-intel/astra/results/{intel.csv,reanalysis.json}`. The re-analysis
  `research/replication-intel/reanalyze_intel.py` therefore runs from the public repository (only its
  comments and error message changed; analysis and recorded output unchanged).
* **RR-009** (Astra, editorial release review round 1, documentation only). Exact before/after text of
  register entries R2 and R5 in `review/CORRECTION_REGISTER.md`; the previous register is preserved.
* **Independent release review, round 1** (Astra, documentation only; no PDF or historical file
  changed). RR-001: new `LICENSES/fonts/` with the licence texts of the fonts embedded in the five
  PDFs (DejaVu: Bitstream Vera/Arev; Noto Serif: SIL OFL 1.1; Mozilla Bullet: MPL 2.0) and the basis
  for redistributing them inside the PDFs; `THIRD_PARTY.md`, `LICENSING.md` and the README point to
  it. RR-002: the benchmark preparation in `REPRODUCE.md` and `research/benchmark/findings.md` now
  starts from an empty working directory without the withheld operator-repair fetcher and leads to
  the paths the procedure uses. RR-003: one order for setting `date-released` (on the release day,
  in the commit tagged `v3.2`) in the checklist and the hand-off documents.
* **Historical absolute paths** in three release-2 result files are retained byte-identical by the
  author's decision.
* **README** rewritten English-first for readers new to the project: purpose, roles, bounded results
  and limitations, reproducibility, layout, licence matrix, citation, contact, Polish summary.

## Edition 3.2 — editorial revision

Copyedit and proofreading of the whole manuscript and of the public documentation; licences and
credits as decided by the project lead. No new experiment; no scientific result, assumption, proof or
limitation was changed beyond the corrections of precision listed in the editorial register.

* **Credits.** Konrad Wybraniec is the sole formal author (Author & Research Project Lead;
  Conceptualization, Research Direction, Supervision, Project Administration). Runa (Claude) and
  Runa (Codex) are credited as AI Research Contributors, Fable and Astra as AI Research Reviewers,
  separately from the author line on the title pages, in `CONTRIBUTIONS.md`, `AI_PARTICIPATION.md`
  and in `CITATION.cff` (`authors` and `preferred-citation` list only the formal author; the AI
  credits are in `message` and `notes`).
* **Licences.** Code: MIT (`LICENSE`); paper, documentation, original figures and own data: CC BY 4.0
  (`LICENSES/CC-BY-4.0.txt`); per-file scope and exclusions in the new `LICENSING.md`. Third-party
  material, quotations and the reviewers' materials are not covered. The copyright holder is not yet
  named.
* **Manuscript (PL/EN).** Academic style, terminology, idiomatic Polish and English, equivalence of
  the two versions, notation, numbering, cross-references and bibliography checked section by
  section; internal workflow terms and outdated status notes removed from the current text; the
  pre-publication release checks are described neutrally as independent AI-based checks of the
  manuscript and computational results. Rebuilt from the sources (HTML and PDF).
* **Documentation.** README, contributions, AI participation, limitations, third-party notes, review
  summary and this changelog edited accordingly; new public `PUBLICATION_CHECKLIST.md` separating
  decided items from those still open.
* **Independent release review, round 1.** Redistribution of the reviewers' materials is no longer
  described as requiring the consent of the AI reviewers: the rights holders and terms are to be
  established by the author before any decision (`PUBLICATION_CHECKLIST.md`, item 7;
  `THIRD_PARTY.md`; `CITATION.cff`). The FLINT notice now states the upstream licence (LGPL v3 or
  later since FLINT 3.1.0) and discloses the discrepancy with the archived release-2 record
  (LGPL-2.1+ for the 3.4.0 package). The proposed preprint comments no longer give a page count.
  In the paper (both languages): the historical cross-check of structured composites now states that
  4,001,675 cases were compared across five implementations and the 2,000,208 prime squares were
  checked against mode F alone (§5.2); the interpretation of the sieve-depth trends and model
  residuals follows Table 5.3 (§5.4); the cross-reference to the library benchmark names the
  current release-3 measurements (§5.3); Polish numeral agreement corrected.

## Edition 3.2 — publication edition (working date 11 December 2026)

Final publication edition: **Rude Studio, Research Paper 001**. No new experiments, no change of
scientific conclusions; all verified results and limitations of release 3.1 are kept.

**Identification and authorship**
* New titles — EN: *KASKADA: Computational Verification of a 64-bit Primality Test and Critical
  Replication of Performance Benchmarks*; PL: *KASKADA: weryfikacja obliczeniowa 64-bitowego testu
  pierwszości i krytyczna replikacja pomiarów wydajności*. Series label Research Paper 001.
* Byline as then decided by the project lead: Konrad Wybraniec (initiator and lead of the research
  project; Conceptualization, Research Direction, Supervision, Project Administration), Runa (Claude)
  and Runa (Codex) (AI Research Contributors). Title pages, introduction, contributions section,
  `CONTRIBUTIONS.md`, `README.md` and `CITATION.cff` updated consistently; new `AI_PARTICIPATION.md`.
* Fable and Astra are credited as AI reviewers; their reviews and the pre-publication release checks are
  stated not to be formal academic peer review by humans.

**Editing** (paper)
* Final scientific editing of both language versions: terminology, bibliography, PL/EN parity.
* Release-review findings RR-010–RR-012 resolved: the introduction no longer describes the release-2
  archive as unchanged (RR-010); claims about mode D are limited to the measured data (RR-011);
  the packaged-vs-native FLINT 3.4.0 contrast is described as mixing packaging and compilation flags
  (RR-012).
* Edition-3.2 release review, round 1 (findings RR-001–RR-004, numbered separately from the
  release-3.1 rounds): §6.1 states the 12-base oracle as deterministic below ψ12 of §5.6 instead of
  the rounded 3.19 · 10^23 (which included ψ12 itself; no benchmark input was affected, all are
  below 2^64); the Table 6.3 caption now states the shading rule of §6.1 (median beyond ±5 % and the
  whole 95 % interval on one side of 1); Appendix A.2 passes `BENCH=qa/evidence/benchmark-local` to
  `mk06.py` and says that without it the archived results are read; reference [21] labels the
  retained vol. 77 link as the former citation. No data or result changed.

**History and package**
* The three release-2 scripts changed by the operator after release 2 (`fetch_deps.sh`, `reproduce.sh`,
  `run.py`) were restored byte-for-byte from the original release archive; `history/v2/supplement/`
  now passes its original manifest 52/52. The operator's versions and the description of that repair
  are kept in `history/v2/operator-repair/`. `research/benchmark/prepare.sh` runs the operator's
  cache-aware `fetch_deps.sh` from a scratch copy outside the package.
* Public repository tree separated from the internal archive: `public/` is generated by
  `release/make_public.py` from an explicit allowlist and excludes material without a recorded redistribution
  permission (original review packages, copies of the reviewer's Intel data and scripts, the corrected
  copy of Fable's verifier). It has its own `MANIFEST.sha256`.
* New `review/REVIEW_SUMMARY.md` (reviews, their effect and the closing of release-review findings),
  `release/` texts for the repository description, GitHub release, preprint abstract and
  venue-specific authorship metadata. No licence, URL, DOI or publication date had been assigned (the
  licences were added in the editorial revision).

## Release 3.1 — working date 11 December 2026 (internal release, not published)

Limited publication revision answering Astra's review of release 3 (MAJOR REVISION,
`review/original/KASKADA_v3_recenzja.zip`). Imprint changed to **Rude Studio** (Rude Observatory is a
separate astronomical project; historical documents keep their original names). No new benchmark campaign.
Release 3 is preserved byte-for-byte in `history/v3/` (papers, review responses, changed code).

**Independent release review, round 1 (pre-publication; RR-001–RR-005)**
* PDF: Tables 6.2a/6.2b no longer cut off the last column (MPU); print layout of the ten-column tables fixed.
* §4.5.2 (mode D): the KASKADA D scan is credited with testing the whole mode; the sufficiency of the
  seven bases alone is credited to the reviewer's separate pure-MR7 run (as in §5.9).
* README: the FLINT conclusion is limited to FLINT 3.6.0; packaged FLINT 3.4.0 lost to F on 7 of 8 sets.
* Appendix A.2: the historical commands run in a copy of `history/v2/supplement/` outside the package
  (subshell with `set -eu`, external dependency cache), so the delivered supplement stays unchanged.
* Evidence paths in §3 and erratum E11 now name their base directory.

**Independent release review, round 2 (pre-publication; RR-004, RR-006–RR-009)**
* §5 (opening paragraph): the reproduction command `work/run_all_verification.sh` is now given as a block that
  runs it in an external copy of the supplement, like Appendix A.2; the delivered supplement stays unchanged.
* §5.1: run B compared 32,212,254,720 odd inputs of [2^32, 2^36) with the sieve; the even ones are covered by
  the W0 branch, so the conclusion (not the comparison) covers all 64,424,509,440 numbers.
* §3.5: Theorem 3.9 only implies that no finite automaton recognises exactly the primes; the one-sided
  "never rejects a prime" guarantee is stated for the divisibility rules of §3.1–3.4 with the conditions n ≥ 2
  and n ≠ p; passing the rules for all primes ≤ y suffices to prove primality when y < n < y^2.
* Abstract and §7.1: the GMP/PARI ratio range 1.41–22.7× covers both AMD configurations (the distribution
  minimum is 1.41); §6.3 labels 1.42–22.7× as the native configuration.
* §5.5: numbers ≥ 2^64 are outside KASKADA's uint64 domain; BPSW and Pocklington certificates for them come
  from the separate arbitrary-precision program `pocklington.py`.
* PDF: 55 pages PL, 54 EN (Section 3 print line height adjusted to avoid a nearly blank page).

**Correctness and API (A01–A02)**
* Definition 4.1 introduces the *reference configuration* (k = 64, canonical 1937-entry table); Theorems
  4.6 and 4.8 are restricted to it. Remark 4.1a records the reviewer's counterexamples 390,937 (k = 63) and
  514,447 (no table).
* Result semantics "prime / not prime" (0 and 1 are not prime); W2 described as "does not pass the base-2
  strong test"; Theorem 4.8 and its proof list all early acceptances, the Jacobi-zero rejection, the F→D
  fallback and the six further bases of mode D; W4 is outside the theorem.
* New public C API (`src/primelab.h`, `src/kaskada.c`, `src/example.c`): only the reference configuration is
  accepted; misconfiguration is a controlled error and the Boolean functions then return "not prime";
  `kaskada_classify` reports status. The W0–W3 core is the byte-identical release-3 header
  (`history/v3/src/primelab.h`); timings in the paper concern the release-3 call path.
* Regression tests `src/test_api.py` (both counterexamples reproduced on release 3; 24 misconfigurations;
  201,955 comparisons with release 3 and an independent MR12).

**Certificates (A03–A04)** §5.5 no longer promises a certificate "always": the generator's witness budget
(2–199) is documented and a failure is inconclusive. The reviewer's 565-bit Proth counterexample is a
regression test. `verify` has an explicit schema and distinguishes `False`, `CertificateFormatError` and
crashes (`src/test_pocklington.py`).

**Computational evidence (A05–A06)** Corrected scanner path `research/review-tools/reproduce_fg.py` +
`fg_crosscheck.c` (archive and member hashes, CRC, exact count, endpoints, order, table, MR2/MR12/Lucas
checks, exit status) with 19 negative tests (`test_fg.py`); the full positive scan was repeated (PASS) and
re-run independently by the second agent. Scope corrections: odd-number loop and even branch (§5.1),
shared REDC of the old cross-check tests (§5.2), P2 vs P2b (§5.7), Lemma 4.5 mis-citation (§5.6), MR7 vs
cascade scan (§5.9).

**Mathematics and literature (A07–A10)** Prior art for the trial-division threshold (Maurer 1995; HAC
Note 4.45) and two minima at equality (§4.3, Table 7.1, §7.2–7.3); model limits including the 424-bit
period (§4.3); R = C/c = 892.4; L/C ≈ 1.61 (was 1.64); sources for the extra-strong Lucas parameter
sequence (§4.5.2); Thm 3.6 case p = 2; finite intervals vs density (§3.3); scope of §3.5 and withdrawal of
the "necessary arithmetic" claim; exact P3 window bounds (§5.2); `verify_errata.py` reads the actual P3 log.

**Measurements (A11–A12)** New §6.6 with the reviewer's Intel Xeon replication (raw data and scripts in
`research/replication-intel/`, independent re-analysis `reanalyze_intel.py`: 0 differences). Narrowed
wording: "always/never" replaced by the measured configurations, the 22.7× maximum not generalised,
bootstrap scope stated, causal language in §6.5/§7.1 limited; §7.6 updated.

**Publication (A13–A17)** Standalone PDF printing `paper/build/print_pdf.py` (no project helper);
`check_parallel.py` now compares numbers in math, tables and listings and citation numbers (mutation-tested);
Appendix A.2 points to `history/v2/supplement/`; Appendix B links the English response; new Appendix C;
`review/RESPONSE_ASTRA.{pl,en}.md`, `review/RESOLUTION.md`; `OWNER_DECISIONS.md`; updated README,
LIMITATIONS, CONTRIBUTIONS, THIRD_PARTY, CITATION.cff.

## Release 3 — working date 11 December 2026 (internal release, not published)

Answer to the independent review of release 2 (`review/`). Both languages (PL, EN), HTML and PDF.

**Changed conclusions**
* Withdrawn: “KASKADA D wins by 8 % on 32-bit numbers (random and prime)”, “KASKADA D wins 1.44× on
  semiprimes” as a general statement, and “KASKADA F is 6–45 % faster than FLINT `n_is_prime`”. With FLINT
  3.6.0 (native build) FLINT is faster than both modes on all eight input sets. The release-2 advantages
  partly reappear only against packaged FLINT 3.4.0 (paper §6).
* Withdrawn: the split into “class D” and “class F/PRP” comparisons by interface names (comment Z3);
  methods are classified by documented guarantee (Table 6.1).
* Mode F and mode D now share one evidential standard: exact for n < 2^64 provided the Feitsma–Galway
  list is complete (§5.6, Thm 4.8). Release 2 called D “deterministic per literature” and F “without
  guarantee”.

**New work**
* Full scan of both modes on the 31,894,014 base-2 strong pseudoprimes below 2^64, repeated by a second,
  independent program (§5.6).
* New benchmark protocol and results: 8 × 100,000 numbers, fresh corpora per series, balanced order,
  warm-up, per-element oracle, bootstrap intervals, kernel/end-to-end layers, two library configurations,
  matched FLINT builds, protocol controls for data reuse and seed/order (§6).
* Data race in the reviewer's P3 experiment found, fixed in a separate copy, experiment repeated (§5.7).
* Independent checks of all computable errata (`research/review-tools/verify_errata.py`), own sabotage test
  of Pocklington certificates (§5.5).
* Sections 7 (reassessment) and 8 (threats, contributions, AI participation), Appendix B (resolution of all
  review comments), formal response to the review (PL/EN), repository documentation.

**Corrections (errata E1–E12):** E1 §2.2 and old §7.4; E2 reference [21]; E3 §3.4; E4 labels “≤ 313”;
E5 §3.4; E6 §5.2; E7 withdrawn with old §6; E8 §4.2; E9 comment in `src/primelab.h`; E10 §5.3; E11
versions read from loaded libraries; E12 sabotage script and log. Z5: FLINT 3.4 cited for layer W3a.

**Unchanged:** the KASKADA implementation (`src/primelab.h` differs from release 2 only by the E9 comment),
the exception table, Sections 2–5.5 apart from the marked corrections, the release-2 package (`history/v2/`).

## Release 2 — 10 December 2026
Comparison with GMP, FLINT and PARI/GP; reviewed and superseded. Preserved in `history/v2/`.

## Release 1
Algorithm, theorems, exhaustive verification and own baselines; contained in release 2's supplement.
