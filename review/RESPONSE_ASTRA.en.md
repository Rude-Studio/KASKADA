# Authors' response to the review of KASKADA v3 (Astra, 11 Dec 2026)

**Release 3.1 · Rude Studio · working draft for private acceptance, unpublished**

We thank the reviewer for the review, the reproduction package and the measurements on Intel Xeon. We accept the MAJOR REVISION verdict.
We have accepted all of the defects identified after checking them ourselves; on no point do we report a disagreement
about the facts. Below we respond to each point of the review in the order of its sections, with references to
the changed files and to the tests actually run. The matrix of acceptance criteria A01–A18 (status, source,
files, command, result, limitation) is in `review/RESOLUTION.md`; a summary is in Appendix C of the paper.

Paths are relative to the package directory. `$W` denotes a working directory outside the package, `$FG` — the downloaded file
`2-SPRP-2-to-64.zip`, `$A` — the unpacked review (details in `REPRODUCE.md`). We run Python with `-B`
and `PYTHONDONTWRITEBYTECODE=1`. We distinguish: **the reviewer's findings** (cited as others' results),
**new results of release 3.1** (carried out by us, with logs) and **historical materials** (releases 1–3, not
repeated unless stated). The review of release 2 (Fable) and our response to it remain unchanged:
`review/RESPONSE.{pl,en}.md`, archive `history/v3/review/`.

## Editorial decision and nature of the contribution

We agree with the assessment of the nature of the work: a replication note, a study of a measurement error and teaching
material, with a negative performance result. Release 3.1 does not change the default algorithm, does not add
new research claims and does not carry out a new measurement campaign. The imprint of the current release is
Rude Studio (title page, README, CITATION.cff, §8.2); historical documents keep the former name.

## §1. Mathematics and state of the art

**1.1 Thm 3.1–3.3: density versus fraction on a finite interval.** Accepted. §3.3 now states that the share
φ(M)/M is exact on intervals whose length is a multiple of M, and elsewhere is an
approximation; we do not identify asymptotic density with the fraction on an arbitrary interval.

**1.2 Thm 3.6, the case p = 2.** Accepted. The minimality proof now contains a separate case p = 2
(b odd, b ≡ 1 ≡ −1, k(2) = 1, both forms of the rule identical); thereafter p > 2.

**1.3 Thm 3.7–3.8, 3.9.** No substantive changes — the review did not identify an error. The counterexamples q² in Thm 3.8
remain with q larger than all sieve divisors.

**1.4 Priority of the threshold (major).** Accepted in full. §4.3 now begins with the precedent: Maurer
(1995) analysed the optimal trial-division bound before MR [30], and the *Handbook of Applied
Cryptography*, ch. 4, remark 4.45 (p. 146), gives B ≈ E/D [31]. We checked the content of remark 4.45 in the PDF of the
chapter, and Maurer's bibliographic data on the publisher's page. We describe our own contribution as a rigorous
derivation in an idealised single-classification model, a mixed variant and a calibration — so in §4.3,
Table 7.1 ("known (rule); ours: derivation, variant, calibration"), §7.2, §7.3, the abstract and the
README. We added the equality case p_k = R (two adjacent minima).

**1.5 Limits of interpretation of the model.** Accepted. A new remark "Limits of the model" in §4.3: a period of 424 bits at
k = 64 (checked: the product of the 64 odd primes up to 313 has 424 bits), the omitted shortcut
n ≤ p_k², branch costs and the input dependence of the W2 cost, the assumption about the survival of the group of "hard" inputs.
We corrected C/c to 892.4 in §4.2, §4.3 and §5.4; k* = 153, the last prime 887 and s* = 0.16433 do not
change.

**1.6 The conclusion about "necessary arithmetic" and the title of §3.5.** Accepted. The title now reads "neither a finite sieve nor a
finite automaton decides primality"; a new paragraph defines the class of patterns (divisibility rules
by a fixed prime; rules realisable by a finite automaton reading a representation of arbitrary length)
and notes that in the finite uint64 range the set of primes is finite. We withdrew the conclusion about the necessity of
a specific arithmetic; the summary of §3.5 and §7.3 has been narrowed to numbers of arbitrary length.

