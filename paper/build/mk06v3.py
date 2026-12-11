#!/usr/bin/env python3
"""Generate Section 6 of the v3 paper (PL and EN) from research/benchmark/results.json.
Writes src/<lang>/06.html and merges numeric facts into src/<lang>/facts.json.
Conclusions stated in the text are derived from the data and guarded by assertions: if a re-run changes
the data so that a sentence would no longer be true, generation fails instead of printing it."""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; PROD = HERE.parents[1]
R = json.loads((PROD / 'research/benchmark/results.json').read_text())
SETS = ['rand32', 'rand48', 'rand64', 'prime32', 'prime48', 'prime64', 'semi31x32', 'no_factor_le_313']
SETNAME = {'pl': {'rand32': 'losowe nieparzyste 32-bit', 'rand48': 'losowe nieparzyste 48-bit', 'rand64': 'losowe nieparzyste 64-bit',
                  'prime32': 'pierwsze 32-bit', 'prime48': 'pierwsze 48-bit', 'prime64': 'pierwsze 64-bit',
                  'semi31x32': 'półpierwsze 31×32 bity', 'no_factor_le_313': '64-bit bez dzielnika ≤ 313'},
           'en': {'rand32': 'random odd 32-bit', 'rand48': 'random odd 48-bit', 'rand64': 'random odd 64-bit',
                  'prime32': 'primes 32-bit', 'prime48': 'primes 48-bit', 'prime64': 'primes 64-bit',
                  'semi31x32': 'semiprimes 31×32 bits', 'no_factor_le_313': '64-bit, no factor ≤ 313'}}
METH = ['D', 'F', 'FLINT_prime', 'FLINT_legacy', 'GMP25', 'GMP50', 'PARI_pseudo', 'PARI_prime', 'MPU_is_prime']
MNAME = {'D': 'KASKADA D', 'F': 'KASKADA F', 'FLINT_prime': 'FLINT <code>n_is_prime</code>', 'FLINT_legacy': 'FLINT <code>n_is_probabprime</code>',
         'GMP25': 'GMP <code>mpz_probab_prime_p</code>, reps 25', 'GMP50': 'GMP, reps 50', 'PARI_pseudo': 'PARI <code>ispseudoprime(x,0)</code>',
         'PARI_prime': 'PARI <code>isprime(x,0)</code>', 'MPU_is_prime': 'MPU <code>is_prime</code> (Perl)'}
MSHORT = {'D': 'K-D', 'F': 'K-F', 'FLINT_prime': 'FLINT prime', 'FLINT_legacy': 'FLINT probab', 'GMP25': 'GMP 25', 'GMP50': 'GMP 50',
          'PARI_pseudo': 'PARI pseudo', 'PARI_prime': 'PARI isprime', 'MPU_is_prime': 'MPU (Perl)'}
MARGIN = 0.05            # practical-equivalence margin for ratios (see text)

def num(x, lang, d=2):
    s = f'{x:.{d}f}'
    return s.replace('.', ',') if lang == 'pl' else s
def ns(x, lang):
    s = f'{x:,.0f}' if x >= 1000 else f'{x:.0f}'
    return s.replace(',', ' ' if lang == 'pl' else ' ')
def layer(t):  # preferred layer for a timing table
    return t.get('kernel') or t.get('perl_api') or t.get('e2e')
def ratio(cfg, s, m, mode, lay='kernel'):
    return R['configs'][cfg]['datasets'][s]['library_over_kaskada'][m][lay][mode]
def verdict(r):
    lo, hi = r['ci95']
    if r['median'] > 1 + MARGIN and lo > 1: return 'K'          # KASKADA faster
    if r['median'] < 1 - MARGIN and hi < 1: return 'L'          # library faster
    return '='
def cell(r, lang):
    v = verdict(r); txt = f"{num(r['median'], lang)} <small>[{num(r['ci95'][0], lang)}; {num(r['ci95'][1], lang)}]</small>"
    return f'<td class="num{" kwin" if v == "K" else " lwin" if v == "L" else ""}">{txt}</td>'

# ---------------------------------------------------------------- derived facts (asserted)
C = R['configs']; P = R['protocol']
assert R['corpora_identical_across_builds'] and all(C[c]['mismatches'] == 0 for c in C)
assert all(C[c]['n_per_set_per_series'] == 100000 and C[c]['series'] == 8 for c in C)
V = {c: {(s, mo): verdict(ratio(c, s, 'FLINT_prime', mo)) for s in SETS for mo in 'DF'} for c in C}
nat_lib_wins = sum(v == 'L' for v in V['native'].values()); nat_k_wins = sum(v == 'K' for v in V['native'].values())
dist_F_k = [s for s in SETS if V['dist'][(s, 'F')] == 'K']; dist_D_k = [s for s in SETS if V['dist'][(s, 'D')] == 'K']
dist_D_l = [s for s in SETS if V['dist'][(s, 'D')] == 'L']
# claims used in the text
assert nat_k_wins == 0, 'text says KASKADA never significantly faster than native FLINT'
nat_F = [ratio('native', s, 'FLINT_prime', 'F')['median'] for s in SETS]; nat_D = [ratio('native', s, 'FLINT_prime', 'D')['median'] for s in SETS]
assert max(nat_F) < 1 and max(nat_D) < 1, 'text says FLINT 3.6.0 faster on all eight sets'
assert set(dist_D_k) == {'semi31x32', 'prime32'}, dist_D_k
assert 'rand32' not in dist_F_k and len(dist_F_k) == 7, dist_F_k
# FLINT legacy equals n_is_prime in 3.6.0 (wrapper): timings within 3 %
for s in SETS:
    a = C['native']['datasets'][s]['timings_ns']['FLINT_legacy']['kernel']['median']; b = C['native']['datasets'][s]['timings_ns']['FLINT_prime']['kernel']['median']
    assert abs(a / b - 1) < 0.03, (s, a, b)
# F vs GMP/PARI (native): always KASKADA faster
fo = [ratio('native', s, m, 'F')['median'] for s in SETS for m in ('GMP25', 'GMP50', 'PARI_pseudo', 'PARI_prime')]
assert min(fo) > 1.2
# e2e vs kernel for GMP/PARI within 3 %
for c in C:
    for s in SETS:
        for m in ('GMP25', 'GMP50', 'PARI_pseudo', 'PARI_prime'):
            t = C[c]['datasets'][s]['timings_ns'][m]; assert abs(t['e2e']['median'] / t['kernel']['median'] - 1) < 0.03, (c, s, m)
# protocol: small re-use
SR = P['small_reuse']; reuse = {(s, m): SR[s][m]['repeated_over_fresh']['median'] for s in SR for m in SR[s]}
assert reuse[('rand32', 'D')] < 0.75 and reuse[('rand32', 'FLINT_prime')] > reuse[('rand32', 'D')]
SO = P['seed_and_order']
spread = max(abs(SO[s][p][m]['median'] / SO[s]['fresh_rotate'][m]['median'] - 1) for s in SO for p in SO[s] for m in 'DF')
assert spread < 0.02, spread
tel = {c: C[c]['telemetry'] for c in C}
import csv
from statistics import median as _med
_rows = [r for r in csv.DictReader(open(PROD / 'research/benchmark/raw/dist/protocol.csv')) if r['dataset'] == 'rand32' and r['protocol'] in ('repeat_small', 'fresh_small') and r['layer'] == 'kernel']
def _trial(proto, meth):
    d = {}
    for r in _rows:
        if r['protocol'] == proto and r['method'] == meth and 2 <= int(r['position']) <= 10:
            d.setdefault(r['series'], []).append(int(r['wall_ns']) / int(r['n']))
    return {k: _med(v) for k, v in d.items()}
