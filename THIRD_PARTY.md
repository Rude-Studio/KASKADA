# Third-party material and redistribution status

The **public repository** contains the project's own material, short quotations and references, and
three factual datasets from the AI review packages (below). Material whose redistribution has not been
cleared stays in the **internal archive** (the full release package), unchanged, and is listed here and
with exact hashes in [INVENTORY.md](INVENTORY.md) so that its absence is visible. This includes the
studio operator's post-release adjustments of three release-2 scripts (`history/v2/operator-repair/`),
withheld by the author's decision until their rights are established. No permission has been assumed,
and the project's licences do not apply to any material listed here except as stated.

| Material | Location in the internal archive | In the public repository? | Licence / terms |
| --- | --- | --- | --- |
| Fable's verification package for release 2, `prime-numbers-v2-weryfikacja` | `review/original/prime-numbers-v2-weryfikacja.zip` (unmodified, SHA-256 `bcf8894d288312dade1f982365406815f2820314d3e302cd7de390f45c3bb448`) | **no** (one dataset yes, see below) | no licence notice in the package. Commissioned by the author with his own account; he approved publication subject to the rights to redistribute. No verified rights basis for the expressive texts and code, so the ZIP is withheld ([review/REVIEW_MATERIALS.md](review/REVIEW_MATERIALS.md)) |
| Fable's P2 survivor records `logs/indep_p2_survivors.txt` | public at `review/evidence/fable-v2/indep_p2_survivors.txt` (byte-identical member) | **yes** | factual machine-recorded data; CC BY 4.0 only to the extent the author holds rights; attribute to Fable (AI Research Reviewer) |
| Fable's `indep.c` (corrected copy), `indep.c.diff`, `p3_digest_only.patch` (contain the reviewer's code) | `research/review-tools/src/indep.c`, `research/review-tools/*.diff`, `*.patch` | **no** | reuse and modification of the reviewer's code not cleared; the P3 result and our run logs (`research/review-tools/logs/`) are public |
| Astra's review of release 3, `KASKADA_v3_recenzja` (report, PDF, scripts, logs, results) | `review/original/KASKADA_v3_recenzja.zip` (unmodified, SHA-256 `ea053389f2c9e5a11c38345efed6d5c6ff0776ca54742cfe713a286b327fc1b2`) | **no** (two datasets yes, see below) | no licence notice in the package. Commissioned by the author with his own account; publication approved subject to the rights to redistribute. Withheld: no verified rights basis for the texts and code; contains a capture of the mirror's HTML page, third-party Crossref response fields and embedded DejaVu Sans font subsets whose notices are not supplied ([review/REVIEW_MATERIALS.md](review/REVIEW_MATERIALS.md)) |
| Astra's Intel data `results/intel.csv`, `results/reanalysis.json` | public at `research/replication-intel/astra/results/` (byte-identical members) | **yes** | factual measurements and statistics; CC BY 4.0 only to the extent the author holds rights; attribute to Astra (AI Research Reviewer). Our re-analysis script (MIT) and its result `reanalysis_v31.json` are public |
| Copies of Astra's Intel scripts and logs (`bench_three.{c,py}`, `statistics_review.py`, `corpus.c`, `corpora.py`, four logs, `SHA256SUMS.subset`) | `research/replication-intel/astra/` (byte-identical) | **no** | as for the package |
| Astra's counterexample scripts (`proth.py`, `depth.c`, `raw7.c`) | only inside the original ZIP | **no** | as for the package; their results are cited as the reviewer's evidence. Our log of re-running `proth.py` (`research/review-tools/logs/astra_proth_v3_replay.log`) is public |
| Feitsma–Galway list, `2-SPRP-2-to-64` mirror | not included | no | third-party data; obtained from the public mirror and pinned by size, SHA-256 and MD5 (`research/verification/findings.md`, `REPRODUCE.md`) |
| GMP 6.3.0 | not included (Ubuntu package) | no | dual: LGPL v3 or later / GPL v2 or later |
| FLINT 3.4.0 (package), 3.4.0 and 3.6.0 (source); `libflint24 3.6.0-3` (Debian, Astra's run) | not included | no | LGPL v3 or later according to upstream: the FLINT 3.1.0 release notes record the change from "LGPL 2.1 or later" to "LGPL 3 or later", which covers 3.4.0 and 3.6.0 (<https://flintlib.org/doc/history/flint3/v3-1.html>, checked 11 December 2026). **Unresolved discrepancy:** the archived release-2 records `history/v2/supplement/docs/PROVENANCE.md` and `docs/API-notes.md` list FLINT 3.4.0 (Ubuntu package `3.4.0-1`, taken from its copyright file) as LGPL-2.1+. Those historical files are kept byte-identical; the licence files inside the 3.4.0 package and tarball were not re-inspected for this edition. |
| PARI/GP 2.17.3 (package), 2.17.4 (source) | not included | no | GPL v2+ |
| MPFR 4.2.2 | not included (Ubuntu package) | no | LGPL v3 or later |
| Math::Prime::Util 0.75 | not included (CPAN) | no | same terms as Perl |
| Font subsets embedded in the five public PDFs (82 in each edition 3.2 PDF, 70 in each release-3 PDF, 57 in release 2): DejaVu Sans/Sans Mono/Serif and DejaVu Math TeX Gyre 2.37, Noto Serif 2.004, Mozilla Bullet 1.1 | embedded only, inside `paper/*/paper.pdf`, `history/v2/paper.pdf` and `history/v3/paper/*/paper.pdf`; no standalone font files | embedded subsets only | DejaVu: Bitstream Vera and Arev licences, DejaVu changes and math extensions public domain; Noto Serif: SIL OFL 1.1; Mozilla Bullet (Firefox's internal list-marker font): MPL 2.0. Subsetting dropped the licence records, so the notices, the basis for redistribution in PDF form and the source location are in [LICENSES/fonts/](LICENSES/fonts/README.md). The PDFs are unchanged; the project does not relicense the fonts |
| Handbook of Applied Cryptography, ch. 4 (cited, Note 4.45) | not included; cited | no | CRC Press; the free chapter permits personal copies only |
| Excerpts of library documentation/source cited in the paper | quoted briefly with references | quotation only | respective licences |

Pinned download hashes: `research/benchmark/source-sha256.txt`, `history/v2/supplement/work/bench/SHA256SUMS`.

Naming the AI reviewers Fable and Astra and describing their findings in the paper, the review
responses and `review/REVIEW_SUMMARY.md` follows the author's brief for release 3.2. Fable and Astra
are AI systems: they are credited for their work, but they are not treated as rights holders or
licensors. The author's approval to publish the review materials is conditional on the rights to
redistribute them; it is not a legal guarantee, and it was not extended beyond the components cleared
by the audit ([PUBLICATION_CHECKLIST.md](PUBLICATION_CHECKLIST.md), item 5).

The project's own code is licensed under MIT and its own text, figures and data under CC BY 4.0,
only to the extent that the project holds rights ([LICENSING.md](LICENSING.md)). Neither licence
extends to any material in the table above, except that the three public reviewer datasets marked
"yes" are offered under CC BY 4.0 only to the extent the author holds rights in them.