**1.7 The ratio 359.9/223.1.** Accepted: ≈ 1.61 (not 1.64) in §4.5.2, with a remark that the measurement of L includes
initialisation, which the model πL partly counts again. The remaining numbers of Tables 3.1–3.3 were confirmed by the reviewer
(`logs/math.txt` in the review ZIP); there were no other numerical changes.

## §2. Correctness of algorithms F and D

**2.1 Verdict for the reference implementation.** We adopt the wording of the review as the content of the theorem:
Thm 4.8 (release 3.1) concerns n of type uint64, the reference configuration and correctly initialised
constants; the external condition is the completeness of the list, and the transfer to the program assumes correctness of
the implementation and of execution. We note that the scan of composites does not exclude false rejections of
primes — that follows from part (a) of the theorem, separately.

**2.2 Points 1–3 of the proof (W0, W1, n ≤ 313², MR2, Jacobi 0, branch D, zero base).** Accepted. The new proof of
Thm 4.8 lists all early acceptances and rejections, including 0 < D ≤ 999,996 < n with symbol 0,
the skipping of a zero base and the F→D transition. We checked the code against the text (`history/v3/src/primelab.h`,
`extra_strong_lucas_mont`, `mr7_rest`, `kaskada_mode`). We corrected the erroneous reference to Lemma 4.5 in §5.6:
the implication follows from the definition of a strong pseudoprime and the completeness of the list.

**2.3 Variable depth and the constant table (major).** Accepted and fixed in the text and in the API (A01, A02).
Def. 4.1 introduces the reference configuration (k = 64, canonical T); Remark 4.1a cites the reviewer's results
(377/112/9 false acceptances at k = 0/32/63, 390,937 at k = 63, 514,447 without T). The public API of
release 3.1 accepts only this configuration (`src/primelab.h`, `src/kaskada.c`, `src/README.md`).
New results: on the v3 header we reproduced both counterexamples in both modes; 24 cases of incorrect
configuration (other k, missing/truncated/wrong order/changed element of T, eight defective files, missing
initialisation, failed initialisation after a successful one) end with a controlled error without acceptance; 201,955
classifications agree with v3 and with an independent MR12. Command: `python3 -B src/test_api.py "$W"` → 0, log
`research/review-tools/logs/api_v31.log`. This was checked independently by the other Runa (her own probe; a mutation of the
scanner with k = 63 gave exactly 9 + 9 acceptances and a failure). We do not define tables T_k for other depths;
this is a documented limitation.

**2.4 Boolean result and W2 (major).** Accepted. The "prime / not prime" semantics in Def. 4.1, the pseudocode
and Thm 4.8 (0 and 1: "not prime"; "composite" only for n ≥ 2). W2: "if n does not pass the strong test
to base 2". Mode D: "six further Sinclair bases" (base 2 in W2). We moved part (iii) of the former Thm 4.8
outside the theorem: W4 is a separate high-precision program (§5.5).

## §3. Computational proofs and independence

**3.1 Provenance of the list, the SFU address (404), the mirror.** Accepted. The package does not claim availability of the SFU address;
the file from the mirror is pinned by its size of 203,889,146 B, the SHA-256 of the archive, and the SHA-256 and MD5 of the text member
(`research/review-tools/reproduce_fg.py`, `REPRODUCE.md`, `research/verification/findings.md`). We did not find a persistent
identifier (e.g. a DOI); this is a limitation (LIMITATIONS). The hash confirms the identity of the copy,
not the completeness of the computation — this is what we write in §5.9.

