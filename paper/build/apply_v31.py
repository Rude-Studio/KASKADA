#!/usr/bin/env python3
"""Release 3.1 layer: derive src31/<lang>/ from the release-3 section sources src/<lang>/.

Every edit addresses a point of Astra's review of release 3 (review/original/KASKADA_v3_recenzja.zip);
the comment before each group names it. Each replacement must match exactly once (assertion), so a
changed source fails loudly instead of being edited silently. New sections (5.9, 6.6, Appendix C,
the v3.1 boxes) are generated here; numbers in them are read from the evidence files and guarded by
assertions. The release-3 chain (split_v2 -> apply_pl -> mk06v3) is unchanged and must run first.
Usage: python3 -B apply_v31.py        Output: src31/{pl,en}/*.html and facts.json
"""
import json, re, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
PROD = HERE.parents[1]
SRC, OUT = HERE / 'src', HERE / 'src31'

def M(x): return f'<span class="m">{x}</span>'
P64, P32 = M('2<sup>64</sup>'), M('2<sup>32</sup>')
NLT64 = M('<i>n</i> &lt; 2<sup>64</sup>')
FRAC_D = ('(<span style="display:inline-block;vertical-align:middle;text-align:center;line-height:1.25">'
          '<span style="display:block;border-bottom:.6pt solid;padding:0 .25em"><i>D</i></span>'
          '<span style="display:block;padding:0 .25em"><i>n</i></span></span>)')

# ---------------------------------------------------------------- edit primitives
def _unique(s, anchor, where):
    i = s.find(anchor)
    assert i >= 0, f'{where}: anchor not found: {anchor[:70]!r}'
    assert s.find(anchor, i + 1) < 0, f'{where}: anchor not unique: {anchor[:70]!r}'
    return i
def _span(s, anchor, tag, where):
    i = _unique(s, anchor, where)
    a = max(s.rfind(f'<{tag}>', 0, i), s.rfind(f'<{tag} ', 0, i))
    assert a >= 0, f'{where}: no <{tag}> before {anchor[:50]!r}'
    b = s.find(f'</{tag}>', i)
    assert b >= 0
    inner = s[a + 1:b]
    assert f'<{tag}>' not in inner and f'<{tag} ' not in inner, f'{where}: nested <{tag}> around {anchor[:50]!r}'
    return a, b + len(tag) + 3
def once(old, new):
    def f(s, w):
        n = s.count(old); assert n == 1, f'{w}: {n} matches for {old[:70]!r}'
        return s.replace(old, new)
    return f
def block(anchor, new, tag='p'):
    def f(s, w): a, b = _span(s, anchor, tag, w); return s[:a] + new + s[b:]
    return f
def after(anchor, new, tag='p'):
    def f(s, w): a, b = _span(s, anchor, tag, w); return s[:b] + '\n' + new + s[b:]
    return f
def before(anchor, new, tag='p'):
    def f(s, w): a, b = _span(s, anchor, tag, w); return s[:a] + new + '\n' + s[a:]
    return f
def apply(s, edits, where):
    for i, e in enumerate(edits): s = e(s, f'{where}#{i}')
    return s

def num(x, lang, d):
    s = f'{x:.{d}f}'
    return s.replace('.', ',') if lang == 'pl' else s
def grp(n, lang):
    return f'{int(n):,}'.replace(',', ' ' if lang == 'pl' else ',')

# ---------------------------------------------------------------- evidence (read, check, format)
def load_facts():
    f = {}
    intel = json.loads((PROD / 'research/replication-intel/reanalysis_v31.json').read_text())
    c = intel['checks']
    assert c['rows'] == 192 and c['classifications'] == 19_200_000 and c['mismatches_total'] == 0
    assert c['differences_vs_astra'] == []
    sm = intel['summary']
    assert sm['datasets_flint_faster_by_median'] == {'F': 8, 'D': 8} and sm['cpu_clock_agrees_in_direction']
    f['intel'] = intel
    res = json.loads((PROD / 'research/benchmark/results.json').read_text())
    f['amd'] = {d: {m: res['configs']['native']['datasets'][d]['library_over_kaskada']['FLINT_prime']['kernel'][m]
                    for m in 'FD'} for d in intel['datasets']}
    return f

SETS = ['rand32', 'rand48', 'rand64', 'prime32', 'prime48', 'prime64', 'semi31x32', 'no_factor_le_313']
SETNAME = {'pl': {'rand32': 'losowe nieparzyste 32-bit', 'rand48': 'losowe nieparzyste 48-bit', 'rand64': 'losowe nieparzyste 64-bit',
                  'prime32': 'pierwsze 32-bit', 'prime48': 'pierwsze 48-bit', 'prime64': 'pierwsze 64-bit',
                  'semi31x32': 'półpierwsze 31×32 bity', 'no_factor_le_313': '64-bit bez dzielnika ≤ 313'},
           'en': {'rand32': 'random odd 32-bit', 'rand48': 'random odd 48-bit', 'rand64': 'random odd 64-bit',
                  'prime32': 'primes 32-bit', 'prime48': 'primes 48-bit', 'prime64': 'primes 64-bit',
                  'semi31x32': 'semiprimes 31×32 bits', 'no_factor_le_313': '64-bit, no factor ≤ 313'}}

# ---------------------------------------------------------------- new sections
def sec_intel(lang, F):
    """Section 6.6: Astra's external Intel replication, numbers from reanalysis_v31.json."""
    I, A = F['intel'], F['amd']
    rows = []
    for d in SETS:
        cells = [SETNAME[lang][d]]
        for m in 'FD':
            a = A[d][m]['median']; cells.append(num(a, lang, 3))
        for m in 'FD':
            w = I['datasets'][d][m]['wall_ns']
            cells.append(f"{num(w['median'], lang, 3)} ({w['flint_faster']}/8)")
        rows.append('<tr>' + ''.join(f'<td>{c}</td>' for c in cells) + '</tr>')
    lo_f, hi_f = I['summary']['median_ratio_range_FLINT_over_F']
    lo_d, hi_d = I['summary']['median_ratio_range_FLINT_over_D']
    allr = [x for d in SETS for m in 'FD' for x in I['datasets'][d][m]['wall_ns']['ratios']]
    rmin, rmax = min(allr), max(allr)
    semiF = I['datasets']['semi31x32']['F']['wall_ns']['flint_faster']
    semiD = I['datasets']['semi31x32']['D']['wall_ns']['flint_faster']
    assert (round(lo_f, 3), round(hi_f, 3), round(lo_d, 3), round(hi_d, 3)) == (0.692, 0.909, 0.306, 0.88)
    assert all(A[d][m]['median'] < 1 for d in SETS for m in 'FD')
    T = {
'pl': dict(
 h='6.6. Zewnętrzna replikacja na procesorze Intel Xeon (Astra, wydanie 3.1)',
 p1=('Recenzentka wydania 3, Astra, powtórzyła porównanie KASKADY F i D z FLINT <code>n_is_prime</code> na innym sprzęcie [33]. '
     'Jest to <i>cudzy</i> zestaw pomiarów, zewnętrzny względem zespołu wydania 3; włączamy go bez zmian, z surowymi danymi, skryptami i opisem środowiska '
     '(<code>research/replication-intel/</code>). Środowisko według recenzentki: Intel Xeon Platinum 8573C, Debian 13, środowisko współdzielone, GCC 14.2.0, '
     'KASKADA z nagłówka wydania 3 skompilowana z <code>-O3 -march=native -fno-lto</code>, FLINT 3.6.0 z pakietu Debiana (nie nasza kompilacja natywna), '
     'jeden przypięty procesor logiczny. Protokół: 8 serii, korpusy odtworzone niezależnie z ziaren wydania 3 (wszystkie 64 odciski SHA-256 zgodne), '
     'kolejność zbiorów losowana w każdej serii, kolejność trzech funkcji permutowana, 1024 wywołania rozgrzewki, 100 000 liczb na partię, '
     'kontrola każdego wyniku poza pomiarem. Razem 192 partie i 19 200 000 klasyfikacji, 0 rozbieżności.'),
 cap=('Tabela 6.6. Mediana ośmiu sparowanych ilorazów czasu FLINT 3.6.0 <code>n_is_prime</code> do czasu trybu KASKADY (poniżej 1 — szybszy FLINT). '
      'AMD: nasza konfiguracja natywna (Sekcja 6.3). Intel: pomiar recenzentki; w nawiasie liczba serii, w których szybszy był FLINT. '
      'Ilorazy z dwóch maszyn zestawiamy obok siebie, nie łączymy ich i nie porównujemy czasów bezwzględnych.'),
 hd=['zbiór', 'AMD FLINT/F', 'AMD FLINT/D', 'Intel FLINT/F', 'Intel FLINT/D'],
 p2=('Kolumny Intel Tabeli 6.6 przeliczyliśmy z surowego pliku <code>intel.csv</code> własnym skryptem, który nie korzysta z kodu recenzentki '
     '(<code>reanalyze_intel.py</code>, wyłącznie biblioteka standardowa; kolumny AMD pochodzą z <code>research/benchmark/results.json</code>): mediany, minima, maksima i liczby zwycięstw zgadzają się z jej '
     'analizą (<code>reanalysis.json</code>) z dokładnością 10<sup>−12</sup>, a ilorazy czasu CPU wątku mają ten sam kierunek co ilorazy czasu ściennego '
     'we wszystkich 16 komórkach. Na Intel Xeon mediany sparowanych ilorazów wynoszą ' + M(f'{num(lo_f,lang,3)}–{num(hi_f,lang,3)}') + ' dla trybu F i '
     + M(f'{num(lo_d,lang,3)}–{num(hi_d,lang,3)}') + ' dla trybu D: <b>FLINT 3.6.0 był według median szybszy od obu trybów na wszystkich ośmiu zbiorach '
     'w obu zmierzonych konfiguracjach</b>. Pojedyncze serie na Intelu są znacznie bardziej rozrzucone niż u nas (ilorazy od '
     + num(rmin, lang, 2) + ' do ' + num(rmax, lang, 2) + '); na półpierwszych FLINT wygrał w ' + f'{semiF}/8' + ' seriach z trybem F i ' + f'{semiD}/8'
     + ' z trybem D.'),
 p3=('<b>Ograniczenia.</b> Różnią się jednocześnie procesor, system, binarium FLINT (pakiet zamiast kompilacji natywnej), kompilator i harness '
     '(<code>bench_three.c</code> zamiast <code>bench.c</code>), a środowisko recenzentki było współdzielone. Zgodność kierunku na drugiej konfiguracji wzmacnia '
     'wniosek dla zmierzonych konfiguracji, ale nie pozwala przypisać różnic wartości samemu procesorowi ani uogólnić wyniku na inne platformy. '
     'Bootstrap z ośmiu serii (w analizie recenzentki) opisuje zmienność w obrębie jednej sesji, nie między dniami czy maszynami, i nie daje łącznego '
     'pokrycia 16 porównań. Na Intelu nie mierzono GMP, PARI ani Math::Prime::Util. Pomiar dotyczy ścieżki wywołania z wydania 3; '
     'interfejs wydania 3.1 dodaje kontrolę stanu konfiguracji (Sekcja 5.9) i nie przypisujemy mu tych czasów.')),
'en': dict(
 h='6.6. External replication on an Intel Xeon processor (Astra, release 3.1)',
 p1=('The reviewer of release 3, Astra, repeated the comparison of KASKADA F and D with FLINT <code>n_is_prime</code> on different hardware [33]. '
     'It is a <i>third-party</i> set of measurements, external to the release-3 team; we include it unchanged, with raw data, scripts and the description of the environment '
     '(<code>research/replication-intel/</code>). Environment as reported by the reviewer: Intel Xeon Platinum 8573C, Debian 13, a shared environment, GCC 14.2.0, '
     'KASKADA from the release-3 header compiled with <code>-O3 -march=native -fno-lto</code>, FLINT 3.6.0 from the Debian package (not our native build), '
     'one pinned logical CPU. Protocol: 8 series, corpora reconstructed independently from the release-3 seeds (all 64 SHA-256 fingerprints matched), '
     'dataset order shuffled in every series, order of the three functions permuted, 1024 warm-up calls, 100,000 numbers per batch, '
     'every result checked outside the timed loop. In total 192 batches and 19,200,000 classifications, 0 mismatches.'),
 cap=('Table 6.6. Median of eight paired ratios of FLINT 3.6.0 <code>n_is_prime</code> time to KASKADA mode time (below 1 — FLINT faster). '
      'AMD: our native configuration (Section 6.3). Intel: the reviewer\'s measurement; in brackets the number of series in which FLINT was faster. '
      'Ratios from the two machines are shown side by side; they are not pooled, and absolute times are not compared.'),
 hd=['set', 'AMD FLINT/F', 'AMD FLINT/D', 'Intel FLINT/F', 'Intel FLINT/D'],
 p2=('We recomputed the Intel columns of Table 6.6 from the raw file <code>intel.csv</code> with our own script, which does not use the reviewer\'s code '
     '(<code>reanalyze_intel.py</code>, standard library only; the AMD columns come from <code>research/benchmark/results.json</code>): medians, minima, maxima and win counts agree with her '
     'analysis (<code>reanalysis.json</code>) to 10<sup>−12</sup>, and thread-CPU-time ratios have the same direction as wall-clock ratios '
     'in all 16 cells. On the Intel Xeon the medians of the paired ratios are ' + M(f'{num(lo_f,lang,3)}–{num(hi_f,lang,3)}') + ' for mode F and '
     + M(f'{num(lo_d,lang,3)}–{num(hi_d,lang,3)}') + ' for mode D: <b>by the medians, FLINT 3.6.0 was faster than both modes on all eight sets '
     'in both measured configurations</b>. Individual series on the Intel machine are much more dispersed than ours (ratios from '
     + num(rmin, lang, 2) + ' to ' + num(rmax, lang, 2) + '); on semiprimes FLINT won ' + f'{semiF}/8' + ' series against mode F and ' + f'{semiD}/8'
     + ' against mode D.'),
 p3=('<b>Limitations.</b> The processor, operating system, FLINT binary (package instead of native build), compiler and harness '
     '(<code>bench_three.c</code> instead of <code>bench.c</code>) all differ at once, and the reviewer\'s environment was shared. Agreement in direction on a second '
     'configuration strengthens the conclusion for the measured configurations, but does not allow the differences in magnitude to be attributed to the processor alone, '
     'nor the result to be generalised to other platforms. The bootstrap over eight series (in the reviewer\'s analysis) describes variability within one session, not '
     'between days or machines, and gives no simultaneous coverage of the 16 comparisons. GMP, PARI and Math::Prime::Util were not measured on Intel. '
     'The measurement concerns the release-3 call path; the release-3.1 interface adds a configuration-state check (Section 5.9), and we do not attribute these times to it.'))}[lang]
    head = ''.join(f'<th>{h}</th>' for h in T['hd'])
    return (f'<section id="s06b">\n<h2>{T["h"]}</h2>\n<p>{T["p1"]}</p>\n'
            f'<div class="tw"><table class="t"><caption>{T["cap"]}</caption>\n<thead><tr>{head}</tr></thead><tbody>\n'
            + '\n'.join(rows) + '\n</tbody></table></div>\n'
            f'<p>{T["p2"]}</p>\n<p>{T["p3"]}</p>\n</section>\n')

def box31(lang):
    return {'pl': (
'<div class="v3box"><p><b>Co zmienia wydanie 3.1.</b> Wydanie 3 przeszło drugą recenzję (Astra, werdykt MAJOR REVISION) [33]. Wydanie 3.1 jest ograniczoną '
'rewizją publikacyjną pod szyldem Rude Studio: (i) wiąże twierdzenia 4.6 i 4.8 z konfiguracją referencyjną (<span class="m"><i>k</i> = 64</span>, kanoniczna tablica '
'<span class="m"><i>T</i></span>) i poprawia semantykę wyniku („niepierwsza” dla 0 i 1), opis W2, wczesnych akceptacji, symbolu Jacobiego i przejścia F→D; '
'(ii) zabezpiecza publiczne API przed błędną konfiguracją i dodaje testy regresji dla kontrprzykładów recenzentki (Sekcja 5.9); (iii) usuwa bezwarunkową '
'obietnicę certyfikatu z Sekcji 5.5 i ustala kontrakt weryfikatora; (iv) naprawia kryterium sukcesu drugiego skanera i powtarza pełny skan listy Feitsmy–Galwaya; '
'(v) cytuje Maurera i <i>Handbook of Applied Cryptography</i> przy regule progu (Sekcja 4.3) oraz źródła parametrów extra-strong Lucas; (vi) poprawia twierdzenie 3.6 '
'(przypadek <span class="m"><i>p</i> = 2</span>), zakres wniosków Sekcji 3.5, iloraz 1,61, granice okien i interpretację statystyczną; (vii) włącza zewnętrzną '
'replikację pomiarów na Intel Xeon (Sekcja 6.6). Nie przeprowadzono nowej kampanii pomiarowej. Rozstrzygnięcie wszystkich uwag: Dodatek C i '
'<code>review/RESOLUTION.md</code>.</p></div>'),
'en': (
'<div class="v3box"><p><b>What release 3.1 changes.</b> Release 3 underwent a second review (Astra, verdict MAJOR REVISION) [33]. Release 3.1 is a limited '
'publication revision under the Rude Studio imprint: (i) it binds Theorems 4.6 and 4.8 to the reference configuration (<span class="m"><i>k</i> = 64</span>, the canonical table '
'<span class="m"><i>T</i></span>) and corrects the semantics of the result (“not prime” for 0 and 1), the description of W2, of early acceptances, of the Jacobi symbol and of the F→D fallback; '
'(ii) it protects the public API against misconfiguration and adds regression tests for the reviewer\'s counterexamples (Section 5.9); (iii) it removes the unconditional '
'promise of a certificate from Section 5.5 and fixes the verifier contract; (iv) it repairs the success criterion of the second scanner and repeats the full scan of the Feitsma–Galway list; '
'(v) it cites Maurer and the <i>Handbook of Applied Cryptography</i> for the threshold rule (Section 4.3) and the sources of the extra-strong Lucas parameters; (vi) it corrects Theorem 3.6 '
'(the case <span class="m"><i>p</i> = 2</span>), the scope of the conclusions of Section 3.5, the ratio 1.61, the window bounds and the statistical interpretation; (vii) it includes the external '
'replication of the measurements on an Intel Xeon (Section 6.6). No new measurement campaign was run. Resolution of all comments: Appendix C and '
'<code>review/RESOLUTION.md</code>.</p></div>')}[lang]

