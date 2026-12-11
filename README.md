# KASKADA: Computational Verification of a 64-bit Primality Test and Critical Replication of Performance Benchmarks

**Rude Studio · Research Paper 001 · Edition 3.2** — paper in English and Polish, code, data and review
history.

Polish edition: *KASKADA: weryfikacja obliczeniowa 64-bitowego testu pierwszości i krytyczna replikacja
pomiarów wydajności* ([`paper/pl/`](paper/pl/), summary [below](#streszczenie-pl)).

> **Edition 3.2 · 11 December 2026.** [GitHub release v3.2](https://github.com/Rude-Studio/KASKADA/releases/tag/v3.2).
> **Archived on Zenodo:** [DOI 10.5281/zenodo.25099510](https://doi.org/10.5281/zenodo.25099510) (edition 3.2).
> All versions: [DOI 10.5281/zenodo.25099509](https://doi.org/10.5281/zenodo.25099509).
> arXiv submission is pending ([PUBLICATION_CHECKLIST.md](PUBLICATION_CHECKLIST.md)).
>
> **Review status.** The work was reviewed only by AI systems (Fable, Astra and independent AI-based
> checks). **No independent human peer review has taken place**, and the AI reviews are not formal
> peer review. Independent expert review is welcome — see [Contact](#contact).

## The project in brief

KASKADA started from a question posed by **Konrad Wybraniec**: can digit patterns and divisibility
rules reject composite numbers immediately, and do further patterns lead to an efficient primality
test? Over three releases the project turned that question into a cascaded 64-bit primality test,
verified it against all entries of the Feitsma–Galway list of base-2 strong pseudoprimes below 2^64
(a third-party enumeration whose completeness the guarantee assumes), and then subjected its own
earlier performance claims to a critical replication — which withdrew them.

The research was carried out as a human-led, AI-executed project:

* **Konrad Wybraniec — Author & Research Project Lead.** Initiated the research and set its question,
  direction, scope and priorities ("scientific integrity before attractive results"); supervised and
  administered the work across releases; commissioned two independent AI reviews and had every
  finding resolved and recorded; decided authorship, credit, licensing and the publication boundary.
  He accepts responsibility for the final scientific content, including the AI-assisted parts.
* **Runa (Claude) and Runa (Codex) — AI Research Contributors.** Two AI agents that developed the
  algorithm, analysed the literature, wrote the proofs, code and experiments, drafted both language
  versions, and cross-checked each other's work.
* **Fable and Astra — AI Research Reviewers.** AI systems that reviewed releases 2 and 3 with their own
  reproduction packages; Astra also carried out the release checks of Edition 3.2.

Konrad Wybraniec does not claim to have personally written the code or proofs or run the experiments;
who did what is documented per release in [CONTRIBUTIONS.md](CONTRIBUTIONS.md) and
[AI_PARTICIPATION.md](AI_PARTICIPATION.md).

**What the algorithm is.** KASKADA is built from known parts: a small-divisor sieve (multiplicative
divisibility tests up to 313), a base-2 strong probable-prime test in Montgomery arithmetic, a table of
the 1937 base-2 strong pseudoprimes below 2^32 that survive the sieve, and above 2^32 either an
extra-strong Lucas test (mode F) or six further Miller–Rabin bases (mode D). It is not a new primality
test, and in every measured configuration FLINT 3.6.0 `n_is_prime` was faster than both modes.

## Key results (bounded)

| Question | Answer | Evidence |
| --- | --- | --- |
| Is KASKADA correct on the whole uint64 range? | **Conditionally, in the reference configuration.** With sieve depth k = 64 and the canonical 1937-entry exception table, both modes rejected all **31,894,014** base-2 strong pseudoprimes below 2^64 of the Feitsma–Galway list (full scan repeated in release 3.1 with a corrected scanner and a strict success criterion). KASKADA is therefore exact for every n < 2^64 **provided the list is complete** (a third-party computation we did not repeat) and the implementation is correct (tested, not formally proven). Without the list, exhaustive sieve verification covers only n < 2^36 (mode F) and n < 2^34 (mode D). | paper Def. 4.1, Thm 4.8, §5.6, §5.9; `research/verification/` |
| Does the guarantee depend on the configuration? | **Yes.** Other sieve depths or tables are not covered: at k = 63 both modes accept 390,937 = 313 × 1249, and without the table they accept 514,447. The public API therefore accepts only k = 64 with a table identical to the canonical one; any other configuration, a missing or damaged table or missing initialisation is a controlled error, and the Boolean functions then return "not prime". | paper §4.5, Remark 4.1a; `src/README.md`, `src/test_api.py` |
| Is KASKADA faster than FLINT 3.6.0? | **No, in the measured configurations.** By the median of paired per-series time ratios, FLINT 3.6.0 `n_is_prime` was faster than both modes on all 8 input sets on our AMD Zen 3 machine (native build; FLINT/F 0.70–0.94, FLINT/D 0.28–0.94) and in the reviewer's external replication on an Intel Xeon (Debian package; FLINT/F 0.692–0.909, FLINT/D 0.306–0.880). Platform, binary and harness differ between the two, so the size of the differences is not attributed to the CPU. | paper §6.3, §6.6; `research/benchmark/`, `research/replication-intel/` |
| Why did release 2 report advantages? | With packaged FLINT 3.4.0 on our machine KASKADA F was faster on 7 of 8 sets and D on 2 (e.g. 31×32-bit semiprimes, FLINT/D 1.41); with natively built FLINT 3.6.0 on none. Matched builds put most of the change on the FLINT version (3.6.0/3.4.0 time ratio 0.65–0.82 with identical flags) and little on how 3.4.0 was obtained (packaged vs native 3.4.0: 0.94–1.00, a contrast that mixes packaging and compilation flags). On random 32-bit inputs, re-timing one small data set — the release-2 protocol — additionally flatters KASKADA. No causal claim about a specific code change or hardware mechanism. | paper §6.4–6.5, Appendix B |
| Faster than GMP and PARI/GP? | KASKADA F was 1.41–22.7× faster than GMP and PARI/GP on AMD, but those are general-purpose tests for numbers of any size; this is not a measure of the algorithm's quality. | paper §6.3, §7.1 |
| What is new? | Modest: a systematisation of digit/block rules and their limits; an exact derivation and calibration of the **known** trial-division threshold rule (Maurer 1995; HAC Note 4.45 — not our rule); open computational proofs; a measured example of micro-benchmark bias. KASKADA is not a new primality test, and FLINT 3.6.0 was faster in both tested configurations. Priority of individual results was not established by a systematic literature search. | paper §7, [LIMITATIONS.md](LIMITATIONS.md) |
| Pocklington certificates (n ≥ 2^64) | Outside KASKADA's uint64 domain, handled by a separate program. The generator has a bounded witness budget (2–199): no certificate means **inconclusive**, not composite. The verifier has an explicit schema and distinguishes `False`, a format error and a crash. | paper §5.5, §5.9; `src/pocklington.py` |

**Limitations in one paragraph.** Correctness below 2^64 rests on a third-party enumeration that we
did not repeat and on testing, not formal proof, of the implementation; the guarantee covers only the
reference configuration; the timing results are specific to the measured machines, builds and
harnesses; the full list scans and timing campaigns are historical runs that were not repeated for
this edition; priority of individual results was not established by a systematic literature search.
Details: [LIMITATIONS.md](LIMITATIONS.md) and the paper's §7.

## How the conclusions changed under review

Release 2 claimed benchmark advantages over FLINT; after Fable's review, release 3 withdrew them with
a new measurement protocol and matched library builds. After Astra's review (verdict *major
revision*), release 3.1 bound the correctness claims to the verified configuration, made the API
reject every other configuration, and turned the reviewer's counterexamples into regression tests.
Edition 3.2 is the copyedited, bilingual, publication-ready version. Each finding and its resolution
is recorded: [review/REVIEW_SUMMARY.md](review/REVIEW_SUMMARY.md), [CHANGELOG.md](CHANGELOG.md),
archived releases in [`history/`](history/). Which original review materials are redistributed, and
which are withheld and why, is listed in [INVENTORY.md](INVENTORY.md) and
[THIRD_PARTY.md](THIRD_PARTY.md).

## Quick start

Linux x86-64, GCC with `__int128`, Python 3.11+. From the repository root:

```bash
mkdir -p ../work
gcc -O3 -std=c11 src/kaskada.c src/example.c -lm -o ../work/kaskada   # uses history/v3/src/primelab.h
../work/kaskada src/exc32.bin 514447        # F: not prime; D: not prime
PYTHONDONTWRITEBYTECODE=1 python3 -B src/test_api.py ../work          # API regression tests
PYTHONDONTWRITEBYTECODE=1 python3 -B src/test_pocklington.py          # certificate tests
```

```c
#include "primelab.h"            /* compile together with src/kaskada.c */

if (kaskada_init_file(KASKADA_DEPTH, "src/exc32.bin") != 0) {
    /* configuration error: the file is not the canonical little-endian table */
}
int prime;
if (kaskada_classify(n, KASKADA_MODE_F, &prime) == 0) {
    /* prime is 1 or 0 for the uint64_t n (KASKADA_MODE_D for mode D) */
}
```

Initialise once, in one thread, before concurrent queries; details in [src/README.md](src/README.md).
If you need a fast 64-bit primality test in production, use a maintained library: FLINT 3.6.0
`n_is_prime` was faster than both modes in every configuration measured with it.

## Reproducibility

[REPRODUCE.md](REPRODUCE.md) gives the exact commands for:

* **current regression checks** — repository manifest, the 52-entry release-2 manifest, C API and
  Pocklington tests, the full-list scanner's failure gates and the errata checks (offline);
* **the full Feitsma–Galway scan** — download of the pinned 194 MiB list and a scan of all 31,894,014
  pseudoprimes in both modes (needs about 1 GiB of scratch space);
* **rebuilding the paper** — HTML byte-for-byte from the sources, PDF via Firefox;
* **the benchmark build** — third-party libraries are downloaded and checked against pinned hashes,
  never redistributed.

`MANIFEST.sha256` lists the SHA-256 of every file (`sha256sum -c MANIFEST.sha256`).

## Repository layout

| Path | Contents |
| --- | --- |
| [`paper/en/`](paper/en/), [`paper/pl/`](paper/pl/) | The paper in English and Polish (PDF and self-contained HTML) |
| [`paper/build/`](paper/build/) | Sources and build chain of the paper |
| [`src/`](src/) | Public C API (`primelab.h`, `kaskada.c`), example, canonical exception table, Pocklington layer, regression tests |
| [`research/verification/`](research/verification/) | Provenance of the Feitsma–Galway list, the release-3 full scan, the release-3.1 summary |
| [`research/review-tools/`](research/review-tools/) | Corrected full-list scanner and its failure gates, P3 tools, errata checks, run logs |
| [`research/benchmark/`](research/benchmark/) | Release-3 benchmark: harness, raw timings, environment, results, matched FLINT builds |
| [`research/replication-intel/`](research/replication-intel/) | The reviewer's Intel Xeon timing data and our independent re-analysis of it |
| [`review/`](review/) | Responses to both reviews, the A01–A18 resolution matrix, review summary, audit of the original AI review packages ([REVIEW_MATERIALS.md](review/REVIEW_MATERIALS.md)), correction register, Fable's P2 dataset |
| [`history/v3/`](history/v3/), [`history/v2/`](history/v2/) | Releases 3 and 2 as reviewed; the release-2 supplement is byte-identical to the original release |
| [INVENTORY.md](INVENTORY.md) | Material kept out of this repository, with hashes and reasons |
| [LICENSE](LICENSE), [LICENSING.md](LICENSING.md), [`LICENSES/`](LICENSES/) | Licences and the file-by-file rights map |
| [PUBLICATION_CHECKLIST.md](PUBLICATION_CHECKLIST.md) | Decided items, pending publication steps and open questions |
| [CHANGELOG.md](CHANGELOG.md), [LIMITATIONS.md](LIMITATIONS.md), [THIRD_PARTY.md](THIRD_PARTY.md) | History of changes, known limitations, third-party material |
| [CONTRIBUTIONS.md](CONTRIBUTIONS.md), [AI_PARTICIPATION.md](AI_PARTICIPATION.md), [CITATION.cff](CITATION.cff) | Contributions, AI participation statement, citation metadata |

No third-party library, binary or the pseudoprime list is redistributed. The PDFs contain embedded
subsets of third-party fonts (DejaVu, Noto Serif, Mozilla Bullet); their licences are in
[`LICENSES/fonts/`](LICENSES/fonts/README.md).

## Licence

`Copyright (c) 2026 Konrad Wybraniec`, to the extent of rights actually held.

| Material | Licence |
| --- | --- |
| Code, scripts, tests, build tooling | [MIT](LICENSE) |
| Paper (EN/PL), own documentation, original figures, own research data | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Font subsets embedded in the PDFs | their own licences (Bitstream Vera/Arev, SIL OFL 1.1, MPL 2.0) — see [`LICENSES/fonts/`](LICENSES/fonts/README.md) |
| Third-party material, quotations, reviewer materials not cleared for redistribution | not licensed by this project — see [THIRD_PARTY.md](THIRD_PARTY.md), [INVENTORY.md](INVENTORY.md) |

Parts of the work were produced by AI systems; the licences do not claim that every such part is
protected by copyright. File-by-file scope: [LICENSING.md](LICENSING.md).

## Citation

The formal bibliographic author is Konrad Wybraniec ([ORCID 0009-0008-2713-3328](https://orcid.org/0009-0008-2713-3328);
machine-readable: [CITATION.cff](CITATION.cff)):

> Konrad Wybraniec. *KASKADA: Computational Verification of a 64-bit Primality Test and Critical
> Replication of Performance Benchmarks.* Rude Studio, Research Paper 001, Edition 3.2.
> 11 December 2026. https://doi.org/10.5281/zenodo.25099510.
> AI Research Contributors: Runa (Claude), Runa (Codex).
> Not formally peer reviewed.

Please keep the AI contributor credit when citing. Use the edition-specific DOI above to cite the
archived release; the [GitHub tag v3.2](https://github.com/Rude-Studio/KASKADA/releases/tag/v3.2)
remains unchanged. The DOI and ORCID were added to the main branch after archiving.

## Contact

Konrad Wybraniec — konrad.wybraniec@gmail.com. For bug reports, questions about the results and
research discussion, please prefer **GitHub Issues** of this repository.

## Streszczenie (PL)

**KASKADA: weryfikacja obliczeniowa 64-bitowego testu pierwszości i krytyczna replikacja pomiarów
wydajności** — Rude Studio, Research Paper 001, wydanie 3.2. Autor: Konrad Wybraniec (autor
i kierownik projektu badawczego). Współtwórcy AI (AI Research Contributors): Runa (Claude) i Runa
(Codex); recenzentki AI (AI Research Reviewers): Fable i Astra.

KASKADA to test pierwszości liczb 64-bitowych złożony ze znanych elementów: sita małych dzielników,
silnego testu przy podstawie 2, tablicy 1937 wyjątków oraz testu Lucasa (tryb F) albo sześciu
dalszych podstaw Millera–Rabina (tryb D). Pytanie badawcze postawił Konrad Wybraniec: czy wzorce
cyfrowe i reguły podzielności pozwalają natychmiast odrzucać liczby złożone i czy dalsze wzorce
prowadzą do wydajnego testu pierwszości. W konfiguracji referencyjnej (głębokość sita 64,
kanoniczna tablica) oba tryby odrzuciły wszystkie 31 894 014 silnych pseudopierwszych przy
podstawie 2 poniżej 2^64 z listy Feitsmy–Galwaya, więc KASKADA jest dokładna w całym zakresie
uint64 pod warunkiem kompletności tej zewnętrznej listy i poprawności implementacji. Inne
konfiguracje sita i tablicy nie są objęte gwarancją, a publiczne API je odrzuca. Krytyczna
replikacja pomiarów na AMD i w niezależnym przebiegu na Intel Xeon pokazała, że dawne przewagi nad
FLINT wynikały głównie z wersji biblioteki oraz — dla losowych liczb 32-bitowych — z protokołu
pomiaru; FLINT 3.6.0 był szybszy od obu trybów na wszystkich ośmiu zbiorach. Praca nie wnosi nowego
testu pierwszości; jej wkład jest skromny i opisany wraz z ograniczeniami nowości. Recenzje
(Fable, Astra) oraz niezależne kontrole manuskryptu i wyników obliczeniowych wykonały systemy AI —
nie jest to formalna recenzja akademicka przeprowadzona przez człowieka. Kod jest udostępniony na
licencji MIT, a tekst, dokumentacja, własne rysunki i dane — na licencji CC BY 4.0 (zakres:
`LICENSING.md`). Publikacja po polsku: `paper/pl/`.
Kontakt: konrad.wybraniec@gmail.com; zgłoszenia błędów i dyskusję naukową najlepiej prowadzić przez
GitHub Issues repozytorium.