**3.2 What PASS means (major).** Accepted and fixed (A05). New path: `reproduce_fg.py` checks
the archive and the member (size, SHA-256, CRC, MD5, end of stream) without a shell pipeline, compiles and runs
`fg_crosscheck.c`, which requires the exact count, endpoints, ordering, parity, 2314 low entries, a correct
T (via the API), MR2 and an MR12 witness for every row, zero acceptances by our own Lucas test and no missing parameters,
zero F/D acceptances and configuration errors; the exit code is non-zero on any deviation. New results:
full run PASS (rc = 0): 31,894,014 rows, 2047 … 18,446,744,066,047,760,377, 2314 low entries, T 1937,
2 squares, our own Lucas test on 31,894,012 non-squares without acceptance, max. P = 101, F = D = 0
(`research/review-tools/logs/fg_v31.log`). The other Runa repeated the full run independently (PASS) and checked the mutation k = 63
(F = 9, D = 9, rc = 1). 19 negative tests (empty, truncated, unterminated, NUL, garbage after CR, overflow,
too long, empty lines, sign, duplicate, decreasing, even, read error, wrong T, wrong ZIP size and hash,
changed member of the same length, CRC error, valid ZIP with wrong T) end in failure
(`python3 -B research/review-tools/test_fg.py "$W" --archive "$FG"` → 0, `research/review-tools/logs/fg_v31_negatives.log`).
We reproduced the historical PASS on empty input (`research/review-tools/logs/fg_v3_empty_replay.log`); we keep the archived full
v3 run as historical.

**3.3 Limits of independence.** Accepted (A06). §5.9 and LIMITATIONS: both scanners use the same list and
the same code under test; only the control implementations of MR and Lucas are independent. The scan of the cascade does not
by itself prove the effectiveness of the seven bases — we cite the reviewer's separate run of pure MR7 (`logs/raw7.txt` in the review ZIP: 31,894,014
→ … → 0). A witness of failing MR proves that a row is composite; the Sorenson–Webster result is needed only
when the 12 bases serve as a two-sided oracle.

## §4. Certificates and the scope of the remaining tests

**4.1 Counterexample to §5.5 (major).** Accepted (A03). §5.5 no longer promises a certificate "always":
the generator has a witness budget of 2–199 and limited Pollard ρ attempts; failure is an
inconclusive result. We did not change the budget. New results: the reviewer's script reproduced on the v3 code
the Proth number (565 bits, t = 57, exponent 288; all tested a give +1 at q = 2, witness 233 gives −1),
`certify(N) = None`, and the certificate with F = 2²⁸⁸ and witness 233 is accepted by the v3 and v3.1 verifiers
(`python3 -B "$A/scripts/proth.py" "$PWD/history/v3"` → 0, `research/review-tools/logs/astra_proth_v3_replay.log`). The example is
a regression test in `src/test_pocklington.py`. We do not question the mathematical Pocklington criterion.

**4.2 Verifier and sabotage.** Accepted (A04). An explicit schema (integer types excluding bool, exact fields, 2 ≤ q < n,
1 ≤ e ≤ bit_length(n), 2 ≤ a < n, exact set of witness keys, `sub` exactly for q ≥ 2⁶⁴ with n = q),
iterative traversal over nodes of decreasing n. Bad structure → `CertificateFormatError` (a subclass of
`ValueError`); correct structure with a refuted condition → `False`; an unexpected exception propagates.
New results: 5 test groups, 24 defective structures, 6 false proofs, a correct certificate with 3 nodes
(two levels of subcertificates), a failure-propagation test (`python3 -B src/test_pocklington.py` → 0,
`research/review-tools/logs/pocklington_v31.log`). The other Runa additionally checked 38,689 forged certificates for
odd composites < 20,000: 0 acceptances. We keep the historical `pock_sabotage_v3.py` as evidence
of limited scope (broad `except`, one base for all q) and describe it as such in §5.5.