REV = {}
for proto in ('repeat_small', 'fresh_small'):
    fl, dd = _trial(proto, 'FLINT_prime'), _trial(proto, 'D'); assert set(fl) == set(dd) and len(fl) == 12
    rr = [fl[k] / dd[k] for k in fl]; REV[proto] = (_med(rr), sum(x > 1 for x in rr), len(rr))
assert REV['repeat_small'][0] > 1.05 and REV['fresh_small'][0] < 0.95 and REV['repeat_small'][1] == 12 and REV['fresh_small'][1] == 0, REV
MF = json.loads((PROD / 'research/benchmark/matched_flint.json').read_text())['datasets']
mver = [MF[s]['native36_over_native34']['median'] for s in SETS]; mbld = [MF[s]['native34_over_dist34']['median'] for s in SETS]
assert max(mver) < 0.85 and min(mbld) > 0.93 and max(mbld) < 1.01, (mver, mbld)
assert all(MF[s]['native36_over_native34']['ci95'][1] < 1 for s in SETS)

def facts(lang):
    f = {}
    f['b6_nat_F_min'] = num(min(nat_F), lang); f['b6_nat_F_max'] = num(max(nat_F), lang)
    f['b6_nat_D_min'] = num(min(nat_D), lang); f['b6_nat_D_max'] = num(max(nat_D), lang)
    f['b6_dist_semi_D'] = num(ratio('dist', 'semi31x32', 'FLINT_prime', 'D')['median'], lang)
    f['b6_dist_p32_D'] = num(ratio('dist', 'prime32', 'FLINT_prime', 'D')['median'], lang)
    f['b6_dist_F_lo'] = num(min(ratio('dist', s, 'FLINT_prime', 'F')['median'] for s in dist_F_k), lang)
    f['b6_dist_F_hi'] = num(max(ratio('dist', s, 'FLINT_prime', 'F')['median'] for s in dist_F_k), lang)
    f['b6_F_other_min'] = num(min(fo), lang); f['b6_F_other_max'] = num(max(fo), lang, 1)
    f['b6_gmp50_p64'] = num(ratio('native', 'prime64', 'GMP50', 'F')['median'], lang, 1)
    f['b6_reuse_D32'] = num(reuse[('rand32', 'D')], lang); f['b6_reuse_F32'] = num(reuse[('rand32', 'F')], lang)
    f['b6_reuse_FL32'] = num(reuse[('rand32', 'FLINT_prime')], lang)
    f['b6_spread'] = num(100 * spread, lang, 1)
    f['b6_measurements'] = ns(sum(C[c]['measurements'] for c in C) + P['measurements'], lang)
    f['b6_elements'] = ns(sum(C[c]['per_element_comparisons'] for c in C) + P['per_element_comparisons'], lang)
    f['b6_nat_lib_wins'] = str(nat_lib_wins)
    f['b6_rev_rep'] = num(REV['repeat_small'][0], lang, 3); f['b6_rev_fresh'] = num(REV['fresh_small'][0], lang, 3)
    f['b6_mver_min'] = num(min(mver), lang); f['b6_mver_max'] = num(max(mver), lang)
    f['b6_mbld_min'] = num(min(mbld), lang); f['b6_mbld_max'] = num(max(mbld), lang)
    dfp = C['native']['datasets']['prime64']['timings_ns']['D']['kernel']['median'] / C['native']['datasets']['prime64']['timings_ns']['F']['kernel']['median']
    assert 2.2 < dfp < 2.8, dfp
    f['b6_DF_p64'] = num(dfp, lang, 1)
    return f