def appendix_c(lang):
    rows = {
'pl': [
 ('§2, §8 — k ≠ 64 i brak <span class="m"><i>T</i></span> (390 937, 514 447)', 'przyjęta, naprawiona', 'Def. 4.1, uwaga 4.1a, Tw. 4.6/4.8; API i testy regresji (Sekcja 5.9)'),
 ('§2 — semantyka 0/1, W2, wczesne akceptacje, Jacobi, F→D, sześć baz, W4', 'przyjęta, naprawiona', 'Def. 4.1, Tw. 4.8 i dowód, §4.5.2'),
 ('§4 — „zawsze” w §5.5, liczba Protha 565 bitów', 'przyjęta, naprawiona', '§5.5; test regresji (Sekcja 5.9)'),
 ('§4 — schemat weryfikatora, szerokie <code>except</code>', 'przyjęta, naprawiona', 'kontrakt weryfikatora, testy negatywne (Sekcja 5.9)'),
 ('§3 — PASS na pustym wejściu drugiego skanera', 'przyjęta, naprawiona', 'nowy przebieg i testy negatywne (Sekcja 5.9)'),
 ('§3–4 — MR7 a skan kaskady, wspólne REDC, P2/P2b, pętle', 'przyjęta', '§§5.1, 5.2, 5.6, 5.7, Tabela 7.1'),
 ('§1, §8 — pierwszeństwo progu (Maurer, HAC 4.45)', 'przyjęta', '§4.3, Tabela 7.1, §7.2–7.3'),
 ('§1 — Tw. 3.6 dla <span class="m"><i>p</i> = 2</span>, gęstości, klasa wzorców, arytmetyka', 'przyjęta', '§3.3, Tw. 3.6, §3.5'),
 ('§1, §8 — model kosztów, 424 bity, 1,61, źródło parametrów Lucasa', 'przyjęta', '§4.3, §4.5.2'),
 ('§4, §7 — granice okien P3, E6, <code>verify_errata.py</code>', 'przyjęta, naprawiona', '§5.2, §5.8, skrypt czyta log'),
 ('§5–6 — replikacja Intel', 'przyjęta, włączona', 'Sekcja 6.6, <code>research/replication-intel/</code>'),
 ('§5–6 — statystyka, „zawsze/nigdy”, 22,7×, przyczynowość', 'przyjęta', '§§6.1, 6.3, 6.5, 7.1, 7.6'),
 ('§3, §7 — adresy listy, REPRODUCE, Dodatek A, przyszłe badania', 'przyjęta', 'Dodatek A.2, §7.6, <code>REPRODUCE.md</code>'),
 ('§7 — <code>check_parallel.py</code>, wydruk PDF bez prywatnego narzędzia', 'przyjęta, naprawiona', '<code>paper/build/</code>'),
 ('§8 — szyld, metadane, prawa do materiałów recenzji', 'przyjęta; decyzje praw — właściciel', 'strona tytułowa, §8.2, <code>THIRD_PARTY.md</code>')],
'en': [
 ('§2, §8 — k ≠ 64 and missing <span class="m"><i>T</i></span> (390,937, 514,447)', 'accepted, fixed', 'Def. 4.1, Remark 4.1a, Thms 4.6/4.8; API and regression tests (Section 5.9)'),
 ('§2 — semantics of 0/1, W2, early acceptances, Jacobi, F→D, six bases, W4', 'accepted, fixed', 'Def. 4.1, Thm 4.8 and proof, §4.5.2'),
 ('§4 — “always” in §5.5, 565-bit Proth number', 'accepted, fixed', '§5.5; regression test (Section 5.9)'),
 ('§4 — verifier schema, broad <code>except</code>', 'accepted, fixed', 'verifier contract, negative tests (Section 5.9)'),
 ('§3 — PASS on empty input of the second scanner', 'accepted, fixed', 'new run and negative tests (Section 5.9)'),
 ('§3–4 — MR7 vs cascade scan, shared REDC, P2/P2b, loops', 'accepted', '§§5.1, 5.2, 5.6, 5.7, Table 7.1'),
 ('§1, §8 — priority of the threshold (Maurer, HAC 4.45)', 'accepted', '§4.3, Table 7.1, §7.2–7.3'),
 ('§1 — Thm 3.6 for <span class="m"><i>p</i> = 2</span>, densities, class of patterns, arithmetic', 'accepted', '§3.3, Thm 3.6, §3.5'),
 ('§1, §8 — cost model, 424 bits, 1.61, source of the Lucas parameters', 'accepted', '§4.3, §4.5.2'),
 ('§4, §7 — P3 window bounds, E6, <code>verify_errata.py</code>', 'accepted, fixed', '§5.2, §5.8, the script reads the log'),
 ('§5–6 — Intel replication', 'accepted, included', 'Section 6.6, <code>research/replication-intel/</code>'),
 ('§5–6 — statistics, “always/never”, 22.7×, causality', 'accepted', '§§6.1, 6.3, 6.5, 7.1, 7.6'),
 ('§3, §7 — list addresses, REPRODUCE, Appendix A, future work', 'accepted', 'Appendix A.2, §7.6, <code>REPRODUCE.md</code>'),
 ('§7 — <code>check_parallel.py</code>, PDF printing without a private tool', 'accepted, fixed', '<code>paper/build/</code>'),
 ('§8 — imprint, metadata, rights to the review materials', 'accepted; rights decisions — owner', 'title page, §8.2, <code>THIRD_PARTY.md</code>')]}[lang]
    T = {'pl': ('Dodatek C. Rozstrzygnięcie uwag recenzji wydania 3 (Astra)',
                'Skrót. Pełna odpowiedź z dowodami, komendami i wynikami testów: <code>review/RESPONSE_ASTRA.pl.md</code>; macierz kryteriów odbioru A01–A18: <code>review/RESOLUTION.md</code>. Odpowiedź na recenzję wydania 2 (Dodatek B) pozostaje bez zmian.',
                'Tabela C.1. Uwagi recenzji wydania 3 i ich rozstrzygnięcie.', ['uwaga (sekcja recenzji)', 'status', 'gdzie']),
         'en': ('Appendix C. Resolution of the comments on release 3 (Astra)',
                'Summary. The full response with evidence, commands and test results: <code>review/RESPONSE_ASTRA.en.md</code>; the A01–A18 acceptance matrix: <code>review/RESOLUTION.md</code>. The response to the review of release 2 (Appendix B) is unchanged.',
                'Table C.1. Comments of the release-3 review and their resolution.', ['comment (review section)', 'status', 'where'])}[lang]
    body = '\n'.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows)
    head = ''.join(f'<th>{h}</th>' for h in T[3])
    return (f'<section id="sc1">\n<h1>{T[0]}</h1>\n<p>{T[1]}</p>\n<table class="t small"><caption>{T[2]}</caption>\n'
            f'<thead><tr>{head}</tr></thead><tbody>\n{body}\n</tbody></table>\n</section>\n')

def sec_59(lang):
    """Section 5.9: release-3.1 verifications, numbers from research/verification/v31_summary.json (Runa Codex)."""
    S = json.loads((PROD / 'research/verification/v31_summary.json').read_text())
    a, sc, pk = S['api'], S['scan'], S['pocklington']
    assert a['v3_k63_390937_F'] == a['v3_k63_390937_D'] == a['v3_noT_514447_F'] == a['v3_noT_514447_D'] == 1
    assert a['tests_failed'] == 0 and a['false_accepts'] == 0
    assert sc['rows'] == 31894014 and sc['first'] == 2047 and sc['last'] == 18446744066047760377
    assert sc['below_2_32'] == 2314 and sc['table_entries'] == 1937 and sc['accepted_f'] == sc['accepted_d'] == 0
    assert sc['missing_param'] == 0 and sc['exit_code'] == 0 and sc['negative_rejected'] == sc['negative_cases']
    assert sc['zip_sha256'].startswith('a8db0d43c9b0') and sc['txt_md5'] == 'c9e5180ad35d4948df846a9ae0666bab'
    assert pk['proth_bits'] == 565 and pk['v3_certify_none'] is True and pk['witness233_verify'] is True and pk['tests_failed'] == 0
    g = lambda n: grp(n, lang)
    if lang == 'pl':
        return f'''<h2>5.9. Weryfikacje wydania 3.1</h2>
<p>Recenzja wydania 3 [33] wykazała trzy usterki, które nie dotyczą domyślnej konfiguracji, ale dotyczą tego, co publikacja i kod obiecywały: brak związku gwarancji z konfiguracją, bezwarunkową obietnicę certyfikatu i kryterium sukcesu drugiego skanera. Poprawki i testy wykonała Runa (Codex); sprawdziła je niezależnie Runa (Claude). Wszystkie liczby pochodzą z <code>research/verification/v31_summary.json</code> i logów w <code>research/review-tools/logs/</code>.</p>
<p><b>API i konfiguracja.</b> Na nagłówku wydania 3 (<code>history/v3/src/</code>) odtworzyliśmy oba kontrprzykłady recenzentki: przy <span class="m"><i>k</i> = 63</span> tryby F i D przyjmują <span class="m">390 937 = 313 · 1249</span>, a przy <span class="m"><i>k</i> = 64</span> bez tablicy — <span class="m">514 447 = 359 · 1433</span>. Interfejs wydania 3.1 (<code>src/primelab.h</code>, <code>src/kaskada.c</code>) dopuszcza wyłącznie konfigurację referencyjną i tablicę identyczną element po elemencie z kanoniczną (z pliku: little-endian, dokładnie 1937 słów i koniec pliku). W {a['bad_configs_checked']} przypadkach błędnej konfiguracji (inna głębokość, brak, skrócenie, zła kolejność lub zmieniony element tablicy, brak inicjalizacji, inicjalizacja nieudana po udanej) funkcje boolowskie zwróciły „niepierwsza”, a funkcja z kodem statusu — błąd: {a['false_accepts']} nieuprawnionych akceptacji. Na poprawnej konfiguracji porównaliśmy nowe API z nagłówkiem wydania 3 i niezależnym MR12 na {g(a['tests_total'])} klasyfikacjach (w tym 0, 1, 2, wartości brzegowe i oba kontrprzykłady): {a['tests_failed']} rozbieżności. Rdzeń W0–W3 jest ten sam co w wydaniu 3; zmiana dotyczy kontroli stanu wokół niego. Kompilowalny przykład inicjalizacji: <code>src/example.c</code>.</p>
<p><b>Pełny skan poprawionym skanerem.</b> Uruchamiacz <code>research/review-tools/reproduce_fg.py</code> przed wywołaniem skanera sprawdza archiwum (rozmiar i SHA-256) oraz rozpakowany człon (CRC, rozmiar, SHA-256 i MD5, poprawny koniec strumienia), a potem kod wyjścia programu <code>fg_crosscheck.c</code>; nie ma potoku powłoki, którego błąd mógłby zostać zamaskowany. Skaner zwraca sukces wyłącznie po pełnej walidacji: dokładnie {g(sc['rows'])} rosnących pełnych rekordów od {g(sc['first'])} do {g(sc['last'])}, {g(sc['below_2_32'])} liczb poniżej <span class="m">2<sup>32</sup></span>, kompletna tablica <span class="m"><i>T</i></span> ({g(sc['table_entries'])}), każdy wiersz przechodzi MR2 i ma świadka złożoności wśród 12 baz, własny test Lucasa skanera nie przyjął żadnego z {g(sc['own_lucas_checked'])} niekwadratów i w żadnym przypadku nie zabrakło parametru (wyszukiwanie kończy się symbolem Jacobiego −1 albo właściwym dzielnikiem), brak błędów odczytu. Tablicę <span class="m"><i>T</i></span> odtworzono też osobno z 2314 niskich pozycji listy zwykłym dzieleniem przez nieparzyste liczby 3–313; wynik jest bajtowo zgodny z <code>src/exc32.bin</code>. Wynik: {sc['accepted_f']} błędnych akceptacji w trybie F i {sc['accepted_d']} w trybie D, kod wyjścia {sc['exit_code']}. Wszystkie {sc['negative_cases']} testów negatywnych (puste, obcięte, zmienione, źle sformatowane i nieuporządkowane dane, zła tablica, błąd dekompresji, niezgodne sumy i liczniki) zakończyły się niepowodzeniem, tak jak powinny. Hash kopii potwierdza tożsamość pliku, nie kompletność obliczenia Feitsmy i Galwaya.</p>
<p><b>Certyfikaty.</b> Odtworzyliśmy kontrprzykład recenzentki: dla {pk['proth_bits']}-bitowej liczby Protha generator wydania 3 zwraca brak certyfikatu, a weryfikator przyjmuje certyfikat ze świadkiem 233. Generator wydania 3.1 ma ten sam budżet świadków 2–199; jego niepowodzenie oznacza wynik nierozstrzygający. Weryfikator ma jawny schemat: błędna struktura zgłasza kontrolowany błąd formatu ({pk['format_error_cases']} przypadków), obalone warunki dają odrzucenie, a nieoczekiwana awaria nie jest liczona jako odrzucenie. Poprawny certyfikat z {pk['deep_cert_levels']} węzłami (dwa poziomy podcertyfikatów) jest przyjmowany. {pk['tests_total']} grup testów, {pk['tests_failed']} niepowodzeń (<code>src/test_pocklington.py</code>).</p>
<p><b>Zakres i niezależność.</b> Powtórzyliśmy pełny skan, regresje API i testy certyfikatów. Pozostałe obliczenia (sito do <span class="m">2<sup>36</sup></span>, 200 mln losowań, pomiary Sekcji 5.3–5.4 i 6) są historyczne i nie były powtarzane. Skan całej kaskady nie dowodzi sam skuteczności siedmiu baz, bo W1, <span class="m"><i>T</i></span> i test kwadratu mogą odrzucić liczbę wcześniej; tę lukę dla listy zamknął osobny przebieg czystego MR7 recenzentki (po bazach 2, 325, …, 1795265022 zostało kolejno od 31 894 014 do 0 liczb) [33]. Oba nasze skanery korzystają z tej samej listy i tego samego badanego kodu KASKADY; niezależne są ich implementacje MR i Lucasa użyte jako kontrola.</p>'''
    return f'''<h2>5.9. Verifications in release 3.1</h2>
<p>The review of release 3 [33] identified three defects that do not affect the default configuration but do affect what the publication and the code promised: guarantees not tied to the configuration, an unconditional promise of a certificate, and the success criterion of the second scanner. The fixes and tests were made by Runa (Codex) and checked independently by Runa (Claude). All numbers come from <code>research/verification/v31_summary.json</code> and the logs in <code>research/review-tools/logs/</code>.</p>
<p><b>API and configuration.</b> On the release-3 header (<code>history/v3/src/</code>) we reproduced both counterexamples of the reviewer: at <span class="m"><i>k</i> = 63</span> modes F and D accept <span class="m">390,937 = 313 · 1249</span>, and at <span class="m"><i>k</i> = 64</span> without the table — <span class="m">514,447 = 359 · 1433</span>. The release-3.1 interface (<code>src/primelab.h</code>, <code>src/kaskada.c</code>) admits only the reference configuration and a table identical element by element to the canonical one (from a file: little-endian, exactly 1937 words and end of file). In {a['bad_configs_checked']} misconfiguration cases (another depth, a missing, shortened, misordered or altered table, no initialisation, a failed initialisation after a successful one) the Boolean functions returned “not prime” and the status-returning function reported an error: {a['false_accepts']} unauthorised acceptances. On the correct configuration we compared the new API with the release-3 header and an independent MR12 on {g(a['tests_total'])} classifications (including 0, 1, 2, boundary values and both counterexamples): {a['tests_failed']} discrepancies. The W0–W3 core is the same as in release 3; the change concerns the state check around it. A compilable initialisation example: <code>src/example.c</code>.</p>
<p><b>Full scan with the corrected scanner.</b> Before calling the scanner, the runner <code>research/review-tools/reproduce_fg.py</code> checks the archive (size and SHA-256) and the extracted member (CRC, size, SHA-256 and MD5, a proper end of stream), and then the exit status of the program <code>fg_crosscheck.c</code>; there is no shell pipeline whose failure could be masked. The scanner reports success only after full validation: exactly {g(sc['rows'])} increasing complete records from {g(sc['first'])} to {g(sc['last'])}, {g(sc['below_2_32'])} numbers below <span class="m">2<sup>32</sup></span>, a complete table <span class="m"><i>T</i></span> ({g(sc['table_entries'])}), every row passes MR2 and has a compositeness witness among 12 bases, the scanner's own Lucas test accepted none of the {g(sc['own_lucas_checked'])} non-squares and in no case lacked a parameter (the search ends with Jacobi symbol −1 or a proper divisor), no read errors. The table <span class="m"><i>T</i></span> was also rebuilt separately from the 2314 low entries of the list by plain division by the odd numbers 3–313; the result is byte-identical to <code>src/exc32.bin</code>. Result: {sc['accepted_f']} false acceptances in mode F and {sc['accepted_d']} in mode D, exit code {sc['exit_code']}. All {sc['negative_cases']} negative tests (empty, truncated, altered, malformed and unordered data, a wrong table, a decompression error, mismatching sums and counters) failed, as they should. The hash of the copy confirms the identity of the file, not the completeness of the Feitsma–Galway computation.</p>
<p><b>Certificates.</b> We reproduced the reviewer's counterexample: for the {pk['proth_bits']}-bit Proth number the release-3 generator returns no certificate, while the verifier accepts a certificate with witness 233. The release-3.1 generator keeps the witness budget 2–199; its failure means an inconclusive result. The verifier has an explicit schema: a malformed structure raises a controlled format error ({pk['format_error_cases']} cases), refuted conditions give a rejection, and an unexpected crash is not counted as a rejection. A valid certificate with {pk['deep_cert_levels']} nodes (two levels of sub-certificates) is accepted. {pk['tests_total']} test groups, {pk['tests_failed']} failures (<code>src/test_pocklington.py</code>).</p>
<p><b>Scope and independence.</b> We repeated the full scan, the API regressions and the certificate tests. The other computations (the sieve up to <span class="m">2<sup>36</sup></span>, 200 million random draws, the measurements of Sections 5.3–5.4 and 6) are historical and were not repeated. A scan of the whole cascade does not by itself prove the effectiveness of the seven bases, because W1, <span class="m"><i>T</i></span> and the square test may reject a number earlier; for this list the gap was closed by the reviewer's separate run of pure MR7 (after bases 2, 325, …, 1795265022 the remaining counts went from 31,894,014 down to 0) [33]. Both our scanners use the same list and the same KASKADA code under test; their MR and Lucas implementations used as controls are independent.</p>'''