**4.3 Scope of the earlier computations.** Accepted (A06). §5.1 and the proof of Thm 4.6: run B iterates over odd
numbers and separately checks 0, 1, 2 and 4; the remaining even numbers are decided by branch W0 (`history/v2/supplement/
work/src/primelab.c`, function `verify`). §5.2: MR12, MR7 and BPSW are our implementations sharing REDC with F/D,
so they are not implementation-independent. §5.7 and Table 7.1: P2b — all odd composites, P2 — every
sixteenth prime; the limitation concerns the second confirmation.

**4.4 P3 and window boundaries.** Accepted (A10). §5.2: window [s, s + 2²⁷ − 1]; the first is
[2⁶⁴ − 1 − 2²⁷, 2⁶⁴ − 2], UINT64_MAX covered by a separate test; the word "centre" removed. The exact endpoints of
the five windows: `research/verification/v31_summary.json`. `verify_errata.py` now reads the starts, counts,
discrepancies and FNV hashes from the actual P3 log; the three archived runs and the reviewer's log → rc = 0,
a changed window start → rc = 1, E6 FAIL (positive runs: `research/review-tools/logs/errata_v31.log`; the negative run is recorded in the production QA outside the package, `qa/evidence/codex-v31/errata-negative.log`, and is reproducible with `--p3-log`). We did not carry out a new full P3.

## §5. Benchmark and independent measurement

**5.1 Table of paired ratios, the authors' data.** We adopt the method (median of eight paired ratios,
the series as the unit of replication). The AMD columns of Table 6.6 come from `research/benchmark/results.json` and
agree with the reviewer's values.

**5.2 Own measurement on Intel Xeon.** Accepted and incorporated (A11) as a separate §6.6 and
`research/replication-intel/` (byte-identical copies of `intel.csv`, `reanalysis.json`, the scripts and environment logs with
a manifest; the original ZIP in `review/original/`). We describe the methodology, provenance and limitations as
given by the reviewer. New results: an independent reanalysis from the CSV (`reanalyze_intel.py`, standard
library only) — 192 batches, 19,200,000 classifications, 0 discrepancies, 6 method orderings, FLINT/F 0.692–0.909,
FLINT/D 0.306–0.880, 8/8 sets in both modes, 0 differences from `reanalysis.json` (tolerance 10⁻¹²),
CPU-time direction consistent in all 16 cells. We do not combine AMD and Intel timings; we do not attribute
differences to the CPU alone. We note that individual series on Intel are scattered (0.23–2.20) and on
semiprimes FLINT won 6/8 series against F and 7/8 against D.

**5.3 Statistics.** Accepted (A12). §6.1: the percentile interval from 8 series describes variability within
a session, not between days or platforms, and does not give joint coverage. §6.6 repeats this for Intel.

## §6. Interpretation of the measurements and the response to the v2 review

**6.1 Reuse of data.** Agreed; §6.4 already presents the mechanism as a hypothesis without hardware
counters. We do not generalise the bias mechanism.

**6.2 Library version.** Accepted. §6.5 ("Version and compilation", "Hardware", "Response") now states only that
on this machine the change of version has a larger effect than the build method on every set, that comparing the package with
a native build does not isolate a single flag, and that the reversal of the ranking after a version change on the same
machine suffices to explain the discrepancy. §7.1: "FLINT 3.6.0 — on none of the eight sets in
the measured configurations", without "the right choice everywhere".

**6.3 Comparability, GMP 25/50, 22.7×.** Accepted. §6.3: the maximum of 22.7× concerns one parameter, layer
and set; `mpz_probab_prime_p` with parameter 25/50 does not perform 25/50 new rounds [24]. §7.1: "on all
eight sets in our configurations" instead of "always". The GMP/PARI representation and the Perl/XS overhead were already
described in §6.3.

**6.4 Closure of Z1–Z5 of the v2 review.** We accept the assessment. The missing "separate full descriptive document"
of the v2 review is not part of the package (the preserved ZIP contains a README and an erratum); in the v3 response we did not
claim to have it.

## §7. Errata, bilingual release and repeatability

**7.1 E1–E12.** We accept the reviewer's findings. E6 — see 4.4. E7 — the p-values remain auxiliary;
none of them remedies the dependence between series. E8 — 892.4 (see 1.5).

