#!/usr/bin/env python3
"""Editorial layer for the current paper. Historical editions and data are inputs."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def select(lang, en, pl):
    return en if lang == 'en' else pl


def replace_once(text, old, new):
    count = text.count(old)
    if count != 1:
        raise ValueError(f'expected one occurrence, found {count}: {old[:120]!r}')
    return text.replace(old, new, 1)


def block(text, start, end, new):
    begin = text.index(start)
    stop = text.index(end, begin) + len(end)
    return text[:begin] + new + text[stop:]


def introduction(text, lang):
    text = block(text, '<p>', '</p>', select(lang,
        '<p>Konrad Wybraniec initiated and led the study. He asked whether digit patterns and divisibility rules could reject composites immediately, and whether further patterns could support an efficient primality test. Runa (Claude) and Runa (Codex) developed KASKADA from this question using established tests. Section 8.2 details the contributions.</p>',
        '<p>Konrad Wybraniec zainicjował badania i nimi kierował. Zapytał, czy wzorce w zapisie liczb i reguły podzielności mogą natychmiast odrzucać liczby złożone oraz czy dalsze wzorce pozwolą zbudować wydajny test pierwszości. Runa (Claude) i Runa (Codex) opracowały na tej podstawie KASKADĘ, korzystając ze znanych testów. Wkład uczestników opisano w sekcji 8.2.</p>'))
    start = select(lang, '<p>For decimal numbers', '<p>Dla liczb dziesiętnych')
    text = block(text, start, '</p>', select(lang,
        '<p>An integer greater than 5 with final decimal digit 0, 2, 4, 5, 6 or 8 is divisible by 2 or 5 and therefore composite. Primality thus requires a final digit of 1, 3, 7 or 9. This condition is insufficient, as the composite 21 shows. The primes 2 and 5 are handled separately.</p>',
        '<p>Liczba całkowita większa od 5, której zapis dziesiętny kończy się cyfrą 0, 2, 4, 5, 6 lub 8, jest podzielna przez 2 lub 5, a więc złożona. Cyfra jedności 1, 3, 7 lub 9 jest zatem warunkiem koniecznym pierwszości. Nie jest to warunek wystarczający, czego przykładem jest liczba złożona 21. Liczby pierwsze 2 i 5 rozpatrujemy osobno.</p>'))
    start = select(lang, '<p>The same idea', '<p>Ten sam pomysł')
    text = block(text, start, '</p>', select(lang,
        '<p>A set of small primes defines a <em>residue wheel</em>: for candidates larger than those primes, only residues coprime to their product remain. The wheel eliminates some composites before more costly tests. Surviving residues can still contain composites.</p>',
        '<p>Zbiór małych liczb pierwszych wyznacza <em>koło reszt</em>: wśród kandydatów większych od tych liczb pozostają tylko klasy reszt względnie pierwszych z ich iloczynem. Koło odrzuca część liczb złożonych przed kosztowniejszymi testami. W pozostałych klasach nadal mogą występować liczby złożone.</p>'))
    start = select(lang, '<p>In practice', '<p>W praktyce')
    text = block(text, start, '</p>', select(lang,
        '<p>A compositeness witness can take the form of a proper divisor or a failed congruence. A probable-prime result follows from passing a probabilistic or heuristic test. A conclusive claim of primality requires a guarantee covering the input or a verifiable certificate.</p>',
        '<p>Świadkiem złożoności może być dzielnik właściwy lub niespełniona kongruencja. Wynik „prawdopodobnie pierwsza” oznacza, że liczba przeszła test probabilistyczny lub heurystyczny. Rozstrzygnięcie pierwszości wymaga gwarancji obejmującej dane wejście lub sprawdzalnego certyfikatu.</p>'))
    start = select(lang, '<p>The survey', '<p>Przegląd ma')
    text = block(text, start, '</p>', select(lang,
        '<p>The literature survey addresses representative families of tests and the sources of their guarantees. Section 3 describes the scope and limits of digit-based rules, Sections 4–5 establish and test the guarantees of the cascade, and Section 6 evaluates the effect of the measurement protocol and library version on the timings.</p>',
        '<p>Przegląd literatury obejmuje reprezentatywne rodziny testów i źródła ich gwarancji. Sekcja 3 omawia zakres i granice reguł opartych na zapisie liczb, sekcje 4–5 uzasadniają i sprawdzają gwarancje kaskady, a sekcja 6 ocenia wpływ protokołu pomiarowego i wersji biblioteki na zmierzone czasy.</p>'))
    return text[:text.index('<div class="v3box">')] + select(lang,
        '<p><b>Verification history.</b> Fable’s AI assessment of release 2 [28] prompted corrections to the manuscript, a revised timing protocol and checks of the Feitsma–Galway list and experiment P3. Astra’s AI assessment of release 3 [33] led to a precise statement of the reference configuration, corresponding API checks, a revised certificate specification, and a repeated full scan. Astra also repeated the timing comparison on Intel. Appendices B and C identify the findings and corrections.</p>',
        '<p><b>Historia weryfikacji.</b> Ocena AI wydania 2 przez Fable [28] doprowadziła do poprawek tekstu, zmiany protokołu pomiarowego oraz sprawdzenia listy Feitsmy–Galwaya i eksperymentu P3. Po ocenie AI wydania 3 przez Astrę [33] doprecyzowano konfigurację referencyjną, wprowadzono jej kontrolę w API, poprawiono specyfikację certyfikatów i powtórzono pełny skan. Astra powtórzyła również porównanie czasów na procesorze Intel. Dodatki B i C opisują ustalenia i poprawki.</p>') + '\n</section>\n'


def revise_source(path, lang):
    if path.stem not in SECTIONS:
        return
    text = path.read_text(encoding='utf-8')
    transform, pairs = SECTIONS[path.stem]
    if transform is not None:
        text = transform(text, lang)
    for old_en, new_en, old_pl, new_pl in pairs:
        old, new = (old_en, new_en) if lang == 'en' else (old_pl, new_pl)
        text = replace_once(text, old, new)
    text = add_links(text, path.stem)
    path.write_text(text, encoding='utf-8')


def apply(target):
    for lang in ('en', 'pl'):
        for section in sorted((target / lang).glob('*.html')):
            try:
                revise_source(section, lang)
            except ValueError as exc:
                raise ValueError(f'{lang}/{section.name}: {exc}') from exc


def experiments(text, lang):
    text = block(text, '<p>', '</p>', select(lang,
        '<p>The computations and timings in Sections 5.1–5.5 are historical. The recorded outputs are in <code>qa/evidence/v1/</code> within the <code>history/v2/supplement/</code> directory. Run the following commands from the package root to create a working copy and reproduce the verification. Appendix A.2 lists the individual commands and describes their outputs.</p>',
        '<p>Sekcje 5.1–5.5 przedstawiają historyczne obliczenia i pomiary. Ich wyniki zapisano w katalogu <code>qa/evidence/v1/</code> w obrębie <code>history/v2/supplement/</code>. Poniższe polecenia należy uruchomić z katalogu głównego pakietu, aby utworzyć kopię roboczą i odtworzyć weryfikację. Dodatek A.2 zawiera poszczególne polecenia i opis ich wyników.</p>'))
    text = block(text, select(lang, '<p><i>Release 3:', '<p><i>Wydanie 3:'), '</p>', select(lang,
        '<p>The timings in Tables 5.2–5.3 date from release 1 and were not repeated. The comparisons with libraries in Section 6 use a separate protocol.</p>',
        '<p>Czasy podane w tabelach 5.2–5.3 zmierzono w wydaniu 1 i pomiarów tych nie powtarzano. Porównania z bibliotekami w sekcji 6 wykorzystują odrębny protokół.</p>'))
    text = block(text, select(lang, '<p><i>Release 3.1:', '<p><i>Wydanie 3.1:'), '</p>', select(lang,
        '<p>Run B checks each odd integer and separately checks 0, 1, 2 and 4. The parity check in W0 determines the remaining even cases without a separate call for each one (<code>history/v2/supplement/work/src/primelab.c</code>, function <code>verify</code>).</p>',
        '<p>Przebieg B sprawdza każdą liczbę nieparzystą, a osobno 0, 1, 2 i 4. Pozostałe przypadki parzyste rozstrzyga kontrola parzystości w W0, bez oddzielnego wywołania dla każdej liczby (<code>history/v2/supplement/work/src/primelab.c</code>, funkcja <code>verify</code>).</p>'))
    text = block(text, select(lang, '<p>For larger numbers', '<p>Dla większych liczb'), '</p>', select(lang,
        '<p>The historical <code>scan64</code> comparison defines agreement as identical classifications from KASKADA modes F and D, Miller–Rabin with the first 12 prime bases (MR12, deterministic below the strict bound in Section 5.6 [5]), Miller–Rabin with Sinclair’s seven bases (MR7), and Baillie–PSW with a strong Lucas test (BPSW). These implementations share Montgomery arithmetic and some helper functions.</p>',
        '<p>W historycznym porównaniu <code>scan64</code> zgodność oznacza jednakową klasyfikację w trybach F i D KASKADY, teście Millera–Rabina z 12 pierwszymi bazami pierwszymi (MR12, deterministycznym poniżej ścisłej granicy z sekcji 5.6 [5]), teście Millera–Rabina z siedmioma bazami Sinclaira (MR7) oraz teście Bailliego–PSW z silnym testem Lucasa (BPSW). Implementacje współdzielą arytmetykę Montgomery’ego i część funkcji pomocniczych.</p>'))
    text = block(text, select(lang, '<li><b>6,001,883', '<li><b>6\u00a0001\u00a0883'), '</li>', select(lang,
        '<li><b>6,001,883 checks of structured composites.</b> Only mode F checked the 2,000,208 prime squares and rejected them all. For the other 4,001,675 checks (products of two primes and Carmichael numbers of the form <span class="m">(6<i>k</i>+1)(12<i>k</i>+1)(18<i>k</i>+1)</span>), all five implementations returned composite. The subgroup counts follow from the scan code and the total in <code>qa/evidence/v1/scan64.txt</code>.</li>',
        '<li><b>6\u00a0001\u00a0883 sprawdzenia liczb złożonych o zadanej strukturze.</b> Kwadraty liczb pierwszych (2\u00a0000\u00a0208 sprawdzeń) badano tylko w trybie F, który odrzucił je wszystkie. W pozostałych 4\u00a0001\u00a0675 sprawdzeniach (iloczyny dwóch liczb pierwszych i liczby Carmichaela postaci <span class="m">(6<i>k</i>+1)(12<i>k</i>+1)(18<i>k</i>+1)</span>) każda z pięciu implementacji zwróciła wynik „złożona”. Liczebności grup wynikają z kodu skanu oraz łącznego wyniku w <code>qa/evidence/v1/scan64.txt</code>.</li>'))
    text = block(text, select(lang, '<li><b>These are release-1 measurements', '<li><b>To są pomiary wydania 1'), '</li>', select(lang,
        '<li><b>Table 5.2 compares the study’s own implementations in release 1.</b> Section 6 reports the paired comparisons with GMP [8], FLINT [11] and PARI/GP [22] performed for release 3. The superseded release-2 comparison remains in Section 6 of <code>history/v2/paper.pdf</code>.</li>',
        '<li><b>Tabela 5.2 porównuje własne implementacje z wydania 1.</b> Sekcja 6 przedstawia sparowane pomiary z bibliotekami GMP [8], FLINT [11] i PARI/GP [22] wykonane w wydaniu 3. Wcześniejsze porównanie, zastąpione tymi pomiarami, znajduje się w sekcji 6 dokumentu <code>history/v2/paper.pdf</code>.</li>'))
    return block(text, select(lang, '<p>The measured minimum for random numbers', '<p>Zmierzone minimum dla losowych liczb'), '</p>', select(lang,
        '<p>For random inputs the measured minimum is at <span class="m"><i>k</i> = 128</span>, with times within 1.5 % of the minimum from <span class="m"><i>k</i> = 96</span> to 192. The model predicts a minimum near <span class="m"><i>k</i><sup>*</sup> = 153</span>. At <span class="m"><i>k</i> = 128</span> relative to no sieve, the measured speed-up is 3.13 and the model gives 3.90. The residual (measured minus modelled time) varies with depth: −1.97 ns at <span class="m"><i>k</i> = 0</span> and +13.63 ns at <span class="m"><i>k</i> = 64</span>. Section 4.3 predicts increasing cost for inputs without small divisors. Measured prime and semiprime costs rise overall, with local decreases, for instance from <span class="m"><i>k</i> = 8</span> to 16.</p>',
        '<p>Dla losowych wejść zmierzone minimum wypada przy <span class="m"><i>k</i> = 128</span>. Od <span class="m"><i>k</i> = 96</span> do 192 czasy różnią się od minimum o mniej niż 1,5 %. Model przewiduje minimum w pobliżu <span class="m"><i>k</i><sup>*</sup> = 153</span>. Przy <span class="m"><i>k</i> = 128</span> względem wariantu bez sita pomiar daje przyspieszenie 3,13, a model 3,90. Różnica między czasem zmierzonym a modelowym zależy od głębokości: wynosi −1,97 ns przy <span class="m"><i>k</i> = 0</span> i +13,63 ns przy <span class="m"><i>k</i> = 64</span>. Model z sekcji 4.3 przewiduje wzrost kosztu dla wejść bez małych dzielników. Dla liczb pierwszych i półpierwszych zmierzone czasy na ogół rosną, z lokalnymi spadkami, np. od <span class="m"><i>k</i> = 8</span> do 16.</p>'))


def full_scan(text, lang):
    text = block(text, '<p>', '<h2>', select(lang,
        '<p>Sections 5.6–5.8 report the verification performed for release 3, with corrections to its scope. Section 5.9 describes the repeated scan and additional tests for release 3.1. The verification distinguishes recorded computations, independent results (such as the Feitsma–Galway enumeration), and hypotheses.</p>\n<h2>',
        '<p>Sekcje 5.6–5.8 przedstawiają weryfikację przeprowadzoną dla wydania 3 z uwzględnieniem późniejszych doprecyzowań. Sekcja 5.9 opisuje powtórzony skan i dodatkowe testy wydania 3.1. Rozróżniamy udokumentowane obliczenia, wyniki niezależne (np. enumerację Feitsmy–Galwaya) i hipotezy.</p>\n<h2>'))
    n = '<span class="m"><i>n</i> &lt; 2<sup>64</sup></span>'
    return block(text, select(lang, '<p><b>What follows.', '<p><b>Co z tego wynika.'), '</p>', select(lang,
        f'<p><b>Correctness under the stated assumptions.</b> W0 rejects the even composites. Any odd composite {n} that passes W1 and W2 is a base-2 strong pseudoprime and belongs to the Feitsma–Galway list if that list is complete. Both modes rejected every entry (Table 5.5). Primes pass by Lemmas 4.5 and 4.7 and Theorem 4.8, assuming a correct implementation. Both modes therefore have the same conditional correctness guarantee in the reference configuration.</p>',
        f'<p><b>Poprawność przy przyjętych założeniach.</b> W0 odrzuca parzyste liczby złożone. Każda nieparzysta liczba złożona {n}, która przechodzi W1 i W2, jest silną pseudopierwszą bazy 2 i należy do listy Feitsmy–Galwaya, o ile lista jest kompletna. Oba tryby odrzuciły każdy wpis (tabela 5.5). Liczby pierwsze przechodzą na mocy lematów 4.5 i 4.7 oraz twierdzenia 4.8, przy założeniu poprawnej implementacji. Oba tryby mają zatem tę samą warunkową gwarancję poprawności w konfiguracji referencyjnej.</p>'))


def benchmark(text, lang):
    text = block(text, '<p>', '</p>', select(lang,
        '<p>Fable’s assessment identified two limitations of the release-2 measurements (Z1–Z3). The same set of 2500 numbers was timed eleven times in succession, and the FLINT comparison used a single packaged build of version 3.4.0. The release-3 measurements use a paired protocol and compare two library configurations. The supporting timing records are in <code>research/benchmark/</code>.</p>',
        '<p>Ocena Fable wskazała dwa ograniczenia pomiarów wydania 2 (Z1–Z3). Ten sam zbiór 2500 liczb mierzono jedenaście razy z rzędu, a do porównania z FLINT użyto jednego pakietu dystrybucyjnego wersji 3.4.0. W wydaniu 3 zastosowano pomiary sparowane i porównano dwie konfiguracje bibliotek. Dane pomiarowe znajdują się w <code>research/benchmark/</code>.</p>'))
    text = block(text, '<td>KASKADA D / F</td>', '</tr>', select(lang,
        '<td>KASKADA D / F</td><td>GCC 15.2.0, <code>-O3 -march=native</code></td><td>same</td><td>exact in the reference configuration, assuming list completeness and implementation correctness (Section 5.6)</td></tr>',
        '<td>KASKADA D / F</td><td>GCC 15.2.0, <code>-O3 -march=native</code></td><td>tak samo</td><td>wynik dokładny w konfiguracji referencyjnej przy założeniu kompletności listy i poprawności implementacji (sekcja 5.6)</td></tr>'))
    return text


def assessment(text, lang):
    text = block(text, '<p>', '</p>', select(lang,
        '<p>The assessment below considers the correctness and timing results in Sections 5–6 and identifies the contributions of this study.</p>',
        '<p>Poniższa ocena opiera się na wynikach weryfikacji i pomiarów z sekcji 5–6. Określa też wkład tej pracy.</p>'))
    start = select(lang, '<p>We do not identify', '<p>Nie wskazujemy')
    text = block(text, start, '</p>', select(lang,
        '<p>KASKADA can serve as teaching material on the guarantees of primality tests or as a separately structured implementation for cross-checking classifications below <span class="m">2<sup>64</sup></span>. We have not measured the benefit in either setting or identified an application with a performance advantage over FLINT.</p>',
        '<p>KASKADA może służyć jako materiał dydaktyczny o gwarancjach testów pierwszości lub jako odrębna implementacja do kontroli wyników poniżej <span class="m">2<sup>64</sup></span>. Nie zmierzono korzyści w żadnym z tych zastosowań ani nie wskazano zastosowania, w którym KASKADA miałaby przewagę wydajnościową nad FLINT.</p>'))
    return text


def disclosures(text, lang):
    text = block(text, select(lang, '<li><b>Review.', '<li><b>Recenzja.'), '</li>', select(lang,
        '<li><b>Independent assessment.</b> Fable and Astra assessed earlier releases as AI reviewers. Further independent AI checks examined the manuscript and computational results. Formal academic peer review by a human and a systematic literature search remain outside the scope of the study.</li>',
        '<li><b>Niezależna ocena.</b> Fable i Astra oceniły wcześniejsze wydania jako recenzentki AI. Dodatkowe niezależne kontrole AI objęły manuskrypt i wyniki obliczeniowe. Formalna recenzja akademicka przeprowadzona przez człowieka i systematyczna kwerenda literatury pozostają poza zakresem pracy.</li>'))
    text = block(text, select(lang, '<p>Rude Studio presents', '<p>Rude Studio przedstawia'), '</p>', select(lang,
        '<p>Konrad Wybraniec is the sole author and led the research project. He proposed investigating digit patterns and divisibility rules to reject composites immediately and to identify further patterns for an efficient primality test. The AI contributors developed KASKADA from this proposal using established divisibility rules and primality tests.</p>',
        '<p>Konrad Wybraniec jest jedynym autorem pracy i kierował projektem badawczym. Zaproponował zbadanie wzorców w zapisie liczb i reguł podzielności, aby natychmiast odrzucać liczby złożone i szukać dalszych wzorców przydatnych w wydajnym teście pierwszości. Na tej podstawie współpracownicy badawczy AI opracowali KASKADĘ, wykorzystując znane reguły podzielności i testy pierwszości.</p>'))
    text = block(text, '<tr><td>Konrad Wybraniec</td>', '</tr>', select(lang,
        '<tr><td>Konrad Wybraniec (author)</td><td>Conceptualization, research direction, supervision and project administration. Formulated the research question and set the scope and priorities of the study.</td></tr>',
        '<tr><td>Konrad Wybraniec (autor)</td><td>Konceptualizacja, kierunek badań, nadzór i zarządzanie projektem. Sformułował pytanie badawcze oraz określił zakres i priorytety badań.</td></tr>'))
    return block(text, select(lang, '<p><b>AI participation and review.', '<p><b>Udział AI i recenzje.'), '</p>', select(lang,
        '<p><b>AI participation.</b> Runa (Claude) and Runa (Codex) identify the AI agents that performed the research tasks listed above and cross-checked the principal results. Recorded model information: {{ai_models}}. Fable’s and Astra’s independent computations are attributed to them. The proofs from releases 1–2 were retained in release 3; Fable checked their computable consequences and the contributors repeated the errata checks. The contribution and assessment records provide further details (<code>CONTRIBUTIONS.md</code>, <code>AI_PARTICIPATION.md</code> and <code>review/REVIEW_SUMMARY.md</code>).</p>',
        '<p><b>Udział AI.</b> Nazwy Runa (Claude) i Runa (Codex) oznaczają agentów AI, którzy wykonali prace wymienione w tabeli i wzajemnie sprawdzili główne wyniki. Informacja o użytych modelach: {{ai_models}}. Niezależne obliczenia przypisujemy Fable i Astrze. W wydaniu 3 zachowano dowody z wydań 1–2. Fable sprawdziła ich obliczalne konsekwencje, a współpracownicy powtórzyli kontrolę errat. Szczegóły podają <code>CONTRIBUTIONS.md</code>, <code>AI_PARTICIPATION.md</code> i <code>review/REVIEW_SUMMARY.md</code>.</p>'))


def appendix_a(text, lang):
    start = select(lang, '<p><i>Edition 3.2:', '<p><i>Wydanie 3.2:')
    text = block(text, start, '</p>', select(lang,
        '<p>Table A.1 describes the historical supplement preserved under <code>history/v2/supplement/</code>; its paths are relative to that directory. The current implementation is in <code>src/</code>. The <code>research/</code> directory contains the computational evidence and measurements. See <code>REPRODUCE.md</code> for current and historical instructions. The supplement documents external dependencies in <code>docs/PROVENANCE.md</code>; <code>work/bench/fetch_deps.sh</code> obtains the specified, checksummed library packages.</p>',
        '<p>Tabela A.1 przedstawia historyczny suplement zachowany w <code>history/v2/supplement/</code>. Ścieżki w tabeli są względne wobec tego katalogu. Bieżąca implementacja znajduje się w <code>src/</code>, a dane obliczeniowe i pomiarowe w <code>research/</code>. Plik <code>REPRODUCE.md</code> zawiera aktualne i historyczne instrukcje. Suplement opisuje zależności zewnętrzne w <code>docs/PROVENANCE.md</code>, a <code>work/bench/fetch_deps.sh</code> pobiera wskazane pakiety bibliotek i weryfikuje sumy kontrolne.</p>'))
    return block(text, start, '</p>', select(lang,
        '<p>Run the listing from the package root. The commands create a working copy before generating binaries, tables and figures. The historical benchmark script downloads its dependencies into the copy’s <code>work/deps/</code> directory. The <code>BENCH</code> setting selects the new timing results as input to figure generation.</p>',
        '<p>Poniższe polecenia należy uruchomić z katalogu głównego pakietu. Tworzą kopię roboczą przed wygenerowaniem programów, tabel i wykresów. Historyczny skrypt pomiarowy pobiera zależności do katalogu <code>work/deps/</code> w tej kopii. Ustawienie <code>BENCH</code> wskazuje nowe wyniki pomiarów jako źródło danych do wykresów.</p>'))


def appendix_c(text, lang):
    text = block(text, '<p>', '</p>', select(lang,
        '<p>Astra’s assessment of release 3 identified limitations in the scope of the guarantees, certificate generation and the verification protocol. The table records the scientific and reproducibility findings. See <code>review/RESPONSE_ASTRA.en.md</code> and <code>review/RESOLUTION.md</code> for supporting evidence and the full record.</p>',
        '<p>W ocenie wydania 3 Astra wskazała ograniczenia gwarancji, generowania certyfikatów i protokołu weryfikacji. Tabela obejmuje uwagi naukowe oraz dotyczące odtwarzalności. Dowody i pełny zapis znajdują się w <code>review/RESPONSE_ASTRA.pl.md</code> i <code>review/RESOLUTION.md</code>.</p>'))
    for en_label, pl_label in (
        ('§7 — <code>check_parallel.py</code>', '§7 — <code>check_parallel.py</code>'),
        ('§8 — imprint', '§8 — szyld'),
    ):
        text = block(text, '<tr><td>' + select(lang, en_label, pl_label), '</tr>\n', '')
    return text


def appendix_b(text, lang):
    return block(text, '<p>', '</p>', select(lang,
        '<p>The table records how the findings of Fable’s AI assessment were addressed. “Accepted” denotes a finding confirmed by independent checks by the contributors; “partly accepted” denotes a finding whose interpretation was narrowed by those checks. See <code>review/RESPONSE.en.md</code> for the evidence and detailed responses.</p>',
        '<p>Tabela przedstawia sposób rozpatrzenia uwag z oceny AI przeprowadzonej przez Fable. „Przyjęta” oznacza, że współpracownicy potwierdzili uwagę niezależnym sprawdzeniem, a „przyjęta częściowo”, że sprawdzenie ograniczyło zakres jej wniosku. Dowody i szczegółowe odpowiedzi podano w <code>review/RESPONSE.pl.md</code>.</p>'))


def add_links(text, section):
    historical = 'history/v2/supplement/'
    allowed_roots = ('history/', 'research/', 'review/', 'src/')
    library_sources = {
        '06b': {'bench.c': 'research/benchmark/bench.c',
                'reanalyze_intel.py': 'research/replication-intel/reanalyze_intel.py'},
        '05b': {'fg_crosscheck.c': 'research/review-tools/fg_crosscheck.c',
                'limbs.py': historical + 'work/exp/limbs.py'},
    }

    def link_code(match):
        label = match[1]
        if label in {'CONTRIBUTIONS.md', 'AI_PARTICIPATION.md', 'REPRODUCE.md', 'THIRD_PARTY.md'}:
            target = label
        elif label.startswith(allowed_roots):
            target = label
        elif label in library_sources.get(section, {}):
            target = library_sources[section][label]
        elif section in {'05', 'a1'} and label.startswith(('work/', 'qa/', 'docs/')):
            target = historical + label
        else:
            return match[0]
        if target.endswith('/'):
            target += 'README.md'
        if not (ROOT / target).is_file():
            return match[0]
        return f'<a href="../../{target}">{match[0]}</a>'

    text = re.sub(r'<code>([^<]+)</code>', link_code, text)
    if section == 'refs':
        def link_url(match):
            url = match[1]
            return f'<a href="{url.rstrip(".")}">{url.rstrip(".")}</a>' + ('.' if url.endswith('.') else '')

        text = re.sub(r'<a\b[^>]*>.*?</a>|(https?://[^\s;<)]+)',
                      lambda match: link_url(match) if match[1] else match[0], text)
    return text


SECTIONS = {
    '01': (introduction, []),
    '02': (None, [
        ('Strong Lucas tests, combined in BPSW with a strong base test, are practical filters', 'The usual strong Baillie–PSW variant combines a base-2 strong probable-prime test with a strong Lucas test',
         'Testy silnego Lucasa, łączone w BPSW z silnym testem bazowym, są praktycznymi filtrami', 'Typowy silny wariant Baillie–PSW łączy silny test prawdopodobnej pierwszości przy bazie 2 z silnym testem Lucasa'),
        ('found no number that also passes the Lucas test.', 'found that none satisfied the Lucas U congruence.',
         'nie znaleźli liczby przechodzącej także test Lucasa.', 'stwierdzili, że żadna nie spełniała kongruencji dla ciągu Lucasa U.'),
        ('Miller–Rabin (strong probable-prime test).</strong> It writes', 'Miller–Rabin (strong probable-prime test).</strong> The test writes',
         'Miller–Rabin (silny test prawdopodobieństwa pierwszości).</strong> Rozkłada', 'Miller–Rabin (silny test prawdopodobnej pierwszości).</strong> Test rozkłada'),

        ('For <em>n</em> it suffices to check prime divisors', 'For an integer <em>n</em> ≥ 2, it suffices to test prime divisors',
         'Dla <em>n</em> wystarczy sprawdzić dzielniki pierwsze', 'Dla całkowitego <em>n</em> ≥ 2 wystarczy sprawdzić dzielniki pierwsze'),
        ('valid base. For a composite', 'valid base. For an odd composite',
         'poprawną podstawę. Dla złożonej', 'poprawną podstawę. Dla nieparzystej liczby złożonej'),
        ('It is a good filter but a weak final guarantee.', 'The test is useful as a filter before stronger tests.',
         'To dobry filtr, ale słaba końcowa gwarancja.', 'Test może służyć jako filtr przed silniejszymi testami.'),
        ('2.3. What follows from the comparison', '2.3. Scope of the guarantees',
         '2.3. Co wynika z porównania', '2.3. Zakres gwarancji'),
    ]),
    '03': (None, [
        ('3. An atlas of patterns: what can be rejected “on the spot”?', '3. Digit-based divisibility rules',
         '3. Atlas wzorców: co można odrzucić „z miejsca”?', '3. Reguły podzielności oparte na zapisie liczb'),
        ('The starting point is the client’s observation', 'The starting point is the final-digit rule',
         'Punktem wyjścia jest obserwacja zleceniodawcy', 'Punktem wyjścia jest reguła ostatniej cyfry'),
        ('Among all natural numbers, exactly', 'The natural density of integers that',
         'Wśród wszystkich liczb naturalnych dokładnie', 'Gęstość naturalna liczb, których'),
        ('<span class="m">4/10</span> have a last digit in <span class="m">{1,3,7,9}</span>.', 'have a final digit in <span class="m">{1,3,7,9}</span> is <span class="m">4/10</span>.',
         '<span class="m">4/10</span> ma ostatnią cyfrę z <span class="m">{1,3,7,9}</span>.', 'ostatnia cyfra należy do zbioru <span class="m">{1,3,7,9}</span>, wynosi <span class="m">4/10</span>.'),
        ('The observation is <i>empirical and provable at the same time</i>:', 'The historical computation illustrates the theorem:',
         'Obserwacja ma charakter <i>empiryczny i dowodowy jednocześnie</i>:', 'Historyczne obliczenie ilustruje twierdzenie:'),
        ('at this level the client’s observation is <i>optimal</i>: the proportion of surviving numbers remains', 'the natural density of survivors is',
         'i na tym poziomie obserwacja zleceniodawcy jest <i>optymalna</i>: udział liczb ocalałych pozostaje', 'a gęstość naturalna liczb przechodzących filtr wynosi'),
        ('Theorem 3.7 explains why “clever” decimal rules are exhausted quickly', 'Theorem 3.7 bounds the number of short decimal rules',
         'Twierdzenie 3.7 wyjaśnia, dlaczego „sprytne” reguły dziesiętne wyczerpują się szybko', 'Twierdzenie 3.7 ogranicza liczbę krótkich reguł dziesiętnych'),
        ('one can reject only by the primes', 'these rules test divisibility only by the primes',
         'da się odrzucić tylko liczby pierwsze', 'reguły te sprawdzają podzielność tylko przez liczby pierwsze'),
        ('Such long blocks have no advantage whatsoever over ordinary division.', 'The operation count alone does not establish a performance advantage over trial division.',
         'Tak długie bloki nie mają żadnej przewagi nad zwykłym dzieleniem.', 'Sama liczba operacji nie rozstrzyga o przewadze wydajnościowej nad dzieleniem próbnym.'),
        ('checked “for free”', 'checked using the resulting residue',
         'są wtedy „za darmo” sprawdzane jednym przebiegiem po słowach dużej liczby.', 'można sprawdzić na podstawie reszty uzyskanej w jednym przebiegu po słowach dużej liczby.'),
        ('from which — by a single division of small numbers — we read off divisibility by', 'from which small-integer remainder tests determine divisibility by',
         'z której — przez jedno dzielenie małych liczb — odczytujemy podzielność przez', 'na podstawie której testy reszt dla małych liczb rozstrzygają podzielność przez'),
        ('The answer to the client’s question is therefore:', 'The preceding results answer the initial research question:',
         ('Odpowiedź na pytanie zleceniodawcy brzmi więc:'), 'Powyższe wyniki odpowiadają na wyjściowe pytanie badawcze:'),
        ('a self-contained and complete proof for the completeness of the argument', 'a self-contained proof',
         'samodzielny i kompletny dowód dla pełności wywodu', 'samodzielny dowód'),
    ]),
    '04': (None, [
        ('in which primes cost one modular exponentiation.', 'using one modular exponentiation for primes that reach W2.',
         'w którym liczby pierwsze kosztują jedno potęgowanie modularne.', 'w którym liczby pierwsze docierające do W2 wymagają jednego potęgowania modularnego.'),
        ('(ii) For composites: if', '(ii) For inputs that are not prime, W0 rejects 0, 1 and even composites. For the remaining odd composites, if',
         '(ii) Dla liczb złożonych: jeśli', '(ii) Dla wejść, które nie są pierwsze, W0 odrzuca 0, 1 i parzyste liczby złożone. Dla pozostałych, nieparzystych liczb złożonych, jeśli'),
        ('We attribute the difference to the early exit from the loop (branch misprediction on a hit), which the model does not account for — this is a hypothesis that we have not tested separately.',
         'Branch mispredictions on early exits are one possible explanation for the difference and were not measured separately.',
         'Różnicę przypisujemy wczesnemu wyjściu z pętli (błędna predykcja skoku przy trafieniu), którego model nie uwzględnia — jest to hipoteza, której osobno nie testowaliśmy.',
         'Jednym z możliwych wyjaśnień różnicy są błędy predykcji skoku przy wczesnym wyjściu z pętli. Nie mierzono ich osobno.'),

        ('a layered primality test with a proof of correctness and a cost model', 'configuration, correctness and cost model',
         'warstwowy test pierwszości z dowodem poprawności i modelem kosztów', 'konfiguracja, poprawność i model kosztów'),
        ('chosen by a formula rather than “by eye”', 'chosen with reference to a cost model',
         'jest dobrana przez wzór, a nie „na oko”', 'wynika z modelu kosztów'),
        ('an “obvious” optimization', 'an alternative exponentiation method',
         '„oczywista” optymalizacja', 'alternatywna metoda potęgowania'),
        ('The reason is architectural:', 'One possible explanation concerns instruction dependencies:',
         'Powód jest architektoniczny:', 'Jedno z możliwych wyjaśnień dotyczy zależności między instrukcjami:'),
        ('For the sake of fairness we keep both variants in the code', 'Both variants are available in the code',
         'Dla uczciwości zachowujemy oba warianty w kodzie', 'Oba warianty są dostępne w kodzie'),
        (' (fast).</b> After W2, the <i>extra-strong Lucas</i> test is performed. Let us recall the definition.', '.</b> After W2, the <i>extra-strong Lucas</i> test is performed.',
         ' (szybki).</b> Po W2 wykonywany jest test <i>extra-strong Lucasa</i>. Przypomnijmy definicję.', '.</b> Po W2 wykonywany jest test <i>extra-strong Lucasa</i>.'),
    ]),
    '05': (experiments, [
        ('agreement on 64 bits and timing measurements', '64-bit cross-checks and historical timings',
         'zgodność na 64 bitach i pomiary czasu', 'kontrole wyników 64-bitowych i historyczne pomiary czasu'),
        ('# release 3.1: paste from the package root; work in a copy', '# Run from the package root. The commands work in a copy.',
         '# wydanie 3.1: wkleic z korzenia pakietu; praca w kopii', '# Uruchom z katalogu głównego pakietu. Polecenia pracują w kopii.'),
        ('5.2. Agreement over the whole 64-bit range (cross-check, not a proof)', '5.2. Cross-checks on selected 64-bit inputs',
         '5.2. Zgodność w całym zakresie 64-bitowym (kontrola krzyżowa, nie dowód)', '5.2. Kontrola wyników dla wybranych liczb 64-bitowych'),
        ('at the boundaries where overflow errors hide', 'chosen to probe boundary conditions for overflow',
         'przy granicach, gdzie ukrywają się błędy przepełnienia', 'wybranych do sprawdzenia warunków brzegowych pod kątem przepełnienia'),
        ('KASKADA F, MR12, MR7 and BPSW had to give the same result for every number', 'compared using KASKADA F and D, MR12, MR7 and BPSW',
         'KASKADA F, MR12, MR7 i BPSW musiały dać ten sam wynik dla każdej liczby', 'porównano wyniki KASKADY F i D, MR12, MR7 oraz BPSW'),
        ('— that is, the “obvious” optimisation is slower by a factor of 1.38', '. For primes the first variant takes 1.38 times as long',
         '— czyli „oczywista” optymalizacja jest wolniejsza o 1,38 raza', '. Dla liczb pierwszych pierwszy wariant trwa 1,38 raza dłużej'),
        ('Pocklington proofs for <span class="m"><i>n</i> &gt; 2<sup>64</sup></span> (optional layer W4)', 'Pocklington certificates outside the 64-bit range (W4)',
         'Dowody Pocklingtona dla <span class="m"><i>n</i> &gt; 2<sup>64</sup></span> (warstwa opcjonalna W4)', 'Certyfikaty Pocklingtona poza zakresem 64-bitowym (W4)'),
        ('Sabotage test (release 3, erratum E12;', 'Tests with modified certificates (release 3, erratum E12;',
         'Test sabotażu (wydanie 3, erratum E12;', 'Testy zmodyfikowanych certyfikatów (wydanie 3, erratum E12;'),
    ]),
    '05b': (full_scan, [
        ('5a. Verifications in releases 3 and 3.1', '5 (continued). Verification on the Feitsma–Galway list and related tests',
         '5a. Weryfikacje wydań 3 i 3.1', '5 (cd.). Weryfikacja na liście Feitsmy–Galwaya i testy uzupełniające'),
        ('Table 5.5 (new).', 'Table 5.5.',
         'Tabela 5.5 (nowa).', 'Tabela 5.5.'),
        ('The reviewer wrote her own verifier', 'Fable implemented an independent verifier',
         'Recenzentka napisała własny weryfikator', 'Fable zaimplementowała niezależny weryfikator'),
        ('All {{errata_checks}} checks pass; the reviewer was right on each of these points.', 'All {{errata_checks}} checks confirmed the corresponding errata.',
         'Wszystkie {{errata_checks}} kontroli przechodzą; recenzentka miała rację w każdym z tych punktów.', 'Wszystkie {{errata_checks}} sprawdzenia potwierdziły odpowiednie punkty erraty.'),
    ]),
    '06': (benchmark, [
        ('6. Comparison with libraries: a new protocol (release 3)', '6. Performance comparison with libraries',
         '6. Porównanie z bibliotekami: nowy protokół (wydanie 3)', '6. Porównanie wydajności z bibliotekami'),
        ('±5 %: a difference is called an advantage only if the median exceeds the margin and the whole interval lies on one side of 1.', '±5 %. KASKADA has an advantage under this rule if the median is above 1.05 and the entire interval lies above 1. FLINT has an advantage if the median is below 0.95 and the entire interval lies below 1.',
         '±5 %: różnicę nazywamy przewagą tylko wtedy, gdy mediana przekracza próg, a cały przedział leży po jednej stronie 1.', '±5 %. Zgodnie z tą regułą KASKADA ma przewagę, gdy mediana przekracza 1,05, a cały przedział leży powyżej 1. FLINT ma przewagę, gdy mediana jest mniejsza niż 0,95, a cały przedział leży poniżej 1.'),
        ("The reviewer's harness", 'The reviewer’s benchmark program',
         'Harness recenzentki', 'Program pomiarowy recenzentki'),
        ('Answer.</b> On our machine', 'Interpretation.</b> On the AMD system',
         'Odpowiedź.</b> Na naszej maszynie', 'Interpretacja.</b> Na systemie z procesorem AMD'),
    ]),
    '06b': (None, [
        ('6.6. External replication on an Intel Xeon processor (Astra, release 3.1)', '6.6. Independent replication on Intel Xeon',
         '6.6. Zewnętrzna replikacja na procesorze Intel Xeon (Astra, wydanie 3.1)', '6.6. Niezależna replikacja na procesorze Intel Xeon'),
        ('The reviewer of release 3, Astra, repeated', 'Astra, an AI reviewer, repeated',
         'Recenzentka wydania 3, Astra, powtórzyła', 'Astra, recenzentka AI, powtórzyła'),
        ('It is a <i>third-party</i> set of measurements, external to the release-3 team; the public', 'Astra performed this replication independently of the original measurements. The public',
         'Jest to <i>cudzy</i> zestaw pomiarów, zewnętrzny względem zespołu wydania 3; pakiet', 'Astra przeprowadziła replikację niezależnie od pierwotnych pomiarów. Pakiet'),
        ('her analysis (<code>reanalysis.json</code>)', 'Astra’s analysis',
         'jej analizą (<code>reanalysis.json</code>)', 'analizą Astry'),
    ]),
    '07': (assessment, [
        ('Against FLINT 3.6.0 — on none of the eight sets in the measured configurations.', 'FLINT 3.6.0 in the measured configurations.',
         'Względem FLINT 3.6.0 — na żadnym z ośmiu zbiorów w zmierzonych konfiguracjach.', 'FLINT 3.6.0 w zmierzonych konfiguracjach.'),
        ("Against GMP and PARI — on all eight sets in both AMD configurations (native and distribution), but this comparison does not measure the algorithm's quality.",
         'Timings against GMP and PARI on AMD.',
         'Względem GMP i PARI — na wszystkich ośmiu zbiorach w obu konfiguracjach AMD (natywnej i dystrybucyjnej), ale to porównanie nie mierzy jakości algorytmu.',
         'Pomiary względem GMP i PARI na AMD.'),
        ('KASKADA F is {{b31_F_other_all_min}}', 'Across all eight input sets and both AMD configurations, KASKADA F is {{b31_F_other_all_min}}',
         'KASKADA F jest {{b31_F_other_all_min}}', 'We wszystkich ośmiu zbiorach i obu konfiguracjach AMD KASKADA F jest {{b31_F_other_all_min}}'),
        ('Classification of the contribution. “Known” — described in the literature or used in libraries; “ours” — derived, measured or computed in this work, with no guarantee that nobody has published it before.',
         'Provenance of methods and findings. An original calculation or measurement in this study does not establish priority.',
         'Klasyfikacja wkładu. „Znane” — opisane w literaturze lub stosowane w bibliotekach; „nasze” — wyprowadzone, zmierzone lub obliczone w tej pracy, bez gwarancji, że nikt wcześniej tego nie opublikował.',
         'Pochodzenie metod i wyników. Własne obliczenie lub pomiar w tej pracy nie ustanawia pierwszeństwa.'),

        ('7. A reassessment of KASKADA', '7. Discussion',
         '7. Ponowna ocena KASKADY', '7. Dyskusja'),
        ('7.1. When does KASKADA have a real advantage, and when are the libraries faster?', '7.1. Performance in the tested configurations',
         '7.1. Kiedy KASKADA ma rzeczywistą przewagę, a kiedy biblioteki są szybsze?', '7.1. Wydajność w badanych konfiguracjach'),
        ('7.2. What is known and what is ours', '7.2. Prior work and contributions',
         '7.2. Co jest znane, a co nasze', '7.2. Wcześniejsze prace i wkład niniejszego badania'),
        ('7.3. Which elements have value?', '7.3. Interpretation of the findings',
         '7.3. Które elementy mają wartość?', '7.3. Interpretacja wyników'),
        ('7.4. Are justified optimisations possible?', '7.4. Optimisations for future evaluation',
         '7.4. Czy możliwe są uzasadnione optymalizacje?', '7.4. Optymalizacje do zbadania'),
        ('7.5. Are there new applications?', '7.5. Applications',
         '7.5. Czy są nowe zastosowania?', '7.5. Zastosowania'),
        ('Table 7.1 (updated).', 'Table 7.1.',
         'Tabela 7.1 (zaktualizowana).', 'Tabela 7.1.'),
        ('The actual scientific novelty</b> of this work is modest:', 'The contribution</b> of this work comprises',
         'Faktyczna nowość naukowa</b> tej pracy jest skromna:', 'Wkład naukowy</b> tej pracy obejmuje'),
    ]),
    '08': (disclosures, [
        (' is checked by tests (random comparisons, boundary values, windows near the limits), not by a formal proof.',
         ' remains an implementation assumption supported by random comparisons, boundary cases and tests over contiguous windows.',
         ' jest sprawdzona testami (losowe porównania, wartości brzegowe, okna przy granicach), nie formalnym dowodem.',
         ' pozostaje założeniem dotyczącym implementacji. Przemawiają za nim porównania losowe, przypadki brzegowe i testy w spójnych przedziałach.'),
        ('We retain Tables 5.2–5.3 (release 1) and the release-2 results as historical; they do not meet the protocol of Section 6 (the same data in every series, a fixed method order).',
         'Tables 5.2–5.3 (release 1) and the release-2 results use earlier measurement protocols. Section 6.4 examines the effect of repeatedly timing the same small input set, as done in release 2.',
         'Tabele 5.2–5.3 (wydanie 1) i wyniki wydania 2 pozostawiamy jako historyczne; nie spełniają protokołu z Sekcji 6 (te same dane w każdej serii, stała kolejność metod).',
         'Tabele 5.2–5.3 (wydanie 1) i wyniki wydania 2 opierają się na wcześniejszych protokołach pomiarowych. Sekcja 6.4 bada wpływ ponownego użycia tego samego małego zbioru danych, tak jak w wydaniu 2.'),
        ('<td>Fable (AI reviewer)</td>', '<td>Fable (AI Research Reviewer)</td>',
         '<td>Fable (recenzentka AI)</td>', '<td>Fable (recenzentka badawcza AI)</td>'),
        ('<td>Astra (AI reviewer)</td>', '<td>Astra (AI Research Reviewer)</td>',
         '<td>Astra (recenzentka AI)</td>', '<td>Astra (recenzentka badawcza AI)</td>'),

        ("8. Threats, authors' contributions and the role of AI", '8. Limitations, contributions and disclosure of AI use',
         '8. Zagrożenia, wkład autorów i udział AI', '8. Ograniczenia, wkład uczestników i udział AI'),
        ('8.1. Threats to the validity of the results of releases 3 and 3.1', '8.1. Limitations of the evidence',
         '8.1. Zagrożenia dla ważności wyników wydań 3 i 3.1', '8.1. Ograniczenia wyników'),
        ('One team machine.', 'Measurement platforms.',
         'Jedna maszyna zespołu.', 'Platformy pomiarowe.'),
    ]),
    'refs': (None, [
        ('>cecm.sfu.ca/Pseudoprimes/index-2-to-64.html</a>;', '>cecm.sfu.ca/Pseudoprimes/index-2-to-64.html</a> (original catalogue address);',
         '>cecm.sfu.ca/Pseudoprimes/index-2-to-64.html</a>;', '>cecm.sfu.ca/Pseudoprimes/index-2-to-64.html</a> (pierwotny adres katalogu);'),
        ('<a href="https://eudml.org/doc/148244">eudml.org/doc/148244</a>.',
         '<a href="https://geodesic.mathdoc.fr/item/JRAM_1874__78_148244/">vol. 78, item 148244</a>.',
         '<a href="https://eudml.org/doc/148244">eudml.org/doc/148244</a>.',
         '<a href="https://geodesic.mathdoc.fr/item/JRAM_1874__78_148244/">t. 78, pozycja 148244</a>.'),
    ]),
    'a1': (appendix_a, [
        ('The exception table <span class="m"><i>T</i></span> and materials for reproduction', 'Exception table <span class="m"><i>T</i></span> and reproduction materials',
         'Tablica wyjątków <span class="m"><i>T</i></span> i materiały do odtworzenia', 'Tablica wyjątków <span class="m"><i>T</i></span> i materiały do odtworzenia wyników'),
        ('# edition 3.2: paste from the package root; the work\n# happens in a copy of the supplement outside the package', '# Run from the package root. The commands modify a copy.',
         '# wydanie 3.2: wkleic z korzenia pakietu; dalej praca\n# odbywa sie w kopii suplementu poza pakietem', '# Uruchom z katalogu głównego pakietu. Polecenia zmieniają kopię.'),
    ]),
    'b1': (appendix_b, []),
    'c1': (appendix_c, []),
}