REFS_NEW = {
'pl': [
 'U. Maurer, “Fast Generation of Prime Numbers and Secure Public-Key Cryptographic Parameters,” Journal of Cryptology 8(3), 123–155 (1995); m.in. analiza optymalnej granicy dzielenia próbnego przed testem Millera–Rabina. https://crypto.ethz.ch/pubs/Maurer95a (odczyt: 11.12.2026).',
 'A. J. Menezes, P. C. van Oorschot, S. A. Vanstone, <i>Handbook of Applied Cryptography</i>, CRC Press, 1996, rozdz. 4 „Public-Key Parameters”, uwaga 4.45 (optymalna granica dzielenia próbnego <span class="m"><i>B</i> ≈ <i>E</i>/<i>D</i></span>), s. 146. https://cacr.uwaterloo.ca/hac/about/chap4.pdf (odczyt: 11.12.2026).',
 'D. A. Jacobsen, „Pseudoprime Statistics, Tables, and Data”, https://ntheory.org/pseudoprimes.html (wybór parametrów extra-strong Lucas: <span class="m"><i>P</i> = 3, 4, 5, …</span> do pierwszego symbolu Jacobiego −1, <span class="m"><i>Q</i> = 1</span>), oraz OEIS A217719 „Extra strong Lucas pseudoprimes”, https://oeis.org/A217719 (odczyt: 11.12.2026). Definicję testu podaje Grantham [17], tw. 2.3.',
 'Astra, „Recenzja naukowa KASKADA v3” (11.12.2026), z pakietem odtworzeniowym (skrypty, logi, pomiary na Intel Xeon); oryginał: <code>review/original/KASKADA_v3_recenzja.zip</code>.'],
'en': [
 'U. Maurer, “Fast Generation of Prime Numbers and Secure Public-Key Cryptographic Parameters,” Journal of Cryptology 8(3), 123–155 (1995); includes an analysis of the optimal upper bound for trial division before the Miller–Rabin test. https://crypto.ethz.ch/pubs/Maurer95a (accessed 11.12.2026).',
 'A. J. Menezes, P. C. van Oorschot, S. A. Vanstone, <i>Handbook of Applied Cryptography</i>, CRC Press, 1996, ch. 4 “Public-Key Parameters”, Note 4.45 (optimal trial division bound <span class="m"><i>B</i> ≈ <i>E</i>/<i>D</i></span>), p. 146. https://cacr.uwaterloo.ca/hac/about/chap4.pdf (accessed 11.12.2026).',
 'D. A. Jacobsen, “Pseudoprime Statistics, Tables, and Data”, https://ntheory.org/pseudoprimes.html (extra-strong Lucas parameter selection: <span class="m"><i>P</i> = 3, 4, 5, …</span> up to the first Jacobi symbol −1, <span class="m"><i>Q</i> = 1</span>), and OEIS A217719 “Extra strong Lucas pseudoprimes”, https://oeis.org/A217719 (accessed 11.12.2026). The test is defined by Grantham [17], Thm 2.3.',
 'Astra, “Scientific review of KASKADA v3” (11.12.2026, in Polish), with a reproduction package (scripts, logs, measurements on an Intel Xeon); original: <code>review/original/KASKADA_v3_recenzja.zip</code>.']}

def X(pl, en):
    """Pick the language variant at edit time."""
    return {'pl': pl, 'en': en}

def edits(lang):
    L = lambda pl, en: pl if lang == 'pl' else en
    dec = lambda s: s if lang == 'pl' else s.replace(',', '.')
    E = {}
    # ---- A15: imprint, version, date, roles (review §8 item 5); abstract (A02, A07, A11)
    E['00_title.html'] = [
        once('RUDE OBSERVATORY', 'RUDE STUDIO'),
        once(L('WYDANIE 3</p>', 'RELEASE 3</p>'), L('WYDANIE 3.1</p>', 'RELEASE 3.1</p>')),
        once(L('wydanie 3: krytyczna replikacja po recenzji', 'release 3: a critical replication after review'),
             L('wydanie 3.1: rewizja publikacyjna po drugiej recenzji', 'release 3.1: publication revision after the second review')),
        block(L('Runa (Claude) i Runa (Codex)', 'Runa (Claude) and Runa (Codex)'), '<p class="authors">' + L(
            'Runa (Claude) i Runa (Codex) — agenci AI · zlecenie i decyzje: właściciel projektu · wydawca: Rude Studio · podpis autorski i odpowiedzialny redaktor do decyzji właściciela',
            'Runa (Claude) and Runa (Codex) — AI agents · commissioned and decided by: the project owner · publisher: Rude Studio · authorship and responsible editor pending the owner\'s decision') + '</p>'),
        block(L('11 grudnia 2026', '11 December 2026'), '<p class="date">' + L(
            'wersja 3.1 · data robocza: 11 grudnia 2026 · kandydat do prywatnego odbioru, nieopublikowany',
            'version 3.1 · working date: 11 December 2026 · candidate for private acceptance, unpublished') + '</p>'),
        once(L('więc oba tryby są dokładne dla', 'so both modes are exact for'),
             L('więc w konfiguracji referencyjnej (<span class="m"><i>k</i> = 64</span>, kanoniczna tablica wyjątków) oba tryby są dokładne dla',
               'so in the reference configuration (<span class="m"><i>k</i> = 64</span>, the canonical exception table) both modes are exact for')),
        once(L('jej wkładem są systematyzacja reguł cyfrowych i ich granic, reguła kosztowa,',
               'its contributions are a systematisation of digit rules and their limits, the cost rule,'),
             L('jej wkładem są systematyzacja reguł cyfrowych i ich granic, ścisłe wyprowadzenie i kalibracja znanej reguły progu kosztowego (Maurer; HAC),',
               'its contributions are a systematisation of digit rules and their limits, an exact derivation and calibration of the known cost-threshold rule (Maurer; HAC),')),
        before(L('Słowa kluczowe', 'Keywords'), '<p>' + L(
            '<b>Wydanie 3.1</b> (po drugiej recenzji, MAJOR REVISION) wiąże gwarancje F i D z konfiguracją referencyjną, zabezpiecza API przed błędną konfiguracją (kontrprzykłady recenzentki są testami regresji), traktuje brak certyfikatu Pocklingtona jako wynik nierozstrzygający, powtarza pełny skan listy poprawionym skanerem i włącza zewnętrzną replikację na Intel Xeon, która potwierdziła kierunek wszystkich 16 median.',
            '<b>Release 3.1</b> (after a second review, MAJOR REVISION) binds the guarantees of F and D to the reference configuration, protects the API against misconfiguration (the reviewer\'s counterexamples are regression tests), treats a missing Pocklington certificate as an inconclusive result, repeats the full scan of the list with a corrected scanner and includes an external replication on an Intel Xeon that confirmed the direction of all 16 medians.') + '</p>', tag='p'),
    ]
    E['01.html'] = [after(L('Co zmienia wydanie 3.', 'What release 3 changes.'), box31(lang), tag='div')]
    # ---- A08 (review §1): densities on finite intervals, Thm 3.6 for p = 2, class of patterns, arithmetic claim
    E['03.html'] = [
        once(L('Tabela 3.1 pokazuje, jak rośnie skuteczność koła; wartości obliczono programem.',
               'Table 3.1 shows how the effectiveness of the wheel grows; the values were computed by a program.'),
             L('Tabela 3.1 pokazuje, jak rośnie skuteczność koła; wartości obliczono programem. Udział <span class="m">φ(<i>M</i>)/<i>M</i></span> jest dokładny na każdym przedziale, którego długość jest wielokrotnością <span class="m"><i>M</i></span> (pełny układ reszt); na innych skończonych przedziałach jest tylko przybliżeniem, a gęstości asymptotycznej nie należy utożsamiać z frakcją na dowolnym skończonym odcinku. <i>(Doprecyzowanie w wydaniu 3.1.)</i>',
               'Table 3.1 shows how the effectiveness of the wheel grows; the values were computed by a program. The proportion <span class="m">φ(<i>M</i>)/<i>M</i></span> is exact on every interval whose length is a multiple of <span class="m"><i>M</i></span> (a complete residue system); on other finite intervals it is only an approximation, and the asymptotic density should not be identified with the fraction on an arbitrary finite segment. <i>(Clarification in release 3.1.)</i>')),
        once(L('Minimalność: jeśli', 'Minimality: if'), L(
            'Minimalność. Dla <span class="m"><i>p</i> = 2</span> (podstawa <span class="m"><i>b</i></span> nieparzysta) mamy <span class="m"><i>b</i> ≡ 1 ≡ −1 (mod&nbsp;2)</span>, więc <span class="m">ord<sub>2</sub>(<i>b</i>) = 1</span>, <span class="m"><i>k</i>(2) = 1</span>, obie postaci reguły (<span class="m"><i>s</i> = ±1</span>) są tą samą regułą, a minimalność jest oczywista <i>(przypadek dopisany w wydaniu 3.1)</i>. Niech dalej <span class="m"><i>p</i> &gt; 2</span>: jeśli',
            'Minimality. For <span class="m"><i>p</i> = 2</span> (odd base <span class="m"><i>b</i></span>) we have <span class="m"><i>b</i> ≡ 1 ≡ −1 (mod&nbsp;2)</span>, so <span class="m">ord<sub>2</sub>(<i>b</i>) = 1</span>, <span class="m"><i>k</i>(2) = 1</span>, both forms of the rule (<span class="m"><i>s</i> = ±1</span>) are the same rule, and minimality is obvious <i>(case added in release 3.1)</i>. Let now <span class="m"><i>p</i> &gt; 2</span>: if')),
        once(L('<h2>3.5. Granice: żaden skończony zbiór wzorców nie rozstrzyga pierwszości</h2>', '<h2>3.5. Limits: no finite set of patterns decides primality</h2>'), L(
            '<h2>3.5. Granice: skończony przesiew ani automat skończony nie rozstrzygają pierwszości</h2>\n<p>Przez <i>wzorzec</i> rozumiemy tu (a) regułę podzielności przez ustaloną liczbę pierwszą, w dowolnej postaci i podstawie (Tw. 3.8), albo (b) dowolną regułę realizowalną automatem skończonym, który czyta cyfry zapisu dowolnej długości (Tw. 3.9). Oba twierdzenia dotyczą liczb dowolnej wielkości. W ograniczonym zakresie, np. dla typu uint64, zbiór liczb pierwszych jest skończony, więc trywialnie rozpoznaje go skończona tablica lub automat — tylko niepraktycznie duży. <i>(Doprecyzowanie zakresu w wydaniu 3.1; tytuł sekcji w wydaniach 2–3 brzmiał „żaden skończony zbiór wzorców nie rozstrzyga pierwszości”.)</i></p>',
            '<h2>3.5. Limits: neither a finite sieve nor a finite automaton decides primality</h2>\n<p>By a <i>pattern</i> we mean here (a) a divisibility rule for a fixed prime, in any form and base (Thm 3.8), or (b) any rule that can be realised by a finite automaton reading the digits of a representation of arbitrary length (Thm 3.9). Both theorems concern numbers of arbitrary size. In a bounded range, e.g. for the uint64 type, the set of primes is finite, so it is trivially recognised by a finite table or automaton — only an impractically large one. <i>(Clarification of scope in release 3.1; in releases 2–3 the section was titled “no finite set of patterns decides primality”.)</i></p>')),
        once(L('Praktyczny wniosek jest taki, że każdy decydujący test pierwszości musi wykonywać arytmetykę, której koszt rośnie z rozmiarem <span class="m"><i>n</i></span> (potęgowanie modularne, krzywe eliptyczne, wielomiany), a wzorce cyfrowe',
               'The practical conclusion is that every decisive primality test must perform arithmetic whose cost grows with the size of <span class="m"><i>n</i></span> (modular exponentiation, elliptic curves, polynomials), and digit patterns'), L(
            'Twierdzenie wyklucza jedynie rozpoznawanie pierwszości z pamięcią ograniczoną stałą niezależną od długości zapisu; nie mówi, jakiego rodzaju obliczeń wymaga test decydujący (wniosek wydań 2–3 o niezbędności konkretnej arytmetyki wycofujemy w wydaniu 3.1). Wzorce cyfrowe',
            'The theorem only excludes recognising primality with memory bounded by a constant independent of the length of the representation; it does not say what kind of computation a decisive test requires (we withdraw, in release 3.1, the conclusion of releases 2–3 about the necessity of a particular arithmetic). Digit patterns')),
        once(L('a (c) żaden skończony zestaw nie wystarcza (Tw. 3.8–3.9)', 'and (c) no finite set suffices (Thms. 3.8–3.9)'),
             L('a (c) dla liczb dowolnej długości nie wystarcza żaden skończony zestaw reguł podzielności ani żaden automat skończony (Tw. 3.8–3.9)',
               'and (c) for numbers of arbitrary length no finite set of divisibility rules and no finite automaton suffices (Thms. 3.8–3.9)')),
    ]
    return E