**7.2 PL/EN and `check_parallel.py`.** Accepted (A14). The new `paper/build/check_parallel.py` compares the sequence of
markers, placeholders, number sequences in each mathematical element, numbers in table cells and captions,
in listings, and citation numbers; a mutation test (changed number, marker, cell, citation in EN) gives
4 failures, and the full sources — 0. The check does not concern the meaning of the translation; we checked that by reading (the other
Runa independently compared 416 numeric fields per language and inspected the HTML).

**7.3 Reproducibility of the printout.** Accepted (A14). `paper/build/print_pdf.py` prints the PDF on its own (standard
library, Firefox + geckodriver, random ports, temporary profile). Test in a fresh copy of the package: the full
chain `split_v2 → apply_pl → mk06v3 → apply_v31 → check_parallel → build → print_pdf` produced HTML byte-identical
to the product and an A4 PDF (55 pages PL, 54 EN; after a layout correction, no near-empty pages). Byte differences in the PDF between renderers are expected.
Appendix A.2 points to `history/v2/supplement/` for the earlier data and to `src/`, `research/` and `REPRODUCE.md`
for releases 3–3.1. §7.6 lists the steps already taken and proposes concrete further ones (ARM, counters, version 3.5.0,
a control measurement of the 3.1 API, human review).

## §8. Conditions for publication and limitations of the opinion

**Major 1–3** — see §2, §4.1, §3.2 above. **Major 4** — see §1.4 and the sources of the Lucas parameters in §4.5.2:
Grantham, Thm 2.3 [17] (the extra-strong definition), Baillie–Wagstaff [13] (the Jacobi −1 requirement), the sequence
P = 3, 4, 5, … with Q = 1 following OEIS A217719 and Jacobsen's tables [32], the same as in the MPU predicate [27];
distinguished from Selfridge's method A and the PARI variant. We checked that the OEIS page itself does not give the
parameters; they are given by Jacobsen's page, which refers to A217719. **Major 5** — the Rude Studio imprint, version 3.1,
a working date, the roles of publisher and editor left to the owner's decision, the actual roles (`CONTRIBUTIONS.md`, §8.2).
Permissions to redistribute the materials of both reviewers have not been recorded; we do not claim them
(`THIRD_PARTY.md`, `OWNER_DECISIONS.md`).

**Minor.** "Always/never" — §7.1 and §6.3; boundaries of the first window — §5.2; 1.61 — §4.5.2; p = 2 — Thm 3.6;
paths in Appendix A — A.2; the English reference in Appendix B now points to `RESPONSE.en.md`. The quick example
with the comment "loading the table" has been replaced in the README with a call to `kaskada_init_file` with a check of the
status; the complete example `src/example.c` loads exactly 1937 little-endian words, checks the length and
the end of the file, and the content — by comparison with a canonical copy of static lifetime in the
`kaskada.c` unit (not only the order and length); initialisation must take place in a single thread before any queries.

**Bibliography and AI involvement.** We adopt the reviewer's DOI register. We did not carry out a systematic
literature search (§7.6, §8.1, LIMITATIONS). We extended the AI involvement statement to cover release 3.1; we agree
that the files do not authenticate the identity of the agents who did the work or the chronology, and that mutual checking by two agents is not
human expert review.

**Limitations of the opinion.** The reviewer did not compute the FG list from scratch nor repeat the historical
measurements — neither did we. The opinion on the modes above the sieve bound remains conditional, and we formulate it as such.

## What we did not do

* We did not change the algorithm or the budget of the certificate generator; we did not define tables for other k.
* We did not carry out a new measurement campaign or a control measurement of the new API; the timings concern the v3 path.
* We did not reproduce the three v2 scripts from release `bbd6cf3a9c52` — it is not available in the workspace.
* We did not make decisions on authorship, licence, redistribution or publication (`OWNER_DECISIONS.md`).
