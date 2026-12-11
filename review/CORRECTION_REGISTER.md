# Edition 3.2 historical correction register

## RR-009 · Exact wording for entries R2 and R5

This supplement to the previous register fills the two incomplete quotations flagged in the
independent release assessment of immutable base `e1c44eca6469` (Astra, round 1). The
original register remains in the previous release evidence. Each unified diff hunk below
compares the pre-edit copy supplied in that evidence with the prior Edition 3.2 file from the
immutable base. This edition implements the subsequently approved copyright notice separately
in [LICENSING.md](../LICENSING.md).

```diff
--- before/LICENSING.md
+++ edition-3.2-prior/LICENSING.md
@@ -21 +21 @@
-refer to the copyright holder(s) of the project's material. The holder has **not yet been named**; it
+refer to the copyright holder(s) of the project's material. The holder has **not yet been confirmed**; it
@@ -23 +23,4 @@
-[PUBLICATION_CHECKLIST.md](PUBLICATION_CHECKLIST.md)). This package does not name one on his behalf.
+[PUBLICATION_CHECKLIST.md](PUBLICATION_CHECKLIST.md), item 1). Until then the copyright line of
+[`LICENSE`](LICENSE) is an explicit placeholder, so **the MIT notice is incomplete and must be completed
+before publication**. This package does not name a holder on his behalf, and none should be inferred
+from the formal authorship or the project leadership.
--- before/OWNER_DECISIONS.md
+++ edition-3.2-prior/OWNER_DECISIONS.md
@@ -13 +13 @@
-| D3 | Licences | *Decided (brief of the editorial revision):* MIT for code, scripts, tests and build tooling; CC BY 4.0 for the PL/EN paper, own documentation, original figures and own data, to the extent the project holds rights. Implemented in `LICENSE`, `LICENSES/CC-BY-4.0.txt`, `LICENSING.md`, `CITATION.cff`. **Still open:** the copyright holder named in the MIT notice and in CC BY attribution (checklist item 1); coverage of `history/v2/operator-repair/` (item 10). | holder blocks a complete MIT notice |
+| D3 | Licences | *Decided (brief of the editorial revision):* MIT for code, scripts, tests and build tooling; CC BY 4.0 for the PL/EN paper, own documentation, original figures and own data, to the extent the project holds rights. Implemented in `LICENSE`, `LICENSES/CC-BY-4.0.txt`, `LICENSING.md`, `CITATION.cff`. **Still open:** the copyright holder named in the MIT notice and in CC BY attribution (checklist item 1; `LICENSE` carries an explicit placeholder, the AI contributors did not infer a holder from authorship or project leadership); coverage of `history/v2/operator-repair/` (item 10). | holder blocks a complete MIT notice |
```