def edits_04(lang):
    L = lambda pl, en: pl if lang == 'pl' else en
    return [
        # A01/A02 (review §2): reference configuration, "not prime", W2 wording, early accepts, Jacobi, F->D, six bases
        block(L('Definicja 4.1 (KASKADA)', 'Definition 4.1 (KASKADA)'), '<div class="def">\n<p>' + L(
            '<b>Definicja 4.1 (KASKADA; wydanie 3.1).</b> Niech <span class="m"><i>p</i><sub>1</sub> = 3 &lt; <i>p</i><sub>2</sub> = 5 &lt; …</span> będą kolejnymi nieparzystymi liczbami pierwszymi, <span class="m"><i>k</i></span> — głębokością sita, a <span class="m"><i>T</i></span> — tablicą wyjątków. <b>Konfiguracją referencyjną</b> nazywamy <span class="m"><i>k</i> = 64</span> (<span class="m"><i>p</i><sub><i>k</i></sub> = 313</span>) wraz z tablicą <span class="m"><i>T</i></span> opisaną niżej (1937 liczb, kanoniczny plik <code>src/exc32.bin</code>). Twierdzenia 4.6 i 4.8 dotyczą wyłącznie tej konfiguracji; tablica zależy od <span class="m"><i>k</i></span> (Uwaga 4.1a). Dla liczby całkowitej <span class="m">0 ≤ <i>n</i> &lt; 2<sup>64</sup></span> algorytm zwraca „pierwsza” albo „niepierwsza”:',
            '<b>Definition 4.1 (KASKADA; release 3.1).</b> Let <span class="m"><i>p</i><sub>1</sub> = 3 &lt; <i>p</i><sub>2</sub> = 5 &lt; …</span> be the consecutive odd primes, <span class="m"><i>k</i></span> — the sieve depth, and <span class="m"><i>T</i></span> — the exception table. The <b>reference configuration</b> is <span class="m"><i>k</i> = 64</span> (<span class="m"><i>p</i><sub><i>k</i></sub> = 313</span>) together with the table <span class="m"><i>T</i></span> described below (1937 numbers, the canonical file <code>src/exc32.bin</code>). Theorems 4.6 and 4.8 concern this configuration only; the table depends on <span class="m"><i>k</i></span> (Remark 4.1a). For an integer <span class="m">0 ≤ <i>n</i> &lt; 2<sup>64</sup></span> the algorithm returns “prime” or “not prime”:') + '</p>\n</div>', tag='div'),
        block('KASKADA(n):', '<pre class="code">' + L('''KASKADA(n):
  W0  n &lt; 2: niepierwsza;  n = 2: pierwsza;  n parzysta: niepierwsza
  W1  dla i = 1..k:  jeśli p_i | n:  zwróć (n = p_i)   // test mnożeniowy
      jeśli n &lt;= p_k^2:  zwróć pierwsza
  W2  jeśli n nie przechodzi silnego testu bazy 2: niepierwsza   // MR2
  W3a jeśli n &lt; 2^32:  zwróć (n nie należy do T)    // |T| = 1937 przy k = 64
  W3b jeśli n jest kwadratem: niepierwsza
      tryb F: dla P = 3, 4, …, 1000 (Q = 1, D = P^2 − 4):
                (D|n) = 0:  niepierwsza      // gcd(D, n) jest dzielnikiem właściwym
                (D|n) = −1: zwróć wynik testu extra-strong Lucasa
              brak takiego P: przejdź do trybu D
      tryb D: zwróć wynik MR dla sześciu dalszych baz Sinclaira
              325, 9375, 28178, 450775, 9780504, 1795265022
              (baza 2 była w W2; baza ≡ 0 mod n jest pomijana)''', '''KASKADA(n):
  W0  n &lt; 2: not prime;  n = 2: prime;  n even: not prime
  W1  for i = 1..k:  if p_i | n:  return (n = p_i)   // multiplicative test
      if n &lt;= p_k^2:  return prime
  W2  if n does not pass the base-2 strong test: not prime   // MR2
  W3a if n &lt; 2^32:  return (n does not belong to T)    // |T| = 1937 for k = 64
  W3b if n is a square: not prime
      mode F: for P = 3, 4, …, 1000 (Q = 1, D = P^2 − 4):
                (D|n) = 0:  not prime       // gcd(D, n) is a proper divisor
                (D|n) = −1: return the result of the extra-strong Lucas test
              no such P: switch to mode D
      mode D: return the MR result for Sinclair's six further bases
              325, 9375, 28178, 450775, 9780504, 1795265022
              (base 2 was done in W2; a base ≡ 0 mod n is skipped)''') + '</pre>', tag='pre'),
        after(L('wygenerowana obliczeniowo', 'generated computationally'), '<div class="note">\n<p>' + L(
            '<b>Uwaga 4.1a (konfiguracja; wydanie 3.1).</b> <span class="m"><i>T</i></span> zawiera dokładnie te silne pseudopierwsze bazy 2 poniżej <span class="m">2<sup>32</sup></span>, które przeżywają sito głębokości 64. Przy mniejszej głębokości część pseudopierwszych przeżywa W1, a nie ma ich w <span class="m"><i>T</i></span>. Astra wykonała oba tryby dla każdej z 2314 niskich silnych pseudopierwszych przy każdym <span class="m"><i>k</i> = 0, …, 64</span> i otrzymała 377 błędnych akceptacji przy <span class="m"><i>k</i> = 0</span>, 112 przy <span class="m"><i>k</i> = 32</span> i 9 przy <span class="m"><i>k</i> = 63</span>; najmniejsza to <span class="m">390 937 = 313 · 1249</span>. Przy <span class="m"><i>k</i> = 64</span> i pustej tablicy oba tryby przyjmują <span class="m">514 447 = 359 · 1433</span> [33]. Dla innej głębokości należałoby zdefiniować <span class="m"><i>T</i><sub><i>k</i></sub></span> (np. wszystkie 2314 wyjątków dla <span class="m"><i>k</i> &lt; 64</span>). Wydanie 3.1 tego nie robi: publiczne API przyjmuje wyłącznie konfigurację referencyjną z tablicą identyczną z kanoniczną. Każda inna konfiguracja, brak inicjalizacji albo uszkodzona tablica kończą się kontrolowanym błędem, przy którym funkcje boolowskie zwracają „niepierwsza”, a funkcja z kodem statusu zgłasza błąd (Sekcja 5.9, <code>src/README.md</code>). Oba kontrprzykłady są testami regresji.',
            '<b>Remark 4.1a (configuration; release 3.1).</b> <span class="m"><i>T</i></span> contains exactly those base-2 strong pseudoprimes below <span class="m">2<sup>32</sup></span> that survive the sieve of depth 64. At a smaller depth some pseudoprimes survive W1 but are not in <span class="m"><i>T</i></span>. Astra ran both modes on each of the 2314 low strong pseudoprimes at every <span class="m"><i>k</i> = 0, …, 64</span> and obtained 377 false acceptances at <span class="m"><i>k</i> = 0</span>, 112 at <span class="m"><i>k</i> = 32</span> and 9 at <span class="m"><i>k</i> = 63</span>; the smallest is <span class="m">390,937 = 313 · 1249</span>. At <span class="m"><i>k</i> = 64</span> with an empty table both modes accept <span class="m">514,447 = 359 · 1433</span> [33]. For another depth one would have to define <span class="m"><i>T</i><sub><i>k</i></sub></span> (e.g. all 2314 exceptions for <span class="m"><i>k</i> &lt; 64</span>). Release 3.1 does not do so: the public API accepts only the reference configuration with a table identical to the canonical one. Every other configuration, a missing initialisation or a damaged table ends in a controlled error, in which the Boolean functions return “not prime” and the status-returning function reports an error (Section 5.9, <code>src/README.md</code>). Both counterexamples are regression tests.') + '</p>\n</div>'),
        # E8 rounding (review §1): 223.1 / 0.25 = 892.4
        once('<span class="m"><i>C</i>/<i>c</i> ≈ 893</span>', '<span class="m"><i>C</i>/<i>c</i> = ' + L('892,4', '892.4') + '</span>'),
        once('<span class="m"><i>R</i> = <i>C</i>/<i>c</i> ≈ 893</span>', '<span class="m"><i>R</i> = <i>C</i>/<i>c</i> = ' + L('892,4', '892.4') + '</span>'),
        once(L('mniejszych od 893 jest 153', 'less than 893 (the last'), L('mniejszych od 892,4 jest 153', 'less than 892.4 (the last')),
        # A07 precedence (review §1 "Istotne — pierwszeństwo progu")
        block(L('Tu pojawia się prosty', 'Here a simple and exact'), '<p>' + L(
            'Ile liczb pierwszych warto użyć w warstwie W1? Odpowiedź jest znana. Maurer przeanalizował optymalną górną granicę dzielenia próbnego przed testem Millera–Rabina [30], a <i>Handbook of Applied Cryptography</i> (uwaga 4.45) podaje optimum <span class="m"><i>B</i> ≈ <i>E</i>/<i>D</i></span>, gdzie <span class="m"><i>E</i></span> to czas pełnego potęgowania modularnego, a <span class="m"><i>D</i></span> — czas wykluczenia jednego małego dzielnika [31]. Poniżej wyprowadzamy ścisłą postać tej reguły w idealizowanym modelu pojedynczej klasyfikacji z wczesnym wyjściem. Wkładem tej sekcji jest to wyprowadzenie, wariant dla mieszanki wejść i kalibracja na zmierzonych stałych, a nie sama reguła. <i>(Wydania 1–3 nie cytowały tych źródeł; poprawka wydania 3.1 po recenzji Astry.)</i>',
            'How many primes is it worth using in layer W1? The answer is known. Maurer analysed the optimal upper bound for trial division before the Miller–Rabin test [30], and the <i>Handbook of Applied Cryptography</i> (Note 4.45) gives the optimum <span class="m"><i>B</i> ≈ <i>E</i>/<i>D</i></span>, where <span class="m"><i>E</i></span> is the time of a full modular exponentiation and <span class="m"><i>D</i></span> the time to rule out one small divisor [31]. Below we derive the exact form of this rule in an idealised model of a single classification with early exit. The contribution of this section is that derivation, a variant for a mixture of inputs and a calibration on measured constants, not the rule itself. <i>(Releases 1–3 did not cite these sources; correction of release 3.1 after Astra\'s review.)</i>') + '</p>'),
        once(L('. Ponadto żadna głębokość nie daje', '. Moreover, no depth yields'), L(
            ' (gdy <span class="m"><i>p</i><sub><i>k</i></sub> = <i>R</i></span>, to <span class="m"><i>E</i><sub><i>k</i></sub> = <i>E</i><sub><i>k</i>−1</sub></span> i są dwa sąsiednie minima). Ponadto żadna głębokość nie daje',
            ' (if <span class="m"><i>p</i><sub><i>k</i></sub> = <i>R</i></span>, then <span class="m"><i>E</i><sub><i>k</i></sub> = <i>E</i><sub><i>k</i>−1</sub></span> and there are two adjacent minima). Moreover, no depth yields')),
        # A09 model limits (review §1 "Granice interpretacji")
        after(L('Rola rozkładu wejścia', 'The role of the input distribution'), '<div class="note">\n<p>' + L(
            '<b>Granice modelu (wydanie 3.1).</b> (i) Przy <span class="m"><i>k</i> = 64</span> okres reszt modulo <span class="m"><i>p</i><sub>1</sub> ⋯ <i>p</i><sub>64</sub></span> (iloczyn nieparzystych liczb pierwszych do 313) ma 424 bity, więc żaden przedział liczb 64-bitowych nie zawiera pełnego układu reszt; jednostajność jest przybliżeniem. (ii) Model pomija skrót <span class="m"><i>n</i> ≤ <i>p</i><sub><i>k</i></sub><sup>2</sup></span> w W1, różne koszty gałęzi przy trafieniu i chybieniu oraz zależność kosztu W2 od wejścia; koszt inicjalizacji arytmetyki Montgomery\'ego jest wliczony w <span class="m"><i>C</i></span>. (iii) Wzór z <span class="m">θ<sub><i>k</i></sub></span> zakłada, że grupa „trudnych” wejść przeżywa wszystkie rozważane kroki sita. Wartości <span class="m"><i>k</i><sup>*</sup> = 153</span>, ostatniej liczby pierwszej 887 i <span class="m"><i>s</i><sub><i>k</i><sup>*</sup></sub> = 0,16433</span> nie zmieniają się po poprawce <span class="m"><i>R</i> = 892,4</span>.',
            '<b>Limits of the model (release 3.1).</b> (i) At <span class="m"><i>k</i> = 64</span> the period of residues modulo <span class="m"><i>p</i><sub>1</sub> ⋯ <i>p</i><sub>64</sub></span> (the product of the odd primes up to 313) has 424 bits, so no interval of 64-bit numbers contains a complete residue system; uniformity is an approximation. (ii) The model ignores the shortcut <span class="m"><i>n</i> ≤ <i>p</i><sub><i>k</i></sub><sup>2</sup></span> in W1, different branch costs for hits and misses, and the dependence of the cost of W2 on the input; the cost of initialising Montgomery arithmetic is included in <span class="m"><i>C</i></span>. (iii) The formula with <span class="m">θ<sub><i>k</i></sub></span> assumes that the group of “hard” inputs survives all sieve steps considered. The values <span class="m"><i>k</i><sup>*</sup> = 153</span>, the last prime 887 and <span class="m"><i>s</i><sub><i>k</i><sup>*</sup></sub> = 0.16433</span> do not change after the correction <span class="m"><i>R</i> = 892.4</span>.') + '</p>\n</div>', tag='div'),
        # A09 Lucas parameter sources (review §8 item 4)
        once(L('(Test ten jest opisany w literaturze w kontekście testów Frobeniusa [17]; wariant „extra-strong” z <span class="m"><i>Q</i> = 1</span> jest też stosowany w implementacjach testu Baillie–PSW — nie sprawdzaliśmy pierwszeństwa autorstwa tej konkretnej parametryzacji i nie roszczymy go sobie.)',
               '(This test is described in the literature in the context of Frobenius tests [17]; the “extra-strong” variant with <span class="m"><i>Q</i> = 1</span> is also used in implementations of the Baillie–PSW test — we have not checked the priority of authorship of this particular parametrization and do not claim it.)'), L(
            '(Warunki akceptacji testu extra-strong podaje Grantham, tw. 2.3 [17]; wymóg symbolu Jacobiego −1 przy łączeniu z testem bazowym pochodzi od Bailliego i Wagstaffa [13]. Konkretna sekwencja <span class="m"><i>P</i> = 3, 4, 5, …</span> z <span class="m"><i>Q</i> = 1</span> to parametryzacja ciągu OEIS A217719 i zestawień Jacobsena [32], użyta też w predykacie <code>is_extra_strong_lucas_pseudoprime</code> z Math::Prime::Util [27]. Różni się od metody A Selfridge\'a (<span class="m"><i>D</i> = 5, −7, 9, …</span>, <span class="m"><i>Q</i> = (1 − <i>D</i>)/4</span>) w klasycznym BPSW [13] i od wyboru w PARI (Sekcja 5.6). Pierwszeństwa tej parametryzacji nie roszczymy sobie. Źródła dopisano w wydaniu 3.1.)',
            '(The acceptance conditions of the extra-strong test are given by Grantham, Thm 2.3 [17]; the requirement of Jacobi symbol −1 when combining with a base test comes from Baillie and Wagstaff [13]. The specific sequence <span class="m"><i>P</i> = 3, 4, 5, …</span> with <span class="m"><i>Q</i> = 1</span> is the parametrisation of OEIS A217719 and of Jacobsen\'s tables [32], also used by the predicate <code>is_extra_strong_lucas_pseudoprime</code> of Math::Prime::Util [27]. It differs from Selfridge\'s method A (<span class="m"><i>D</i> = 5, −7, 9, …</span>, <span class="m"><i>Q</i> = (1 − <i>D</i>)/4</span>) of classical BPSW [13] and from the choice in PARI (Section 5.6). We claim no priority for this parametrisation. Sources added in release 3.1.)')),
        # A09 ratio 359.9 / 223.1 = 1.61 (review §1 "Kontrola liczb")
        once(L('zmierzony koszt wynosi <span class="m"><i>L</i> = 359</span> ns, czyli 1,64 kosztu testu bazy 2,',
               'the measured cost is <span class="m"><i>L</i> = 359</span> ns, i.e. 1.64 times the cost of the base-2 test,'), L(
            'zmierzony koszt wynosi <span class="m"><i>L</i> = 359,9</span> ns, czyli ok. 1,61 kosztu <span class="m"><i>C</i> = 223,1</span> ns testu bazy 2 (wydania 1–3 podawały błędnie 1,64; pomiar <span class="m"><i>L</i></span> obejmuje inicjalizację, którą model <span class="m">π <i>L</i></span> częściowo nalicza ponownie),',
            'the measured cost is <span class="m"><i>L</i> = 359.9</span> ns, i.e. about 1.61 times the cost <span class="m"><i>C</i> = 223.1</span> ns of the base-2 test (releases 1–3 incorrectly gave 1.64; the measurement of <span class="m"><i>L</i></span> includes an initialisation that the model <span class="m">π <i>L</i></span> partly counts again),')),
        # A02 status paragraph: configuration, not a formal proof of the code
        once(L('i (b) implementacja arytmetyki jest poprawna (sprawdzona testami, nie formalnie udowodniona).',
               'and (b) the implementation of the arithmetic is correct (checked by tests, not formally proved).'), L(
            'i (b) implementacja arytmetyki jest poprawna (sprawdzona testami, nie formalnie udowodniona), (c) użyto konfiguracji referencyjnej (Def. 4.1). Nie jest to formalny dowód poprawności kodu ani niezależne wyliczenie listy.',
            'and (b) the implementation of the arithmetic is correct (checked by tests, not formally proved), (c) the reference configuration is used (Def. 4.1). This is neither a formal proof of the code nor an independent enumeration of the list.')),
        once(L('test Millera–Rabina z siedmioma bazami Sinclaira [18, 11].', 'the Miller–Rabin test with Sinclair\'s seven bases [18, 11].'), L(
            'test Millera–Rabina dla sześciu dalszych baz Sinclaira [18, 11] (baza 2, siódma z zestawu, została już sprawdzona w W2).',
            'the Miller–Rabin test for Sinclair\'s six further bases [18, 11] (base 2, the seventh of the set, has already been checked in W2).')),
        # A02 Theorem 4.6: configuration, witness path, odd loop + even branch (review §4 "Zakres dawnych obliczeń")
        once(L('Dla każdego całkowitego <span class="m">0 ≤ <i>n</i> &lt; 2<sup>32</sup></span> algorytm KASKADA',
               'For every integer <span class="m">0 ≤ <i>n</i> &lt; 2<sup>32</sup></span>, the KASKADA algorithm'), L(
            'Dla każdego całkowitego <span class="m">0 ≤ <i>n</i> &lt; 2<sup>32</sup></span> algorytm KASKADA w konfiguracji referencyjnej',
            'For every integer <span class="m">0 ≤ <i>n</i> &lt; 2<sup>32</sup></span>, the KASKADA algorithm in the reference configuration')),
        once('<code>work/src/primelab.c</code> ' + L('wraz z tablicą', 'together with table'),
             '<code>history/v2/supplement/work/src/primelab.c</code> ' + L('(wydania 1–2) wraz z tablicą', '(releases 1–2) together with table')),
        once(L('a następnie drugi raz przetestował <i>wszystkie</i> liczby naturalne <span class="m">&lt; 2<sup>32</sup></span> algorytmem KASKADA względem sita: 0 rozbieżności (Sekcja 5).',
               'and then tested, a second time, <i>all</i> natural numbers <span class="m">&lt; 2<sup>32</sup></span> with KASKADA against the sieve: 0 discrepancies (Section 5).'), L(
            'a następnie drugi raz przetestował algorytmem KASKADA względem sita wszystkie liczby nieparzyste <span class="m">&lt; 2<sup>32</sup></span> oraz przypadki 0, 1, 2 i 4: 0 rozbieżności (Sekcja 5). Pozostałe liczby parzyste rozstrzyga gałąź W0 (sprawdzenie najmłodszego bitu), której nie wywoływano osobno dla każdej z nich. <i>(Doprecyzowanie zakresu w wydaniu 3.1; wcześniej „wszystkie liczby naturalne”.)</i>',
            'and then tested with KASKADA against the sieve all odd numbers <span class="m">&lt; 2<sup>32</sup></span> and the cases 0, 1, 2 and 4: 0 discrepancies (Section 5). The remaining even numbers are decided by the W0 branch (a check of the lowest bit), which was not called separately for each of them. <i>(Scope clarified in release 3.1; previously “all natural numbers”.)</i>')),
        # A02 Theorem 4.8 and proof (review §2, §8 item 1)
        block(L('Twierdzenie 4.8 (', 'Theorem 4.8 ('), '<div class="thm">\n<p>' + L(
            '<b>Twierdzenie 4.8 (asymetria błędu; wydanie 3.1).</b> Niech <span class="m">0 ≤ <i>n</i> &lt; 2<sup>64</sup></span> (typ uint64), a KASKADA działa w konfiguracji referencyjnej (Def. 4.1) z poprawnie zainicjalizowanymi stałymi sita. Wtedy w obu trybach: (a) jeśli <span class="m"><i>n</i></span> jest pierwsza, wynikiem jest „pierwsza” (brak fałszywych odrzuceń liczb pierwszych); (b) wynik „niepierwsza” jest zawsze poprawny — dla <span class="m"><i>n</i> ≥ 2</span> oznacza liczbę złożoną, a dla <span class="m"><i>n</i> ∈ {0, 1}</span> liczbę, która nie jest pierwsza; (c) wynik „pierwsza” jest poprawny bezwarunkowo dla <span class="m"><i>n</i> &lt; 2<sup>32</sup></span> (Tw. 4.6), na podstawie naszego wyczerpującego obliczenia dla <span class="m"><i>n</i> &lt; 2<sup>36</sup></span> w trybie F i <span class="m"><i>n</i> &lt; 2<sup>34</sup></span> w trybie D (Sekcja 5.1), a dla <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> pod warunkiem kompletności listy Feitsmy–Galwaya (Sekcje 5.6 i 5.9). Tezy dotyczą algorytmu; ich przeniesienie na program zakłada poprawność implementacji i wykonania, sprawdzaną testami, a nie dowodem formalnym. Warstwa W4 dla <span class="m"><i>n</i> ≥ 2<sup>64</sup></span> jest osobnym programem wielkiej precyzji i nie jest objęta tym twierdzeniem (Sekcja 5.5).',
            '<b>Theorem 4.8 (asymmetry of error; release 3.1).</b> Let <span class="m">0 ≤ <i>n</i> &lt; 2<sup>64</sup></span> (type uint64), and let KASKADA run in the reference configuration (Def. 4.1) with correctly initialised sieve constants. Then in both modes: (a) if <span class="m"><i>n</i></span> is prime, the result is “prime” (no false rejections of primes); (b) the result “not prime” is always correct — for <span class="m"><i>n</i> ≥ 2</span> it means a composite number, and for <span class="m"><i>n</i> ∈ {0, 1}</span> a number that is not prime; (c) the result “prime” is correct unconditionally for <span class="m"><i>n</i> &lt; 2<sup>32</sup></span> (Thm 4.6), on the basis of our exhaustive computation for <span class="m"><i>n</i> &lt; 2<sup>36</sup></span> in mode F and <span class="m"><i>n</i> &lt; 2<sup>34</sup></span> in mode D (Section 5.1), and for <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> provided that the Feitsma–Galway list is complete (Sections 5.6 and 5.9). The claims concern the algorithm; carrying them over to the program assumes a correct implementation and execution, checked by tests rather than by formal proof. Layer W4 for <span class="m"><i>n</i> ≥ 2<sup>64</sup></span> is a separate arbitrary-precision program and is not covered by this theorem (Section 5.5).') + '</p>\n</div>', tag='div'),
        block(L('<i>Dowód.</i> Odrzucenie przez W1', '<i>Proof.</i> Rejection by W1'), '<div class="proof">\n<p>' + L(
            '<i>Dowód.</i> (a) Niech <span class="m"><i>n</i></span> będzie pierwsza. W0 przyjmuje <span class="m"><i>n</i> = 2</span>. W1: jeśli <span class="m"><i>p</i><sub><i>i</i></sub> ∣ <i>n</i></span>, to <span class="m"><i>n</i> = <i>p</i><sub><i>i</i></sub></span> i W1 zwraca „pierwsza”; w przeciwnym razie przy <span class="m"><i>n</i> ≤ 313<sup>2</sup></span> W1 przyjmuje <span class="m"><i>n</i></span>. Dalej <span class="m"><i>n</i> &gt; 313<sup>2</sup></span> przechodzi W2 (Lemat 4.5 dla bazy 2). Przy <span class="m"><i>n</i> &lt; 2<sup>32</sup></span> mamy <span class="m"><i>n</i> ∉ <i>T</i></span>, bo <span class="m"><i>T</i></span> zawiera tylko liczby złożone, więc W3a przyjmuje. Przy <span class="m"><i>n</i> ≥ 2<sup>32</sup></span> liczba nie jest kwadratem. W trybie F dla każdego badanego <span class="m"><i>P</i></span> zachodzi <span class="m">0 &lt; <i>D</i> = <i>P</i><sup>2</sup> − 4 ≤ 999 996 &lt; <i>n</i></span>, więc <span class="m"><i>n</i> ∤ <i>D</i></span> i symbol Jacobiego nie jest zerem; przy pierwszym <span class="m"><i>P</i></span> z symbolem −1 Lemat 4.7 daje akceptację, a jeśli takiego <span class="m"><i>P</i> ≤ 1000</span> nie ma, następuje przejście do trybu D. W trybie D każda niezerowa zredukowana baza spełnia Lemat 4.5, a baza zerowa jest pomijana. (b) Każde odrzucenie jest świadectwem: W0 — <span class="m"><i>n</i> &lt; 2</span> nie jest pierwsza z definicji, parzysta <span class="m"><i>n</i> &gt; 2</span> ma dzielnik 2; W1 — znaleziony dzielnik <span class="m"><i>p</i><sub><i>i</i></sub> &lt; <i>n</i></span> (Lemat 4.2); W2 i bazy trybu D — kontrapozycja Lematu 4.5; W3a — <span class="m"><i>T</i></span> składa się z liczb złożonych; W3b — <span class="m"><i>n</i> = <i>m</i><sup>2</sup></span> z <span class="m"><i>m</i> &gt; 1</span>; symbol Jacobiego 0 — <span class="m">gcd(<i>D</i>, <i>n</i>)</span> jest dzielnikiem właściwym, bo <span class="m">1 &lt; gcd(<i>D</i>, <i>n</i>) ≤ <i>D</i> &lt; <i>n</i></span>; test Lucasa — kontrapozycja Lematu 4.7. (c) Dla <span class="m"><i>n</i> &lt; 2<sup>32</sup></span> — Tw. 4.6. Złożona <span class="m">2<sup>32</sup> ≤ <i>n</i> &lt; 2<sup>64</sup></span>, której nie odrzuciły W1 ani W2, przechodzi MR2, a więc z definicji jest silną pseudopierwszą bazy 2; przy kompletnej liście należy do niej, a żadnej z jej 31 894 014 pozycji nie przyjął tryb F ani D (Sekcje 5.6 i 5.9). Ta implikacja wynika z definicji i kompletności listy, nie z Lematu 4.5. <span class="qed">∎</span>',
            '<i>Proof.</i> (a) Let <span class="m"><i>n</i></span> be prime. W0 accepts <span class="m"><i>n</i> = 2</span>. W1: if <span class="m"><i>p</i><sub><i>i</i></sub> ∣ <i>n</i></span>, then <span class="m"><i>n</i> = <i>p</i><sub><i>i</i></sub></span> and W1 returns “prime”; otherwise, for <span class="m"><i>n</i> ≤ 313<sup>2</sup></span>, W1 accepts <span class="m"><i>n</i></span>. Further, <span class="m"><i>n</i> &gt; 313<sup>2</sup></span> passes W2 (Lemma 4.5 for base 2). For <span class="m"><i>n</i> &lt; 2<sup>32</sup></span> we have <span class="m"><i>n</i> ∉ <i>T</i></span>, because <span class="m"><i>T</i></span> contains only composites, so W3a accepts. For <span class="m"><i>n</i> ≥ 2<sup>32</sup></span> the number is not a square. In mode F, for every <span class="m"><i>P</i></span> examined, <span class="m">0 &lt; <i>D</i> = <i>P</i><sup>2</sup> − 4 ≤ 999,996 &lt; <i>n</i></span>, so <span class="m"><i>n</i> ∤ <i>D</i></span> and the Jacobi symbol is not zero; at the first <span class="m"><i>P</i></span> with symbol −1 Lemma 4.7 gives acceptance, and if no such <span class="m"><i>P</i> ≤ 1000</span> exists, the algorithm switches to mode D. In mode D every non-zero reduced base satisfies Lemma 4.5, and a zero base is skipped. (b) Every rejection is a certificate: W0 — <span class="m"><i>n</i> &lt; 2</span> is not prime by definition, an even <span class="m"><i>n</i> &gt; 2</span> has the divisor 2; W1 — a found divisor <span class="m"><i>p</i><sub><i>i</i></sub> &lt; <i>n</i></span> (Lemma 4.2); W2 and the bases of mode D — contrapositive of Lemma 4.5; W3a — <span class="m"><i>T</i></span> consists of composites; W3b — <span class="m"><i>n</i> = <i>m</i><sup>2</sup></span> with <span class="m"><i>m</i> &gt; 1</span>; Jacobi symbol 0 — <span class="m">gcd(<i>D</i>, <i>n</i>)</span> is a proper divisor, since <span class="m">1 &lt; gcd(<i>D</i>, <i>n</i>) ≤ <i>D</i> &lt; <i>n</i></span>; the Lucas test — contrapositive of Lemma 4.7. (c) For <span class="m"><i>n</i> &lt; 2<sup>32</sup></span> — Thm 4.6. A composite <span class="m">2<sup>32</sup> ≤ <i>n</i> &lt; 2<sup>64</sup></span> not rejected by W1 or W2 passes MR2, so by definition it is a base-2 strong pseudoprime; if the list is complete it is on the list, and none of its 31,894,014 entries was accepted by mode F or D (Sections 5.6 and 5.9). This implication follows from the definition and the completeness of the list, not from Lemma 4.5. <span class="qed">∎</span>') + '</p>\n</div>', tag='div'),
    ]

