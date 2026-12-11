#!/usr/bin/env python3
"""Apply the edition-3.2 publication edits to src31/ and generate src32/."""
from pathlib import Path
import shutil

from apply_editorial import apply
from apply_lang32 import apply as apply_language_corrections

HERE = Path(__file__).resolve().parent


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'expected one occurrence of {old!r}')
    return text.replace(old, new, 1)


def edit(directory, section, substitutions):
    file = directory / f'{section}.html'
    text = file.read_text(encoding='utf-8')
    for old, new in substitutions:
        text = replace(text, old, new)
    file.write_text(text, encoding='utf-8')


def fragment(lang, name):
    return (HERE / 'edition32' / lang / f'{name}.html').read_text(encoding='utf-8').strip()


def main():
    source = HERE / 'src31'
    target = HERE / 'src32'
    shutil.copytree(source, target, dirs_exist_ok=True)
    for lang in ('en', 'pl'):
        out = target / lang
        shutil.copyfile(HERE / 'edition32' / lang / '00_title.html', out / '00_title.html')
        edit(out, '01', [
            ('</h1>\n', '</h1>\n' + fragment(lang, 'concept') + '\n'),
            ('\n</section>', '\n' + fragment(lang, 'release') + '\n</section>'),
        ])

    edit(target / 'en', '01', [
        ('The package contains release 2 unchanged (<code>history/v2/</code>) and the reviewer\'s original package (<code>review/original/</code>).',
         'The release-2 materials and Fable’s original verification package are part of the research record.'),
        ('Release 2 underwent an independent review with a verification package',
         'Fable reviewed release 2 independently and supplied a verification package'),
    ])
    edit(target / 'pl', '01', [
        ('Pakiet zawiera wydanie 2 bez zmian (<code>history/v2/</code>) i oryginalny pakiet recenzentki (<code>review/original/</code>).',
         'Materiały wydania 2 oraz oryginalny pakiet weryfikacyjny Fable są częścią dokumentacji badań.'),
        ('Wydanie 2 przeszło niezależną recenzję z pakietem weryfikacyjnym',
         'Fable niezależnie zrecenzowała wydanie 2 i przekazała pakiet weryfikacyjny'),
    ])
    edit(target / 'en', '07', [
        ('KASKADA as an algorithm is not a new primality test and is not faster than the current state of the art.',
         'The algorithmic design of KASKADA is limited to composing established primality-test components. FLINT 3.6.0 was faster in both tested configurations.'),
        ('an expert human review of release 3.1', 'a formal academic review by a human expert'),
        ('<b>Mode D is redundant.</b> Since both modes have the same evidential status (Section 5.6) and mode D is {{b6_DF_p64}} times slower on 64-bit primes, there is no reason to use it below <span class="m">2<sup>64</sup></span>.',
         '<b>The relative cost of F and D depends on the input set.</b> Both modes have the same conditional correctness status in the reference configuration for <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> (Section 5.6). On 64-bit primes, the median D/F time ratio was {{b6_DF_p64}} on AMD. On Intel it was {{b31_intel_DF_p64}} for 64-bit primes, but slightly below one for <code>rand32</code>, <code>prime32</code> and <code>semi31x32</code> (Section 6.6).'),
    ])
    edit(target / 'pl', '07', [
        ('KASKADA jako algorytm nie jest nowym testem pierwszości i nie jest szybsza od aktualnego stanu techniki.',
         'Konstrukcja algorytmu KASKADA ogranicza się do połączenia znanych elementów testów pierwszości. W obu badanych konfiguracjach FLINT 3.6.0 był szybszy.'),
        ('ludzka recenzja ekspercka wydania 3.1', 'formalna recenzja akademicka przeprowadzona przez człowieka'),
        ('<b>Tryb D jest zbędny.</b> Skoro oba tryby mają ten sam status dowodowy (Sekcja 5.6), a tryb D jest na 64-bitowych liczbach pierwszych {{b6_DF_p64}} raza wolniejszy, nie ma powodu go stosować poniżej <span class="m">2<sup>64</sup></span>.',
         '<b>Względny koszt trybów F i D zależy od zbioru wejść.</b> Oba tryby mają ten sam status warunkowej poprawności w konfiguracji referencyjnej dla <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> (sekcja 5.6). Na 64-bitowych liczbach pierwszych mediana ilorazów czasów D/F wyniosła {{b6_DF_p64}} na AMD. Na Intelu wyniosła {{b31_intel_DF_p64}} dla 64-bitowych liczb pierwszych, a dla <code>rand32</code>, <code>prime32</code> i <code>semi31x32</code> była nieco niższa od jedności (sekcja 6.6).'),
    ])
    edit(target / 'en', '05b', [
        ('their original logs are in <code>review/original/</code>.',
         'the original logs are retained in the private research archive (<code>review/REVIEW_SUMMARY.md</code>).'),
        ('the corrected program and the patch are in <code>research/review-tools/</code>, and the reviewer\'s original package remained unchanged.',
         'the corrected program and patch are retained in the private research archive alongside the unmodified original review package.'),
    ])
    edit(target / 'pl', '05b', [
        ('ich oryginalne logi są w <code>review/original/</code>.',
         'oryginalne logi zachowano w prywatnym archiwum badań (<code>review/REVIEW_SUMMARY.md</code>).'),
        ('poprawiony program i łatka są w <code>research/review-tools/</code>, a oryginalny pakiet recenzentki pozostał bez zmian.',
         'poprawiony program i łatkę zachowano w prywatnym archiwum badań obok niezmienionego oryginału pakietu recenzentki.'),
    ])
    edit(target / 'en', '06b', [
        ('we include it unchanged, with raw data, scripts and the description of the environment (<code>research/replication-intel/</code>).',
         'the public package includes our reanalysis and the timing data it uses (<code>research/replication-intel/</code>). The original review archive and scripts are retained internally.'),
    ])
    edit(target / 'pl', '06b', [
        ('włączamy go bez zmian, z surowymi danymi, skryptami i opisem środowiska (<code>research/replication-intel/</code>).',
         'pakiet publiczny zawiera naszą reanalizę i wykorzystane w niej dane pomiarowe (<code>research/replication-intel/</code>). Oryginalne archiwum recenzji i skrypty zachowano wewnętrznie.'),
    ])
    edit(target / 'en', 'c1', [
        ('The response to the review of release 2 (Appendix B) is unchanged.',
         'Appendix B records the resolution of the release-2 review, with the version and build comparison clarified in edition 3.2.'),
    ])
    edit(target / 'pl', 'c1', [
        ('Odpowiedź na recenzję wydania 2 (Dodatek B) pozostaje bez zmian.',
         'Dodatek B dokumentuje rozstrzygnięcia recenzji wydania 2. Porównanie wersji i kompilacji doprecyzowano w wydaniu 3.2.'),
    ])
    edit(target / 'en', 'b1', [
        ('matched builds show a small effect of the flags', 'at version 3.4.0, the distribution package and native build differ little in the measured timings'),
    ])
    edit(target / 'pl', 'b1', [
        ('dopasowane kompilacje pokazują mały wpływ flag', 'dla wersji 3.4.0 czasy pakietu dystrybucyjnego i kompilacji natywnej różnią się nieznacznie'),
    ])
    edit(target / 'en', 'refs', [
        ('Scientific review and errata for “Prime Numbers v2”', 'Fable (AI reviewer), review and errata for “Prime Numbers v2”'),
        ('in the package: <code>review/original/</code>.', 'original retained in the private research archive.'),
        ('<li>Astra, “Scientific review of KASKADA v3”', '<li>Astra (AI reviewer), “Scientific review of KASKADA v3”'),
        ('original: <code>review/original/KASKADA_v3_recenzja.zip</code>.', 'original retained in the private research archive.'),
    ])
    edit(target / 'pl', 'refs', [
        ('Recenzja naukowa i errata „Prime Numbers v2”', 'Fable (recenzentka AI), recenzja i errata „Prime Numbers v2”'),
        ('w pakiecie: <code>review/original/</code>.', 'oryginał zachowano w prywatnym archiwum badań.'),
        ('<li>Astra, „Recenzja naukowa KASKADA v3”', '<li>Astra (recenzentka AI), „Recenzja naukowa KASKADA v3”'),
        ('oryginał: <code>review/original/KASKADA_v3_recenzja.zip</code>.', 'oryginał zachowano w prywatnym archiwum badań.'),
    ])
    edit(target / 'en', 'a1', [
        ('Release 3.1:</i> this appendix', 'Edition 3.2:</i> this appendix'),
        ('new evidence and measurements', 'the evidence and measurements'),
        ('the complete reproduction instructions for releases 3 and 3.1', 'the reproduction instructions for this edition and previous releases'),
        ('<i>Release 3.1:</i> the commands', '<i>Edition 3.2:</i> the commands'),
        ('its first lines create the copy and the dependency cache directory, and the subshell',
         'the restored v2 scripts store dependencies under <code>work/deps/</code> in that copy, and the subshell'),
        ('# release 3.1: paste', '# edition 3.2: paste'),
        ('export KASKADA_CACHE_DIR="$W/deps" PYTHONDONTWRITEBYTECODE=1',
         'export PYTHONDONTWRITEBYTECODE=1'),
    ])
    edit(target / 'pl', 'a1', [
        ('Wydanie 3.1:</i> ten dodatek', 'Wydanie 3.2:</i> ten dodatek'),
        ('nowe dowody i pomiary', 'dowody i pomiary'),
        ('kompletną instrukcję odtworzenia wydań 3 i 3.1', 'instrukcję odtworzenia tego i wcześniejszych wydań'),
        ('<i>Wydanie 3.1:</i> polecenia', '<i>Wydanie 3.2:</i> polecenia'),
        ('pierwsze wiersze tworzą kopię i katalog podręczny zależności, a podpowłoka',
         'przywrócone skrypty v2 zapisują zależności w <code>work/deps/</code> w tej kopii, a podpowłoka'),
        ('# wydanie 3.1:', '# wydanie 3.2:'),
        ('export KASKADA_CACHE_DIR="$W/deps" PYTHONDONTWRITEBYTECODE=1',
         'export PYTHONDONTWRITEBYTECODE=1'),
    ])
    # Independent release review, round 1 (RR-001..RR-004).
    edit(target / 'en', '06', [
        ('with 12 bases (deterministic below <span class="m">3.19 · 10<sup>23</sup></span>)',
         'with the first 12 prime bases (deterministic below <span class="m">ψ<sub>12</sub></span> of Section 5.6, so on all inputs <span class="m">&lt; 2<sup>64</sup></span>)'),
        ('green background: KASKADA faster by more than 5 % over the whole interval; grey background: FLINT faster by more than 5 % over the whole interval; no background: difference within ±5 % or uncertain.',
         'shading follows the rule of Section 6.1: green — the median shows KASKADA faster by more than 5 % (ratio &gt; 1.05) and the whole 95 % interval lies above 1; grey — the median shows FLINT faster by more than 5 % (ratio &lt; 0.95) and the whole interval lies below 1; no background — otherwise. Shading does not mean that the whole interval lies beyond the 5 % margin.'),
    ])
    edit(target / 'pl', '06', [
        ('z 12 bazami (deterministycznym poniżej <span class="m">3,19 · 10<sup>23</sup></span>)',
         'z 12 pierwszymi liczbami pierwszymi jako bazami (deterministycznym poniżej <span class="m">ψ<sub>12</sub></span> z sekcji 5.6, a więc dla wszystkich wejść <span class="m">&lt; 2<sup>64</sup></span>)'),
        ('tło zielone: KASKADA szybsza o więcej niż 5 % w całym przedziale; tło szare: FLINT szybszy o więcej niż 5 % w całym przedziale; bez tła: różnica w granicach ±5 % lub niepewna.',
         'tło według reguły z sekcji 6.1: zielone — mediana wskazuje KASKADĘ szybszą o więcej niż 5 % (iloraz &gt; 1,05), a cały 95-procentowy przedział leży powyżej 1; szare — mediana wskazuje FLINT szybszy o więcej niż 5 % (iloraz &lt; 0,95), a cały przedział leży poniżej 1; bez tła — pozostałe przypadki. Tło nie oznacza, że cały przedział leży poza progiem 5 %.'),
    ])
    edit(target / 'en', 'a1', [
        ('python3 -B work/src/mk06.py   # tables and charts of Section 6\n',
         '# release-2 tables and charts of Section 6 from the\n# local run; without BENCH, mk06.py reads the archived\n# results in qa/evidence/benchmark\nBENCH=qa/evidence/benchmark-local python3 -B work/src/mk06.py\n'),
    ])
    edit(target / 'pl', 'a1', [
        ('python3 -B work/src/mk06.py   # tabele i wykresy Sekcji 6\n',
         '# wydanie 2: tabele i wykresy Sekcji 6 z lokalnego\n# przebiegu; bez BENCH mk06.py czyta archiwalne\n# wyniki z qa/evidence/benchmark\nBENCH=qa/evidence/benchmark-local python3 -B work/src/mk06.py\n'),
    ])
    edit(target / 'en', 'refs', [
        ('(Correction E2: release 2 cited a different paper from vol. 77.) <a href="https://geodesic.mathdoc.fr/item/JRAM_1874__77_148241/">Bibliographic record and scan</a>.',
         '(Correction E2: release 2 cited a different paper, <a href="https://geodesic.mathdoc.fr/item/JRAM_1874__77_148241/">vol. 77, item 148241</a>.)'),
    ])
    edit(target / 'pl', 'refs', [
        ('(Poprawka E2: wydanie 2 podawało inną pracę z t. 77.) <a href="https://geodesic.mathdoc.fr/item/JRAM_1874__77_148241/">Bibliographic record and scan</a>.',
         '(Poprawka E2: wydanie 2 podawało inną pracę, <a href="https://geodesic.mathdoc.fr/item/JRAM_1874__77_148241/">t. 77, pozycja 148241</a>.)'),
    ])
    for lang in ('en', 'pl'):
        out = target / lang
        text = (out / '08.html').read_text(encoding='utf-8')
        original = text[text.index('<h2>8.2.'):text.index('</section>')].strip()
        edit(out, '08', [(original, fragment(lang, 'contributions'))])


    apply(target)
    # RR-008: distinguish the per-input operation count from the corpus timing.
    edit(target / 'en', '04', [
        ('; for <span class="m"><i>n</i> &lt; 2<sup>32</sup></span>, one exponentiation (measured: 42 ns on a random odd 32-bit number, most of which are rejections by the sieve).',
         '. For <span class="m"><i>n</i> &lt; 2<sup>32</sup></span>, the algorithm performs at most one base-2 modular exponentiation, only for inputs that reach W2. Early returns in W0 or W1 require none. The historical timing for the full primality test in mode F was 42.6 ns per input on a mixed set of random odd 32-bit numbers, including primes and composites, some rejected by the sieve (Table 5.2).'),
    ])
    edit(target / 'pl', '04', [
        ('; dla <span class="m"><i>n</i> &lt; 2<sup>32</sup></span> jedno potęgowanie (zmierzone: 42 ns na losowej liczbie nieparzystej 32-bitowej, z czego większość to odrzucone sito).',
         '. Dla <span class="m"><i>n</i> &lt; 2<sup>32</sup></span> algorytm wykonuje co najwyżej jedno potęgowanie modularne o podstawie 2, wyłącznie dla liczb docierających do W2. Zakończenie w W0 lub W1 nie wymaga potęgowania. Historyczny pomiar pełnego testu pierwszości w trybie F dał 42,6 ns na liczbę w mieszanym zbiorze losowych nieparzystych liczb 32-bitowych. Zbiór zawierał liczby pierwsze i złożone, w tym odrzucone przez sito (Tabela 5.2).'),
    ])
    apply_language_corrections(target)


if __name__ == '__main__':
    main()
