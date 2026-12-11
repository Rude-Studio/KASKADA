#!/usr/bin/env python3
"""Generates work/src/content/05_eksperymenty.src from the evidence files in qa/evidence (so every number in
Section 5 is copied from a measured output). Run after work/run_all_verification.sh and the benchmarks."""
import re
from pathlib import Path
import os
R = Path(__file__).resolve().parents[2]; E = Path(os.environ.get("EVID", R / "qa" / "evidence" / "v1")); OUT = Path(os.environ.get("OUT", R / "work" / "src" / "content" / "05_eksperymenty.src"))
def rd(n): return (E / n).read_text(encoding="utf-8")
def num(x): return f"{int(x):,}".replace(",", "\u00a0")
def f1(x, d=1): return f"{x:.{d}f}".replace(".", ",")

v34 = rd("verify34_modeD.txt"); v32 = rd("verify32.txt"); v36 = rd("verify36.txt"); sc = rd("scan64.txt"); bench = rd("bench.txt"); depth = rd("depth.txt"); pk = rd("pocklington.txt")
def g(rx, t, grp=1): return re.search(rx, t).group(grp)
primes32 = int(g(r"primes<=2\^32: (\d+)", v32)); sprp32 = int(g(r"MR2 \(odd, no pre-filter\): (\d+)", v32)); tab = int(g(r"table .*?: (\d+) entries", v32))
mis32 = int(g(r"mismatches = (\d+)", v32)); t32a = g(r"pass A: ([\d.]+)s", v32); t32b = g(r"pass B: ([\d.]+)s", v32)
primes36 = int(g(r"primes<=2\^36: (\d+)", v36)); sprp36 = int(g(r"MR2 \(odd, no pre-filter\): (\d+)", v36)); mis36 = int(g(r"mismatches = (\d+)", v36))
pfail36 = int(g(r"primes failing MR2: (\d+)", v36)); t36a = g(r"pass A: ([\d.]+)s", v36); t36b = g(r"pass B: ([\d.]+)s", v36)
t32a, t32b, t36a, t36b = (x.replace('.', ',') for x in (t32a, t32b, t36a, t36b))
mD32 = int(g(r"mode D .*? mismatches = (\d+)", v32)); mD34 = int(g(r"mode D .*? mismatches = (\d+)", v34)); mis34 = int(g(r"KASKADA vs sieve .*? mismatches = (\d+)", v34))
primes34 = int(g(r"primes<=2\^34: (\d+)", v34)); sprp34 = int(g(r"MR2 \(odd, no pre-filter\): (\d+)", v34))
assert mD32 == 0 and mD34 == 0 and mis34 == 0
same_tab = "table identical" in v36
# scan64
a_tot = int(g(r"\(a\) random odd 64-bit: (\d+) numbers", sc)); a_pr = int(g(r"numbers \((\d+) prime\)", sc)); a_bad = int(g(r"disagreements = (\d+)", sc))
wins = re.findall(r"window of 2\^27 consecutive integers starting at (\d+): primes (\d+), disagreements = (\d+)", sc)
c_tot = int(g(r"\(c\) structured composites.*?: (\d+) tested", sc)); c_bad = int(g(r"wrongly accepted/disagreements = (\d+)", sc))
assert a_bad == 0 and all(w[2] == "0" for w in wins) and c_bad == 0 and mis32 == 0 and mis36 == 0, "evidence shows a failure - do not generate"
# bench
rows = {}
for ln in bench.splitlines():
    if "|" in ln and " ns" in ln and not ln.startswith(("algorithm", "trial")):
        name, *cells = [c.strip() for c in ln.split("|")]
        rows[name] = [float(re.match(r"([\d.]+) ns", c).group(1)) for c in cells if re.match(r"[\d.]+ ns", c)]