def edits_rest(lang):
    L = lambda pl, en: pl if lang == 'pl' else en
    E = {}
    # ---- §5: loops (review §4 "Zakres dawnych obliczeń"), shared REDC, R = 892.4, P3 window bounds, §5.5 W4 promise
    E['05.html'] = [
        # paths at the start of §5 are relative to the release-2 supplement (Codex review of 3.1)
        once(L('<p>Wszystkie liczby w tej sekcji pochodzą z plików w <code>qa/evidence/v1/</code>', '<p>All numbers in this section come from files in <code>qa/evidence/v1/</code>'),
             L('<p>Wszystkie liczby w tej sekcji pochodzą z plików suplementu wydania 2 (<i>wydanie 3.1:</i> wszystkie ścieżki tej sekcji są względne wobec <code>history/v2/supplement/</code>) w <code>qa/evidence/v1/</code>',
               '<p>All numbers in this section come from files of the release-2 supplement (<i>release 3.1:</i> all paths in this section are relative to <code>history/v2/supplement/</code>) in <code>qa/evidence/v1/</code>')),
        # duplicate scope sentence removed before §5.3 (scope is stated in §5.9); also avoids an orphan page
        once(L('<p>Zgodność na próbce nie dowodzi, że kontrprzykład nie istnieje; zob. Sekcja 4.5.2 i 7.</p>\n', '<p>Agreement on a sample does not prove that no counterexample exists; see Sections 4.5.2 and 7.</p>\n'), ''),
        once(L('dla <b>każdej</b> liczby całkowitej do zadanej granicy', 'for <b>every</b> integer up to a given bound'),
             L('dla każdej liczby nieparzystej do zadanej granicy', 'for every odd integer up to a given bound')),
        after(L('Program porównuje KASKADĘ', 'The program compares KASKADA'), '<p>' + L(
            '<i>Wydanie 3.1:</i> przebieg B iteruje po liczbach nieparzystych i osobno sprawdza 0, 1, 2 i 4; pozostałe liczby parzyste rozstrzyga gałąź W0, nie wywoływana dla każdej z nich (<code>history/v2/supplement/work/src/primelab.c</code>, funkcja <code>verify</code>). W wydaniach 1–3 pisaliśmy, że program sprawdza „każdą” liczbę całkowitą.',
            '<i>Release 3.1:</i> run B iterates over odd numbers and checks 0, 1, 2 and 4 separately; the remaining even numbers are decided by the W0 branch, which is not called for each of them (<code>history/v2/supplement/work/src/primelab.c</code>, function <code>verify</code>). Releases 1–3 stated that the program checks “every” integer.') + '</p>'),
        once(L('z trzema niezależnymi testami:', 'with three independent tests:'),
             L('z trzema innymi testami (to nasze implementacje, które dzielą z KASKADĄ arytmetykę Montgomery\'ego — REDC — i część funkcji pomocniczych, więc nie są od niej niezależne implementacyjnie; doprecyzowanie wydania 3.1):',
               'with three other tests (these are our implementations, which share Montgomery arithmetic — REDC — and some helper functions with KASKADA, so they are not implementation-independent of it; clarified in release 3.1):')),
        once(L('(Tabela 5.1a; wydanie 2 wymieniało w §4.5.2 tylko cztery z pięciu granic, erratum E6)', '(Table 5.1a; release 2 listed in §4.5.2 only four of the five boundaries, erratum E6)'), L(
            '(Tabela 5.1a; wydanie 2 wymieniało w §4.5.2 tylko cztery z pięciu granic, erratum E6). Okno to <span class="m">[<i>s</i>, <i>s</i> + 2<sup>27</sup> − 1]</span>; cztery okna obejmują swoją granicę w środku, a okno przy <span class="m">2<sup>64</sup></span> to <span class="m">[2<sup>64</sup> − 1 − 2<sup>27</sup>, 2<sup>64</sup> − 2]</span> i kończy się tuż pod nią; <span class="m">UINT64_MAX = 2<sup>64</sup> − 1</span> sprawdza osobny test brzegowy (dokładne końce: <code>research/verification/v31_summary.json</code>; wydanie 3 nazywało tę granicę „środkiem” okna, błędnie)',
            '(Table 5.1a; release 2 listed in §4.5.2 only four of the five boundaries, erratum E6). A window is <span class="m">[<i>s</i>, <i>s</i> + 2<sup>27</sup> − 1]</span>; four windows contain their boundary in the middle, while the window at <span class="m">2<sup>64</sup></span> is <span class="m">[2<sup>64</sup> − 1 − 2<sup>27</sup>, 2<sup>64</sup> − 2]</span> and ends just below it; <span class="m">UINT64_MAX = 2<sup>64</sup> − 1</span> is covered by a separate boundary test (exact ends: <code>research/verification/v31_summary.json</code>; release 3 wrongly called this boundary the “centre” of the window)')),
        once('<span class="m"><i>R</i> = <i>C</i>/<i>c</i> ≈ 893</span>', '<span class="m"><i>R</i> = <i>C</i>/<i>c</i> = ' + L('892,4', '892.4') + '</span>'),
        once(L('(wynik cytowany, tryb D)', '(cited result, mode D)'),
             L('(MR7; jego wystarczalność poniżej <span class="m">2<sup>64</sup></span> opiera się na tej samej liście Feitsmy–Galwaya co tryby F i D, Sekcja 5.6)',
               '(MR7; its sufficiency below <span class="m">2<sup>64</sup></span> rests on the same Feitsma–Galway list as modes F and D, Section 5.6)')),
        once(L('— dla liczb specjalnych (Mersenne\'a, Proth\'a, liczb z gładkim <span class="m"><i>n</i> − 1</span>) zawsze, dla losowych liczb o kilkuset bitach zwykle nie;',
               '— for special numbers (Mersenne, Proth, numbers with smooth <span class="m"><i>n</i> − 1</span>) always, for random numbers of several hundred bits usually not;'), L(
            'oraz gdy w ograniczonym budżecie (bazy <span class="m"><i>a</i> = 2, …, 199</span>) znajdzie świadków dla wszystkich pierwszych dzielników rozłożonej części. Niepowodzenie generatora jest <b>wynikiem nierozstrzygającym</b>, nie dowodem złożoności. Wydanie 3 twierdziło, że dla liczb specjalnych (Mersenne\'a, Protha, liczb z gładkim <span class="m"><i>n</i> − 1</span>) certyfikat powstaje „zawsze”; to było fałszywe: Astra podała 565-bitową liczbę pierwszą Protha <span class="m"><i>N</i> = <i>k</i> · 2<sup>288</sup> + 1</span> z całkowicie gładkim <span class="m"><i>N</i> − 1</span>, dla której generator nie wystawia certyfikatu, choć weryfikator przyjmuje certyfikat ze świadkiem 233 [33] (odtworzenie i kontrakt weryfikatora: Sekcja 5.9). Budżetu nie zmieniamy. Dla losowych liczb o kilkuset bitach certyfikat zwykle nie powstaje;',
            'and when, within a bounded budget (bases <span class="m"><i>a</i> = 2, …, 199</span>), it finds witnesses for all prime divisors of the factored part. A failure of the generator is an <b>inconclusive result</b>, not a proof of compositeness. Release 3 claimed that for special numbers (Mersenne, Proth, numbers with smooth <span class="m"><i>n</i> − 1</span>) a certificate is “always” produced; this was false: Astra gave a 565-bit Proth prime <span class="m"><i>N</i> = <i>k</i> · 2<sup>288</sup> + 1</span> with completely smooth <span class="m"><i>N</i> − 1</span> for which the generator issues no certificate, although the verifier accepts a certificate with witness 233 [33] (reproduction and verifier contract: Section 5.9). We do not change the budget. For random numbers of several hundred bits a certificate is usually not produced;')),
        once(L('Wynik zgadza się z niezależnym testem recenzentki.', 'agrees with the reviewer\'s independent test.'), L(
            'Wynik zgadza się z niezależnym testem recenzentki. <i>Wydanie 3.1:</i> Astra zauważyła, że w ostatniej pętli tego skryptu szerokie przechwytywanie wyjątków liczyło awarię jako odrzucenie, a test używał jednej bazy dla wszystkich <span class="m"><i>q</i></span>; skrypt zachowujemy jako historyczny, a kontrakt weryfikatora sprawdzają nowe testy (Sekcja 5.9).',
            'agrees with the reviewer\'s independent test. <i>Release 3.1:</i> Astra noted that in the last loop of this script a broad exception handler counted a crash as a rejection, and that the test used one base for all <span class="m"><i>q</i></span>; we keep the script as historical, and the verifier contract is checked by new tests (Section 5.9).')),
    ]
    # ---- §5a: historical status, Lemma 4.5 mis-citation (review §2 item 3), P2/P2b scope, E6 wording; new §5.9
    E['05b.html'] = [
        once(L('<h1>5a. Weryfikacje wydania 3</h1>', '<h1>5a. Verifications in release 3</h1>'),
             L('<h1>5a. Weryfikacje wydań 3 i 3.1</h1>\n<p><i>Wydanie 3.1:</i> Sekcje 5.6–5.8 opisują weryfikacje wydania 3 i pozostają zapisem historycznym, z poprawkami zakresu oznaczonymi w tekście. Nowe weryfikacje opisuje Sekcja 5.9.</p>',
               '<h1>5a. Verifications in releases 3 and 3.1</h1>\n<p><i>Release 3.1:</i> Sections 5.6–5.8 describe the verifications of release 3 and remain a historical record, with scope corrections marked in the text. The new verifications are described in Section 5.9.</p>')),
        once(L('jest odrzucana przez W2 (Lemat 4.5) albo wcześniej przez W1 (Lemat 4.2)', 'is rejected by W2 (Lemma 4.5) or earlier by W1 (Lemma 4.2)'),
             L('jest odrzucana przez W1 albo W2: gdyby przeszła obie warstwy, byłaby z definicji silną pseudopierwszą bazy 2, a więc — przy kompletnej liście — należałaby do listy (wydanie 3 błędnie powoływało się tu na Lemat 4.5)',
               'is rejected by W1 or W2: if it passed both layers, it would by definition be a base-2 strong pseudoprime and hence — if the list is complete — be on the list (release 3 wrongly cited Lemma 4.5 here)')),
        once(L('KASKADA F i KASKADA D są dokładne dla każdego', 'KASKADA F and KASKADA D are exact for every'),
             L('KASKADA F i KASKADA D w konfiguracji referencyjnej są dokładne dla każdego', 'KASKADA F and KASKADA D in the reference configuration are exact for every')),
        once(L('P2 i P2b (wszystkie liczby nieparzyste złożone w <span class="m">[2<sup>32</sup>, 2<sup>36</sup>)</span>, 0 błędnie przyjętych przez KASKADĘ F)',
               'P2 and P2b (all odd composite numbers in <span class="m">[2<sup>32</sup>, 2<sup>36</sup>)</span>, 0 wrongly accepted by KASKADA F)'), L(
            'P2b (wszystkie nieparzyste liczby złożone w <span class="m">[2<sup>32</sup>, 2<sup>36</sup>)</span>, 0 błędnie przyjętych przez KASKADĘ F), P2 (co szesnasta liczba pierwsza z tego przedziału, bez fałszywych odrzuceń; doprecyzowanie wydania 3.1 — ograniczenie dotyczy drugiego potwierdzenia, nie naszego przebiegu z Sekcji 5.1)',
            'P2b (all odd composite numbers in <span class="m">[2<sup>32</sup>, 2<sup>36</sup>)</span>, 0 wrongly accepted by KASKADA F), P2 (every sixteenth prime of this interval, no false rejections; clarified in release 3.1 — the limitation concerns the second confirmation, not our run of Section 5.1)')),
        once(L('środki okien Tabeli 5.1a', 'the centres of the windows of Table 5.1a'),
             L('granice okien Tabeli 5.1a (w wydaniu 3 skrypt porównywał zakodowane oczekiwane początki; w wydaniu 3.1 odczytuje je z rzeczywistego logu P3)',
               'the bounds of the windows of Table 5.1a (in release 3 the script compared hard-coded expected starts; in release 3.1 it reads them from the actual P3 log)')),
        once('</section>', sec_59(lang) + '\n</section>'),
    ]
    # ---- §6: statistics (review §5), 22.7x, causality (review §6), hardware bullet; Intel §6.6 appended as a new file
    E['06.html'] = [
        once(L('Próg jest konwencją;', 'The margin is a convention;'), L(
            'Przedział percentylowy z ośmiu serii na jednej maszynie opisuje zmienność w obrębie tej sesji pomiarowej; nie mierzy zmienności między dniami ani platformami i nie daje łącznego pokrycia wszystkich porównań (doprecyzowanie wydania 3.1). Próg jest konwencją;',
            'A percentile interval over eight series on one machine describes the variability within that measurement session; it does not measure variability between days or platforms and gives no simultaneous coverage of all comparisons (clarified in release 3.1). The margin is a convention;')),
        once(L('({{b6_gmp50_p64}}×).', '({{b6_gmp50_p64}}×).'), L(
            '({{b6_gmp50_p64}}×). Ta wartość dotyczy jednego parametru, jednej warstwy pomiaru i jednego zbioru; nie uogólniamy jej na całą bibliotekę GMP. Funkcja <code>mpz_probab_prime_p</code> z parametrem 25 lub 50 nie wykonuje na każdym wejściu odpowiednio 25 lub 50 nowych rund Millera–Rabina [24].',
            '({{b6_gmp50_p64}}×). This value concerns one parameter, one measurement layer and one set; we do not generalise it to the GMP library as a whole. The function <code>mpz_probab_prime_p</code> with parameter 25 or 50 does not perform 25 or 50 new Miller–Rabin rounds on every input [24].')),
    ]
    return E

