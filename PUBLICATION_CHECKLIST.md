# Publication checklist

KASKADA — Rude Studio, Research Paper 001, Edition 3.2.

Edition 3.2 is dated **11 December 2026**, with release tag `v3.2` at
<https://github.com/Rude-Studio/KASKADA>. The reviewed public tree was imported into the private
repository and verified against its manifest. On 11 December 2026 the owner made the GitHub release
public and published the Zenodo archive. The edition-specific DOI is [10.5281/zenodo.25099510](https://doi.org/10.5281/zenodo.25099510);
the all-versions DOI is [10.5281/zenodo.25099509](https://doi.org/10.5281/zenodo.25099509). arXiv submission remains pending. The steps below distinguish
completed preparation from release actions and genuinely open questions.

## Decided and implemented in this package

| Item | Decision | Where implemented |
| --- | --- | --- |
| Title, series and edition | *KASKADA: Computational Verification of a 64-bit Primality Test and Critical Replication of Performance Benchmarks* (PL: *KASKADA: weryfikacja obliczeniowa 64-bitowego testu pierwszości i krytyczna replikacja pomiarów wydajności*); Rude Studio, Research Paper 001, Edition 3.2 | title pages, README, `CITATION.cff` |
| Formal authorship and responsibility | Sole formal author and research project lead: Konrad Wybraniec (research initiation, conceptualization, direction, supervision, project administration). He accepts responsibility for the final scientific content, including AI-assisted contributions, without claiming to have personally written all code or proofs or run all experiments | title pages, §8.2, `CITATION.cff`, README, `CONTRIBUTIONS.md` |
| AI credits | Runa (Claude) and Runa (Codex): AI Research Contributors; Fable and Astra: AI Research Reviewers; shown separately from the author line | title pages, §8.2, `CONTRIBUTIONS.md`, `AI_PARTICIPATION.md`, `CITATION.cff` |
| Review status | No independent human peer review has taken place; the AI reviews are not formal human peer review | title pages, README, `AI_PARTICIPATION.md`, `CITATION.cff` |
| Copyright notice | `Copyright (c) 2026 Konrad Wybraniec`, to the extent of rights actually held; Rude Studio is the project/imprint, not a separate legal rights holder | `LICENSE`, `LICENSING.md`, title pages |
| Licences | Code, scripts, tests and build tooling: MIT. Paper (PL/EN), own documentation, original figures and own research data: CC BY 4.0. No claim of protection for purely AI-generated material; third-party material keeps its own terms | `LICENSE`, `LICENSES/CC-BY-4.0.txt`, `LICENSING.md`, `THIRD_PARTY.md` |
| Contact | `konrad.wybraniec@gmail.com`; GitHub Issues preferred for bug reports and research discussion | title pages, README, `CITATION.cff` |
| Repository address | <https://github.com/Rude-Studio/KASKADA> (confirmed repository and destination of release v3.2) | README, paper, `CITATION.cff` (`repository-code`) |
| Reviewer materials | Staged for the public repository or withheld per component after a provenance, content, licence and privacy audit; withheld components and the step that would release them are listed | `INVENTORY.md`, `THIRD_PARTY.md`, `review/` |
| Operator-repair scripts | The three post-release operator-repair scripts of release 2 are withheld from the public repository until rights are established; the original release-2 scripts remain public and byte-identical | `INVENTORY.md`, `REPRODUCE.md`, `LICENSING.md` |
| Historical absolute paths | Non-sensitive absolute build paths in three historical release-2 result files are retained byte-identical for integrity (52/52 original manifest) | `LIMITATIONS.md` |
| Publication sequence | GitHub → Zenodo → arXiv | this file |

## Release and archival steps

| # | Step | Notes |
| --- | --- | --- |
| 1 | **Import public tree — completed** | Only the reviewed public tree was imported to `main`; fresh-clone verification passed. Commit identity uses a GitHub noreply address. |
| 2 | **Release date and visibility — completed** | The author approved 2026-12-11 for `v3.2` and made the repository public on that date. The tagged commit retains the original release metadata and manifest. |
| 3 | **GitHub release and Zenodo archive — completed** | Public release `v3.2` and [Zenodo record 25099510](https://zenodo.org/records/25099510) are available, including both PDFs, the release source ZIP and font notices/licences. Both DOI redirects were verified on 2026-12-11. The DOI and author ORCID are recorded in `CITATION.cff` and the README in a metadata-only follow-up; the published tag is unchanged. |
| 4 | **arXiv submission** | After Zenodo: arXiv metadata, categories and endorsement are settled at submission (proposal in the internal `release/PUBLICATION_METADATA.md`). Check venue-specific requirements at that time, including how the font notices of `LICENSES/fonts/` accompany a stand-alone PDF; do not claim acceptance. |

## Open — genuinely undecided

| # | Item | Notes |
| --- | --- | --- |
| 5 | **Rights in withheld components** | Operator-repair scripts and any reviewer component listed as withheld in `INVENTORY.md`: the author must establish who holds the rights and on what terms before deciding to publish them. The current exclusion is not a finding that publication is impossible. |
| 6 | **Independent human expert review** | Recommended before or after dissemination; none has taken place. |
| 7 | **Preprint categories and endorsement** | Proposal only (e.g. `math.NT` or `cs.DS`, cross-list `cs.MS`); first-time submitters usually need an endorsement. |

### Planned arXiv submission (after Zenodo)

Checked on 11 December 2026 against arXiv's help pages; re-check before submitting.

* Generative AI tools must not be listed as authors; significant use of AI must be reported in the
  paper. The paper's title page, §8.2 and this repository do so.
* Every listed author takes full responsibility for all contents, however they were generated. The
  author has accepted responsibility for the final scientific content, including AI-assisted
  contributions.
* Submissions must be the author's original work; whether that expectation is met for a paper drafted
  largely by AI agents under the author's direction is for the author to judge at submission.
* CC BY 4.0 is an accepted licence; the licence chosen for a submitted version cannot be changed.
* Moderation is not peer review.

## Technical steps after any change

1. Regenerate the public tree and manifests and verify them (in the full archive
   `release/make_public.py --manifest`, `--check`, `--verify-manifest`; in the repository
   `sha256sum -c MANIFEST.sha256`).
2. Re-run the regression checks of [REPRODUCE.md](REPRODUCE.md) on the final files.
3. Any change to the paper requires rebuilding HTML and PDF from `paper/build/` and re-checking the
   rendered pages.
