# Inventory of material withheld from the public repository

KASKADA — Rude Studio, Research Paper 001, Edition 3.2.

The public repository is a selected subset of the project's full internal archive. Every file of the
archive is classified explicitly as public or internal by the release tooling; `MANIFEST.sha256` lists
every public file. This page lists everything that is **kept in the internal archive only**, why, and
what would allow it to be published. Nothing listed here was deleted or altered: it is preserved
unchanged in the internal archive. SHA-256 values identify the exact withheld bytes. Sizes in bytes.

## 1. Operator-repair scripts of release 2

The studio operator adjusted three release-2 supplement scripts after release 2 (dependency cache
outside the package). By the author's decision these adjustments are **withheld from public
distribution until their rights are established**; the directory with their record is withheld with
them.

| Withheld file | Bytes | SHA-256 |
| --- | ---: | --- |
| `history/v2/operator-repair/README.md` | 1,231 | `89f729a70346c7f3878894b884fb27d79acca2da7e43308a96b620950fde4362` |
| `history/v2/operator-repair/work/bench/fetch_deps.sh` | 1,364 | `3d0ca08061b0b571533e52a8e84ab8067f8fd44a35a77faf4936ed09b5b765d4` |
| `history/v2/operator-repair/work/bench/reproduce.sh` | 217 | `6f1c6c02ca334e685f3a81948b39caa491fc84c8fc5ef41c8ac8c6108cf8f215` |
| `history/v2/operator-repair/work/bench/run.py` | 12,165 | `b0e011510ece48717f49b4531e0ab4f3ed84912ef745a5f073df8777be1f85f9` |

The **original** release-2 scripts are public and unchanged in `history/v2/supplement/work/bench/`
(they verify against the original 52-entry release-2 manifest, `history/v2/supplement/MANIFEST.sha256`):

| Public original | Bytes | SHA-256 |
| --- | ---: | --- |
| `history/v2/supplement/work/bench/fetch_deps.sh` | 865 | `dac835525a62673328745f161fb2fed5027f61dc99b92c978af861e493287569` |
| `history/v2/supplement/work/bench/reproduce.sh` | 188 | `436eb1fef7335a5a65398a5732820e1cc6abfb9d4980563833818267ace6f36a` |
| `history/v2/supplement/work/bench/run.py` | 11,748 | `6a8248c8b9bb5dece08b2d6ff0595f826add0c60eecb72616aa88af4321c48d5` |

`history/v2/README.md` (kept unchanged) documents the repair and the differences between the
versions. `research/benchmark/prepare.sh` refers to the withheld `fetch_deps.sh`; in the public
repository fill its dependency cache with the original fetcher first ([REPRODUCE.md](REPRODUCE.md)).
*To release:* the author establishes the rights in the operator's changes and decides.

## 2. Original AI review packages

Both packages were commissioned by the author and produced with his own accounts; he approved their
publication subject to the rights to redistribute them. The audit of every member (provenance,
content, licences, privacy) is in [review/REVIEW_MATERIALS.md](review/REVIEW_MATERIALS.md), with the
disposition and SHA-256 of each member in [review/REVIEW_MEMBERS.tsv](review/REVIEW_MEMBERS.tsv). The
packages contain expressive review texts and code without a verified rights basis for redistribution,
and the Astra package also contains third-party captures and embedded font subsets whose notices are
not supplied, so both ZIP files are withheld unchanged.

| Withheld file | Bytes | SHA-256 |
| --- | ---: | --- |
| `review/original/prime-numbers-v2-weryfikacja.zip` | 68,178 | `bcf8894d288312dade1f982365406815f2820314d3e302cd7de390f45c3bb448` |
| `review/original/KASKADA_v3_recenzja.zip` | 148,648 | `ea053389f2c9e5a11c38345efed6d5c6ff0776ca54742cfe713a286b327fc1b2` |

