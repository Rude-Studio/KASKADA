# Reproduce KASKADA · Rude Studio Research Paper 001, edition 3.2

Edition 3.2 adds no experiment; the commands below reproduce the checks of
releases 3 and 3.1 and rebuild the paper. Sections marked *internal archive
only* need material that is not in the public repository (`INVENTORY.md`).

Start in the root of this package (or of the public repository). The examples create data and executables
in a sibling work directory; use a fresh directory with at least 1 GiB free
for the full scan. Linux x86-64, GCC
with GNU 128-bit integer support and OpenMP, Python 3.11+ (standard library),
Bash, curl, unzip and GNU Coreutils suffice for the current numerical checks.
The scanner allocates about 244 MiB for the list. Its temporary file contains
the 633 MiB extracted member and is cleaned up by the runner. Record compiler
and platform when comparing runs.

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
P="$(pwd -P)"
mkdir -p ../work
W="$(cd ../work && pwd -P)"
```

## Current regression checks

```bash
(cd "$P" && sha256sum -c --quiet MANIFEST.sha256)
(cd "$P/history/v2/supplement" && sha256sum -c --quiet MANIFEST.sha256)
python3 -B "$P/src/test_api.py" "$W"
python3 -B "$P/src/test_pocklington.py"
python3 -B "$P/research/review-tools/test_fg.py" "$W"
python3 -B "$P/research/review-tools/verify_errata.py"
```

The public C build uses the preserved core in `history/v3/src/primelab.h`
through `src/kaskada.c`. Keep that directory when copying the C sources.
The C tests reproduce the v3 false acceptances, check wrong depths and 8
invalid table files, and compare v3.1, the v3 header and independently
implemented wide-division MR12 on 201,955 inputs. The certificate suite
exercises valid, malformed and mathematically false certificates, including
Astra's 565-bit Proth example with witness 233. The errata script reads actual
starts, counts and digests from the archived P3 v3 rerun; use `--p3-log FILE`
to feed another P3 log. It checks all five inclusive windows and treats the
largest uint64 as outside the first. The current API tests exercise that value
separately. Current run logs are in [research/review-tools/logs/](research/review-tools/logs/).

## Full Feitsma–Galway scan

Use the [publisher's mirror listing](https://miller-rabin.appspot.com/#links)
and its [Google Drive download](https://drive.google.com/file/d/0B5LrzXUFBfhKNDlkNDExYWUtNjYyMC00ZDJmLWE5YTQtYmI1ZGI2NDgxOTgz/view).
The former SFU index URL returned HTTP 404 in Astra's run and the v3.1 check.
The download below worked in v3.1 QA. The runner pins the exact artifact,
checks the ZIP and text before any classification, and checks compiler and
scanner exit status. It prints `verdict=PASS` only after all steps succeed.

```bash
FG="$W/2-SPRP-2-to-64.zip"
curl --fail --location --retry 2 --connect-timeout 12 --max-time 240 \
  'https://drive.usercontent.google.com/download?id=0B5LrzXUFBfhKNDlkNDExYWUtNjYyMC00ZDJmLWE5YTQtYmI1ZGI2NDgxOTgz&export=download&confirm=t' \
  -o "$FG.part"
