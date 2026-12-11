# AI participation statement

KASKADA (Rude Studio, Research Paper 001, Edition 3.2) was produced by one human and two AI agents.
This statement is meant to be read before using, citing or redistributing the work.

## Who did what

* **Konrad Wybraniec** (human; Author & Research Project Lead, the sole formal author) conceived
  the research idea — using digit patterns and divisibility rules to reject composite numbers
  immediately and searching for further patterns from which an efficient primality test could be
  built — set the research direction, scope and priorities, and supervised and administered the
  project.
* **Runa (Claude)** (Anthropic Claude) and **Runa (Codex)** (OpenAI Codex), two AI agents credited
  as **AI Research Contributors**, developed the idea into the KASKADA algorithm and did the
  literature analysis, mathematical argumentation, implementation, computational experiments,
  documentation and drafting of both language versions, and cross-checked each other's work. Details per release: [CONTRIBUTIONS.md](CONTRIBUTIONS.md).
* **Fable** and **Astra**, credited as **AI Research Reviewers**, reviewed releases 2 and 3; Astra
  also reviewed Edition 3.2 before release. Further independent AI-based checks of the manuscript and
  computational results were run on release 3.1; all their findings were resolved in releases 3.1
  and 3.2 (`review/REVIEW_SUMMARY.md`).

## What this means for readers

* **No formal peer review.** The reviews by Fable and Astra and the other independent AI-based checks
  were carried out by AI systems. They are not formal academic peer review by humans. No independent
  human peer review has taken place; one is recommended before or after dissemination.
* **Claims rest on computation and cited sources, not on model knowledge.** The numbers in the paper
  come from programs and run logs in this repository or from cited sources. Most of them can be
  re-checked with the included scripts and data ([REPRODUCE.md](REPRODUCE.md)); some rest on
  historical run logs (for example the full Feitsma–Galway scans and the timing campaigns on the
  original machines) that are kept as recorded and were not repeated for this edition, and some
  reviewer materials are not redistributed ([THIRD_PARTY.md](THIRD_PARTY.md)).
* **What is proven, tested and assumed** is stated in the paper and in [LIMITATIONS.md](LIMITATIONS.md).
  In particular, correctness below 2^64 is conditional on the completeness of the third-party
  Feitsma–Galway list, on the correctness of the implementation and on the reference configuration
  of the sieve and exception table.
* **Authorship.** Konrad Wybraniec is the sole formal author. He accepts responsibility for the
  final scientific content, including the AI-assisted contributions, without claiming to have
  personally written all code or proofs or run all experiments. The AI agents are credited as "AI Research Contributors" next to
  the author line so that their substantial role is visible; this credit records contributions and
  makes no claim about legal status. The same separation is used in the citation metadata (`CITATION.cff`) and is intended for
  venues that do not accept AI systems as authors: the AI participation is disclosed, not hidden.
* **Rights.** The licences of the project (MIT for code, CC BY 4.0 for text, figures and data) apply
  only to the extent that rights exist; the package does not claim that every AI-generated part is
  protected by copyright ([LICENSING.md](LICENSING.md)).
* **No AI-generated images.** The figures are vector charts generated from the data by the build
  scripts.