def edits_more(lang):
    L = lambda pl, en: pl if lang == 'pl' else en
    E = {}
    E['06.html'] = [
        once(L('Zmiana kodu FLINT między wersjami jest więc głównym czynnikiem;', 'The change in FLINT\'s code between versions is therefore the main factor;'), L(
            'Na tej maszynie i przy tych flagach zmiana wersji daje więc większy efekt niż sposób budowy, na każdym z ośmiu zbiorów; porównanie pakietu z kompilacją natywną 3.4.0 obejmuje sposób budowy i pakietowania i nie izoluje pojedynczej flagi;',
            'On this machine and with these flags, the change of version therefore has a larger effect than the way of building, on each of the eight sets; the comparison of the package with the native 3.4.0 build covers the way of building and packaging and does not isolate any single flag;')),
        block(L('<b>Sprzęt.</b>', '<b>Hardware.</b>'), '<li>' + L(
            '<b>Sprzęt.</b> Sami nie mieliśmy dostępu do procesora Intel. Zewnętrzna replikacja recenzentki wydania 3 na Intel Xeon (Sekcja 6.6), z FLINT 3.6.0 z pakietu Debiana, dała ten sam kierunek wszystkich 16 median co nasza konfiguracja natywna. Różnice sprzętu, binariów i harnessu nie pozwalają przypisać różnic wartości samemu procesorowi. Do wyjaśnienia rozbieżności między wydaniem 2 a recenzją wystarcza to, że na tej samej maszynie zamiana FLINT 3.4.0 z pakietu na natywnie zbudowany 3.6.0 odwraca ranking, a dopasowane kompilacje przypisują większą część tej zmiany wersji niż sposobowi budowy; nie formułujemy wniosku przyczynowego co do sprzętu.',
            '<b>Hardware.</b> We ourselves had no access to an Intel processor. The external replication by the reviewer of release 3 on an Intel Xeon (Section 6.6), with FLINT 3.6.0 from the Debian package, gave the same direction of all 16 medians as our native configuration. Differences in hardware, binaries and harness do not allow differences in magnitude to be attributed to the processor alone. To explain the disagreement between release 2 and the review it suffices that, on the same machine, replacing packaged FLINT 3.4.0 by natively built 3.6.0 reverses the ranking, and the matched builds attribute the larger part of this change to the version rather than to the way of building; we draw no causal conclusion about hardware.') + '</li>', tag='li'),
        block(L('<b>Odpowiedź.</b>', '<b>Answer.</b>'), '<p>' + L(
            '<b>Odpowiedź.</b> Na naszej maszynie, przy tym samym protokole i tych samych danych, wystarczy zamienić FLINT 3.4.0 z pakietu na natywnie zbudowany 3.6.0, by ranking się odwrócił (KASKADA F przestaje być szybsza na siedmiu zbiorach, a D na dwóch); na losowych liczbach 32-bitowych dodatkowo działa protokół powtarzania danych, a sposób kompilacji ma w zmierzonych konfiguracjach mniejszy wpływ niż wersja. Nie przypisujemy efektu konkretnej zmianie kodu ani flagi i nie badaliśmy sami wpływu sprzętu. Wynik wydania 2 dotyczył jednej, nieaktualnej wersji biblioteki i nie należało go uogólniać. <i>(Sformułowanie zawężone w wydaniu 3.1.)</i>',
            '<b>Answer.</b> On our machine, with the same protocol and the same data, replacing packaged FLINT 3.4.0 by natively built 3.6.0 suffices to reverse the ranking (KASKADA F is no longer faster on seven sets, nor D on two); on random 32-bit numbers the data-reuse protocol acts in addition, and the way of compiling has, in the measured configurations, a smaller effect than the version. We do not attribute the effect to a specific code change or flag, and we did not study the effect of hardware ourselves. The release-2 result concerned one, outdated library version and should not have been generalised. <i>(Wording narrowed in release 3.1.)</i>') + '</p>'),
    ]
    # ---- §7: "always/never", precedence, P2/P2b, Intel, future work (review §1, §3, §6, §7)
    E['07.html'] = [
        once(L('Względem aktualnego FLINT — nigdy w naszych pomiarach.</b>', 'Against the current FLINT — never in our measurements.</b>'),
             L('Względem FLINT 3.6.0 — na żadnym z ośmiu zbiorów w zmierzonych konfiguracjach.</b>', 'Against FLINT 3.6.0 — on none of the eight sets in the measured configurations.</b>')),
        once(L('Dla 64-bitowych testów pierwszości FLINT <code>n_is_prime</code> jest właściwym wyborem tam, gdzie można go użyć.',
               'For 64-bit primality testing, FLINT <code>n_is_prime</code> is the right choice wherever it can be used.'), L(
            'Ten sam kierunek median dała zewnętrzna replikacja na Intel Xeon z pakietem Debiana (Sekcja 6.6). W tych konfiguracjach FLINT <code>n_is_prime</code> jest szybszym wyborem; nie twierdzimy, że tak jest na każdej platformie i przy każdym sposobie budowy.',
            'The external replication on an Intel Xeon with the Debian package gave the same direction of the medians (Section 6.6). In these configurations FLINT <code>n_is_prime</code> is the faster choice; we do not claim that this holds on every platform and for every build.')),
        once(L('Względem GMP i PARI — zawsze, ale to porównanie nie mierzy jakości algorytmu.</b>', 'Against GMP and PARI — always, but this comparison does not measure the algorithm\'s quality.</b>'),
             L('Względem GMP i PARI — na wszystkich ośmiu zbiorach w naszych konfiguracjach, ale to porównanie nie mierzy jakości algorytmu.</b>', 'Against GMP and PARI — on all eight sets in our configurations, but this comparison does not measure the algorithm\'s quality.</b>')),
        once(L('(Sekcja 6.3).</li>', '(Section 6.3).</li>'),
             L('(Sekcja 6.3). Górna wartość dotyczy GMP z <code>reps</code> = 50 na liczbach pierwszych 64-bitowych i nie charakteryzuje całej biblioteki.</li>',
               '(Section 6.3). The upper value concerns GMP with <code>reps</code> = 50 on 64-bit primes and does not characterise the library as a whole.</li>')),
        once(L('<tr><td>reguła kosztowa głębokości sita (Tw. 4.3)</td><td>nasze (w tej postaci)</td><td>zasada „dzielenie próbne do progu kosztowego” jest praktyką; dokładnego sformułowania nie znaleźliśmy.</td></tr>',
               '<tr><td>cost rule for the sieve depth (Thm 4.3)</td><td>ours (in this form)</td><td>the principle “trial division up to a cost threshold” is common practice; we have not found the exact formulation.</td></tr>'), L(
            '<tr><td>reguła progu kosztowego głębokości sita (Tw. 4.3)</td><td>znane (reguła); nasze: ścisłe wyprowadzenie w modelu, wariant mieszany, kalibracja</td><td>optimum <span class="m"><i>B</i> ≈ <i>E</i>/<i>D</i></span>: Maurer [30], HAC, uwaga 4.45 [31]. Wydania 1–3 tego nie cytowały i przypisywały sobie regułę „w tej postaci” (recenzja wydania 3).</td></tr>',
            '<tr><td>cost-threshold rule for the sieve depth (Thm 4.3)</td><td>known (rule); ours: exact derivation in the model, mixed variant, calibration</td><td>optimum <span class="m"><i>B</i> ≈ <i>E</i>/<i>D</i></span>: Maurer [30], HAC, Note 4.45 [31]. Releases 1–3 did not cite this and claimed the rule “in this form” (review of release 3).</td></tr>')),
        once(L('niezależnie potwierdzone przez recenzentkę (P2b) [28].', 'independently confirmed by the reviewer (P2b) [28].'),
             L('niezależnie potwierdzone przez recenzentkę wydania 2: P2b — wszystkie nieparzyste złożone, P2 — co szesnasta pierwsza [28].',
               'independently confirmed by the reviewer of release 2: P2b — all odd composites, P2 — every sixteenth prime [28].')),
        once(L('nie nowym faktem matematycznym.</td></tr>', 'not a new mathematical fact.</td></tr>'), L(
            'nie nowym faktem matematycznym. Wydanie 3.1 powtórzyło skan poprawionym skanerem. Skan całej kaskady nie dowodzi sam skuteczności siedmiu baz; to wykazał osobny przebieg MR7 recenzentki [33].</td></tr>\n<tr><td>zewnętrzna replikacja pomiarów F, D i FLINT 3.6.0 na Intel Xeon</td><td>cudzy wynik (recenzentka wydania 3)</td><td>ten sam kierunek 16 median; inna platforma, binarium i harness (Sekcja 6.6) [33].</td></tr>',
            'not a new mathematical fact. Release 3.1 repeated the scan with a corrected scanner. A scan of the whole cascade does not by itself prove the effectiveness of the seven bases; that was shown by the reviewer\'s separate MR7 run [33].</td></tr>\n<tr><td>external replication of the F, D and FLINT 3.6.0 measurements on an Intel Xeon</td><td>third-party result (reviewer of release 3)</td><td>same direction of the 16 medians; different platform, binary and harness (Section 6.6) [33].</td></tr>')),
        once(L('klasyczne kryterium; implementacja własna, test sabotażu (Sekcja 5.5).', 'classical criterion; own implementation, sabotage test (Section 5.5).'),
             L('klasyczne kryterium; implementacja własna; generator z ograniczonym budżetem świadków (niepowodzenie nierozstrzygające), weryfikator z jawnym schematem (Sekcje 5.5, 5.9).',
               'classical criterion; own implementation; generator with a bounded witness budget (failure is inconclusive), verifier with an explicit schema (Sections 5.5, 5.9).')),
        once(L('sformułowanie reguły kosztowej (Tw. 4.3)', 'the formulation of the cost rule (Thm 4.3)'),
             L('ścisłe wyprowadzenie i kalibracja znanej reguły progu kosztowego (Tw. 4.3; [30, 31])', 'an exact derivation and calibration of the known cost-threshold rule (Thm 4.3; [30, 31])')),
        once(L('żaden skończony zbiór reguł cyfrowych nie rozstrzyga pierwszości.', 'no finite set of digit rules decides primality.'),
             L('ani skończony zbiór reguł podzielności, ani automat skończony nie rozstrzyga pierwszości liczb dowolnej długości.', 'neither a finite set of divisibility rules nor a finite automaton decides primality for numbers of arbitrary length.')),
        once(L('reguła kosztowa głębokości sita (Tw. 4.3) jest przenośna na inne implementacje;', 'the cost rule for the sieve depth (Thm 4.3) is transferable to other implementations;'),
             L('ścisła postać znanej reguły progu (Tw. 4.3) i procedura jej kalibracji są przenośne na inne implementacje;', 'the exact form of the known threshold rule (Thm 4.3) and the procedure for calibrating it are transferable to other implementations;')),
        block(L('Najcenniejsze następne kroki', 'The most valuable next steps'), '<p>' + L(
            'Część kroków wskazanych w wydaniu 3 wykonano: porównanie FLINT 3.4.0 i 3.6.0 przy identycznych flagach (Sekcja 6.5) oraz zewnętrzną replikację F, D i FLINT na Intel Xeon (Sekcja 6.6). Otwarte pozostają: pomiar na architekturze ARM i na kilku maszynach z tym samym harnessem; odczyt liczników sprzętowych (chybione predykcje rozgałęzień, chybienia pamięci podręcznej) w eksperymencie z Sekcji 6.4; pomiar pośrednich wersji FLINT (np. 3.5.0) przy tych samych flagach, aby zawęzić, w którym wydaniu nastąpiła zmiana; pomiar kontrolny interfejsu wydania 3.1; ludzka recenzja ekspercka wydania 3.1 oraz systematyczna kwerenda literatury, której nie przeprowadziliśmy.',
            'Some of the steps named in release 3 have been done: the comparison of FLINT 3.4.0 and 3.6.0 with identical flags (Section 6.5) and the external replication of F, D and FLINT on an Intel Xeon (Section 6.6). Still open: a measurement on the ARM architecture and on several machines with the same harness; reading hardware counters (branch mispredictions, cache misses) in the experiment of Section 6.4; measuring intermediate FLINT versions (e.g. 3.5.0) with the same flags to narrow down in which release the change occurred; a control measurement of the release-3.1 interface; an expert human review of release 3.1 and a systematic literature search, which we did not carry out.') + '</p>'),
    ]
    # ---- §8: threats, imprint, roles (review §8, A15-A17)
    E['08.html'] = [
        once(L('<h2>8.1. Zagrożenia dla ważności wyników wydania 3</h2>', '<h2>8.1. Threats to the validity of the release-3 results</h2>'),
             L('<h2>8.1. Zagrożenia dla ważności wyników wydań 3 i 3.1</h2>', '<h2>8.1. Threats to the validity of the results of releases 3 and 3.1</h2>')),
        block(L('<b>Jedna maszyna.</b>', '<b>One machine.</b>'), '<li>' + L(
            '<b>Jedna maszyna zespołu.</b> Wszystkie nasze pomiary czasu wykonano na jednym procesorze (AMD Ryzen 5 5600H, Zen 3) w jednym systemie. Recenzentka wydania 3 zmierzyła F, D i FLINT 3.6.0 na Intel Xeon (Sekcja 6.6); to jedna dodatkowa konfiguracja, różniąca się jednocześnie sprzętem, binarium i harnessem, więc nie rozdziela wpływu architektury.',
            '<b>One team machine.</b> All our timing measurements were made on a single processor (AMD Ryzen 5 5600H, Zen 3) under a single system. The reviewer of release 3 measured F, D and FLINT 3.6.0 on an Intel Xeon (Section 6.6); that is one additional configuration, differing at once in hardware, binary and harness, so it does not separate the effect of the architecture.') + '</li>', tag='li'),
        once(L('<li><b>Recenzja.</b>', '<li><b>Review.</b>'), L(
            '<li><b>Konfiguracja i interfejs.</b> Gwarancje F i D dotyczą wyłącznie konfiguracji referencyjnej (Def. 4.1). Czasy z Sekcji 6 i 6.6 zmierzono dla ścieżki wywołania wydania 3; interfejs wydania 3.1 dodaje kontrolę stanu, której nie mierzyliśmy, więc nie przypisujemy mu tych czasów.</li>\n<li><b>Recenzja.</b>',
            '<li><b>Configuration and interface.</b> The guarantees of F and D concern the reference configuration only (Def. 4.1). The times of Sections 6 and 6.6 were measured for the release-3 call path; the release-3.1 interface adds a state check that we did not measure, so we do not attribute these times to it.</li>\n<li><b>Review.</b>')),
        block(L('Wydanie 3 jest odpowiedzią na jedną recenzję', 'Release 3 is a response to a single review'), '<li>' + L(
            '<b>Recenzja.</b> Wydanie 3 odpowiadało na recenzję wydania 2, a wydanie 3.1 na recenzję wydania 3 (Astra). Wydanie 3.1 przeszło wzajemną kontrolę dwóch agentów AI; nie zostało ponownie ocenione przez recenzentkę ani przez niezależnego eksperta-człowieka, a wzajemna kontrola agentów nie jest recenzją naukową. Nie przeprowadziliśmy systematycznej kwerendy literatury.',
            '<b>Review.</b> Release 3 responded to the review of release 2, and release 3.1 to the review of release 3 (Astra). Release 3.1 has undergone mutual checking by two AI agents; it has not been re-assessed by the reviewer or by an independent human expert, and mutual checking by agents is not a scientific review. We did not carry out a systematic literature search.') + '</li>', tag='li'),
        once(L('Praca powstała w ramach projektu Rude Observatory.', 'The work was produced within the Rude Observatory project.'), L(
            'Wydanie 3.1 przygotowano pod szyldem Rude Studio. Wydania 1–3 nosiły w wersjach roboczych nazwę Rude Observatory, która oznacza odrębny projekt astronomiczny; dokumenty historyczne pozostawiamy bez zmian.',
            'Release 3.1 was prepared under the Rude Studio imprint. Releases 1–3 carried, in their working versions, the name Rude Observatory, which denotes a separate astronomical project; we leave the historical documents unchanged.')),
        once(L('<caption>Tabela 8.1. Kto co zrobił w wydaniach 1–3.</caption>', '<caption>Table 8.1. Who did what in releases 1–3.</caption>'),
             L('<caption>Tabela 8.1. Kto co zrobił w wydaniach 1–3.1.</caption>', '<caption>Table 8.1. Who did what in releases 1–3.1.</caption>')),
        once(L('<tr><td>recenzentka</td><td>recenzja wydania 2,', '<tr><td>the reviewer</td><td>review of release 2,'),
             L('<tr><td>recenzentka wydania 2</td><td>recenzja wydania 2,', '<tr><td>the reviewer of release 2</td><td>review of release 2,')),
        once(L('<tr><td>Runy w wydaniach 1–2</td>', '<tr><td>the Runas in releases 1–2</td>'), L(
            '<tr><td>Astra, recenzentka wydania 3</td><td>recenzja wydania 3 (MAJOR REVISION) z pakietem odtworzeniowym: kontrprzykłady 390 937, 514 447 i 565-bitowej liczby Protha, przebieg czystego MR7, pełne skany, analiza statystyczna, replikacja pomiarów na Intel Xeon [33]. Jej wyniki traktujemy jako cudze wyniki obliczeniowe.</td></tr>\n<tr><td>Runa (Claude), wydanie 3.1</td><td>analiza recenzji Astry, poprawki matematyczne i literaturowe obu wersji publikacji, niezależna reanaliza replikacji Intel, samodzielny wydruk PDF i kontrola zgodności PL/EN, odpowiedź na recenzję, dokumentacja pakietu; recenzja pracy drugiej Runy.</td></tr>\n<tr><td>Runa (Codex), wydanie 3.1</td><td>bezpieczne API i testy regresji, kontrakt i testy certyfikatów, poprawiony skaner z pełnym przebiegiem i testami negatywnymi, odczyt granic okien z logów, instrukcja odtworzenia; recenzja pracy drugiej Runy.</td></tr>\n<tr><td>Runy w wydaniach 1–2</td>',
            '<tr><td>Astra, reviewer of release 3</td><td>review of release 3 (MAJOR REVISION) with a reproduction package: the counterexamples 390,937, 514,447 and a 565-bit Proth number, a pure MR7 run, full scans, statistical analysis, replication of the measurements on an Intel Xeon [33]. We treat her results as third-party computational results.</td></tr>\n<tr><td>Runa (Claude), release 3.1</td><td>analysis of Astra\'s review, mathematical and bibliographic corrections of both versions of the publication, independent re-analysis of the Intel replication, standalone PDF printing and PL/EN consistency checks, response to the review, package documentation; review of the other Runa\'s work.</td></tr>\n<tr><td>Runa (Codex), release 3.1</td><td>safe API and regression tests, certificate contract and tests, corrected scanner with a full run and negative tests, reading window bounds from logs, reproduction instructions; review of the other Runa\'s work.</td></tr>\n<tr><td>the Runas in releases 1–2</td>')),
    ]
    # ---- Appendix A.2 paths (review §7), Appendix B English link (review §8 "Drobne")
    E['a1.html'] = [
        once(L('Materiały towarzyszące leżą w katalogu <code>supplement/</code> obok publikacji (<code>paper.pdf</code>, <code>paper.html</code>);',
               'The accompanying materials are located in the <code>supplement/</code> directory next to the publication (<code>paper.pdf</code>, <code>paper.html</code>);'), L(
            '<i>Wydanie 3.1:</i> ten dodatek opisuje suplement wydań 1–2, zachowany w pakiecie jako <code>history/v2/supplement/</code>; polecenia z tabeli i listingu uruchamia się w kopii tego katalogu poza pakietem (listing niżej) i odtwarzają one wyniki historyczne. Aktualny kod jest w <code>src/</code>, nowe dowody i pomiary w <code>research/</code>, a kompletną instrukcję odtworzenia wydań 3 i 3.1 zawiera <code>REPRODUCE.md</code>. Materiały towarzyszące wydania 2 leżały w katalogu <code>supplement/</code> obok publikacji;',
            '<i>Release 3.1:</i> this appendix describes the supplement of releases 1–2, preserved in the package as <code>history/v2/supplement/</code>; the commands of the table and listing are run in a copy of that directory outside the package (listing below) and reproduce historical results. The current code is in <code>src/</code>, new evidence and measurements in <code>research/</code>, and <code>REPRODUCE.md</code> contains the complete reproduction instructions for releases 3 and 3.1. The accompanying materials of release 2 were located in the <code>supplement/</code> directory next to the publication;')),
    ]
    E['b1.html'] = [once(L('<td>§5.2 uzupełniony o piątą granicę.</td>', '<td>§5.2 supplemented with the fifth boundary.</td>'), L(
        '<td>§5.2 uzupełniony o piątą granicę. <i>Sprostowanie w wydaniu 3.1 (recenzja Astry): wymienione wartości to granice, a nie środki okien; cztery okna obejmują granicę w środku, a okno przy <span class="m">2<sup>64</sup></span> to <span class="m">[2<sup>64</sup> − 1 − 2<sup>27</sup>, 2<sup>64</sup> − 2]</span> (§5.2).</i></td>',
        '<td>§5.2 supplemented with the fifth boundary. <i>Correction in release 3.1 (Astra\'s review): the values listed are boundaries, not window centres; four windows contain their boundary in the middle, while the window at <span class="m">2<sup>64</sup></span> is <span class="m">[2<sup>64</sup> − 1 − 2<sup>27</sup>, 2<sup>64</sup> − 2]</span> (§5.2).</i></td>'))]
    # ---- independent release review of 3.1, round 1 (exchange/RELEASE_REVIEW.md)
    # RR-002: the F/D scan tests the whole mode D; sufficiency of the seven bases alone = Astra's pure-MR7 run
    E.setdefault('04.html', []).append(once(L(
        'Ich wystarczalność dla <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> wynika z tej samej listy Feitsmy–Galwaya; w wydaniu 3 sprawdziliśmy ją sami, uruchamiając KASKADĘ D na całej liście (Sekcja 5.6).',
        'Their sufficiency for <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> follows from the same Feitsma–Galway list; in release 3 we verified it ourselves by running KASKADA D on the entire list (Section 5.6).'), L(
        'Ich wystarczalność dla <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> wynika z tej samej listy Feitsmy–Galwaya. Nasz skan KASKADY D na całej liście (Sekcje 5.6 i 5.9) nie przyjął żadnej jej liczby, lecz sprawdza cały tryb, a nie same bazy: część liczb odrzucają wcześniej W1, tablica <span class="m"><i>T</i></span> lub test kwadratu. Wystarczalność samych siedmiu baz dla liczb z listy wykazał osobny przebieg czystego MR7 recenzentki wydania 3 (31 894 014 → 0 liczb) [33]; nie powtarzaliśmy go.',
        'Their sufficiency for <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> follows from the same Feitsma–Galway list. Our scan of KASKADA D on the entire list (Sections 5.6 and 5.9) accepted none of its numbers, but it tests the whole mode, not the bases alone: W1, the table <span class="m"><i>T</i></span> or the square test reject some numbers earlier. The sufficiency of the seven bases alone for the numbers of the list was shown by a separate pure-MR7 run of the reviewer of release 3 (31,894,014 → 0 numbers) [33]; we did not repeat it.')))
    # RR-005: the release-1 evidence files of Section 3 live in the preserved release-2 supplement
    for f in ('patterns', 'limbs'):
        E.setdefault('03.html', []).append(once(f'<code>qa/evidence/{f}.txt</code>', f'<code>history/v2/supplement/qa/evidence/v1/{f}.txt</code>'))
    E['03.html'].append(once('<code>work/exp/patterns.py</code>', '<code>history/v2/supplement/work/exp/patterns.py</code>'))
    E['b1.html'].append(once('<code>raw/*/versions.log</code>', '<code>research/benchmark/raw/*/versions.log</code>'))
    # RR-004: Appendix A.2 commands must not write into the delivered package -> run them in an external copy
    E['a1.html'].append(block('work/bin/primelab selftest', L(
        '<p><i>Wydanie 3.1:</i> polecenia z listingu tworzą binaria, pobrane pakiety i wyniki (a <code>verify 32</code> nadpisuje <code>work/exp/exc32.bin</code>), dlatego uruchamia się je w kopii suplementu poza pakietem; dostarczony katalog <code>history/v2/supplement/</code> pozostaje niezmieniony. Cały listing wkleja się z korzenia pakietu: pierwsze wiersze tworzą kopię i katalog podręczny zależności, a podpowłoka z <code>set -eu</code> przerywa wykonanie, jeśli kopia lub zmiana katalogu się nie powiedzie.</p>\n' + '<pre class="code">' + '# wydanie 3.1: wkleic z korzenia pakietu; dalej praca\n# odbywa sie w kopii suplementu poza pakietem\n( set -eu\nW=$(mktemp -d)\ncp -r history/v2/supplement "$W/supplement"\ncd "$W/supplement"\nexport KASKADA_CACHE_DIR="$W/deps" PYTHONDONTWRITEBYTECODE=1\n# kod KASKADY i dowody obliczeniowe (wydanie 1)\nmkdir -p work/bin\ngcc -O2 -march=native -fopenmp -o work/bin/primelab \\\n    work/src/primelab.c -lm\n# zgodnosc testow z dzieleniem probnym, n &lt; 3e6\nwork/bin/primelab selftest\n# wyczerpujaco do 2^32 (tworzy T) i do 2^36\nwork/bin/primelab verify 32 work/exp/exc32.bin\nwork/bin/primelab verify 36 work/exp/exc32_chk.bin\nwork/bin/primelab scan64          # kontrole krzyzowe 64-bit\nwork/bin/primelab bench 200000    # Tabela 5.2 (wydanie 1)\nwork/bin/primelab depth 200000    # Tabela 5.3, kalibracja\npython3 -B work/src/pocklington.py   # certyfikaty\n# porownanie z bibliotekami (wydanie 2): reproduce.sh\n# sam wywoluje fetch_deps.sh (pobranie, SHA-256, bez\n# instalacji); --out nie nadpisuje wynikow referencyjnych\nsh work/bench/reproduce.sh --out qa/evidence/benchmark-local\npython3 -B work/src/mk06.py   # tabele i wykresy Sekcji 6\necho "kopia robocza: $W" )' + '</pre>',
        '<p><i>Release 3.1:</i> the commands of the listing create binaries, downloaded packages and results (and <code>verify 32</code> overwrites <code>work/exp/exc32.bin</code>), so they are run in a copy of the supplement outside the package; the delivered directory <code>history/v2/supplement/</code> stays unchanged. The whole listing is pasted from the package root: its first lines create the copy and the dependency cache directory, and the subshell with <code>set -eu</code> stops execution if the copy or the change of directory fails.</p>\n' + '<pre class="code">' + '# release 3.1: paste from the package root; the work\n# happens in a copy of the supplement outside the package\n( set -eu\nW=$(mktemp -d)\ncp -r history/v2/supplement "$W/supplement"\ncd "$W/supplement"\nexport KASKADA_CACHE_DIR="$W/deps" PYTHONDONTWRITEBYTECODE=1\n# KASKADA code and computational proofs (release 1)\nmkdir -p work/bin\ngcc -O2 -march=native -fopenmp -o work/bin/primelab \\\n    work/src/primelab.c -lm\n# agreement of the tests with trial division, n &lt; 3e6\nwork/bin/primelab selftest\n# exhaustive up to 2^32 (creates T) and up to 2^36\nwork/bin/primelab verify 32 work/exp/exc32.bin\nwork/bin/primelab verify 36 work/exp/exc32_chk.bin\nwork/bin/primelab scan64          # 64-bit cross-checks\nwork/bin/primelab bench 200000    # Table 5.2 (release 1)\nwork/bin/primelab depth 200000    # Table 5.3, calibration\npython3 -B work/src/pocklington.py   # certificates\n# comparison with libraries (release 2): reproduce.sh\n# itself runs fetch_deps.sh (download, SHA-256, no\n# installation); --out keeps the reference results intact\nsh work/bench/reproduce.sh --out qa/evidence/benchmark-local\npython3 -B work/src/mk06.py   # tables and charts of Section 6\necho "working copy: $W" )' + '</pre>'), tag='pre'))
    # ---- independent release review of 3.1, round 2 (exchange/RELEASE_REVIEW.md)
    # RR-004: the Section 5 reproduction command must also run in a copy outside the package
    E.setdefault('05.html', []).append(once(L(
        'Odtworzenie: <code>work/run_all_verification.sh</code> (ok. 20 min), <code>primelab bench</code>, <code>primelab depth</code>.</p>',
        'Reproduction: <code>work/run_all_verification.sh</code> (approx. 20 min), <code>primelab bench</code>, <code>primelab depth</code>.</p>'), L(
        'Odtworzenie: <code>work/run_all_verification.sh</code> (ok. 20 min), <code>primelab bench</code>, <code>primelab depth</code>. <i>Wydanie 3.1:</i> skrypt kompiluje <code>work/bin/primelab</code>, nadpisuje <code>work/exp/exc32.bin</code> i pliki w <code>qa/evidence/</code>, dlatego — jak listing A.2 — uruchamia się go w kopii suplementu poza pakietem; poniższe polecenia wkleja się z korzenia pakietu, a dostarczony katalog <code>history/v2/supplement/</code> pozostaje niezmieniony.</p>',
        'Reproduction: <code>work/run_all_verification.sh</code> (approx. 20 min), <code>primelab bench</code>, <code>primelab depth</code>. <i>Release 3.1:</i> the script compiles <code>work/bin/primelab</code> and overwrites <code>work/exp/exc32.bin</code> and files in <code>qa/evidence/</code>, so — like listing A.2 — it is run in a copy of the supplement outside the package; the commands below are pasted from the package root, and the delivered directory <code>history/v2/supplement/</code> stays unchanged.</p>')
        + '\n<pre class="code">' + L(
        '# wydanie 3.1: wkleic z korzenia pakietu; praca w kopii\n',
        '# release 3.1: paste from the package root; work in a copy\n') +
        '( set -eu\nW=$(mktemp -d)\ncp -r history/v2/supplement "$W/supplement"\ncd "$W/supplement"\n'
        'export PYTHONDONTWRITEBYTECODE=1\nsh work/run_all_verification.sh\n'
        + L('echo "kopia robocza: $W" )', 'echo "working copy: $W" )') + '</pre>'))
    # RR-006: run B compares only odd inputs with the sieve; even ones are covered by W0
    E.setdefault('05.html', []).append(once(L(
        'na wszystkich 64 424 509 440 liczbach z przedziału <span class="m">[2<sup>32</sup>, 2<sup>36</sup>)</span></i>.',
        'on all 64,424,509,440 numbers in the interval <span class="m">[2<sup>32</sup>, 2<sup>36</sup>)</span></i>.'), L(
        'na wszystkich 32 212 254 720 liczbach nieparzystych z przedziału <span class="m">[2<sup>32</sup>, 2<sup>36</sup>)</span></i>; pozostałe 32 212 254 720 liczb parzystych nie były porównywane z sitem — rozstrzyga je gałąź W0 (akapit przed tabelą), więc wniosek obejmuje wszystkie 64 424 509 440 liczb przedziału. <i>(Sprostowanie w wydaniu 3.1: wydania 1–3 podawały, że z sitem porównano wszystkie 64 424 509 440 liczb.)</i>',
        'on all 32,212,254,720 odd numbers in the interval <span class="m">[2<sup>32</sup>, 2<sup>36</sup>)</span></i>; the remaining 32,212,254,720 even numbers were not compared with the sieve — they are decided by the W0 branch (paragraph before the table), so the conclusion covers all 64,424,509,440 numbers of the interval. <i>(Correction in release 3.1: releases 1–3 stated that all 64,424,509,440 numbers were compared with the sieve.)</i>')))
    # RR-007: one-sided guarantees hold for the divisibility rules of 3.1-3.4 under a stated condition, not for every automaton
    E.setdefault('03.html', []).append(once(L(
        'Wzorce cyfrowe mogą pełnić tylko rolę <i>taniego, bezbłędnego prefiltra</i>: odrzucają tylko liczby złożone, nigdy pierwsze, ale pewności o pierwszości nigdy nie dają.',
        'Digit patterns can serve only as a <i>cheap, error-free prefilter</i>: they reject only composite numbers, never primes, but they never give certainty of primality.'), L(
        'Dla dowolnego automatu skończonego wynika z niego tylko tyle, że nie rozpoznaje on dokładnie wszystkich liczb pierwszych: odrzuca jakąś liczbę pierwszą albo przyjmuje jakąś złożoną. Taki automat może poprawnie rozstrzygać część wejść, ale ogólnej gwarancji jednostronnej nie ma (np. trzystanowy automat, który przyjmuje wyłącznie zapis „2”, odrzuca liczbę pierwszą 3). Taką gwarancję mają reguły podzielności z Sekcji 3.1–3.4 i ich kombinacje, pod warunkiem że <span class="m"><i>n</i> ≥ 2</span> i <span class="m"><i>n</i></span> nie jest samą liczbą pierwszą <span class="m"><i>p</i></span> sprawdzanej reguły (np. <span class="m"><i>n</i> &gt; 5</span> w Tw. 3.1; w kaskadzie: <span class="m"><i>n</i> &gt; <i>y</i></span> dla reguł do <span class="m"><i>y</i></span>): odrzucona liczba ma wtedy właściwy dzielnik, więc jest złożona, i żadna liczba pierwsza nie zostaje odrzucona. Takie reguły mogą więc pełnić rolę <i>taniego, bezbłędnego prefiltra</i>; przejście reguł dla wszystkich liczb pierwszych <span class="m">≤ <i>y</i></span> wystarcza do dowodu pierwszości, gdy <span class="m"><i>y</i> &lt; <i>n</i> &lt; <i>y</i><sup>2</sup></span> (dzielenie próbne), ale żaden ustalony zestaw takich reguł nie dowodzi pierwszości liczb dowolnej wielkości (Tw. 3.8). <i>(Doprecyzowanie w wydaniu 3.1: wydania 2–3 przypisywały tę własność wszystkim wzorcom.)</i>',
        'For an arbitrary finite automaton it implies only that the automaton does not recognise exactly all primes: it rejects some prime or accepts some composite. Such an automaton may decide some inputs correctly, but there is no general one-sided guarantee (e.g. a three-state automaton accepting only the representation “2” rejects the prime 3). The divisibility rules of Sections 3.1–3.4 and their combinations do have such a guarantee, provided that <span class="m"><i>n</i> ≥ 2</span> and <span class="m"><i>n</i></span> is not the prime <span class="m"><i>p</i></span> of the rule itself (e.g. <span class="m"><i>n</i> &gt; 5</span> in Thm 3.1; in a cascade: <span class="m"><i>n</i> &gt; <i>y</i></span> for rules up to <span class="m"><i>y</i></span>): a rejected number then has a proper divisor, so it is composite, and no prime is rejected. Such rules can therefore serve as a <i>cheap, error-free prefilter</i>; passing the rules for all primes <span class="m">≤ <i>y</i></span> suffices to prove primality when <span class="m"><i>y</i> &lt; <i>n</i> &lt; <i>y</i><sup>2</sup></span> (trial division), but no fixed set of such rules proves primality of numbers of arbitrary size (Thm 3.8). <i>(Clarification in release 3.1: releases 2–3 attributed this property to all patterns.)</i>')))
    E.setdefault('04.html', []).append(once(L('Sekcja 3 pokazała, że wzorce cyfrowe są tanie, ale nigdy nie rozstrzygają.', 'Section 3 showed that digit patterns are cheap but never decisive.'),
        L('Sekcja 3 pokazała, jak tanio odrzucać część liczb złożonych za pomocą reguł podzielności, i że żaden ich ustalony zestaw nie rozstrzyga pierwszości liczb dowolnej wielkości.',
          'Section 3 showed how divisibility rules can cheaply reject some composites, and that no fixed set of them decides primality of numbers of arbitrary size.')))
    # RR-008: the GMP/PARI range of the abstract and Section 7.1 covers both AMD configurations (dist minimum 1.41)
    for f in ('00_title.html', '07.html'):
        E.setdefault(f, []).append(once('{{b6_F_other_min}}–{{b6_F_other_max}}', '{{b31_F_other_all_min}}–{{b31_F_other_all_max}}'))
    E.setdefault('07.html', []).append(once(L('na wszystkich ośmiu zbiorach w naszych konfiguracjach,', 'on all eight sets in our configurations,'),
                             L('na wszystkich ośmiu zbiorach w obu konfiguracjach AMD (natywnej i dystrybucyjnej),', 'on all eight sets in both AMD configurations (native and distribution),')))
    E.setdefault('06.html', []).append(once(L('{{b6_F_other_min}}–{{b6_F_other_max}}× (Tabela 6.4)', '{{b6_F_other_min}}–{{b6_F_other_max}}× (Table 6.4)'), L(
        '{{b6_F_other_min}}–{{b6_F_other_max}}× w konfiguracji natywnej (Tabela 6.4; w dystrybucyjnej {{b31_F_other_dist_min}}–{{b31_F_other_dist_max}}×)',
        '{{b6_F_other_min}}–{{b6_F_other_max}}× in the native configuration (Table 6.4; in the distribution configuration {{b31_F_other_dist_min}}–{{b31_F_other_dist_max}}×)')))
    # RR-009: numbers >= 2^64 are outside KASKADA's domain; BPSW and certificates there come from pocklington.py
    E.setdefault('05.html', []).append(once(L(
        'Dla liczb większych niż <span class="m">2<sup>64</sup></span> KASKADA F daje wynik „prawdopodobnie pierwsza”. Jeśli wymagana jest pewność, program <code>work/src/pocklington.py</code> próbuje',
        'For numbers larger than <span class="m">2<sup>64</sup></span> KASKADA F gives the result “probably prime”. If certainty is required, the program <code>work/src/pocklington.py</code> tries'), L(
        'KASKADA (tryby F i D) przyjmuje wyłącznie <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> (typ <code>uint64_t</code>; przykładowy program z <code>src/</code> odrzuca większe wejścia kodem 2). Liczby <span class="m"><i>n</i> ≥ 2<sup>64</sup></span> obsługuje osobny program dowolnej precyzji <code>work/src/pocklington.py</code> (tabela niżej; bieżąca wersja: <code>src/pocklington.py</code> w korzeniu pakietu, Sekcja 5.9): jeśli <span class="m"><i>n</i></span> przejdzie jego test BPSW (ta sama para co w trybie F: silny test bazy 2 i extra-strong Lucas), wynik brzmi „prawdopodobnie pierwsza”, a jeśli wymagana jest pewność, program próbuje',
        'KASKADA (modes F and D) accepts only <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> (type <code>uint64_t</code>; the example program in <code>src/</code> rejects larger inputs with code 2). Numbers <span class="m"><i>n</i> ≥ 2<sup>64</sup></span> are handled by a separate arbitrary-precision program, <code>work/src/pocklington.py</code> (table below; current version: <code>src/pocklington.py</code> at the package root, Section 5.9): if <span class="m"><i>n</i></span> passes its BPSW test (the same pair as mode F: the base-2 strong test and extra-strong Lucas), the result is “probably prime”, and if certainty is required, the program tries')))
    if lang == 'en':
        E['b1.html'].append(once('<code>review/RESPONSE.pl.md</code>', '<code>review/RESPONSE.en.md</code>'))
    return E

