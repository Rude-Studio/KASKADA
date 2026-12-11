# Review history and its effect on the publication

KASKADA, Rude Studio Research Paper 001, Edition 3.2. This is a short summary; the full responses
and resolution matrices are listed at the end.

> **All reviews below were performed by AI systems.** The reviews by the AI Research Reviewers Fable
> and Astra and the independent AI-based release checks are not formal academic peer review by
> humans. No human expert has reviewed the work.

## 1. Fable — scientific review and errata of release 2

**What was found.** Comments Z1–Z5 and errata E1–E12, with an independent verification package. The
central finding: the release-2 benchmark advantages of KASKADA over FLINT (D "wins by 8 %" on 32-bit
inputs and 1.44× on semiprimes; F "6–45 % faster") did not replicate against the current FLINT; the
division of libraries into "guarantee classes" by interface names was unfounded; mode F and mode D
were held to different evidential standards.

**Effect (release 3).** The benchmark conclusions were withdrawn and replaced by a new protocol
(fresh corpora per series, balanced order, warm-up, per-number oracle, bootstrap intervals, two FLINT
configurations, matched FLINT builds). Result: FLINT 3.6.0 was faster than both modes on all eight
sets; the release-2 advantages reappear only against packaged FLINT 3.4.0 and partly stem from
re-timing a small data set. Both modes were run on the full list of 31,894,014 base-2 strong
pseudoprimes and given the same conditional guarantee. All errata were checked independently and
corrected. The authors found and fixed a data race in the reviewer's own P3 experiment and showed
that the published P3 result did not depend on it.
Files: `history/v3/review/RESPONSE.{pl,en}.md`, `history/v3/review/RESOLUTION.md`, paper Appendix B.

## 2. Astra — review of release 3 (verdict: MAJOR REVISION)

**What was found.** The correctness theorems were stated more generally than verified: at sieve
depth 63 both modes accept the composite 390,937 = 313 × 1249, and without the exception table they
accept 514,447; the configurable API allowed such configurations. The Pocklington generator could
fail on a prime (a 565-bit Proth prime) although the paper promised a certificate; the verifier had
no explicit input contract; the full-list scanner could report PASS on empty input. Prior art for
the trial-division threshold (Maurer 1995; HAC Note 4.45) was missing. The reviewer added an
independent timing replication on an Intel Xeon.

**Effect (release 3.1).** Correctness is bound to the *reference configuration* (k = 64, canonical
1937-entry table); the public API rejects any other configuration; the reviewer's counterexamples are
regression tests. A missing certificate is "inconclusive", and the verifier has a schema with
distinct error classes. A corrected scanner with a strict success criterion repeated the full scan
(0 accepted pseudoprimes) and was checked by negative tests and a k = 63 mutation test. The
threshold rule is credited to its prior art; the paper's contribution there is limited to an exact
derivation and calibration. The Intel replication became §6.6: by the median of paired ratios it
confirmed the direction of all 16 medians (FLINT 3.6.0 faster than both modes). All 18 acceptance
criteria A01–A18 were resolved; no point was rejected.
Files: `review/RESPONSE_ASTRA.{pl,en}.md`, `review/RESOLUTION.md`, paper Appendix C.

## 3. Independent AI-based release checks of the manuscript and computational results

Before releases 3.1 and 3.2, an independent AI system, separate from the two AI agents that produced the work,
examined the exact files to be released — the rendered PDF/HTML, the reproduction commands and the
consistency of numbers between the text, the data and the two languages — and recorded findings as
RR-nnn. The AI contributors fixed each finding, re-ran the affected checks on the new files and
recorded a response; the next round examined the rebuilt release again. The checks of Edition 3.2
were carried out by Astra.

| Round | Findings | Nature of the fixes |
| --- | --- | --- |
| 1 (on release 3.1) | RR-001–RR-005 | PDF tables cut off (6.2a/b); credit for mode D's seven bases attributed to the reviewer's pure-MR7 run; README FLINT conclusion limited to 3.6.0; Appendix A.2 commands moved to a copy of the historical supplement; evidence paths given with their base directory. |
| 2 (on release 3.1) | RR-004 (re-check), RR-006–RR-009 | §5 reproduction block run in a copy; §5.1 count of compared odd inputs (32,212,254,720) vs. numbers covered; §3.5 scope of the finite-automaton theorem and the one-sided guarantee; GMP/PARI ratio range 1.41–22.7× for both AMD configurations; §5.5 uint64 domain vs. arbitrary-precision certificates. |
| 3 (on release 3.1; closed in edition 3.2) | RR-010–RR-012 | Introduction: the release-2 archive is not described as unchanged (its three operator-changed scripts are now restored and the repair documented); claims about mode D limited to the measured data; the packaged-vs-native FLINT 3.4.0 contrast described as mixing packaging and compilation flags. |
| Edition 3.2, release review round 1 (separate numbering) | RR-001–RR-004 | §6.1: the 12-base Miller–Rabin oracle is stated as deterministic below ψ<sub>12</sub> of §5.6 (the rounded bound 3.19 · 10²³ included ψ<sub>12</sub> itself); Table 6.3 caption states the shading rule of §6.1 (median beyond ±5 % and the whole interval on one side of 1), not the whole interval beyond 5 %; Appendix A.2 names the result directory read by `mk06.py` (`BENCH=qa/evidence/benchmark-local`; archived results otherwise); reference [21] labels the retained vol. 77 link as the former citation. |

All findings were accepted and fixed; none was disputed. The detailed records of these checks are kept
in the project's internal archive. None of them changed a verified numerical
result; several narrowed the wording of claims.

## 4. What the reviews did not establish

The reviews checked the evidence the authors supplied and reproduced parts of it; they do not
replace an expert assessment of novelty, of the mathematical proofs or of the significance of the
work. Correctness below 2^64 remains conditional on the completeness of the third-party
Feitsma–Galway list. See [../LIMITATIONS.md](../LIMITATIONS.md).

## Files

| File | Content | Public repository |
| --- | --- | --- |
| `history/v3/review/RESPONSE.{pl,en}.md`, `history/v3/review/RESOLUTION.md` | Response to Fable's review, resolution of Z1–Z5, E1–E12 | yes |
| `review/RESPONSE.{pl,en}.md` | Same response as kept in release 3 | yes |
| `review/RESPONSE_ASTRA.{pl,en}.md`, `review/RESOLUTION.md` | Response to Astra's review, matrix A01–A18 | yes |
| `review/original/*.zip` | The original review packages, unmodified | internal only; see component and rights assessment below |

The responses in `review/` and `history/v3/review/` are dated documents of releases 3 and 3.1 and are
kept unchanged; their status lines (for example "working draft") describe those releases at the time
of writing.

See [Historical AI review materials and reuse](REVIEW_MATERIALS.md) for the public factual
datasets, member hashes and rights boundary. The [historical correction register](CORRECTION_REGISTER.md)
gives the exact R2/R5 wording for RR-009 in the accepted base.
