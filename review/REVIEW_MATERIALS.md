# Historical AI review materials and reuse

Fable assessed release 2 and Astra assessed release 3 as AI Research Reviewers. The project lead
confirmed that he commissioned both packages through his own accounts and conditionally authorised
redistribution where the relevant rights and privacy checks allow it. The assessments document
the earlier work and its corrections. The current scientific claims and their qualifications
are in the Edition 3.2 manuscript. The project has received no independent human peer review.

## Original packages

| AI assessment | Original in the internal archive | SHA-256 | Checks |
| --- | --- | --- | --- |
| Fable, release 2 verification and errata | `review/original/prime-numbers-v2-weryfikacja.zip` | `bcf8894d288312dade1f982365406815f2820314d3e302cd7de390f45c3bb448` | CRC and 30/30 supplied member hashes verified; 31 files including manifest |
| Astra, release 3 review and replication | `review/original/KASKADA_v3_recenzja.zip` | `ea053389f2c9e5a11c38345efed6d5c6ff0776ca54742cfe713a286b327fc1b2` | CRC and 45/45 supplied member hashes verified; 46 files including manifest |

The [member inventory](REVIEW_MEMBERS.tsv) records the disposition and exact hash of every file
inside both originals. The audit checked member names, formats, CRCs, coverage, text patterns for
credential and personal data, and the PDF's visible text, metadata, URI annotations, fonts and
attachments. No nested archive, installer, external research dataset or compiled library appears
in either ZIP. Astra's PDF has nine pages, a generic creator, an AI review byline, creation and
modification timestamps, bibliographic URI annotations, embedded subsets of DejaVu Sans, no file
attachments, no form and no JavaScript. Generic test-runner paths remain in a few historic logs.
Fable's ZIP extra fields are standard extended timestamps and Unix UID/GID records. Pattern scans
are supplemented by the component and format checks; they do not prove the absence of all private
information.

## Facts available in the repository

| Public path | Source and scope |
| --- | --- |
| [Fable's P2 records](evidence/fable-v2/indep_p2_survivors.txt) | Byte-identical to `logs/indep_p2_survivors.txt` in the Fable ZIP. Historical run: 4,630 distinct odd composites in `[2^32, 2^36)` selected by that run and recorded in its original emission order; the fields show candidate, Lucas parameter and the three decisions. The table describes observations from Fable's run, separate from the current manuscript's guarantee. |
| [Astra's Intel batch timings](../research/replication-intel/astra/results/intel.csv) | Byte-identical to `results/intel.csv` in the Astra ZIP. Eight series, eight input sets and three methods; 192 rows of machine-recorded timing and mismatch data. |
| [Astra's reference statistics](../research/replication-intel/astra/results/reanalysis.json) | Byte-identical to `results/reanalysis.json` in the Astra ZIP. Fixed experiment labels and numerical results only. Includes historical AMD re-analysis and Astra's Intel aggregation. The v3.1 independent script recomputes Intel point estimates from the CSV and cross-checks this JSON, without using the reviewer's implementation. |
| `research/verification/{lucas_comparison.json,results.json,scan.log}` | The existing project verification files are byte-identical to Astra's members `results/{lucas.json,results.json,scan.log}`. One public copy of each is sufficient. The archive's separate placement records Astra's verification. |
| Four existing project logs | The outputs for errata verification, the GMP return-code probe, the limb checks and certificate sabotage are present in the prior public package and are byte-identical to Astra's members `logs/{errata,gmp-probe,limbs,sabotage}.txt`. The [member inventory](REVIEW_MEMBERS.tsv) names the canonical paths. These logs record output of project programs and remain in their preserved locations. |

Attribute the first dataset to Fable and the next two to Astra as AI Research Reviewers, with the
work title, Edition 3.2 and source ZIP identified. The project applies CC BY 4.0 only to any rights
the author holds in the selected material, with no claim of exclusive rights in machine-measured
facts or purely AI-generated material. See the [rights map](../LICENSING.md). The project's own
`reanalyze_intel.py` is MIT. Its separately authored output `reanalysis_v31.json` records paired
per-series ratios and point-estimate cross-checks. It does not recompute the reviewer's bootstrap
intervals. The script's wording was updated for the availability of the two inputs; its analysis
and recorded output were preserved.

## Material held in the internal archive

| Inventory status | Boundary and what would clear it |
| --- | --- |
| `internal-review-text` and `internal-review-code` | The expressive reports, instructions and scripts have no supplied rights notice or independently verified grant covering redistribution and downstream licensing. The commissioning statement establishes provenance. To clear these files, document the terms applicable to each account, feature and time of generation or another applicable rights basis, then identify any incorporated external text and code and retain its notices. The AI reviewers are credited as sources of the work. |
| `internal-review-pdf` | The Astra PDF packages its report and third-party font subsets in one file. Clear the report on the same basis as the Markdown, and establish and supply the notices applicable to the embedded font versions. The audit identified the font names; it did not establish the terms applicable to those embedded copies. |
| `internal-third-party` | Astra's `logs/mirror-excerpt.txt` reproduces HTML from the pseudoprime mirror and `results/doi.json` preserves third-party Crossref response fields and errors. Establish the applicable reuse basis and attribution for the specific captures before distributing them as part of the unmodified ZIP. |
| `internal-run-log` and `internal-manifest` | The remaining logs preserve original outputs, execution context or script messages alongside measurements. Only the selected, separately verified datasets and existing project evidence are staged. For wider release, clear original output rights, confirm disclosure suitability and retain the manifests with the exact authorised archive. |
| Fable verifier derivatives | `research/review-tools/src/indep.c`, `indep.c.diff` and `p3_digest_only.patch` contain or reproduce parts of Fable's original `src/indep.c`. Clear reuse and modification of the original verifier before offering these copies under any licence. The current project logs and analysis describe the P3 concurrency correction and digest. See [the reproduction notes](../research/review-tools/README.md). |
| Astra's duplicate subset | In `research/replication-intel/astra/`, the script and log copies and the internal subset manifest are retained for archival comparison. The public paths above contain the two datasets required by the existing re-analysis. |

The two complete ZIPs are therefore retained internally, unchanged. No provider terms were used
as a licence grant in making this selection. To clear a complete archive for later publication,
resolve each outstanding component in its existing bytes and attach any required notices
separately. A subsequently cleared subset can be identified and distributed as extracted members,
with their original hashes. The packages reference dependencies including GMP, FLINT,
Math::Prime::Util, Python scientific libraries, GCC and OpenMP, and an external Feitsma–Galway list.
Those dependencies and the list are not distributed here. The selected datasets carry their
historical attribution; consult the [third-party inventory](../THIRD_PARTY.md) for the corresponding
exclusions.
