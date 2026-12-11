# Licensing and rights map

KASKADA — Rude Studio, Research Paper 001, Edition 3.2.

The project lead has chosen two licences for the project's own material:

| Scope | Licence | Licence text |
| --- | --- | --- |
| **Software:** source code, scripts, tests, build and release tooling written for this project | **MIT** (SPDX `MIT`) | [`LICENSE`](LICENSE) |
| **Text, figures and data:** the paper in English and Polish (PDF, HTML and their text sources), the project's own documentation, original figures, and the project's own research data, results and run logs | **Creative Commons Attribution 4.0 International** (SPDX `CC-BY-4.0`) | [`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt) (canonical legal code) |

Both licences are granted **only to the extent that the project holds rights it can license**. They do
not grant rights in third-party material (listed below and in [THIRD_PARTY.md](THIRD_PARTY.md)), and
they do not assert that every file is protected by copyright: parts of this work were produced by AI
systems, and whether such parts, or purely factual data such as lists of numbers, attract copyright
depends on the jurisdiction. Where no copyright exists, there is nothing to license and the material
can be used without the licence; attribution is still requested as a matter of scholarly practice
(see "How to attribute").

**Copyright notice.** `Copyright (c) 2026 Konrad Wybraniec` — decided by the author for the MIT
notice in [`LICENSE`](LICENSE) and for the CC BY 4.0 attribution. It applies only to the extent of
rights actually held: it does not claim protection for purely AI-generated material, and it does not
transfer or claim any third-party rights. Rude Studio is the name of the project and imprint, not a
separately established legal rights holder. The AI contributors and reviewers are credited for their
work ([CONTRIBUTIONS.md](CONTRIBUTIONS.md)); they are not licensors.

## Scope by path

Paths are relative to the repository root. "Own" means written or produced for this project.

| Path | Content | Licence |
| --- | --- | --- |
| `src/*.c`, `src/*.h`, `src/*.py` | Public C API, example, Pocklington layer, regression tests | MIT |
| `src/exc32.bin`, `src/exc32.inc` | Canonical exception table (1937 numbers, data) | CC BY 4.0, to the extent protected |
| `src/README.md` | API documentation | CC BY 4.0 |
| `research/**/*.{c,h,py,sh,pl}` | Benchmark harnesses, scanners, verification and analysis scripts | MIT |
| `research/**` (all other own files: `*.json`, `*.csv`, `*.txt`, `*.log`, `*.md`, `raw/`) | Own data, results, run logs and findings | CC BY 4.0, to the extent protected |
| `paper/build/*.py`, `paper/build/v3.css`, `paper/build/v2parts/style.css` | Build chain and style sheets of the paper | MIT |
| `paper/build/src/`, `paper/build/src31/`, `paper/build/v2parts/*.html`, `paper/build/edition32/` | Text sources of the paper (HTML fragments, inline vector figures) | CC BY 4.0 |
| `paper/en/`, `paper/pl/` | The paper (PDF and HTML), including its figures and tables | CC BY 4.0 |
| `*.md` in the root, `review/*.md` | Project documentation; project responses to the reviews and their summaries | CC BY 4.0 (quotations excepted, see below) |
| `review/REVIEW_MATERIALS.md`, `review/REVIEW_MEMBERS.tsv`, `review/CORRECTION_REGISTER.md` | Audit of the AI review packages, member inventory, correction register | CC BY 4.0 |
| `review/evidence/fable-v2/indep_p2_survivors.txt`, `research/replication-intel/astra/results/{intel.csv,reanalysis.json}` | Factual datasets from the AI reviewers' packages, byte-identical to the original members | CC BY 4.0 **only to the extent the author holds rights**; no claim of exclusive rights in machine-measured facts or purely AI-generated material; attribution to Fable or Astra as given in `review/REVIEW_MATERIALS.md` |
| `CITATION.cff` | Citation metadata | CC BY 4.0 |
| `history/v3/` | Archived release 3 (paper, code, review responses), unchanged | code MIT, other files CC BY 4.0, as above |
| `history/v2/README.md`, `history/v2/paper.*`, `history/v2/supplement/` | Archived release 2, byte-identical to the original release archive | code MIT, other files CC BY 4.0, as above |
| `history/v2/operator-repair/` (internal archive only) | Post-release adjustments of three release-2 scripts made by the studio operator | **not distributed and not licensed** — withheld from the public repository by the author's decision until rights are established ([INVENTORY.md](INVENTORY.md)) |
| `INVENTORY.md` | Public inventory of withheld material | CC BY 4.0 |
| `LICENSE`, `LICENSES/` | Licence texts | not licensed by the project (the texts belong to their stewards) |

### Historical licence statements

Files in `history/` are kept byte-identical to the releases in which they appeared, so that their
original checksums (for example the 52-entry manifest of the release-2 supplement) still verify. Some of
them state that no licence had been chosen at the time (for example `history/v2/supplement/README.md`).
Those statements describe the situation at the time of those releases; for the copies distributed with
Edition 3.2 the scope map above applies. The archived files themselves have not been edited.

## Not covered by either licence

* **Quotations** of the reviewers' reports and of third-party documentation or source code in the
  paper, in `review/` and elsewhere. They are reproduced as short quotations with attribution and
  remain under their owners' terms.
* **Reviewer materials withheld from the public repository.** The original review packages of the AI
  reviewers Fable and Astra, the remaining copies of Astra's scripts and logs, and code derived from
  Fable's verifier stay in the internal archive ([INVENTORY.md](INVENTORY.md),
  [review/REVIEW_MATERIALS.md](review/REVIEW_MATERIALS.md)). The output of re-running one of the
  reviewer's scripts (`research/review-tools/logs/astra_proth_v3_replay.log`) is included as evidence;
  the project makes no licence claim over the reviewer's script or its messages.
* **Third-party software and data** that the scripts download or link against: GMP, FLINT, PARI/GP,
  MPFR, Math::Prime::Util and the Feitsma–Galway list of pseudoprimes. None of them is redistributed;
  each keeps its own licence or terms ([THIRD_PARTY.md](THIRD_PARTY.md)).
* **Fonts embedded in the PDFs** (subsets of DejaVu, Noto Serif and Mozilla Bullet, inserted by the
  renderer) remain under their own terms (Bitstream Vera/Arev, SIL OFL 1.1, MPL 2.0) and are not
  relicensed; the licence texts and the basis for distributing them inside the PDFs are in
  [LICENSES/fonts/](LICENSES/fonts/README.md) ([THIRD_PARTY.md](THIRD_PARTY.md)).
* **Names and marks** of third parties (library names, Anthropic, Claude, OpenAI, Codex).

## How to attribute

For the paper, cite it as given in [CITATION.cff](CITATION.cff) and the README (formal author:
Konrad Wybraniec; AI Research Contributors and AI Research Reviewers credited as stated there). For
reuse under CC BY 4.0, name the work and edition, give the notice "© 2026 Konrad Wybraniec, CC BY
4.0", link to the licence and the repository (<https://github.com/Rude-Studio/KASKADA>), and
indicate changes. For code under MIT, keep the `LICENSE` file with the copies.
