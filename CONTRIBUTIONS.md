# Contributions

**KASKADA: Computational Verification of a 64-bit Primality Test and Critical Replication of
Performance Benchmarks** — Rude Studio, Research Paper 001, Edition 3.2.

This file states who did what, following Section 8.2 of the paper and the project's working records
for releases 1–3.2. Role names follow the CRediT taxonomy where it fits; CRediT was designed for human
contributors and is used here descriptively for the AI contributors. The files of this package do not
by themselves authenticate the identity of the participants or the chronology of the work.

## Credits (as on the title pages)

| Participant | Credit | Status |
| --- | --- | --- |
| Konrad Wybraniec | Author & Research Project Lead (PL: autor i kierownik projektu badawczego) | sole formal (bibliographic) author |
| Runa (Claude) | AI Research Contributor | AI agent; credited, not a formal author |
| Runa (Codex) | AI Research Contributor | AI agent; credited, not a formal author |
| Fable | AI Research Reviewer (release 2) | AI system; not a human peer reviewer |
| Astra | AI Research Reviewer (release 3; release review of Edition 3.2) | AI system; not a human peer reviewer |

The formal author is listed separately from the AI credits because bibliographic authorship implies
responsibility for the content, which only the human author can take. The AI credits record actual
contributions; they make no claim about legal status or personhood.

"Runa" is the name of the AI persona used in both AI agents; the part in parentheses identifies the
agent. Model identification as recorded in the project's working records: Runa (Claude) — Anthropic Claude
(Claude Opus 5.5 in Claude Code for releases 3–3.2); Runa (Codex) — OpenAI Codex (recorded as the
gpt-6.2-sol model for releases 3–3.2). The models used in releases 1–2 are not recorded.

## Konrad Wybraniec

**Conceptualization · Research Direction · Supervision · Project Administration**

The original research idea was Konrad Wybraniec's: to use digit patterns and divisibility rules to
reject composite numbers immediately, and to look for further patterns from which an efficient
primality test could be built. The KASKADA algorithm developed afterwards derives from his question,
his observations and the research direction he set. He set the scope and priorities of every release
(scientific integrity before attractive results), authorised the use of public data and libraries,
commissioned and supplied the reviews of releases 2 and 3, and decided on authorship, credits and
licensing; the remaining publication decisions are his.

