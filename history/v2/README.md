# Release v2 (historical, superseded by v3)

This directory preserves the v2 release "Od ostatniej cyfry do dowodu pierwszości — wydanie 2" as it was
reviewed. It is kept for the record; **its benchmark conclusions are revised in v3** (see
`../../review/` and `../../CHANGELOG.md`).

| File | SHA-256 | Status |
| --- | --- | --- |
| `paper.pdf` | `5dafd4fdc13ca633fec53f47cbe01d5d8d2619113b19734f66ebb487ab66fb94` | identical to the reviewed file |
| `paper.html` | `d3de774871fc3b0756a50478e617e355445f0fdfc78303b261227eab7f22b2df` | identical to the v2 release |
| `supplement/` | see `supplement/MANIFEST.sha256` | **52 of 52 manifest entries identical** to the original release (restored in 3.2) |
| `operator-repair/` | see below | operator's post-release copies of three scripts, kept for the record |

## Restoration of the original release-2 scripts (release 3.2)

Before v3 work started, the studio operator removed extracted third-party libraries (including
symbolic links) that the v2 benchmark had left under `supplement/work/deps`, moved them outside the
package, and adjusted three scripts so that downloads and builds go to an external cache directory
(`KASKADA_CACHE_DIR`) instead of the package. No benchmark was re-run and no result changed. Releases
3 and 3.1 therefore shipped the adjusted scripts and disclosed three manifest mismatches.

In release 3.2 the original v2 release archive was available again. The three scripts in
`supplement/work/bench/` were restored byte-for-byte from it, so `sha256sum -c MANIFEST.sha256`
inside `supplement/` now reports 52/52 OK, and the whole `supplement/` tree, `paper.pdf` and
`paper.html` are identical to the original archive. The operator's adjusted versions are preserved
unchanged in `operator-repair/work/bench/`:

| File | Original v2 SHA-256 (now in `supplement/`) | Operator version (now in `operator-repair/`) |
| --- | --- | --- |
| `work/bench/fetch_deps.sh` | `dac835525a62673328745f161fb2fed5027f61dc99b92c978af861e493287569` | `3d0ca08061b0b571533e52a8e84ab8067f8fd44a35a77faf4936ed09b5b765d4` |
| `work/bench/reproduce.sh` | `436eb1fef7335a5a65398a5732820e1cc6abfb9d4980563833818267ace6f36a` | `6f1c6c02ca334e685f3a81948b39caa491fc84c8fc5ef41c8ac8c6108cf8f215` |
| `work/bench/run.py` | `6a8248c8b9bb5dece08b2d6ff0595f826add0c60eecb72616aa88af4321c48d5` | `b0e011510ece48717f49b4531e0ab4f3ed84912ef745a5f073df8777be1f85f9` |

**Do not run the historical scripts inside this directory.** The original `fetch_deps.sh` and
`run.py` download, unpack and build into `work/deps/` and `work/bench/` next to themselves. Copy
`supplement/` to a scratch directory first (see Appendix A.2 of the paper and `../../REPRODUCE.md`).
The release-3 benchmark preparation (`research/benchmark/prepare.sh`) runs the operator's
cache-aware `fetch_deps.sh` from a scratch copy outside the package.

The KASKADA source (`supplement/work/src/primelab.c`, `primelab.h`) and all v2 raw data were never
changed. The v3 package uses `primelab.h` from here as the reference implementation.