Three factual data members are public, byte-identical to their ZIP members:
`review/evidence/fable-v2/indep_p2_survivors.txt`,
`research/replication-intel/astra/results/intel.csv` and
`research/replication-intel/astra/results/reanalysis.json` (attribution and scope in
[review/REVIEW_MATERIALS.md](review/REVIEW_MATERIALS.md)).
*To release more:* follow the per-component steps in [review/REVIEW_MATERIALS.md](review/REVIEW_MATERIALS.md).

## 3. Code derived from Fable's verifier

The corrected copy of Fable's independent verifier and the two patches contain the reviewer's
original code; they are withheld until reuse and modification of that code are cleared. The P3
correction is described, and its run logs are public, in `research/review-tools/`.

| Withheld file | Bytes | SHA-256 |
| --- | ---: | --- |
| `research/review-tools/src/indep.c` | 15,341 | `6c5afbe9cf6f549b8036c6dbf6d28e9cb0b95da8405ae9c504f01d51dc0faa54` |
| `research/review-tools/indep.c.diff` | 1,641 | `bbfea1c91c2841f4fe69c98ecae9e3b69b6e66209488a31d9d1f343c3df2df82` |
| `research/review-tools/p3_digest_only.patch` | 544 | `fca3beb361c7256a4ea6649a4841f6f08577d94ceffb2fc15576e9ae8b55f946` |

## 4. Copies of Astra's Intel replication scripts and logs

Byte-identical copies of members of the Astra package, kept for archival comparison; withheld for the
same reasons as the package (section 2). The two datasets needed by the public re-analysis are public.

| Withheld file | Bytes | SHA-256 |
| --- | ---: | --- |
| `research/replication-intel/astra/SHA256SUMS.subset` | 955 | `6d1f01c83776c8a3a253b6589ff0ab3534a72921c003b9cc52d0c6f81d01ace5` |
| `research/replication-intel/astra/logs/corpora.txt` | 5,184 | `464856e634f6d6d070bbed1399acc13bc3f2d701cda287cda8d6291aa56e740b` |
| `research/replication-intel/astra/logs/environment.txt` | 1,110 | `813a7ffb22a64a7cc78795212545de8cd366240c22c205dcd3b7a7ee0bba1b08` |
| `research/replication-intel/astra/logs/statistics.txt` | 1,324 | `9d3f18659ed81f4165baecf8a5ad5d88d31927bafd63b0d17f378eee4bee6fd0` |
| `research/replication-intel/astra/logs/summarize.txt` | 200 | `4b418494f9789465141f4f5273e3cea3898e7e566e692329602c3542b239e445` |
| `research/replication-intel/astra/scripts/bench_three.c` | 1,736 | `5b57d3d57995b095099df0489c12963d2b4f956513d63d61af671be6f84ce93b` |
| `research/replication-intel/astra/scripts/bench_three.py` | 863 | `391e0c3a8add193e08393723537913e80245d599765fa2c83633f1c6959c3356` |
| `research/replication-intel/astra/scripts/corpora.py` | 762 | `c4c674d959a0c946aa94c87565723baf5eec1d16f525061153cf7d1e57372572` |
| `research/replication-intel/astra/scripts/corpus.c` | 2,157 | `a147de50b6b02ee91fcd67d86edff808a9844f2d86bae0ae586607be6788ac8e` |
| `research/replication-intel/astra/scripts/statistics_review.py` | 4,839 | `42d0a1ec46cc973c11db6d839213c9f5dad2b7f2e9bf27f710c2289282236b57` |

## 5. Internal working records

Not research material: the author's decision record (`OWNER_DECISIONS.md`; public summary in
[PUBLICATION_CHECKLIST.md](PUBLICATION_CHECKLIST.md)), the release tooling and texts for the author
(`release/`), and the manifest of the whole internal archive (`MANIFEST.sha256` of the archive; the
public repository has its own).

## Guarantee checked by the release tooling

The public tree is rebuilt from the internal archive by an explicit classification; an unclassified
file stops the build. The build also refuses any public file, and any member of a public ZIP archive
(recursively), whose content is byte-identical to a withheld file, so no withheld file can enter the
public repository under another name or inside an archive.