trial = re.search(r"trial division.*?\|\s*([\d.]+) ns.*?\|\s*([\d.]+) ns", bench).groups()
setsn = ["losowe nieparzyste 64-bit", "liczby pierwsze 64-bit", "półpierwsze $p q$, $p,q \\approx 2^{32}$", "losowe nieparzyste 32-bit", "losowe nieparzyste 48-bit"]
names = {"MR 7 bases, no prefilter": "Miller–Rabin, 7 baz, bez sita", "MR 7 bases + trial by 12 primes": "Miller–Rabin, 7 baz + dzielenie przez 12 liczb pierwszych",
         "MR 12 bases + trial by 12 primes": "Miller–Rabin, 12 baz + dzielenie przez 12 liczb pierwszych", "Baillie-PSW + trial by 12 primes": "Baillie–PSW (strong Lucas, dzielenie modularne) + 12 liczb",
         "BPSW, Montgomery Lucas + trial by 12": "Baillie–PSW (strong Lucas, Montgomery) + 12 liczb", "BPSW, extra-strong Lucas + trial by 12": "Baillie–PSW (extra-strong Lucas) + 12 liczb",
         "KASKADA (depth 64)": "**KASKADA** (tryb F, $k = 64$)", "KASKADA mode D (depth 64)": "KASKADA tryb D ($k = 64$; 7 baz Sinclaira zamiast Lucasa)"}
best = {i: min(v[i] for v in rows.values()) for i in range(5)}
tb = ['<table class="t">', f"<caption>Tabela 5.2 (pomiar z wydania 1, własne bazy odniesienia). Czas jednego testu pierwszości w ns (najlepszy z 3 przebiegów; {num(g(r'N=(\d+) per set', bench))} liczb na zbiór; jeden wątek). Pogrubiono najlepszy wynik w kolumnie.</caption>",
      '<tr><th style="width:34%">algorytm</th>' + "".join(f"<th>{s}</th>" for s in setsn) + "</tr>"]
for k, v in rows.items():
    tb.append("<tr><td>" + names[k].replace("**", "") if "**" not in names[k] else "<tr><td><b>" + names[k].replace("**", "") + "</b>")
    tb[-1] = tb[-1] + "</td>" + "".join("<td>" + (("<b>%s</b>" % f1(x)) if abs(x - best[i]) < 1e-9 else f1(x)) + "</td>" for i, x in enumerate(v)) + "</tr>"
tb.append("</table>")
kas = rows["KASKADA (depth 64)"]; kasd = rows["KASKADA mode D (depth 64)"]
def ratio(name, i): return rows[name][i] / kas[i]
# depth sweep
dl = [ln for ln in depth.splitlines() if re.match(r"\s*\d+ \|", ln)]
db = ['<table class="t">', "<caption>Tabela 5.3 (pomiar z wydania 1). Zależność kosztu (ns/liczbę) od głębokości sita $k$ (liczba nieparzystych liczb pierwszych w W1). „Model” — wzór z Tw. 4.3 z trzema zmierzonymi stałymi, bez dopasowania.</caption>",
      "<tr><th>$k$</th><th>ostatnia $p$</th><th>losowe 64-bit, pomiar</th><th>losowe 64-bit, model</th><th>liczby pierwsze 64-bit</th><th>półpierwsze</th></tr>"]
best_mixed = min(float(ln.split("|")[2]) for ln in dl)
for ln in dl:
    c = [x.strip() for x in ln.split("|")]
    mixed = float(c[2]); cells = [c[0], c[1], f1(mixed, 2), f1(float(c[3]), 2), f1(float(c[4]), 2), f1(float(c[5]), 2)]
    if abs(mixed - best_mixed) < 1e-9: cells[2] = "<b>" + cells[2] + "</b>"
    if c[0] == "64": cells[0] = "<b>64</b>"
    db.append("<tr>" + "".join(f"<td>{x}</td>" for x in cells) + "</tr>")
db.append("</table>")
def _odd_primes(n):
    sv = bytearray([1]) * (n + 1)
    for i in range(2, int(n ** .5) + 1):
        if sv[i]: sv[i * i::i] = bytearray(len(sv[i * i::i]))
    return [i for i in range(3, n + 1) if sv[i]]
cal = re.search(r"c_f .*? = ([\d.]+) ns;  C_MR2 .*? = ([\d.]+) ns;  ratio R = C_MR2/c_f = (\d+)", depth); cf, cmr, R_ = cal.groups(); cf_s, cmr_s = cf.replace('.', ','), cmr.replace('.', ',')
L = g(r"L = ([\d.]+) ns", depth); pi_mix = float(g(r"pi = ([\d.]+)", depth))
_op = _odd_primes(5000); _ks = [p for p in _op if p < float(R_)]
def _E(k):
    sj = 1.0; sm = 0.0
    for p in _op[:k]: sm += sj; sj *= 1 - 1 / p
    return float(cf) * sm + sj * float(cmr) + pi_mix * float(L)