printf '%s  %s\n' a8db0d43c9b04cb1f9d19fc9a87da779c420a6d88f6c2c7b87cde377a7e1f7fe "$FG.part" | sha256sum -c -
mv "$FG.part" "$FG"
OMP_NUM_THREADS=4 python3 -B "$P/research/review-tools/reproduce_fg.py" "$FG" "$W" | tee "$W/fg_v31.log"
python3 -B "$P/research/review-tools/test_fg.py" "$W" --archive "$FG"
```

The ZIP is 203,889,146 bytes. The one expected decimal member is 663,879,564
bytes, SHA-256 `3bf87f9a7fb5f64d0635534bdaee2b1e494f76d85596dcca678dc13e91cd6302`,
MD5 `c9e5180ad35d4948df846a9ae0666bab`. Expected scan counts: 31,894,014
rows, first 2047, last 18446744066047760377, 2314 below 2³², 1937 canonical
exceptions, 2 squares, maximum independent Lucas P=101, no parameter
failures, zero accepted by either mode, zero disagreements. Checks on the
archive establish identity. The completeness of its parent enumeration
remains external to this work.

## Astra's Intel replication (public data)

The two input datasets of the re-analysis are public, byte-identical to members of Astra's review
package (`research/replication-intel/astra/results/`; [review/REVIEW_MATERIALS.md](review/REVIEW_MATERIALS.md)).

```bash
python3 -B "$P/research/replication-intel/reanalyze_intel.py"
python3 -B "$P/research/replication-intel/reanalyze_intel.py" --out "$W/intel_v31.json"
cmp "$P/research/replication-intel/reanalysis_v31.json" "$W/intel_v31.json"
```

## Review archives (internal archive only)

The original review packages are withheld from the public repository ([INVENTORY.md](INVENTORY.md));
in the internal archive:

```bash
unzip -q "$P/review/original/prime-numbers-v2-weryfikacja.zip" -d "$W/fable"
(cd "$W/fable/prime-numbers-v2-weryfikacja" && sha256sum -c SHA256SUMS)
unzip -q "$P/review/original/KASKADA_v3_recenzja.zip" -d "$W/astra"
A="$W/astra/KASKADA_v3_recenzja"
(cd "$A" && sha256sum -c SHA256SUMS)
python3 -B "$A/scripts/proth.py" "$P/history/v3"
```

These reproduce audits against the supplied archives and aggregate their
published raw times. To reproduce a historical Intel timing session, follow
Astra's `ODTWORZENIE.md`, using `-I "$P/history/v3/src"` for
`bench_three.c` and `"$P/src/exc32.bin"` for T. Record changes in machine,
FLINT build, operating system and harness. The 192 batches in the archive
used Debian's FLINT 3.6.0 and the unwrapped v3 paths. The current study did
not retime the new checked API. Keep other system load low for timing runs.

## Historical scans, sieves and timing evidence

- First full scan in v3. This uses the v2 core from the historical supplement. The JSON is comparable bytewise.
  ```bash
  python3 -B "$P/research/verification/reproduce.py" "$FG" "$W/scan-v3"
  cmp "$P/research/verification/results.json" "$W/scan-v3/results.json"
  ```
- Astra's independent seven-base experiment (internal archive only). This checks MR7 on the full mirror without the cascade, T or square checks. It is separate from the current KASKADA scan.
  ```bash
  gcc -O3 -Wall "$A/scripts/raw7.c" -o "$W/raw7"
  unzip -p "$FG" 2-SPRP-2-to-64.txt | "$W/raw7"
  ```
- Historical v2/v3 reference CLI and sieve. Only the odd integers are traversed in the main loop, with 2 and even edge cases handled separately. High P3 windows, P2b's upper-range odd composites and P2's sampled upper-range primes have distinct scopes. These commands illustrate the historical procedure. v3.1 did not rerun these very large sieves.
  ```bash
  gcc -O3 -march=native -fopenmp "$P/history/v3/src/primelab.c" -lm -o "$W/primelab-v3"
  OMP_NUM_THREADS=4 "$W/primelab-v3" verify 32 "$W/T32.bin"
  cmp "$P/src/exc32.bin" "$W/T32.bin"
  ```
- For the P3 correction, follow [research/review-tools/README.md](research/review-tools/README.md). Historical Fable-package studies use `history/v2/supplement/`. Since edition 3.2 that supplement is byte-identical to the original release 2 (`sha256sum -c MANIFEST.sha256` inside it: 52/52); its original scripts write next to themselves, so run them only in a copy (paper Appendix A.2). The operator's earlier cache-aware versions (`history/v2/operator-repair/`) are kept in the internal archive only and are not in the public repository (author's decision, rights not yet established; [INVENTORY.md](INVENTORY.md)); the record of that repair is in [history/v2/README.md](history/v2/README.md).
- For the historical v3 benchmark build and rerun, follow the [benchmark setup from an empty directory](research/benchmark/findings.md#reproduction-and-build-provenance). It seeds the dependency cache using the original release-2 fetcher in a scratch copy, so it works without the withheld operator-repair scripts when the pinned Ubuntu packages are available. Astra's attempt to use the exact Ubuntu workflow on Debian could not retrieve the pinned packages. The separate Intel run used a Debian FLINT binary. For the historical MPU XS comparison, see [research/verification/findings.md](research/verification/findings.md).

## Publication reconstruction

Build from a fresh copy. PDF requires Firefox and geckodriver accessible on
PATH (or an explicit `GECKODRIVER`), plus the distribution's browser fonts.
The standard-library print driver uses a bounded loopback WebDriver session
and a temporary profile. HTML build requires only Python. The PDF text
comparison uses `pdftotext` from Poppler.

```bash
B="$(mktemp -d "$W/paper-build.XXXXXXXX")"
cp -r "$P" "$B/product"
(
  cd "$B/product/paper/build"
  python3 -B split_v2.py
  python3 -B apply_pl.py
  python3 -B mk06v3.py
  python3 -B apply_v31.py
  python3 -B apply_v32.py
  python3 -B check_parallel.py
  python3 -B build.py --no-pdf
  python3 -B print_pdf.py
)
for lang in pl en; do
  cmp "$P/paper/$lang/paper.html" "$B/product/paper/$lang/paper.html"
  pdftotext -layout "$P/paper/$lang/paper.pdf" "$B/$lang-shipped.txt"
  pdftotext -layout "$B/product/paper/$lang/paper.pdf" "$B/$lang-rebuilt.txt"
  diff -u "$B/$lang-shipped.txt" "$B/$lang-rebuilt.txt"
done
```

Record the Firefox version. The print driver uses A4 with background
graphics and zero printer margins, leaving typography and spacing to the
publication's print styles. Exact PDF bytes can vary by print date,
renderer or fonts. Inspect pagination, figures and table widths in both
outputs, and assess differences in the extracted text. The archived v3
PDF and HTML remain in `history/v3/paper/`.