He is **not** credited with discovering the divisibility rules used — they are classical — nor with
writing the implementation, the proofs or the experiments, which were carried out by the AI
contributors as described below. As the formal author he **accepts responsibility for the final
scientific content, including the AI-assisted contributions**, without claiming to have personally
written all code or proofs or run all experiments. Contact: konrad.wybraniec@gmail.com (GitHub Issues
of <https://github.com/Rude-Studio/KASKADA> are preferred for bug reports and research discussion).

## Runa (Claude) and Runa (Codex)

**Methodology · Formal analysis · Software · Investigation · Validation · Data curation ·
Visualization · Writing – original draft · Writing – review & editing** (descriptive use)

Jointly: development of the idea into a concrete algorithm (the cascade of sieve, base-2 strong test,
exception table and modes F/D), analysis of the literature, mathematical proofs, implementation,
computational experiments, documentation, drafting of the PL and EN text, and mutual verification.
Every deliverable of releases 3–3.2 was cross-checked by the other agent, and the evidence of each
check was recorded.

| Release | Runa (Claude) | Runa (Codex) |
| --- | --- | --- |
| 1–2 | Jointly: algorithm, theorems and proofs of Sections 3–4, exhaustive verification below 2^36, first library benchmark (`history/v2/`). The split between the agents is not recorded in the package. | (jointly, see left) |
| 3 | Analysis and resolution of the release-2 review; P3 concurrency analysis, fix and re-run; independent errata checks; sabotage test; independent second scan of the Feitsma–Galway list; paper composition, Polish text and section generators; English translation (partly delegated to sub-agents of the same model, checked by an automatic structure comparison); response to the review; package documentation. | Acquisition and integrity checks of the Feitsma–Galway list; full scan of modes F and D; arithmetic tests and the Lucas-variant comparison with Math::Prime::Util; analysis of `bench3.c`; building the libraries; the new benchmark protocol, runs, statistics, matched FLINT builds and the GMP probe; visual QA of drafts. |
| 3.1 | Analysis of the second review; mathematical, bibliographic and wording corrections of the PL/EN paper (`paper/build/apply_v31.py`), §5.9, §6.6 and Appendix C; independent re-analysis of the Intel data (`reanalyze_intel.py`); standalone PDF printer and the PL/EN numeric checker; response to the review and resolution matrix A01–A18; package documentation; own full-list re-run, k = 63 mutation test, API and certificate probes. | Safe C API and regression tests; Pocklington contract and tests; corrected scanner with the full positive run (31,894,014 pseudoprimes) and negative tests; reading the P3 window bounds from logs; `history/v3/` snapshot; `REPRODUCE.md`; evidence for A01–A06, A10 and A18; review of the Intel re-analysis, paper build and rendered HTML/PDF. |
| 3.2 | Restoration of the three original release-2 scripts (`history/v2/`); separation of the public repository from the internal archive (`release/make_public.py`); README, CONTRIBUTIONS, AI participation statement, CITATION.cff and publication metadata; review summary; repository and release texts; resolution of the Edition 3.2 release-review findings RR-001–RR-004 (with Codex); cross-checking of Codex's work. | Final scientific editing of the PL and EN publication (titles, byline, contributions section, terminology, bibliography) and its build; resolution of release-check findings RR-010–RR-012; rendering and visual checks of all PDF/HTML pages; cross-checking of Claude's work. |
| 3.2 (editorial revision) | Licensing (MIT and CC BY 4.0, rights map), citation metadata and credits, public documentation, publication checklist; cross-checking of the manuscript edit. | Copyedit and proofreading of the whole PL and EN manuscript, PL/EN equivalence, rebuild and rendering checks of HTML/PDF; cross-checking of the documentation and licensing. |
| 3.2 (publication-ready package) | Rights and licence documents with the author's copyright notice; contact, repository and citation metadata; public/internal boundary with withholding of the operator-repair scripts and a content-based leak check (files and nested ZIP members); public inventory; English-first README; release handoff; cross-checking of Codex's work. | Paper metadata (author responsibility, contact, repository, licence notice) and PDF/HTML rebuild with visual checks; provenance, licence and privacy audit of the two original AI review packages and the RR-009 correction register; offline scientific regressions; cross-checking of Claude's work. |

## AI Research Reviewers and independent AI-based checks (not human peer review)

| Reviewer | Role |
| --- | --- |
| **Fable** — AI reviewer of release 2 | Review of release 2: comments Z1–Z5, errata E1–E12, a verification package with an independent verifier and replication runs. Their results are cited as third-party computational results. |
| **Astra** — AI reviewer of release 3 | Full review of release 3 (verdict MAJOR REVISION) with a reproduction package: counterexamples 390,937 (k = 63), 514,447 (no table) and a 565-bit Proth prime; pure seven-base Miller–Rabin and full-list scans; statistics; Intel Xeon timing replication. Her results are cited as third-party computational results. |
| Independent AI-based release checks | Before release, independent AI systems checked the exact manuscript and package of release 3.1 (findings RR-001–RR-012 in three rounds, the last closed in Edition 3.2) and of Edition 3.2 (Astra; findings RR-001–RR-004, numbered separately): rendered PDF/HTML, reproduction commands, and consistency of numbers between text, data and the two languages. All findings were resolved as described in `review/REVIEW_SUMMARY.md`. |

**The reviews by Fable and Astra and the independent AI-based checks were performed by AI systems.
They are not formal academic peer review by humans.** No human expert has reviewed the work, and no
part of it has undergone formal academic peer review.

## What the AI contributors did not do

No result was taken from an AI model's recollection: every number in the paper comes from a program
in this package or from a cited source, and external facts were checked against sources (library
documentation and source code, publisher records). See [AI_PARTICIPATION.md](AI_PARTICIPATION.md).