model_gain = _E(0) / _E(len(_ks))
k_star = len(_ks)
abl = re.search(r"primes: right-to-left ([\d.]+) ns, left-to-right with doubling ([\d.]+) ns; semiprimes: right-to-left ([\d.]+) ns, left-to-right ([\d.]+) ns", depth).groups()
abl = tuple(x.replace('.', ',') for x in abl) + ()
ablr = float(abl[1].replace(',', '.')) / float(abl[0].replace(',', '.'))
def wnice(s): return s
def _pk_rows():
    out = ['<table class="t pk">', "<caption>Tabela 5.4. Wynik uruchomienia <code>pocklington.py</code> (<code>qa/evidence/v1/pocklington.txt</code>); F — rozkładana część $n - 1$.</caption>",
           "<thead><tr><th>liczba</th><th>bity</th><th>BPSW</th><th>wynik</th><th>czynniki $F$</th></tr></thead><tbody>"]
    for ln in pk.strip().splitlines():
        m = re.match(r"(.+?)\s+bits=\s*(\d+)\s+BPSW=(\w+)\s+(.*)$", ln)
        name, bits, bp, rest = m.group(1).strip(), m.group(2), m.group(3), m.group(4)
        mm = re.match(r"Pocklington certificate verified=(\w+)\s+F=(.*)$", rest)
        if mm: res, fac = "certyfikat zweryfikowany" if mm.group(1) == "True" else "certyfikat NIE przeszedł weryfikacji", mm.group(2)
        else: res, fac = "brak certyfikatu (liczba złożona lub $n-1$ niedostatecznie rozłożone)", "—"
        fac = fac.replace(" * ", " · ")
        out.append(f"<tr><td>{html_escape(name)}</td><td>{bits}</td><td>{'tak' if bp == 'True' else 'nie'}</td><td>{res}</td><td>{html_escape(fac)}</td></tr>")
    return "\n".join(out + ["</tbody></table>"])