TXT = {
'pl': dict(
 h1='6. Porównanie z bibliotekami: nowy protokół (wydanie 3)',
 intro="""<p>Sekcja zastępuje Sekcję 6 wydania 2, której protokół recenzentka słusznie zakwestionowała (uwagi Z1–Z3): ten sam zbiór 2500 liczb był mierzony jedenaście razy z rzędu, a FLINT pochodził z jednej, dystrybucyjnej kompilacji wersji 3.4.0. Pomiary zaprojektowała, wykonała i podsumowała Runa (Codex); wnioski w tekście są generowane z <code>research/benchmark/results.json</code> i chronione asercjami w skrypcie generującym, a drugą Runę traktujemy jako recenzentkę tych danych. Wyniki wydania 2 pozostają w <code>history/v2/</code> jako historyczne.</p>""",
 h_proto='6.1. Protokół',
 proto="""<ul>
<li><b>Korpusy.</b> Osiem zbiorów (losowe nieparzyste 32/48/64-bit, liczby pierwsze 32/48/64-bit, półpierwsze <span class="m"><i>p</i><i>q</i></span> z 31- i 32-bitowych liczb pierwszych, 64-bitowe liczby bez dzielnika ≤ 313) po <b>100 000 liczb</b>. W każdej z <b>8 serii</b> wszystkie zbiory generowane są <b>na nowo</b> z nowego, zapisanego ziarna; w obrębie serii wszystkie metody dostają identyczne dane (sumy SHA-256 korpusów są zapisane i identyczne w obu konfiguracjach).</li>
<li><b>Kolejność.</b> Kolejność zbiorów w serii jest losowana, a kolejność metod rotowana między seriami i zbiorami (plan zrównoważony); konfiguracje „dystrybucyjna” i „natywna” są uruchamiane naprzemiennie (ABBA).</li>
<li><b>Rozgrzewka.</b> Przed każdym mierzonym przebiegiem metoda przetwarza 1024 osobne liczby tego samego typu; nie wchodzą one do pomiaru.</li>
<li><b>Wyrocznia per element.</b> Każda odpowiedź każdej metody jest porównywana z niezależnym testem Millera–Rabina z 12 bazami (deterministycznym poniżej <span class="m">3,19 · 10<sup>23</sup></span>); łącznie {{b6_elements}} porównań w {{b6_measurements}} pomiarach, <b>0 rozbieżności</b>.</li>
<li><b>Warstwy.</b> „Kernel” mierzy sam test na danych przygotowanych w formacie biblioteki (<code>mpz_t</code>, <code>GEN</code>); „end-to-end” obejmuje konwersję z <code>uint64_t</code>. Math::Prime::Util mierzymy przez interfejs Perla (wywołanie z narzutem interpretera), więc jego czasy nie są porównywalne z kernelami C i podajemy je tylko jako kontekst.</li>
<li><b>Środowisko.</b> AMD Ryzen 5 5600H, jeden wątek przypięty do rdzenia 3, GCC 15.2.0 z <code>-O3 -march=native</code> dla harnessu i KASKADY. Telemetria: mediana obciążenia (load1) {{b6_load_dist}} / {{b6_load_nat}}, mediana częstotliwości rdzenia {{b6_freq_dist}} / {{b6_freq_nat}} GHz (dystr. / natyw.), stosunek czasu ściennego do czasu CPU wątku {{b6_wall}}.</li>
<li><b>Statystyka.</b> Dla każdej serii liczymy iloraz czasów <span class="m"><i>t</i><sub>biblioteka</sub> / <i>t</i><sub>KASKADA</sub></span> (sparowany w serii); raportujemy medianę ośmiu ilorazów i 95-procentowy przedział bootstrapowy mediany (8192 losowania). Iloraz &gt; 1 oznacza, że KASKADA jest szybsza. Przyjmujemy próg praktycznej równoważności ±5 %: różnicę nazywamy przewagą tylko wtedy, gdy mediana przekracza próg, a cały przedział leży po jednej stronie 1. Próg jest konwencją; rozrzut między konfiguracjami kompilacji (Tabela 6.3) jest od niego większy.</li>
</ul>""",
 h_conf='6.2. Konfiguracje bibliotek i ich gwarancje',
 conf_cap='Tabela 6.1. Badane funkcje, wersje odczytane z załadowanych bibliotek oraz udokumentowana gwarancja dla <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> (uwaga Z3).',
 conf_head=['funkcja', 'dystrybucyjna', 'natywna', 'gwarancja poniżej 2<sup>64</sup> i jej źródło'],
 conf_rows=[
  ('KASKADA D / F', 'GCC 15.2.0, <code>-O3 -march=native</code>', 'to samo', 'dokładna pod warunkiem kompletności listy Feitsmy–Galwaya; nasz skan (Sekcja 5.6)'),
  ('FLINT <code>n_is_prime</code>', '{{v_flint_dist}} (pakiet Ubuntu)', '{{v_flint_nat}} ze źródeł, <code>-O3 -march=native</code>, bez asemblera', 'dokładna; dokumentacja FLINT: silny test bazy 2 + lista Feitsmy–Galwaya [23, 26]'),
  ('FLINT <code>n_is_probabprime</code>', '{{v_flint_dist}}: osobna implementacja (wariant BPSW)', '{{v_flint_nat}}: „przestarzała”, tylko wywołuje <code>n_is_prime</code>', 'dokładna wg dokumentacji/źródeł; w 3.6.0 identyczna z <code>n_is_prime</code>'),
  ('GMP <code>mpz_probab_prime_p</code>', '{{v_gmp}}', 'to samo GMP', 'BPSW + (reps − 24) rund MR. GMP deklaruje pewność („2”) tylko do 35 · 2<sup>46</sup>; powyżej zwraca „prawdopodobnie pierwsza” (domyślne ustawienie <code>GMP_BPSW_NOFALSEPOSITIVES_UPTO_64BITS = 0</code> w <code>mpz/millerrabin.c</code>) [8, 24]. Sonda na tej kompilacji: 2<sup>64</sup> − 59 → 1 (<code>research/benchmark/gmp_return_probe.c</code>). Dla standardowego BPSW nie są znane kontrprzykłady poniżej 2<sup>64</sup>, ale tego wariantu nie sprawdzaliśmy na liście. W porównaniu z wyrocznią liczy się decyzja 0 / nie-0'),
  ('PARI <code>ispseudoprime(x,0)</code>', '{{v_pari_dist}}', '{{v_pari_nat}} ze źródeł, z GMP dystrybucyjnym', 'dokładna; dokumentacja: „wszystkie liczby złożone ≤ 2<sup>64</sup> wykrywane” [29]'),
  ('PARI <code>isprime(x,0)</code>', '{{v_pari_dist}}', '{{v_pari_nat}}', 'dowód (dla tak małych liczb: BPSW, dokładny poniżej 2<sup>64</sup>) [22]'),
  ('MPU <code>is_prime</code>', 'Math::Prime::Util {{v_mpu}} (XS, Perl)', 'to samo', 'dokładna poniżej 2<sup>64</sup> wg dokumentacji (MR bazy 2 + prawie extra-strong Lucas) [27]')],
 conf_after="""<p><b>Wniosek dla klasyfikacji (Z3).</b> FLINT, PARI i (warunkowo) KASKADA w obu trybach są poniżej <span class="m">2<sup>64</sup></span> dokładne. Gwarancje FLINT i PARI podajemy za ich dokumentacją, która powołuje się na sprawdzenia oparte na liście Feitsmy–Galwaya; naszego skanu nie przenosimy na ich ścieżki kodu (np. <code>n_is_probabprime</code> w FLINT 3.4.0 używa dla części liczb testu Fermata i Fibonacciego). Jedynie GMP deklaruje dla części tego zakresu tylko wynik „prawdopodobnie pierwsza”; w naszych pomiarach także GMP nie dała żadnej błędnej odpowiedzi. Podział wydania 2 na „klasę D” (porównania z deterministycznymi testami) i „klasę F/PRP” (porównania z testami probabilistycznymi) był więc podziałem według nazw interfejsów, nie gwarancji, i go wycofujemy. Właściwym punktem odniesienia dla <i>obu</i> trybów KASKADY jest najszybsza dokładna funkcja, czyli FLINT <code>n_is_prime</code>. Porównania z GMP i PARI pozostawiamy, bo odpowiadają typowemu użyciu tych bibliotek, ale ich funkcje wykonują dodatkową pracę (wiele rund, ogólna arytmetyka wielkich liczb), która w PARI nie zwiększa pewności, a w GMP daje jedynie dodatkowe oszacowanie probabilistyczne dla <span class="m"><i>n</i> &lt; 2<sup>64</sup></span>.</p>""",
 h_res='6.3. Wyniki',
 t_ns_cap='Tabela 6.2{s}. Konfiguracja {c}: mediana czasu jednego testu w ns (8 serii × 100 000 liczb; kernel, dla MPU — wywołanie z Perla).',
 cfgname={'dist': 'dystrybucyjna (FLINT {{v_flint_dist}}, PARI {{v_pari_dist}})', 'native': 'natywna (FLINT {{v_flint_nat}}, PARI {{v_pari_nat}})'},
 set_head='zbiór',
 t_ratio_cap='Tabela 6.3. Iloraz <span class="m"><i>t</i><sub>FLINT n_is_prime</sub> / <i>t</i><sub>KASKADA</sub></span>: mediana z 8 serii i 95-procentowy przedział bootstrapowy. Iloraz &gt; 1 — szybsza KASKADA; tło zielone: KASKADA szybsza o więcej niż 5 % w całym przedziale; tło szare: FLINT szybszy o więcej niż 5 % w całym przedziale; bez tła: różnica w granicach ±5 % lub niepewna.',
 ratio_head=['zbiór', 'dystr.: D', 'dystr.: F', 'natyw.: D', 'natyw.: F'],
 fig_cap='Rysunek 6.1. Iloraz czasu FLINT <code>n_is_prime</code> do czasu KASKADY (skala logarytmiczna; kreski — 95-procentowy przedział bootstrapowy; po prawej od linii 1 szybsza KASKADA). Kółka: tryb D, kwadraty: tryb F. Te same dane co Tabela 6.3.',
 fig_cfg={'dist': 'konfiguracja dystrybucyjna (FLINT {{v_flint_dist}})', 'native': 'konfiguracja natywna (FLINT {{v_flint_nat}})'},
 fig_axis='t(FLINT) / t(KASKADA)', fig_kfaster='szybsza KASKADA →', fig_lfaster='← szybszy FLINT',
 t_other_cap='Tabela 6.4. Konfiguracja natywna: iloraz <span class="m"><i>t</i><sub>biblioteka</sub> / <i>t</i><sub>KASKADA F</sub></span> dla GMP i PARI (mediana z 8 serii; wszystkie przedziały ufności leżą powyżej 1).',
 res_text="""<p><b>FLINT a KASKADA.</b> W konfiguracji natywnej (FLINT {{v_flint_nat}}) FLINT <code>n_is_prime</code> jest szybszy od obu trybów KASKADY na <b>wszystkich ośmiu</b> zbiorach: iloraz wynosi {{b6_nat_F_min}}–{{b6_nat_F_max}} dla trybu F i {{b6_nat_D_min}}–{{b6_nat_D_max}} dla trybu D; na żadnym zbiorze KASKADA nie jest istotnie szybsza. W konfiguracji dystrybucyjnej (FLINT {{v_flint_dist}}, ta sama wersja co w wydaniu 2) obraz jest podobny do wydania 2: KASKADA D wygrywa tylko na półpierwszych ({{b6_dist_semi_D}}×) i na liczbach pierwszych 32-bitowych ({{b6_dist_p32_D}}×), a KASKADA F jest szybsza od FLINT na siedmiu zbiorach ({{b6_dist_F_lo}}–{{b6_dist_F_hi}}×), lecz nie na losowych 32-bitowych. W wersji {{v_flint_nat}} funkcja <code>n_is_probabprime</code> ma ten sam czas co <code>n_is_prime</code> (różnica &lt; 3 % na każdym zbiorze), zgodnie z dokumentacją.</p>
<p><b>GMP i PARI.</b> KASKADA F jest od nich szybsza na wszystkich zbiorach, {{b6_F_other_min}}–{{b6_F_other_max}}× (Tabela 6.4); największy iloraz dotyczy GMP z <code>reps = 50</code> (do 26 dodatkowych rund Millera–Rabina po BPSW) na liczbach pierwszych 64-bitowych ({{b6_gmp50_p64}}×). Iloraz łączy wpływ samego testu oraz reprezentacji danych i ogólnego interfejsu dla liczb dowolnej wielkości; tych składników nie rozdzielamy, więc nie traktujemy go jako miary jakości algorytmu KASKADY. Czasy warstw end-to-end i kernel różnią się dla GMP i PARI o mniej niż 3 %; obie warstwy mają różny ślad pamięciowy, więc nie jest to czysty pomiar narzutu konwersji, ale żaden wniosek od niego nie zależy. Math::Prime::Util przez interfejs Perla potrzebuje {{b6_mpu_r64}} ns na losową liczbę 64-bitową i {{b6_mpu_p64}} ns na liczbę pierwszą 64-bitową; bez pomiaru warstwy C nie da się oddzielić kosztu testu od kosztu wywołania.</p>""",
 h_protoexp='6.4. Wpływ protokołu: powtarzanie danych, ziarno i kolejność',
 protoexp="""<p><b>Ponowne użycie małego zbioru (Z1).</b> W osobnym eksperymencie (12 prób, konfiguracja dystrybucyjna) mierzyliśmy jedenaście kolejnych przebiegów po 2500 liczb: albo ten sam zbiór za każdym razem (jak w wydaniu 2), albo nowe liczby w każdym przebiegu. Na losowych liczbach 32-bitowych mediana czasu powtarzanego zbioru stanowi {{b6_reuse_D32}} czasu dla świeżych liczb w przypadku KASKADY D, {{b6_reuse_F32}} dla KASKADY F i {{b6_reuse_FL32}} dla FLINT. Powtarzanie danych nie tylko zaniża czasy, lecz robi to <i>nierówno</i>, na korzyść KASKADY — aż do odwrócenia wyniku: iloraz <span class="m"><i>t</i><sub>FLINT</sub> / <i>t</i><sub>KASKADA D</sub></span> wynosi {{b6_rev_fresh}} dla świeżych danych i {{b6_rev_rep}} dla powtarzanego zbioru, z tym samym kierunkiem we wszystkich 12 próbach każdego wariantu. To wyjaśnia, dlaczego wydanie 2 widziało przewagę KASKADY D na losowych 32-bitowych, której nowy protokół nie potwierdza. Dane są zgodne z hipotezą, że predyktor rozgałęzień i pamięć podręczna „uczą się” krótkiego zbioru (kaskada podzielności ma wiele rozgałęzień zależnych od danych), ale nie mierzyliśmy liczników sprzętowych, więc nie rozdzielamy tych mechanizmów.</p>
<p><b>Ziarno i kolejność (analiza <code>bench3.c</code>).</b> Harness recenzentki generował zbiory 100 000 liczb raz, ze stałym ziarnem, i mierzył metody w stałej kolejności. Sprawdziliśmy cztery warianty (stałe/nowe ziarno × stała/rotowana kolejność) na zbiorach losowych 32- i 64-bitowych oraz liczbach pierwszych 64-bitowych: mediany ilorazów FLINT/KASKADA różnią się między wariantami o najwyżej {{b6_spread}} %. Dla zbiorów tej wielkości ani stałe ziarno, ani stała kolejność nie wpłynęły istotnie na wynik, więc te słabości protokołu <code>bench3.c</code> nie unieważniają wniosku recenzentki.</p>
<p><b>Częstotliwość i obciążenie.</b> Częstotliwość rdzenia i obciążenie systemu rejestrowaliśmy przy każdym pomiarze (mediany w Sekcji 6.1); czas ścienny był praktycznie równy czasowi CPU wątku, co wskazuje, że pomiary nie zawierały znaczącego czasu poza procesorem (nie dowodzi to jednak braku jakiegokolwiek wywłaszczenia). Nie kontrolowaliśmy trybu boost procesora; rozrzut częstotliwości wchodzi do rozrzutu serii i do przedziałów ufności.</p>""",
 h_disc='6.5. Skąd rozbieżność między wydaniem 2 a recenzją?',
 disc="""<p>Wydanie 2 (FLINT 3.4.0 z pakietu, procesor AMD Zen 3, powtarzany zbiór 2500 liczb) widziało przewagę KASKADY D na półpierwszych i liczbach 32-bitowych oraz przewagę KASKADY F nad FLINT o 6–45 %. Recenzentka (FLINT 3.6.0 z pakietu <code>python-flint</code>, maszyna wirtualna z procesorem Intel Xeon, zbiory 100 000 liczb) widziała przewagę FLINT na wszystkich zbiorach. Nasze eksperymenty pozwalają rozdzielić część czynników:</p>
<ul>
<li><b>Protokół.</b> Powtarzanie małego zbioru zaniża czasy KASKADY bardziej niż FLINT (Sekcja 6.4); wyjaśnia to przewagę na losowych 32-bitowych, ale nie pozostałe różnice — przy nowym protokole i FLINT {{v_flint_dist}} przewagi na półpierwszych i przewaga trybu F nadal występują.</li>
<li><b>Wersja i kompilacja FLINT.</b> Na tym samym procesorze, z tymi samymi danymi i tym samym protokołem, zamiana FLINT {{v_flint_dist}} (pakiet) na FLINT {{v_flint_nat}} (kompilacja natywna) wystarcza, by FLINT był szybszy na wszystkich zbiorach (przy wersji {{v_flint_dist}} KASKADA D była szybsza na 2, a KASKADA F na 7 z 8 zbiorów). Aby rozdzielić wersję i kompilację, Runa (Codex) zbudowała dodatkowo FLINT 3.4.0 ze źródeł z tymi samymi flagami co 3.6.0 i zmierzyła trzy biblioteki na tych samych korpusach (Tabela 6.5, <code>research/benchmark/matched_flint.json</code>). Sama kompilacja natywna FLINT 3.4.0 zmienia czas <code>n_is_prime</code> o niewiele (iloraz {{b6_mbld_min}}–{{b6_mbld_max}}), natomiast przejście z 3.4.0 na 3.6.0 przy identycznych flagach skraca go wyraźnie (iloraz {{b6_mver_min}}–{{b6_mver_max}} na wszystkich zbiorach). Zmiana kodu FLINT między wersjami jest więc głównym czynnikiem; zgadza się to z listą zmian FLINT 3.5.0, która opisuje przyspieszenie <code>n_is_prime</code> o 20–50 % [26], ale nie przypisujemy efektu żadnej konkretnej zmianie w kodzie.</li>
<li><b>Sprzęt.</b> Nie mieliśmy dostępu do procesora Intel, więc wpływu architektury nie badaliśmy. Ponieważ różnica wersji/kompilacji sama odtwarza wynik recenzentki na naszym sprzęcie, sprzęt nie jest konieczny do wyjaśnienia rozbieżności; nie wiemy, czy coś do niej dokłada.</li>
</ul>
<p><b>Odpowiedź.</b> Rozbieżność wynika przede wszystkim z wersji FLINT (3.4.0 w wydaniu 2, 3.6.0 u recenzentki), a na losowych liczbach 32-bitowych dodatkowo z protokołu powtarzania danych; sposób kompilacji FLINT ma wpływ mały. Wpływu sprzętu nie zbadaliśmy. Wynik wydania 2 dotyczył jednej, nieaktualnej wersji biblioteki i nie należało go uogólniać.</p>"""),
'en': dict(
 h1='6. Comparison with libraries: a new protocol (release 3)',
 intro="""<p>This section replaces Section 6 of release 2, whose protocol the reviewer rightly questioned (comments Z1–Z3): the same set of 2500 numbers was timed eleven times in a row, and FLINT came from a single distribution build of version 3.4.0. The measurements were designed, run and summarised by Runa (Codex); statements in the text are generated from <code>research/benchmark/results.json</code> and guarded by assertions in the generating script, and the other Runa acted as reviewer of these data. The release-2 results remain in <code>history/v2/</code> as historical.</p>""",
 h_proto='6.1. Protocol',
 proto="""<ul>
<li><b>Corpora.</b> Eight sets (random odd 32/48/64-bit, primes of 32/48/64 bits, semiprimes <span class="m"><i>p</i><i>q</i></span> of 31- and 32-bit primes, 64-bit numbers without a divisor ≤ 313) of <b>100,000 numbers</b> each. In each of <b>8 series</b> all sets are generated <b>afresh</b> from a new, recorded seed; within a series every method receives identical data (corpus SHA-256 sums are recorded and identical across both configurations).</li>
<li><b>Order.</b> The order of the sets within a series is shuffled and the order of the methods is rotated across series and sets (balanced plan); the “distribution” and “native” configurations alternate (ABBA).</li>
<li><b>Warm-up.</b> Before every timed run a method processes 1024 separate numbers of the same kind; they are not timed.</li>
<li><b>Per-element oracle.</b> Every answer of every method is compared with an independent Miller–Rabin test with 12 bases (deterministic below <span class="m">3.19 · 10<sup>23</sup></span>); in total {{b6_elements}} comparisons in {{b6_measurements}} measurements, <b>0 disagreements</b>.</li>
<li><b>Layers.</b> “Kernel” times the test alone on data prepared in the library's own format (<code>mpz_t</code>, <code>GEN</code>); “end-to-end” includes the conversion from <code>uint64_t</code>. Math::Prime::Util is timed through its Perl interface (including interpreter call overhead), so its times are not comparable with C kernels and are given as context only.</li>
<li><b>Environment.</b> AMD Ryzen 5 5600H, one thread pinned to core 3, GCC 15.2.0 with <code>-O3 -march=native</code> for the harness and KASKADA. Telemetry: median load (load1) {{b6_load_dist}} / {{b6_load_nat}}, median core frequency {{b6_freq_dist}} / {{b6_freq_nat}} GHz (distr. / native), ratio of wall time to thread CPU time {{b6_wall}}.</li>
<li><b>Statistics.</b> For each series we compute the ratio <span class="m"><i>t</i><sub>library</sub> / <i>t</i><sub>KASKADA</sub></span> (paired within the series); we report the median of the eight ratios and a 95 % bootstrap interval for the median (8192 resamples). A ratio &gt; 1 means KASKADA is faster. We use a practical-equivalence margin of ±5 %: a difference is called an advantage only if the median exceeds the margin and the whole interval lies on one side of 1. The margin is a convention; the spread between build configurations (Table 6.3) is larger than it.</li>
</ul>""",
 h_conf='6.2. Library configurations and their guarantees',
 conf_cap='Table 6.1. Functions studied, versions read from the loaded libraries, and the documented guarantee for <span class="m"><i>n</i> &lt; 2<sup>64</sup></span> (comment Z3).',
 conf_head=['function', 'distribution', 'native', 'guarantee below 2<sup>64</sup> and its source'],
 conf_rows=[
  ('KASKADA D / F', 'GCC 15.2.0, <code>-O3 -march=native</code>', 'same', 'exact provided the Feitsma–Galway list is complete; our scan (Section 5.6)'),
  ('FLINT <code>n_is_prime</code>', '{{v_flint_dist}} (Ubuntu package)', '{{v_flint_nat}} from source, <code>-O3 -march=native</code>, no assembly', 'exact; FLINT documentation: base-2 strong test + Feitsma–Galway list [23, 26]'),
  ('FLINT <code>n_is_probabprime</code>', '{{v_flint_dist}}: separate implementation (BPSW variant)', '{{v_flint_nat}}: “obsolete”, only calls <code>n_is_prime</code>', 'exact per documentation/source; in 3.6.0 identical to <code>n_is_prime</code>'),
  ('GMP <code>mpz_probab_prime_p</code>', '{{v_gmp}}', 'same GMP', 'BPSW + (reps − 24) MR rounds. GMP claims certainty (“2”) only up to 35 · 2<sup>46</sup>; above that it returns “probably prime” (default <code>GMP_BPSW_NOFALSEPOSITIVES_UPTO_64BITS = 0</code> in <code>mpz/millerrabin.c</code>) [8, 24]. Probe on this build: 2<sup>64</sup> − 59 → 1 (<code>research/benchmark/gmp_return_probe.c</code>). No counterexample to standard BPSW is known below 2<sup>64</sup>, but we did not check this variant against the list. Against the oracle we compare the 0 / non-0 decision'),
  ('PARI <code>ispseudoprime(x,0)</code>', '{{v_pari_dist}}', '{{v_pari_nat}} from source, with distribution GMP', 'exact; documentation: “all composites ≤ 2<sup>64</sup> are correctly detected” [29]'),
  ('PARI <code>isprime(x,0)</code>', '{{v_pari_dist}}', '{{v_pari_nat}}', 'proof (for numbers this small: BPSW, exact below 2<sup>64</sup>) [22]'),
  ('MPU <code>is_prime</code>', 'Math::Prime::Util {{v_mpu}} (XS, Perl)', 'same', 'exact below 2<sup>64</sup> per documentation (base-2 MR + almost-extra-strong Lucas) [27]')],
 conf_after="""<p><b>Consequence for the classification (Z3).</b> FLINT, PARI and (conditionally) both KASKADA modes are exact below <span class="m">2<sup>64</sup></span>. We state the guarantees of FLINT and PARI as documented by them; their documentation refers to checks based on the Feitsma–Galway list, and we do not transfer our scan to their code paths (e.g. <code>n_is_probabprime</code> in FLINT 3.4.0 uses a Fermat and Fibonacci test for some inputs). Only GMP claims no more than “probably prime” for part of this range; in our measurements GMP, too, gave no wrong answer. The release-2 split into “class D” (comparisons with deterministic tests) and “class F/PRP” (comparisons with probabilistic tests) was therefore a split by interface names, not by guarantees, and we withdraw it. The proper reference for <i>both</i> KASKADA modes is the fastest exact function, FLINT <code>n_is_prime</code>. We keep the comparisons with GMP and PARI because they reflect typical use of these libraries, but their functions do extra work (many rounds, general big-integer arithmetic) that, for PARI, adds no certainty and, for GMP, buys only a probabilistic bound for <span class="m"><i>n</i> &lt; 2<sup>64</sup></span>.</p>""",
 h_res='6.3. Results',
 t_ns_cap='Table 6.2{s}. {c} configuration: median time of one test in ns (8 series × 100,000 numbers; kernel, for MPU the Perl call).',
 cfgname={'dist': 'Distribution (FLINT {{v_flint_dist}}, PARI {{v_pari_dist}})', 'native': 'Native (FLINT {{v_flint_nat}}, PARI {{v_pari_nat}})'},
 set_head='set',
 t_ratio_cap='Table 6.3. Ratio <span class="m"><i>t</i><sub>FLINT n_is_prime</sub> / <i>t</i><sub>KASKADA</sub></span>: median of 8 series and 95 % bootstrap interval. Ratio &gt; 1 — KASKADA faster; green background: KASKADA faster by more than 5 % over the whole interval; grey background: FLINT faster by more than 5 % over the whole interval; no background: difference within ±5 % or uncertain.',
 ratio_head=['set', 'distr.: D', 'distr.: F', 'native: D', 'native: F'],
 fig_cap='Figure 6.1. Ratio of FLINT <code>n_is_prime</code> time to KASKADA time (log scale; whiskers — 95 % bootstrap interval; right of the line at 1 KASKADA is faster). Circles: mode D, squares: mode F. Same data as Table 6.3.',
 fig_cfg={'dist': 'distribution configuration (FLINT {{v_flint_dist}})', 'native': 'native configuration (FLINT {{v_flint_nat}})'},
 fig_axis='t(FLINT) / t(KASKADA)', fig_kfaster='KASKADA faster →', fig_lfaster='← FLINT faster',
 t_other_cap='Table 6.4. Native configuration: ratio <span class="m"><i>t</i><sub>library</sub> / <i>t</i><sub>KASKADA F</sub></span> for GMP and PARI (median of 8 series; all confidence intervals lie above 1).',
 res_text="""<p><b>FLINT versus KASKADA.</b> In the native configuration (FLINT {{v_flint_nat}}) FLINT <code>n_is_prime</code> is faster than both KASKADA modes on <b>all eight</b> sets: the ratio is {{b6_nat_F_min}}–{{b6_nat_F_max}} for mode F and {{b6_nat_D_min}}–{{b6_nat_D_max}} for mode D; on no set is KASKADA significantly faster. In the distribution configuration (FLINT {{v_flint_dist}}, the version used in release 2) the picture resembles release 2: KASKADA D wins only on semiprimes ({{b6_dist_semi_D}}×) and on 32-bit primes ({{b6_dist_p32_D}}×), and KASKADA F is faster than FLINT on seven sets ({{b6_dist_F_lo}}–{{b6_dist_F_hi}}×) but not on random 32-bit numbers. In version {{v_flint_nat}} <code>n_is_probabprime</code> takes the same time as <code>n_is_prime</code> (difference &lt; 3 % on every set), as documented.</p>
<p><b>GMP and PARI.</b> KASKADA F is faster than both on every set, by {{b6_F_other_min}}–{{b6_F_other_max}}× (Table 6.4); the largest ratio is for GMP with <code>reps = 50</code> (up to 26 additional Miller–Rabin rounds after BPSW) on 64-bit primes ({{b6_gmp50_p64}}×). The ratio combines the effect of the test itself with that of the data representation and of a general interface for numbers of any size; we do not separate these components, so we do not treat it as a measure of the quality of the KASKADA algorithm. End-to-end and kernel times differ by less than 3 % for GMP and PARI; the two layers have different memory footprints, so this is not a clean measurement of conversion overhead, but no conclusion depends on it. Math::Prime::Util through its Perl interface needs {{b6_mpu_r64}} ns per random 64-bit number and {{b6_mpu_p64}} ns per 64-bit prime; without a C-level measurement the cost of the test cannot be separated from the cost of the call.</p>""",
 h_protoexp='6.4. Effect of the protocol: data reuse, seed and order',
 protoexp="""<p><b>Reusing a small set (Z1).</b> In a separate experiment (12 trials, distribution configuration) we timed eleven consecutive passes over 2500 numbers: either the same set every time (as in release 2) or new numbers in every pass. On random 32-bit numbers the median time on the repeated set is {{b6_reuse_D32}} of the fresh-data time for KASKADA D, {{b6_reuse_F32}} for KASKADA F and {{b6_reuse_FL32}} for FLINT. Reusing data not only understates the times, it does so <i>unevenly</i>, in KASKADA's favour — to the point of reversing the result: the ratio <span class="m"><i>t</i><sub>FLINT</sub> / <i>t</i><sub>KASKADA D</sub></span> is {{b6_rev_fresh}} on fresh data and {{b6_rev_rep}} on the repeated set, with the same direction in all 12 trials of each variant. This explains why release 2 saw an advantage of KASKADA D on random 32-bit numbers that the new protocol does not confirm. The data are consistent with the hypothesis that the branch predictor and the caches “learn” a short set (the divisibility cascade has many data-dependent branches), but we did not read hardware counters, so we do not separate these mechanisms.</p>
<p><b>Seed and order (analysis of <code>bench3.c</code>).</b> The reviewer's harness generated its sets of 100,000 numbers once, with a fixed seed, and timed the methods in a fixed order. We tested four variants (fixed/fresh seed × fixed/rotated order) on random 32- and 64-bit numbers and on 64-bit primes: the median FLINT/KASKADA ratios differ between variants by at most {{b6_spread}} %. For sets of this size neither the fixed seed nor the fixed order affected the result materially, so these weaknesses of the <code>bench3.c</code> protocol do not invalidate the reviewer's conclusion.</p>
<p><b>Frequency and load.</b> Core frequency and system load were recorded with every measurement (medians in Section 6.1); wall time was practically equal to thread CPU time, which indicates that the measurements contain no significant time off the CPU (it does not, however, prove the absence of any preemption). We did not control the processor's boost mode; frequency variation enters the spread between series and the confidence intervals.</p>""",
 h_disc='6.5. Why do release 2 and the review disagree?',
 disc="""<p>Release 2 (packaged FLINT 3.4.0, AMD Zen 3 processor, a reused set of 2500 numbers) saw KASKADA D ahead on semiprimes and 32-bit numbers and KASKADA F ahead of FLINT by 6–45 %. The reviewer (FLINT 3.6.0 from the <code>python-flint</code> package, a virtual machine with an Intel Xeon processor, sets of 100,000 numbers) saw FLINT ahead on all sets. Our experiments separate some of the factors:</p>
<ul>
<li><b>Protocol.</b> Reusing a small set understates KASKADA's times more than FLINT's (Section 6.4); this explains the advantage on random 32-bit numbers but not the other differences — with the new protocol and FLINT {{v_flint_dist}} the advantage on semiprimes and the advantage of mode F remain.</li>
<li><b>FLINT version and build.</b> On the same processor, with the same data and the same protocol, replacing FLINT {{v_flint_dist}} (package) with FLINT {{v_flint_nat}} (native build) suffices for FLINT to be faster on every set (with version {{v_flint_dist}}, KASKADA D was faster on 2 and KASKADA F on 7 of the 8 sets). To separate version and build, Runa (Codex) additionally built FLINT 3.4.0 from source with the same flags as 3.6.0 and timed the three libraries on the same corpora (Table 6.5, <code>research/benchmark/matched_flint.json</code>). Building FLINT 3.4.0 natively changes the time of <code>n_is_prime</code> little (ratio {{b6_mbld_min}}–{{b6_mbld_max}}), whereas moving from 3.4.0 to 3.6.0 with identical flags shortens it clearly (ratio {{b6_mver_min}}–{{b6_mver_max}} on every set). The change in FLINT's code between versions is therefore the main factor; this agrees with the FLINT 3.5.0 change log, which reports a 20–50 % speed-up of <code>n_is_prime</code> [26], but we do not attribute the effect to any specific code change.</li>
<li><b>Hardware.</b> We had no access to an Intel processor, so we did not study the effect of the architecture. Since the version/build difference alone reproduces the reviewer's result on our hardware, hardware is not needed to explain the disagreement; we do not know whether it contributes.</li>
</ul>
<p><b>Answer.</b> The disagreement stems mainly from the FLINT version (3.4.0 in release 2, 3.6.0 for the reviewer), and on random 32-bit numbers additionally from the data-reuse protocol; the way FLINT is compiled has a small effect. We did not study the effect of hardware. The release-2 result concerned one, outdated library version and should not have been generalised.</p>"""),
}