def refs_edit(lang):
    def f(s, w):
        i = s.rfind('</li>'); assert i > 0 and s.count('<li') == 29, f'{w}: expected 29 references'
        new = ''.join(f'\n<li>{r}</li>' for r in REFS_NEW[lang])
        return s[:i + 5] + new + s[i + 5:]
    return f

def merge(*dicts):
    out = {}
    for d in dicts:
        for k, v in d.items(): out.setdefault(k, []).extend(v)
    return out

NB = re.compile(r'(?<=\d) (?=\d{3}(?!\d))')
def main():
    F = load_facts()
    for lang in ('pl', 'en'):
        E = merge(edits(lang), {'04.html': edits_04(lang)}, edits_rest(lang), edits_more(lang),
                  {'refs.html': [refs_edit(lang)]})
        out = OUT / lang
        if out.exists(): shutil.rmtree(out)
        out.mkdir(parents=True)
        for p in sorted((SRC / lang).iterdir()):
            s = p.read_text()
            if p.name in E: s = apply(s, E.pop(p.name), f'{lang}/{p.name}')
            (out / p.name).write_text(s)
        assert not E, f'edits for missing files: {list(E)}'
        # RR-008 (round 2): GMP/PARI range over both AMD configurations, from the same results.json as mk06v3
        res = json.loads((PROD / 'research/benchmark/results.json').read_text())
        oth = {c: [res['configs'][c]['datasets'][d]['library_over_kaskada'][m]['kernel']['F']['median']
                   for d in SETS for m in ('GMP25', 'GMP50', 'PARI_pseudo', 'PARI_prime')] for c in ('native', 'dist')}
        assert min(oth['dist']) < min(oth['native']) and min(oth['dist']) > 1.2
        fj = json.loads((out / 'facts.json').read_text())
        fj.update({'b31_F_other_all_min': num(min(oth['native'] + oth['dist']), lang, 2),
                   'b31_F_other_all_max': num(max(oth['native'] + oth['dist']), lang, 1),
                   'b31_F_other_dist_min': num(min(oth['dist']), lang, 2), 'b31_F_other_dist_max': num(max(oth['dist']), lang, 1)})
        (out / 'facts.json').write_text(json.dumps(fj, ensure_ascii=False, indent=1) + '\n')
        (out / '06b.html').write_text(sec_intel(lang, F))
        (out / 'c1.html').write_text(appendix_c(lang))
        if lang == 'pl':      # Polish digit groups: no-break space, as in the release-3 sources
            for p in out.glob('*.html'):
                t = p.read_text(); p.write_text(NB.sub(' ', t) if p.name in ('00_title.html', '04.html', '05b.html', '06b.html', '08.html', 'c1.html') else t)
        print('ok', lang, len(list(out.iterdir())), 'files')

if __name__ == '__main__':
    main()
