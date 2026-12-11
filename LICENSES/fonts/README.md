# Fonts embedded in the KASKADA PDFs

The five PDFs in this repository were printed by Firefox, which embeds subsets of the fonts used on the
page. No standalone font file is distributed. This file records which fonts are embedded, the terms
under which each one may be redistributed in that form, and where the required notices are.
The fonts are third-party material: the project's MIT and CC BY 4.0 licences do not apply to them.

PDFs covered (all byte-identical to their published or archived form; none was modified to add these
notices):

| PDF | Embedded subsets |
| --- | --- |
| `paper/en/paper.pdf`, `paper/pl/paper.pdf` (edition 3.2) | 82 each |
| `history/v3/paper/en/paper.pdf`, `history/v3/paper/pl/paper.pdf` (release 3) | 70 each |
| `history/v2/paper.pdf` (release 2) | 57 |

Every subset in every PDF belongs to one of the fonts below, with the same version in all five files.
Subsetting removed the licence-description and licence-URL records (name IDs 13 and 14) from the
embedded copies; the copyright records (name ID 0) are kept where the original font has them.

| Embedded font (PostScript name) | Version | Copyright record in the subset | Terms | Notice |
| --- | --- | --- | --- | --- |
| DejaVuSans, -Bold, -BoldOblique; DejaVuSansMono; DejaVuSerif, -Bold, -Italic, -BoldItalic | 2.37 | "Copyright (c) 2003 by Bitstream, Inc. All Rights Reserved." (Sans adds "Copyright (c) 2006 by Tavmjong Bah"); "DejaVu changes are in public domain" | Bitstream Vera Fonts licence and Arev Fonts licence; DejaVu changes in the public domain | [DejaVu-Bitstream-Vera-Arev.txt](DejaVu-Bitstream-Vera-Arev.txt) |
| DejaVuMathTeXGyre-Regular | 2.37 | "Copyright (c) 2003 by Bitstream, Inc. All Rights Reserved. DejaVu changes are in public domain, math extensions are in public domain." | as DejaVu; the math extensions are in the public domain | [DejaVu-Bitstream-Vera-Arev.txt](DejaVu-Bitstream-Vera-Arev.txt) |
| NotoSerif-Regular | 2.004 | "Copyright 2015 Google LLC. All Rights Reserved." | SIL Open Font License 1.1 | [OFL-1.1.txt](OFL-1.1.txt) |
| Mozilla_Bullet ("Mozilla Bullet"; one subset per PDF) | 1.1 | none | Mozilla Public License 2.0 (see below) | [MPL-2.0.txt](MPL-2.0.txt) |

## Basis for redistribution in the PDFs

* **DejaVu (Bitstream Vera, Arev).** Both licences permit anyone to "reproduce and distribute the Font
  Software ... and/or sell copies", on condition that the copyright and trademark notices and the
  permission notice are included in all copies of the typefaces. The copyright notices are in the
  embedded subsets; the full permission notices are supplied here. Glyph sets may be modified only if
  the font is not distributed under the "Bitstream Vera", "Arev" or "Tavmjong Bah" names: the subsets
  carry the DejaVu names. The fonts are not sold by themselves.
* **Noto Serif (OFL 1.1).** The OFL permits the font to be "bundled, embedded, redistributed and/or
  sold with any software"; condition 5 states that the licence does not apply to any document created
  using the font. The licence text is supplied here nevertheless, together with the copyright record
  that the subset keeps; the SIL OFL FAQ (questions 1.10–1.14,
  <https://openfontlicense.org/ofl-faq/>) treats embedding subsets in documents such as PDFs as
  permitted. Noto Serif has no Reserved Font Name.
* **Mozilla Bullet.** This font is not installed on the system: Firefox's built-in style sheet
  `layout/style/res/html.css` defines it as the `-moz-bullet-font` (an `@font-face` rule with the font
  embedded as WOFF2 data) used to draw list markers, and Firefox inserts it when the page is printed.
  That source file carries the Mozilla Public License 2.0 header
  (<https://github.com/mozilla/gecko-dev/blob/master/layout/style/res/html.css>, lines 5–13 at the
  time of checking, 11 December 2026). The `-moz-bullet-font` declaration is also present in the
  `libxul.so` of the Firefox 161.0 used locally. MPL 2.0 permits distribution as part of a Larger Work
  (section 3.3); for Executable Form, section 3.2 requires telling recipients how to obtain the Source
  Code Form: the font's source is that `html.css` in the Firefox source of the printing version
  (edition 3.2: Firefox 161.0; the release-2 and release-3 PDFs record only "Firefox" and
  "Skia/PDF m149", but the decoded embedded Mozilla Bullet font program is byte-identical in all five
  PDFs, SHA-256 `75567c2dc42d23825fe71394623067354b2c7fc7dcd9677ff54fdfa4aee59ae1`; Mozilla publishes
  source releases at
  <https://archive.mozilla.org/pub/firefox/releases/>). The licence text is supplied here.

## Provenance of these notice files and how to check

* `DejaVu-Bitstream-Vera-Arev.txt` is the licence record (name ID 13) of the installed `DejaVuSans.ttf`
  2.37 (Ubuntu package `fonts-dejavu-core` 2.37-8build1), copied verbatim. The Debian copyright file of
  `fonts-dejavu-core` and `fonts-dejavu-extra` (which supplies `DejaVuMathTeXGyre.ttf`) gives the same
  Bitstream Vera terms for all files.
* `OFL-1.1.txt` is the OFL 1.1 text from the Debian copyright file of `fonts-noto-core`
  20201225-2build1 (Noto Serif 2.004, the version embedded), with the Debian continuation markup
  removed and the licence title line restored; line breaks follow that file.
* `MPL-2.0.txt` is `/usr/share/common-licenses/MPL-2.0` (Ubuntu `base-files`), unchanged.
* To list the embedded fonts: `pdffonts <file.pdf>` (poppler-utils). The name-table records quoted above
  were read from the `FontFile2` streams of all five PDFs; the review log of this check is kept with
  the internal QA records.

These are statements of the project's reading of the licences, not legal advice. The historical PDFs
keep their original bytes and SHA-256 sums.
