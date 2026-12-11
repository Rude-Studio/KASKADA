# Publication checklist

KASKADA — Rude Studio, Research Paper 001, Edition 3.2.

This edition is **prepared for publication, not published**. The repository
<https://github.com/Rude-Studio/KASKADA> has been created by the author but was private and empty when
this package was prepared; nothing has been pushed, released, deposited or submitted, and no release
date, DOI or arXiv identifier exists yet. The list below separates what has been **decided and
implemented**, what is **decided but pending execution** at publication time, and what is genuinely
**open**.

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
| Repository address | <https://github.com/Rude-Studio/KASKADA> (stated as the prepared destination, not as a published release) | README, paper, `CITATION.cff` (`repository-code`) |
| Reviewer materials | Staged for the public repository or withheld per component after a provenance, content, licence and privacy audit; withheld components and the step that would release them are listed | `INVENTORY.md`, `THIRD_PARTY.md`, `review/` |
| Operator-repair scripts | The three post-release operator-repair scripts of release 2 are withheld from the public repository until rights are established; the original release-2 scripts remain public and byte-identical | `INVENTORY.md`, `REPRODUCE.md`, `LICENSING.md` |
| Historical absolute paths | Non-sensitive absolute build paths in three historical release-2 result files are retained byte-identical for integrity (52/52 original manifest) | `LIMITATIONS.md` |
| Publication sequence | GitHub → Zenodo → arXiv | this file |

## Decided, pending execution by the author

| # | Step | Notes |
| --- | --- | --- |
| 1 | **Push the public tree to GitHub** | Push the contents of `public/` (not the internal archive) to `main` of `Rude-Studio/KASKADA`; after checkout run `sha256sum -c MANIFEST.sha256`; keep the repository private until the release day (item 2). Use a commit identity that does not expose a personal e-mail address. |
| 2 | **Release date** | On the day of the release, set `date-released` in `CITATION.cff` (and the release notes) to that date in the commit that will be tagged `v3.2`, so that the GitHub release and the Zenodo snapshot carry it; regenerate the public tree and manifests for that commit, and make the repository public the same day. Never before the actual release day. |
| 3 | **GitHub release and Zenodo archive** | Create release `v3.2` from that commit; archive it on Zenodo, with the font notices of `LICENSES/fonts/` alongside any stand-alone PDF; add the minted DOI to `CITATION.cff` (`doi`/`identifiers`) and the README, in a documented follow-up commit. No DOI exists before that. |
| 4 | **arXiv submission** | After Zenodo: arXiv metadata, categories and endorsement are settled at submission (proposal in the internal `release/PUBLICATION_METADATA.md`). Check venue-specific requirements at that time, including how the font notices of `LICENSES/fonts/` accompany a stand-alone PDF; do not claim acceptance. |

## Open — genuinely undecided

| # | Item | Notes |
| --- | --- | --- |
| 5 | **Rights in withheld components** | Operator-repair scripts and any reviewer component listed as withheld in `INVENTORY.md`: the author must establish who holds the rights and on what terms before deciding to publish them. The current exclusion is not a finding that publication is impossible. |
| 6 | **Independent human expert review** | Recommended before or after dissemination; none has taken place. |
| 7 | **Preprint categories and endorsement** | Proposal only (e.g. `math.NT` or `cs.DS`, cross-list `cs.MS`); first-time submitters usually need an endorsement. |

### If arXiv is chosen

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
