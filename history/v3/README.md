# v3 publication and code snapshots

These files preserve the original bytes of the indicated v3 paths from base
release `b537dafd9012`. This snapshot preserves the issued PDF/HTML, the measured code and the
artifacts needed to demonstrate three v3.1 corrections. The checksums in
`SHA256SUMS.v3-snapshot` match the v3 base release manifest.

| Here | Path in v3 | Purpose |
| --- | --- | --- |
| `paper/{pl,en}/paper.{pdf,html}` | Same paths | Original v3 publications in both languages and formats. |
| `review/{RESPONSE.pl.md,RESPONSE.en.md,RESOLUTION.md}` | Same paths | Original v3 authors’ response and resolutions for Fable. |
| `src/primelab.h` | `src/primelab.h` | Measured C implementation and configurable historical API. Also included privately by the v3.1 implementation. |
| `src/primelab.c` | `src/primelab.c` | Historical CLI for selftest, sieve, windows and benchmarks. |
| `src/pocklington.py` | `src/pocklington.py` | Reproduces the witness-budget counterexample and archived verifier behavior. |
| `src/E9.diff` | `src/E9.diff` | The historical comment-only v2→v3 correction to the Miller–Rabin bound. |
| `review-tools/fg_crosscheck.c` | `research/review-tools/fg_crosscheck.c` | Historical scanner reproduced on the full list and shown to report PASS on empty input. |
| `review-tools/verify_errata.py` | `research/review-tools/verify_errata.py` | Historical script, including the v3 E6 check. Pass the supplement path explicitly from this new location. |

`../../src/exc32.bin` remains the unchanged input table. Historical timings and
review evidence remain under `../../research/` and `../../review/`. See
[REPRODUCE.md](../../REPRODUCE.md) for the corresponding recipes.