def versions():
    v = {}
    for c in ('dist', 'native'):
        line = (PROD / f'research/benchmark/raw/{c}/versions.log').read_text().splitlines()[0]
        m = re.match(r'FLINT=(\S+) GMP=(\S+) PARI=\[(\d+), (\d+), (\d+)\]', line); assert m, line
        v[c] = {'flint': m.group(1), 'gmp': m.group(2), 'pari': '.'.join(m.group(i) for i in (3, 4, 5))}
    assert v['dist']['flint'] == '3.4.0' and v['native']['flint'] == '3.6.0'
    return {'v_flint_dist': v['dist']['flint'], 'v_flint_nat': v['native']['flint'], 'v_gmp': v['dist']['gmp'],
            'v_pari_dist': v['dist']['pari'], 'v_pari_nat': v['native']['pari'], 'v_mpu': '0.75'}

def svg(lang, T):
    W, rowh, top, left, right = 640, 15, 30, 190, 24
    lo, hi = 0.25, 2.0
    import math
    x = lambda r: left + (math.log(r) - math.log(lo)) / (math.log(hi) - math.log(lo)) * (W - left - right)
    blocks = []; y = top
    out = [f'<svg viewBox="0 0 {W} {{H}}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{T["fig_axis"]}" font-family="DejaVu Sans, sans-serif" font-size="10">']
    for c in ('dist', 'native'):
        out.append(f'<text x="{left}" y="{y - 8}" font-weight="bold" fill="#2a3340">{T["fig_cfg"][c]}</text>')
        y0 = y
        for s in SETS:
            out.append(f'<text x="{left - 8}" y="{y + 4 + rowh / 2}" text-anchor="end" fill="#3d4652">{SETNAME[lang][s]}</text>')
            for k, (mode, col, dy) in enumerate((('D', '#2a78d6', 4), ('F', '#eb6834', 11))):
                r = ratio(c, s, 'FLINT_prime', mode); cy = y + dy
                a, b = x(r['ci95'][0]), x(r['ci95'][1]); m = x(r['median'])
                tip = f"{'KASKADA ' + mode}, {SETNAME[lang][s]}: {num(r['median'], lang)} [{num(r['ci95'][0], lang)}; {num(r['ci95'][1], lang)}]"
                out.append(f'<g><title>{tip}</title><line x1="{a:.1f}" x2="{b:.1f}" y1="{cy}" y2="{cy}" stroke="{col}" stroke-width="2"/>')
                if mode == 'D': out.append(f'<circle cx="{m:.1f}" cy="{cy}" r="4" fill="{col}" stroke="#fff" stroke-width="1.5"/></g>')
                else: out.append(f'<rect x="{m - 3.8:.1f}" y="{cy - 3.8}" width="7.6" height="7.6" fill="{col}" stroke="#fff" stroke-width="1.5"/></g>')
            y += rowh + 4
        blocks.append((y0, y)); y += 34
    H = y - 10
    grid = []
    for t in (0.25, 0.33, 0.5, 0.67, 0.8, 1.0, 1.25, 1.5, 2.0):
        X = x(t); strong = t == 1.0
        for (y0, y1) in blocks:
            grid.append(f'<line x1="{X:.1f}" x2="{X:.1f}" y1="{y0 - 2}" y2="{y1 - 2}" stroke="{"#5b6270" if strong else "#e3e6ea"}" stroke-width="{1.2 if strong else 0.8}"/>')
        grid.append(f'<text x="{X:.1f}" y="{blocks[-1][1] + 10}" text-anchor="middle" fill="#5b6270">{num(t, lang, 2).rstrip("0").rstrip(",.") if t != 1 else "1"}</text>')
    grid.append(f'<text x="{x(1.0) + 6:.1f}" y="{blocks[-1][1] + 24}" fill="#5b6270">{T["fig_kfaster"]}</text>')
    grid.append(f'<text x="{x(1.0) - 6:.1f}" y="{blocks[-1][1] + 24}" text-anchor="end" fill="#5b6270">{T["fig_lfaster"]}</text>')
    legend = (f'<g transform="translate({left},{H + 6})"><circle cx="5" cy="-3" r="4" fill="#2a78d6"/><text x="14" y="1" fill="#3d4652">KASKADA D</text>'
              f'<rect x="100" y="-7" width="7.6" height="7.6" fill="#eb6834"/><text x="113" y="1" fill="#3d4652">KASKADA F</text></g>')
    out = [out[0].replace('{H}', str(H + 16))] + grid + out[1:] + [legend, '</svg>']
    return '\n'.join(out)

