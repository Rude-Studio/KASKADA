#!/usr/bin/env python3
"""Targeted edition-3.2 language and credit corrections (owner brief items 2-5).

Called by apply_v32.py as apply(src32) right after apply_editorial; it edits the generated
section sources src32/{pl,en} in place.
Every substitution must match exactly once, so a changed input fails loudly.
Historical editions (history/, src/, src31/, v2parts/) are inputs and are not edited.
Usage: python3 -B apply_lang32.py [srcdir]   (default: src32)"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (language, section file, before, after, register id)
EDITS = [
    # Item 2: PL §7.2, accusative after "obejmuje".
    ('pl', '07',
     'obejmuje systematyzacja reguł blokowych i ich granic (Sekcja 3), ścisłe wyprowadzenie i kalibracja znanej reguły',
     'obejmuje systematyzację reguł blokowych i ich granic (Sekcja 3), ścisłe wyprowadzenie i kalibrację znanej reguły',
     'L1'),
    # Item 3: PL §7.3, standalone labels (EN "Mathematical:" etc. already standalone).
    ('pl', '07', '<li><b>Matematyczną:</b>', '<li><b>Aspekt matematyczny:</b>', 'L2'),
    ('pl', '07', '<li><b>Algorytmiczną:</b>', '<li><b>Aspekt algorytmiczny:</b>', 'L3'),
    ('pl', '07', '<li><b>Edukacyjną i metodologiczną:</b>', '<li><b>Aspekt edukacyjny i metodologiczny:</b>', 'L4'),
    # Item 4: §8.2 Table 8.1, explicit joint credit (no allocation of work, no model IDs).
    ('pl', '08', '<tr><td>Runy w wydaniach <span class="nowrap">1–2</span></td>',
     '<tr><td>Runa (Claude) i Runa (Codex), wspólnie w wydaniach <span class="nowrap">1–2</span></td>', 'L5'),
    ('en', '08', '<tr><td>Runas in releases <span class="nowrap">1–2</span></td>',
     '<tr><td>Runa (Claude) and Runa (Codex), jointly in releases <span class="nowrap">1–2</span></td>', 'L6'),
    # Item 5: "harness" jargon in current PL text -> "program pomiarowy" (declined).
    ('pl', '05b', 'napis wersji FLINT w harnessie wydania 2', 'napis wersji FLINT w programie pomiarowym wydania 2', 'L7'),
    # Adjacent agreement error in the same sentence (errata_checks = 11 -> genitive plural, neuter singular verb).
    ('pl', '05b', 'Wszystkie {{errata_checks}} sprawdzenia potwierdziły', 'Wszystkie {{errata_checks}} sprawdzeń potwierdziło', 'L8'),
    ('pl', '06', 'dla harnessu i KASKADY', 'dla programu pomiarowego i KASKADY', 'L9'),
    ('pl', '06', 'Różnice sprzętu, binariów i harnessu', 'Różnice sprzętu, binariów i programów pomiarowych', 'L10'),
    ('pl', '06b', 'kompilator i harness (<code>bench_three.c</code>', 'kompilator i program pomiarowy (<code>bench_three.c</code>', 'L11'),
    ('pl', '07', 'inna platforma, binarium i harness (Sekcja 6.6)', 'inna platforma, binarium i program pomiarowy (Sekcja 6.6)', 'L12'),
    ('pl', '07', 'na kilku maszynach z tym samym harnessem', 'na kilku maszynach z tym samym programem pomiarowym', 'L13'),
    ('pl', '08', 'sprzętem, binarium i harnessem', 'sprzętem, binarium i programem pomiarowym', 'L14'),
    ('pl', 'a1', '<td>harness porównania z bibliotekami (Sekcja 6)', '<td>program pomiarowy porównania z bibliotekami (Sekcja 6)', 'L15'),
    ('pl', 'b1', 'słabości harnessu recenzentki', 'słabości programu pomiarowego recenzentki', 'L16'),
    ('pl', 'b1', '<td>Harness wydania 2 wypisywał', '<td>Program pomiarowy wydania 2 wypisywał', 'L17'),
    ('pl', 'b1', 'Nowy harness odczytuje', 'Nowy program pomiarowy odczytuje', 'L18'),
]


def apply(base):
    """Apply EDITS in place to base/{pl,en}/*.html (base = generated src32 directory)."""
    base = Path(base)
    for lang, section, old, new, rid in EDITS:
        path = base / lang / f'{section}.html'
        text = path.read_text(encoding='utf-8')
        count = text.count(old)
        if count != 1:
            raise ValueError(f'{rid}: expected one occurrence in {lang}/{section}.html, found {count}: {old!r}')
        path.write_text(text.replace(old, new, 1), encoding='utf-8')
    leftover = [p.name for p in sorted((base / 'pl').glob('*.html'))
                if 'harness' in p.read_text(encoding='utf-8').lower()]
    if leftover:
        raise ValueError(f'"harness" still present in PL sources: {leftover}')
    return len(EDITS)


def main():
    base = HERE / (sys.argv[1] if len(sys.argv) > 1 else 'src32')
    print(f'apply_lang32: {apply(base)} edits applied to {base.name}/')


if __name__ == '__main__':
    main()
