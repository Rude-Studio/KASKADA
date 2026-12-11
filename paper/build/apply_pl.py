#!/usr/bin/env python3
"""Create v3 Polish section sources from the v2 HTML parts by applying the documented corrections.
Every replacement must match exactly once (assert), so a changed source cannot be edited silently.
Output: src/pl/{01..05,refs,a1}.html ; sections 00_title, 06, 07, 08 and appendix B are authored separately."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.join(HERE, 'v2parts'); OUT = os.path.join(HERE, 'src', 'pl')
os.makedirs(OUT, exist_ok=True)
M = lambda x: f'<span class="m">{x}</span>'
P64 = M('2<sup>64</sup>')

EDITS = {
'01.html': [
 ("nie przedstawiamy jej jako nieopublikowanego odkrycia matematycznego.</p>",
  "nie przedstawiamy jej jako nieopublikowanego odkrycia matematycznego.</p>\n"
  "<div class=\"v3box\"><p><b>Co zmienia wydanie 3.</b> Wydanie 2 przeszło niezależną recenzję z pakietem weryfikacyjnym [28]. Wydanie 3 (i) nanosi wszystkie poprawki erraty E1–E12 w miejscach, których dotyczą (każda jest oznaczona w tekście), (ii) dodaje Sekcje 5.6–5.8 z nowymi weryfikacjami: pełną listą Feitsmy–Galwaya, poprawionym eksperymentem P3 recenzentki i niezależnym sprawdzeniem errat, (iii) zastępuje Sekcję 6 nowym protokołem pomiarowym i nowymi wynikami, (iv) zastępuje Sekcję 7 ponowną oceną KASKADY, (v) dodaje Sekcję 8 o zagrożeniach i udziale ludzi i agentów AI oraz Dodatek B z rozstrzygnięciem każdej uwagi recenzji. Sekcje 2–5.5 pozostają poza tym tekstem wydania 2. Pakiet zawiera wydanie 2 bez zmian (<code>history/v2/</code>) i oryginalny pakiet recenzentki (<code>review/original/</code>).</p></div>"),
],
'02.html': [
 # E1 (clarification in §2.2): the 118 968 378 numbers are Fermat pseudoprimes
 ("sprawdzili wszystkie 118 968 378 bazowych pseudopierwszych bazy 2 poniżej 2<sup>64</sup> z zestawienia Feitsmy",
  "sprawdzili wszystkie 118 968 378 pseudopierwszych Fermata przy podstawie 2 poniżej 2<sup>64</sup> z zestawienia Feitsmy i Galwaya [25] (wśród nich 31 894 014 silnych pseudopierwszych bazy 2)"),
],
'03.html': [
 # E3
 ("Wszystkie pozostałe liczby pierwsze, np. <span class=\"m\">17</span> albo <span class=\"m\">19</span>, wymagają bloków o długości 8, 9 cyfr lub dłuższych, co nie ma żadnej przewagi nad zwykłym dzieleniem.",
  "Pozostałe liczby pierwsze wymagają bloków co najmniej 6-cyfrowych: 9901 ma <span class=\"m\"><i>k</i> = 6</span>, a 239, 4649 i 909091 mają <span class=\"m\"><i>k</i> = 7</span>; dla 17 i 19 potrzeba już 8 i 9 cyfr. Tak długie bloki nie mają żadnej przewagi nad zwykłym dzieleniem. <i>(Poprawka w wydaniu 3, erratum E3: w wydaniu 2 pominięto liczby z <span class=\"m\"><i>k</i> = 6, 7</span>.)</i>"),
 # E5
 ("18 000 losowych liczb od 100 do 3000 bitów, bloki 16-, 32- i 64-bitowe: 0 błędów",
  "9000 losowych liczb od 100 do 3000 bitów, bloki 16-, 32- i 64-bitowe, każda sprawdzona dwiema regułami, razem 18 000 sprawdzeń: 0 błędów; erratum E5"),
],
'04.html': [
 # E8
 ("czyli dwa rzędy wielkości mniej niż koszt jednego silnego testu bazowego.",
  "czyli prawie trzy rzędy wielkości mniej niż koszt jednego silnego testu bazowego (<span class=\"m\"><i>C</i>/<i>c</i> ≈ 893</span>; w wydaniu 2 błędnie „dwa rzędy”, erratum E8)."),
 # Z5: prior art for W3a
 ("<h3>4.5.1. Zakres <span class=\"m\"><i>n</i> &lt; 2<sup>32</sup></span>: tablica wyjątków</h3>",
  "<h3>4.5.1. Zakres <span class=\"m\"><i>n</i> &lt; 2<sup>32</sup></span>: tablica wyjątków</h3>\n"
  "<p><b>Pierwszeństwo (uwaga Z5).</b> Konstrukcja W3a — jeden silny test bazy 2, a potem odrzucenie znanych silnych pseudopierwszych bazy 2 z tablicy — nie jest nasza. Ideę tablicowania pseudopierwszych opisali już Pomerance, Selfridge i Wagstaff [14]; w bibliotece FLINT od wersji 3.4.0 <code>n_is_prime</code> wykonuje dla liczb 16–64-bitowych dzielenie próbne i jeden silny test bazy 2, a 2314 pseudopierwszych poniżej <span class=\"m\">2<sup>32</sup></span> odszukuje w tablicy wyjątków (w 3.4.0 wyszukiwaniem binarnym, od 3.5.0 przez tablicę haszującą); powyżej <span class=\"m\">2<sup>32</sup></span> korzysta z listy Feitsmy–Galwaya i tablicy świadków w stylu Forišeka i Jančiny [4, 23, 26]. Wydanie 2 nie cytowało tego źródła. Nasza tablica <span class=\"m\"><i>T</i></span> (1937 liczb, po odrzuceniu tych z dzielnikiem ≤ 313) została wygenerowana niezależnie (Sekcja 5.1).</p>"),
 # Z4: F status rewritten with the full Feitsma–Galway scan (numbers filled from research/verification/results.json)
 (None, re.compile(r'<p>Status dokładności trybu F: <i>nie mamy dowodu</i>.*?„prawdopodobnie pierwsza”\.</p>', re.S),
  "<p><b>Status dokładności trybu F (wydanie 3).</b> Złożona liczba <span class=\"m\"><i>n</i> &lt; 2<sup>64</sup></span>, która przechodzi W2, jest z definicji silną pseudopierwszą bazy 2, więc — <i>o ile lista Feitsmy–Galwaya jest kompletna</i> — należy do tej listy [25]. W wydaniu 3 uruchomiliśmy KASKADĘ F i D na wszystkich {{fg_rows}} liczbach tej listy (Sekcja 5.6): obie wersje odrzuciły każdą z nich ({{fg_accepted_f}} i {{fg_accepted_d}} błędnych akceptacji). Razem z Lematami 4.5 i 4.7 (liczby pierwsze przechodzą W2 i test Lucasa) daje to <i>warunkowy dowód obliczeniowy</i>: KASKADA F zwraca poprawny wynik dla każdego <span class=\"m\"><i>n</i> &lt; 2<sup>64</sup></span>, jeśli (a) lista Feitsmy–Galwaya jest kompletna (cudzy wynik obliczeniowy, którego nie powtarzaliśmy) i (b) implementacja arytmetyki jest poprawna (sprawdzona testami, nie formalnie udowodniona). Ten sam standard stosujemy do trybu D. Niezależnie od listy, bezwarunkowo (bez zewnętrznych danych) sprawdziliśmy tylko zakres <span class=\"m\">[0, 2<sup>36</sup>)</span> (Sekcja 5.1). Poza " + P64 + " test nie jest deterministyczny w żadnym znanym sensie: dla ogólnego testu Baillie–PSW nie jest znany kontrprzykład, a rozważania heurystyczne sugerują, że nieskończenie wiele ich istnieje, dlatego nie rozszerzamy KASKADY F poza " + P64 + " bez jawnego oznaczenia „prawdopodobnie pierwsza”.</p>"),
 (None, re.compile(r'<p><b>Tryb D \(deterministyczny wg literatury\)\.</b>.*?\(sprawdzony względem pełnej listy pseudopierwszych bazy 2 poniżej <span class="m">2<sup>64</sup></span> — nie przez nas\)\.', re.S),
  "<p><b>Tryb D.</b> Zamiast Lucasa wykonujemy test Millera–Rabina z siedmioma bazami Sinclaira [18, 11]. Ich wystarczalność dla <span class=\"m\"><i>n</i> &lt; 2<sup>64</sup></span> wynika z tej samej listy Feitsmy–Galwaya; w wydaniu 3 sprawdziliśmy ją sami, uruchamiając KASKADĘ D na całej liście (Sekcja 5.6). Status trybu D jest więc taki sam jak trybu F: dowód obliczeniowy warunkowy względem kompletności listy. Wydanie 2 traktowało te tryby niespójnie — D jako „deterministyczny wg literatury”, F jako pozbawiony gwarancji — choć oba opierają się na świadectwie tej samej rangi (uwaga Z4 recenzji)."),
 (None, re.compile(r'<p><b>Twierdzenie 4\.8 \(asymetria błędu\)\.</b>.*?bez dowodu\.</p>', re.S),
  "<p><b>Twierdzenie 4.8 (asymetria błędu; wydanie 3).</b> KASKADA nigdy nie odrzuca liczby pierwszej (tryb F i D). Wynik „złożona” jest zawsze poprawny; wynik „pierwsza” jest poprawny (i) bezwarunkowo dla <span class=\"m\"><i>n</i> &lt; 2<sup>32</sup></span> (Tw. 4.6) i — na podstawie naszego wyczerpującego obliczenia — dla <span class=\"m\"><i>n</i> &lt; 2<sup>36</sup></span> w trybie F oraz <span class=\"m\"><i>n</i> &lt; 2<sup>34</sup></span> w trybie D (Sekcja 5.1); (ii) w obu trybach dla <span class=\"m\"><i>n</i> &lt; 2<sup>64</sup></span> pod warunkiem kompletności listy Feitsmy–Galwaya (Sekcja 5.6); (iii) powyżej " + P64 + " — bez dowodu.</p>"),
],
'05.html': [
 # path note
 ("<h2>5.1. Weryfikacja wyczerpująca</h2>",
  "<p><i>Wydanie 3:</i> ścieżki plików w tej sekcji odnoszą się do suplementu wydania 2, zachowanego w pakiecie jako <code>history/v2/supplement/</code>. Pomiary czasu z tej sekcji (Tabele 5.2–5.3) pochodzą z wydania 1, nie były powtarzane i nie należą do protokołu z Sekcji 6. Nowe weryfikacje wydania 3 opisują Sekcje 5.6 i 5.7.</p>\n<h2>5.1. Weryfikacja wyczerpująca</h2>"),
 ("jej poprawność w całym zakresie 64-bitowym opiera się na cytowanym wyniku o siedmiu bazach, nie na naszym obliczeniu.",
  "w wydaniu 2 jej poprawność w całym zakresie 64-bitowym opierała się na cytowanym wyniku o siedmiu bazach; wydanie 3 sprawdza oba tryby na liście Feitsmy–Galwaya (Sekcja 5.6)."),
 # E6 (two places: list item text in §5.2 is fine, Table 5.1a caption region); fix the boundary list wherever it occurs
 ("kolejnych liczb</b> przy granicach, gdzie ukrywają się błędy przepełnienia (Tabela 5.1a)",
  "kolejnych liczb</b> przy granicach, gdzie ukrywają się błędy przepełnienia: <span class=\"m\">2<sup>32</sup>, 2<sup>62</sup>, 2<sup>63</sup>, 2<sup>64</sup> − 2<sup>32</sup></span> i <span class=\"m\">2<sup>64</sup></span> (Tabela 5.1a; wydanie 2 wymieniało w §4.5.2 tylko cztery z pięciu granic, erratum E6)"),
 # E10
 ("<li><b>Względem klasycznego Baillie–PSW</b> (strong Lucas): 1,60;",
  "<li><b>Względem klasycznego Baillie–PSW</b> (strong Lucas, wariant z dzieleniem modularnym; względem tego samego testu w arytmetyce Montgomery'ego iloraz na losowych 64-bitowych wynosi 1,48 = 117,6 / 79,3 ns, erratum E10): 1,60;"),
 # E12
 ("Test sabotażu: certyfikat <span class=\"m\">2<sup>89</sup> − 1</span> z podmienionym świadkiem lub zmienionym <span class=\"m\"><i>n</i></span> nie przechodzi weryfikacji.",
  "Test sabotażu (wydanie 3, erratum E12; skrypt <code>research/review-tools/pock_sabotage_v3.py</code> i log w pakiecie): prawdziwe certyfikaty <span class=\"m\">2<sup>61</sup> − 1</span>, <span class=\"m\">2<sup>89</sup> − 1</span> i <span class=\"m\">2<sup>127</sup> − 1</span> przechodzą weryfikację, a każda z pięciu manipulacji (podmieniony świadek, zmienione <span class=\"m\"><i>n</i></span>, złożony „czynnik”, zbyt mała rozłożona część, zawyżony wykładnik) jest odrzucana; z 638 sfałszowanych certyfikatów dla 11 liczb złożonych (m.in. liczb Carmichaela i silnych pseudopierwszych) nie przyjęto żadnego. Wynik zgadza się z niezależnym testem recenzentki."),
],
'refs.html': [
 # E2
 (None, re.compile(r'F\. Mertens, “Ueber einige asymptotische Gesetze der Zahlentheorie,” <em>Journal für die reine und angewandte Mathematik</em> 77, 289–338 \(1874\)\.'),
  "F. Mertens, “Ein Beitrag zur analytischen Zahlentheorie,” <em>Journal für die reine und angewandte Mathematik</em> 78, 46–62 (1874). <a href=\"https://eudml.org/doc/148244\">eudml.org/doc/148244</a>. (Poprawka E2: wydanie 2 podawało inną pracę z t. 77.)"),
],
}
NEW_REFS = """<li data-keys="FG13">J. Feitsma, W. Galway, wyczerpująca lista pseudopierwszych Fermata przy podstawie 2 poniżej 2<sup>64</sup> (118 968 378 liczb), <a href="https://www.cecm.sfu.ca/Pseudoprimes/index-2-to-64.html">cecm.sfu.ca/Pseudoprimes/index-2-to-64.html</a>; użyty w tej pracy plik <code>2-SPRP-2-to-64</code> to odfiltrowana z niej lista 31 894 014 silnych pseudopierwszych bazy 2, udostępniona przez serwis <a href="https://miller-rabin.appspot.com/">miller-rabin.appspot.com</a> (pozyskanie i sumy kontrolne: <code>research/verification/</code>).</li>
<li data-keys="FLINThist">FLINT team, „History and changes”, <code>doc/source/history.rst</code> w źródłach FLINT 3.6.0 (wydania 3.4.0 z 25.11.2025 i 3.5.0 z 24.04.2026) oraz <code>doc/source/ulong_extras.rst</code> (opis <code>n_is_prime</code> i <code>n_is_probabprime</code>), <a href="https://flintlib.org/">flintlib.org</a>.</li>
<li data-keys="MPU">D. A. Jacobsen, Math::Prime::Util 0.75 (moduł Perl, CPAN), m.in. <code>is_extra_strong_lucas_pseudoprime</code> i dokumentacja testu BPSW, <a href="https://metacpan.org/dist/Math-Prime-Util">metacpan.org/dist/Math-Prime-Util</a>.</li>
<li data-keys="Rev">Recenzja naukowa i errata „Prime Numbers v2” wraz z pakietem weryfikacyjnym <code>prime-numbers-v2-weryfikacja</code> (10.12.2026); w pakiecie: <code>review/original/</code>.</li>
<li data-keys="PARIsrc">The PARI Group, PARI/GP 2.17.4, <code>doc/usersch3.tex</code>, opis <code>ispseudoprime</code> (sprawdzenie wszystkich liczb złożonych ≤ 2<sup>64</sup> względem listy Feitsmy–Galwaya), <a href="https://pari.math.u-bordeaux.fr/">pari.math.u-bordeaux.fr</a>.</li>
"""

def apply(name, edits):
    s = open(os.path.join(V2, name)).read()
    for e in edits:
        if e[0] is None:
            _, rx, new = e
            s, k = rx.subn(lambda m: new, s)
            assert k >= 1, (name, rx.pattern[:60])
        else:
            old, new = e
            assert s.count(old) == 1, (name, old[:60], s.count(old))
            s = s.replace(old, new)
    if name == 'refs.html':
        assert s.count('</ol>') == 1; s = s.replace('</ol>', NEW_REFS + '</ol>')
    return s

for name in ['01.html', '02.html', '03.html', '04.html', '05.html', 'refs.html', 'a1.html']:
    s = apply(name, EDITS.get(name, []))
    open(os.path.join(OUT, name), 'w').write(s)
print('ok')