def build(lang):
    T = TXT[lang]; h = [f'<section id="s06">\n<h1>{T["h1"]}</h1>', T['intro'], f'<h2>{T["h_proto"]}</h2>', T['proto'], f'<h2>{T["h_conf"]}</h2>']
    h.append(f'<div class="tw"><table class="t small"><caption>{T["conf_cap"]}</caption><thead><tr>' + ''.join(f'<th>{x}</th>' for x in T['conf_head']) + '</tr></thead><tbody>')
    for r in T['conf_rows']: h.append('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>')
    h.append('</tbody></table></div>'); h.append(T['conf_after']); h.append(f'<h2>{T["h_res"]}</h2>')
    for k, c in enumerate(('dist', 'native')):
        h.append(f'<div class="tw"><table class="t small"><caption>{T["t_ns_cap"].format(s="ab"[k], c=T["cfgname"][c])}</caption><thead><tr><th>{T["set_head"]}</th>'
                 + ''.join(f'<th class="num">{MSHORT[m]}</th>' for m in METH) + '</tr></thead><tbody>')
        for s in SETS:
            t = C[c]['datasets'][s]['timings_ns']
            h.append(f'<tr><td>{SETNAME[lang][s]}</td>' + ''.join(f'<td class="num">{ns(layer(t[m])["median"], lang)}</td>' for m in METH) + '</tr>')
        h.append('</tbody></table></div>')
    h.append(f'<p class="note small">' + ('Skróty: ' if lang == 'pl' else 'Abbreviations: ') + '; '.join(f'{MSHORT[m]} = {MNAME[m]}' for m in METH) + '.</p>')
    h.append(f'<div class="tw"><table class="t small"><caption>{T["t_ratio_cap"]}</caption><thead><tr>' + ''.join(f'<th{" class=\"num\"" if i else ""}>{x}</th>' for i, x in enumerate(T['ratio_head'])) + '</tr></thead><tbody>')
    for s in SETS:
        h.append(f'<tr><td>{SETNAME[lang][s]}</td>' + ''.join(cell(ratio(c, s, 'FLINT_prime', mo), lang) for c in ('dist', 'native') for mo in 'DF') + '</tr>')
    h.append('</tbody></table></div>')
    h.append(f'<figure class="fig">{svg(lang, T)}<figcaption>{T["fig_cap"]}</figcaption></figure>')
    h.append(T['res_text'])
    om = ('GMP25', 'GMP50', 'PARI_pseudo', 'PARI_prime')
    h.append(f'<div class="tw"><table class="t small"><caption>{T["t_other_cap"]}</caption><thead><tr><th>{T["set_head"]}</th>' + ''.join(f'<th class="num">{MSHORT[m]}</th>' for m in om) + '</tr></thead><tbody>')
    for s in SETS: h.append(f'<tr><td>{SETNAME[lang][s]}</td>' + ''.join(f'<td class="num">{num(ratio("native", s, m, "F")["median"], lang)}</td>' for m in om) + '</tr>')
    h.append('</tbody></table></div>')
    h += [f'<h2>{T["h_protoexp"]}</h2>', T['protoexp'], f'<h2>{T["h_disc"]}</h2>', T['disc']]
    cap = {'pl': 'Tabela 6.5. Dopasowane kompilacje FLINT: iloraz czasów <code>n_is_prime</code> (mediana z 8 serii, 95-procentowy przedział bootstrapowy). „Kompilacja”: natywny 3.4.0 / pakiet 3.4.0; „wersja”: natywny 3.6.0 / natywny 3.4.0 (te same flagi).',
           'en': 'Table 6.5. Matched FLINT builds: ratio of <code>n_is_prime</code> times (median of 8 series, 95 % bootstrap interval). “Build”: native 3.4.0 / packaged 3.4.0; “version”: native 3.6.0 / native 3.4.0 (same flags).'}[lang]
    hd = {'pl': ['zbiór', 'kompilacja', 'wersja', 'łącznie'], 'en': ['set', 'build', 'version', 'combined']}[lang]
    h.append(f'<div class="tw"><table class="t small"><caption>{cap}</caption><thead><tr>' + ''.join(f'<th{" class=\"num\"" if i else ""}>{x}</th>' for i, x in enumerate(hd)) + '</tr></thead><tbody>')
    for s_ in SETS:
        m = MF[s_]
        h.append(f'<tr><td>{SETNAME[lang][s_]}</td>' + ''.join(f'<td class="num">{num(m[k]["median"], lang, 3)} <small>[{num(m[k]["ci95"][0], lang, 3)}; {num(m[k]["ci95"][1], lang, 3)}]</small></td>' for k in ('native34_over_dist34', 'native36_over_native34', 'native36_over_dist34')) + '</tr>')
    h += ['</tbody></table></div>', '</section>']
    html = '\n'.join(h)
    f = facts(lang); f.update(versions())
    f['b6_load_dist'] = num(tel['dist']['load1']['median'], lang); f['b6_load_nat'] = num(tel['native']['load1']['median'], lang)
    f['b6_freq_dist'] = num(tel['dist']['frequency_khz']['median'] / 1e6, lang); f['b6_freq_nat'] = num(tel['native']['frequency_khz']['median'] / 1e6, lang)
    w = [tel[c]['wall_over_thread_cpu'] for c in tel]
    f['b6_wall'] = f"{num(min(x['min'] for x in w), lang, 3)}–{num(max(x['max'] for x in w), lang, 3)}"
    f['b6_mpu_r64'] = ns(C['native']['datasets']['rand64']['timings_ns']['MPU_is_prime']['perl_api']['median'], lang)
    f['b6_mpu_p64'] = ns(C['native']['datasets']['prime64']['timings_ns']['MPU_is_prime']['perl_api']['median'], lang)
    d = HERE / 'src' / lang; d.mkdir(parents=True, exist_ok=True)
    (d / '06.html').write_text(html)
    fj = d / 'facts.json'; old = json.loads(fj.read_text()) if fj.exists() else {}
    old.update(f); fj.write_text(json.dumps(old, ensure_ascii=False, indent=1))
    print(lang, len(html), 'bytes; facts', len(f))

for lang in ('pl', 'en'): build(lang)