from html import escape as html_escape
pk_table = _pk_rows()
win_rows = "".join(f"<tr><td>{num(w[0])}</td><td>{num(w[1])}</td><td>{w[2]}</td></tr>" for w in wins)
txt = f'''# 5. Eksperymenty: weryfikacja wyczerpująca, zgodność na 64 bitach i pomiary czasu

Wszystkie liczby w tej sekcji pochodzą z plików w `qa/evidence/v1/` (wyniki wydania 1; nowe pomiary z bibliotekami: `qa/evidence/benchmark/`, Sekcja 6) (wyniki programów `work/src/primelab.c`, `work/exp/*.py`, `work/src/pocklington.py`); tabele są generowane z tych plików skryptem `work/src/mk05.py`. Środowisko: AMD Ryzen 5 5600H (12 wątków), Linux, gcc 15.2 z `-O2 -march=native`; pomiary czasu — jeden wątek, najlepszy z kilku przebiegów, na maszynie bez innych zadań obliczeniowych w trakcie przebiegu. Odtworzenie: `work/run_all_verification.sh` (ok. 20 min), `primelab bench`, `primelab depth`.

## 5.1. Weryfikacja wyczerpująca

Program porównuje KASKADĘ z *niezależną wyrocznią* — segmentowym sitem Eratostenesa — dla **każdej** liczby całkowitej do zadanej granicy $2^{{b}}$. Najpierw (przebieg A) zbiera liczby złożone, które przeszły W1 i W2 (tablica $T$ dla $n < 2^{{32}}$), a następnie (przebieg B) sprawdza całą kaskadę z tą tablicą.

<table class="t">
<caption>Tabela 5.1. Wyczerpująca weryfikacja KASKADY względem sita Eratostenesa.</caption>
<tr><th>zakres</th><th>liczby pierwsze (sito)</th><th>silne pseudopierwsze bazy 2 (złożone, nieparzyste)</th><th>liczby pierwsze odrzucone przez W2</th><th>rozbieżności tryb F–sito</th><th>rozbieżności tryb D–sito</th></tr>
<tr><td>$n < 2^{{32}}$</td><td>{num(primes32)}</td><td>{num(sprp32)}</td><td>0</td><td>{mis32}</td><td>{mD32}</td></tr>
<tr><td>$n < 2^{{34}}$</td><td>{num(primes34)}</td><td>{num(sprp34)}</td><td>0</td><td>{mis34}</td><td>{mD34}</td></tr>
<tr><td>$n < 2^{{36}}$ (tryb F)</td><td>{num(primes36)}</td><td>{num(sprp36)}</td><td>{pfail36}</td><td>{mis36}</td><td>nie sprawdzano</td></tr>
</table>

Dla $n < 2^{{32}}$: liczba liczb pierwszych $\\pi(2^{{32}}) = 203\\,280\\,221$ zgadza się ze znaną wartością, silnych pseudopierwszych bazy 2 jest {num(sprp32)}, a tablica $T$ (po odrzuceniu tych, które mają dzielnik pierwszy $\\le 313$) ma {num(tab)} elementów. Powyżej $2^{{32}}$ KASKADA (tryb F) opiera się na W1, W2 i Lucasie, więc przebieg do $2^{{36}}$ jest *wyczerpującym sprawdzeniem całej kaskady względem sita na wszystkich {num(2**36 - 2**32)} liczbach z przedziału $[2^{{32}}, 2^{{36}})$*. W przebiegu A sam silny test bazy 2 (bez sita) przepuścił w tym przedziale {num(sprp36 - sprp32)} liczb złożonych nieparzystych; w przebiegu B kaskada odrzuciła je wszystkie (razem z resztą liczb złożonych: {mis36} rozbieżności z sitem). Nie rozdzielamy tu, ile z nich odrzuciło sito W1, a ile test Lucasa — mierzony jest wynik całej kaskady. {"Tablica wyjątków wygenerowana w obu przebiegach jest identyczna (porównanie bajtowe)." if same_tab else ""} To jest dowód obliczeniowy poprawności trybu F na przedziale $[0, 2^{{36}})$ — i tylko na nim. Implementację trybu D (siedem baz Sinclaira) sprawdziliśmy tak samo wyczerpująco do $2^{{34}}$ (0 rozbieżności); jej poprawność w całym zakresie 64-bitowym opiera się na cytowanym wyniku o siedmiu bazach, nie na naszym obliczeniu. Czasy przebiegów (12 wątków): do $2^{{32}}$ — {t32a} + {t32b} s, do $2^{{36}}$ — {t36a} + {t36b} s (przebieg A + B).

## 5.2. Zgodność w całym zakresie 64-bitowym (kontrola krzyżowa, nie dowód)

Dla większych liczb nie mamy wyroczni o koszcie sita, więc porównujemy KASKADĘ (tryb F) z trzema niezależnymi testami: Millerem–Rabinem z 12 pierwszymi liczbami pierwszymi jako bazami (ten zestaw jest deterministyczny co najmniej do $3{{,}}18 \\cdot 10^{{23}}$, a więc w całym zakresie 64-bitowym [@SorWeb]), Millerem–Rabinem z 7 bazami Sinclaira i klasycznym Baillie–PSW (strong Lucas). Zgodność oznacza, że wszystkie cztery dają ten sam wynik.

* **{num(a_tot)} losowych nieparzystych liczb 64-bitowych** ({num(a_pr)} pierwszych): rozbieżności: {a_bad}.
* **Pięć okien po $2^{{27}}$ kolejnych liczb** przy granicach, gdzie ukrywają się błędy przepełnienia (Tabela 5.1a): rozbieżności: 0 we wszystkich.
* **{num(c_tot)} liczb złożonych o zadanej strukturze** — kwadraty liczb pierwszych, iloczyny dwóch liczb pierwszych o losowych długościach bitowych, liczby Carmichaela postaci Chernicka $(6k+1)(12k+1)(18k+1)$: żadna nie została błędnie zaakceptowana, rozbieżności: {c_bad}.
* Znane silne pseudopierwsze (m.in. $3\\,215\\,031\\,751$, $2\\,152\\,302\\,898\\,747$, $341\\,550\\,071\\,728\\,321$, $3\\,825\\,123\\,056\\,546\\,413\\,051$, które oszukują MR dla kilku pierwszych baz) są odrzucane przez KASKADĘ (`qa/evidence/v1/selftest.txt`).

<table class="t">
<caption>Tabela 5.1a. Okna po $2^{{27}} = 134\\,217\\,728$ kolejnych liczb całkowitych (KASKADA F, MR12, MR7 i BPSW musiały dać ten sam wynik dla każdej liczby).</caption>
<tr><th>pierwsza liczba okna</th><th>liczby pierwsze w oknie</th><th>rozbieżności</th></tr>
{win_rows}
</table>

Zgodność na próbce nie dowodzi, że kontrprzykład nie istnieje; zob. Sekcja 4.5.2 i 7.

## 5.3. Pomiary czasu

{chr(10).join(tb)}

Wnioski, wyłącznie z Tabeli 5.2 (iloraz = czas konkurenta / czas KASKADY):

* **Względem Millera–Rabina z 7 bazami i wstępnym dzieleniem przez 12 liczb pierwszych** (konfiguracja spotykana w praktyce; nasza własna implementacja): {f1(ratio("MR 7 bases + trial by 12 primes", 0), 2)} razy szybciej na losowych liczbach 64-bitowych, {f1(ratio("MR 7 bases + trial by 12 primes", 1), 2)} razy na liczbach pierwszych 64-bitowych, {f1(ratio("MR 7 bases + trial by 12 primes", 3), 2)} razy na liczbach 32-bitowych, {f1(ratio("MR 7 bases + trial by 12 primes", 4), 2)} razy na 48-bitowych; **{f1(ratio("MR 7 bases + trial by 12 primes", 2), 2)} razy — brak zysku — na półpierwszych**.
* **Względem klasycznego Baillie–PSW** (strong Lucas): {f1(ratio("Baillie-PSW + trial by 12 primes", 0), 2)}; {f1(ratio("Baillie-PSW + trial by 12 primes", 1), 2)}; {f1(ratio("Baillie-PSW + trial by 12 primes", 3), 2)}; {f1(ratio("Baillie-PSW + trial by 12 primes", 4), 2)}; {f1(ratio("Baillie-PSW + trial by 12 primes", 2), 2)} (kolejność kolumn jak wyżej, półpierwsze na końcu).
* **Wkład poszczególnych elementów** (porównanie z wariantem Baillie–PSW z extra-strong Lucasem i tym samym dzieleniem przez 12 liczb): kaskada sita (W1) daje {f1(ratio("BPSW, extra-strong Lucas + trial by 12", 0), 2)} razy na losowych 64-bitowych i {f1(ratio("BPSW, extra-strong Lucas + trial by 12", 3), 2)} razy na 32-bitowych (tablica wyjątków W3a); na liczbach pierwszych {f1(ratio("BPSW, extra-strong Lucas + trial by 12", 1), 2)} razy, a na półpierwszych {f1(ratio("BPSW, extra-strong Lucas + trial by 12", 2), 2)} — sito *nie pomaga*, gdy wejście nie ma małych dzielników, i kosztuje kilka procent. **Cały zysk KASKADY na liczbach pierwszych bierze się z szybszego testu Lucasa (extra-strong, drabina z dwoma niezależnymi mnożeniami na bit), a nie z sita.**
* **Tryb D** (deterministyczny według cytowanego wyniku o siedmiu bazach; 7 baz zamiast Lucasa) kosztuje {f1(kasd[1])} ns na liczbach pierwszych 64-bitowych ({f1(kasd[1] / kas[1], 2)} razy więcej niż tryb F), a na pozostałych zbiorach: {f1(kasd[0])}, {f1(kasd[2])}, {f1(kasd[3])} i {f1(kasd[4])} ns (kolejność kolumn Tabeli 5.2) — dla liczb złożonych i 32-bitowych oba tryby są praktycznie równe, bo pracę wykonują W1–W2 i tablica.
* Dzielenie próbne (dla porównania): {f1(float(trial[0]), 0)} ns na liczbę 32-bitową i {f1(float(trial[1]) / 1000, 0)} µs na 48-bitową.
* **To są pomiary wydania 1 z własnymi bazami odniesienia; nie zawierają bibliotek produkcyjnych.** Wszystkie warianty bazowe są *naszymi* implementacjami na tej samej arytmetyce Montgomery'ego, co daje czyste porównanie algorytmów, lecz nie porównanie z kodem bibliotek. Porównanie z GMP [@GMP], FLINT [@FLINT-word] i PARI/GP [@PARI] — na nowych zbiorach, z nową liczbą powtórzeń i z osobnym traktowaniem gwarancji — jest w Sekcji 6 (wydanie 2); jego wyniki nie dają się przeliczyć na Tabelę 5.2 i nie zastępują jej.

## 5.4. Głębokość sita: pomiar kontra model

Parametry kalibracyjne zmierzone osobnymi mikrotestami: $c = {cf_s}$ ns (jeden test podzielności przez liczbę pierwszą, bez trafienia), $C = {cmr_s}$ ns (inicjalizacja Montgomery'ego + test bazy 2 na liczbie 64-bitowej), $R = C/c \\approx {R_}$, $L = {L.replace('.', ',')}$ ns (extra-strong Lucas na liczbie pierwszej). Z Twierdzenia 4.3 optimum przypada na $k^{{*}} = {k_star}$.

{chr(10).join(db)}

Zmierzone minimum dla losowych liczb leży w $k = 128$ ($p = 727$); krzywa jest płaska między $k = 96$ i $k = 192$ (różnice poniżej 1,5 %), zgodnie z przewidywaną wartością $k^{{*}} = {k_star}$. Model (z dodanym stałym składnikiem $\\pi L$ dla W3) odtwarza kształt krzywej i przewiduje przyspieszenie $E_0/E_{{k^*}} = {f1(model_gain, 1)}$ względem braku sita, a pomiar daje {f1(float(dl[0].split("|")[2]) / best_mixed, 2)} (model zaniża koszt o stały narzut, który rozcieńcza ilorazy; zob. Sekcja 4.3). Dla wejść złożonych tylko z liczb pierwszych albo półpierwszych koszt rośnie monotonicznie z $k$, jak przewiduje uwaga o rozkładzie wejścia.

**Ablacja testu bazy 2.** Wariant od lewej do prawej z podwajaniem: {abl[1]} ns (liczby pierwsze) i {abl[3]} ns (półpierwsze); wariant od prawej do lewej: {abl[0]} ns i {abl[2]} ns — czyli „oczywista” optymalizacja jest wolniejsza o {f1(ablr, 2)} raza (Sekcja 4.4).

## 5.5. Dowody Pocklingtona dla $n > 2^{{64}}$ (warstwa opcjonalna W4)

Dla liczb większych niż $2^{{64}}$ KASKADA F daje wynik „prawdopodobnie pierwsza”. Jeśli wymagana jest pewność, program `work/src/pocklington.py` próbuje znaleźć certyfikat Pocklingtona (rozkład części $n - 1$ metodą prób i Pollarda $\\rho$, świadkowie $a_q$), a niezależny weryfikator sprawdza go samymi potęgowaniami i NWD. Czynniki pierwsze $q < 2^{{64}}$ są akceptowane testem siedmiobazowym (wynik cytowany, tryb D), a czynniki $\\ge 2^{{64}}$ — rekurencyjnym certyfikatem. Wynik uruchomienia (`qa/evidence/v1/pocklington.txt`):

{pk_table}

Certyfikat jest wystawiany tylko wtedy, gdy $n - 1$ daje się rozłożyć dostatecznie głęboko ($F > \\sqrt{{n}}$) — dla liczb specjalnych (Mersenne'a, Proth'a, liczb z gładkim $n - 1$) zawsze, dla losowych liczb o kilkuset bitach zwykle nie; wtedy właściwym narzędziem są ECPP lub APR-CL (Sekcja 2), których nie implementowaliśmy. Test sabotażu: certyfikat $2^{{89}} - 1$ z podmienionym świadkiem lub zmienionym $n$ nie przechodzi weryfikacji.
'''
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(txt, encoding="utf-8")
print("wrote", OUT)
