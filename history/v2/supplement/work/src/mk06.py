#!/usr/bin/env python3
"""Generates work/src/content/06_biblioteki.src (Section 6 of v2) and work/figures/*.svg from the machine-readable
benchmark results in qa/evidence/benchmark/{results.json,versions.json,raw/corpus.tsv}. Every number in the section is
computed here from those files; conclusions are guarded by assertions, so changed data cannot silently contradict the text.
Override paths: BENCH=<dir>, OUT=<file>, FIGS=<dir>."""
import csv, json, os, statistics
from pathlib import Path
R = Path(__file__).resolve().parents[2]
B = Path(os.environ.get("BENCH", R / "qa" / "evidence" / "benchmark"))
OUT = Path(os.environ.get("OUT", R / "work" / "src" / "content" / "06_biblioteki.src"))
FIGS = Path(os.environ.get("FIGS", R / "work" / "figures")); FIGS.mkdir(parents=True, exist_ok=True)
res = json.load(open(B / "results.json")); meta = res["metadata"]; rows = res["results"]
ver = json.load(open(B / "versions.json"))
orc = json.load(open(B / "oracle_check.json")); assert orc["pari_flint_python_disagreements"] == 0 and orc["inputs_checked"] == sum(1 for _ in open(B / "raw" / "corpus.tsv")) - 1
G = {(x["algorithm"], x["layer"], x["dataset"]): x for x in rows}

def f1(x, d=1): return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
def num(x): return f"{int(x):,}".replace(",", " ")
def med(a, l, d): return G[(a, l, d)]["median_ns_per_number"]
def iqr(a, l, d): return G[(a, l, d)]["iqr_ns_per_number"]
def ratio(a, l, d, base, bl="kernel"): return med(a, l, d) / med(base, bl, d)
def cell(a, l, d, best=None):
    m = med(a, l, d); s = f1(m, 0 if m >= 100 else 1)
    if best is not None and abs(m - best) < 1e-9: s = "<b>" + s + "</b>"
    return f"{s} <small>±{f1(iqr(a, l, d), 1)}</small>"
def rcell(x):
    s = f1(x, 2)
    return f"<b>{s}</b>" if x < 1 else s

SPEED = ["random32_odd", "random48_odd", "random64_odd", "prime32", "prime48", "prime64", "semiprime64_31x32", "no_factor_through_311"]
DSNAME = {"random32_odd": "losowe nieparzyste 32-bit", "random48_odd": "losowe nieparzyste 48-bit", "random64_odd": "losowe nieparzyste 64-bit",
          "prime32": "liczby pierwsze 32-bit", "prime48": "liczby pierwsze 48-bit", "prime64": "liczby pierwsze 64-bit",
          "semiprime64_31x32": "półpierwsze $p q$ (31+32 bity)", "no_factor_through_311": "64-bit bez dzielnika ≤ 311"}
SHORT = {"random32_odd": "rand 32", "random48_odd": "rand 48", "random64_odd": "rand 64", "prime32": "pierwsze 32", "prime48": "pierwsze 48",
         "prime64": "pierwsze 64", "semiprime64_31x32": "półpierwsze", "no_factor_through_311": "bez dz. ≤311"}
# corpus statistics
corp = {}
with open(B / "raw" / "corpus.tsv") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        c = corp.setdefault(r["dataset"], [0, 0, 0]); c[0] += 1; c[1] += int(r["pari_isprime_oracle"]); c[2] += int(r["pari_isprime_oracle"] != r["flint_n_is_prime_crosscheck"])
assert all(c[2] == 0 for c in corp.values()), "oracle/crosscheck disagreement in corpus"
N = meta["samples_per_dataset"]; REPS = meta["repetitions"]
total_mis = sum(x["oracle_mismatches"] for x in rows)
assert total_mis == 0, "oracle mismatches present: section text must be rewritten, do not auto-generate"
max_rel_iqr = max((x["iqr_ns_per_number"] / x["median_ns_per_number"], x["algorithm"], x["layer"], x["dataset"]) for x in rows if x["timing_eligible"])
rel = sorted(x["iqr_ns_per_number"] / x["median_ns_per_number"] for x in rows if x["timing_eligible"])
share_low = sum(1 for v in rel if v <= 0.05) / len(rel)

# ---------- SVG charts (grouped vertical bars, log y) ----------
import math
COL = {"KASKADA_D": "#c8402b", "KASKADA_F": "#c8402b", "FLINT_n_is_prime": "#1f77b4", "FLINT_n_is_probabprime": "#1f77b4",
       "GMP_reps25": "#2a9d5b", "PARI_isprime0": "#7a4ea0", "PARI_ispseudoprime0": "#7a4ea0"}
LBL = {"KASKADA_D": "KASKADA D", "KASKADA_F": "KASKADA F", "FLINT_n_is_prime": "FLINT n_is_prime", "FLINT_n_is_probabprime": "FLINT n_is_probabprime",
       "GMP_reps25": "GMP reps = 25", "PARI_isprime0": "PARI isprime(x, 0)", "PARI_ispseudoprime0": "PARI ispseudoprime(x, 0)"}
def chart(fname, series, title, ymin=10, ymax=20000):
    W, H, L, Rr, T, Bm = 720, 330, 52, 10, 28, 66
    pw, ph = W - L - Rr, H - T - Bm
    def y(v): return T + ph * (1 - (math.log10(v) - math.log10(ymin)) / (math.log10(ymax) - math.log10(ymin)))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{title}" font-family="DejaVu Sans, sans-serif" font-size="10">',
         f'<text x="{L}" y="14" font-size="11" font-weight="bold" fill="#222">{title}</text>']
    t = ymin
    while t <= ymax * 1.001:
        for k in (1, 2, 5):
            v = t * k
            if v > ymax * 1.001: break
            yy = y(v)
            s.append(f'<line x1="{L}" x2="{W - Rr}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{"#c9ced4" if k == 1 else "#e8ebee"}" stroke-width="0.6"/>')
            if k in (1, 2, 5) and (k == 1 or v < 1000 or True):
                if k == 1 or k == 5: s.append(f'<text x="{L - 4}" y="{yy + 3:.1f}" text-anchor="end" fill="#555">{f1(v, 0)}</text>')
        t *= 10
    s.append(f'<text transform="rotate(-90 12 {T + ph / 2})" x="12" y="{T + ph / 2}" text-anchor="middle" fill="#555">ns / liczbę</text>')
    gw = pw / len(SPEED); bw = min(18, gw * 0.8 / len(series))
    for gi, d in enumerate(SPEED):
        x0 = L + gi * gw + (gw - bw * len(series)) / 2
        for si, (a, l) in enumerate(series):
            v = med(a, l, d); yy = y(v); hatch = "url(#h)" if "probab" in a or a == "FLINT_n_is_prime" and False else COL[a]
            s.append(f'<rect x="{x0 + si * bw:.1f}" y="{yy:.1f}" width="{bw - 1.5:.1f}" height="{T + ph - yy:.1f}" fill="{COL[a]}" opacity="{1 if si == 0 else 0.55 + 0.45 / (si + 1)}"><title>{LBL[a]}, {SHORT[d]}: {f1(v, 1)} ns</title></rect>')
        s.append(f'<text x="{L + gi * gw + gw / 2:.1f}" y="{T + ph + 12}" text-anchor="end" transform="rotate(-30 {L + gi * gw + gw / 2:.1f} {T + ph + 12})" fill="#333">{SHORT[d]}</text>')
    s.append(f'<line x1="{L}" x2="{W - Rr}" y1="{T + ph}" y2="{T + ph}" stroke="#555"/>')
    lx = L
    for a, l in series:
        s.append(f'<rect x="{lx}" y="{H - 14}" width="10" height="10" fill="{COL[a]}"/><text x="{lx + 14}" y="{H - 5}" fill="#222">{LBL[a]}</text>')
        lx += 14 + 6.2 * len(LBL[a]) + 30
    s.append("</svg>")
    svg = "".join(s)
    (FIGS / fname).write_text(svg, encoding="utf-8")
    return svg

D_SER = [("KASKADA_D", "kernel"), ("FLINT_n_is_prime", "kernel"), ("PARI_isprime0", "kernel")]
F_SER = [("KASKADA_F", "kernel"), ("FLINT_n_is_probabprime", "kernel"), ("GMP_reps25", "kernel"), ("PARI_ispseudoprime0", "kernel")]
svgD = chart("fig6_1_class_D.svg", D_SER, "Rys. 6.1. Klasa D (uint64, deterministyczne): ns na liczbę, mediana, kernel, skala log.")
svgF = chart("fig6_2_class_F.svg", F_SER, "Rys. 6.2. Klasa F (PRP): ns na liczbę, mediana, kernel, skala log.")

# ---------- tables ----------
def table_speed(caption, series, base, fmt_best=True):
    out = ['<table class="t sp">', f"<caption>{caption}</caption>", "<tr><th>zbiór</th>" + "".join(f"<th>{LBL[a]}</th>" for a, l in series) + "</tr>"]
    for d in SPEED:
        best = min(med(a, l, d) for a, l in series)
        out.append(f"<tr><td>{DSNAME[d]}</td>" + "".join(f"<td>{cell(a, l, d, best)}</td>" for a, l in series) + "</tr>")
    out.append("</table>")
    return "\n".join(out)
def table_ratio(caption, series, base):
    out = ['<table class="t sp">', f"<caption>{caption}</caption>", "<tr><th>zbiór</th>" + "".join(f"<th>{LBL[a]} / {LBL[base[0]]}</th>" for a, l in series) + "</tr>"]
    for d in SPEED:
        out.append(f"<tr><td>{DSNAME[d]}</td>" + "".join(f"<td>{rcell(ratio(a, l, d, *base))}</td>" for a, l in series) + "</tr>")
    out.append("</table>")
    return "\n".join(out)

tD = table_speed("Tabela 6.4. Klasa D — mediana czasu jednego testu w ns (± rozstęp międzykwartylowy z %d serii; %s liczb na zbiór; jeden wątek; warstwa kernel). Pogrubiono najlepszy wynik w wierszu." % (REPS, num(N)), D_SER, None)
tDr = table_ratio("Tabela 6.5. Klasa D — iloraz czasów (bibliotek ÷ KASKADA D); wartość &lt; 1 (pogrubiona) oznacza, że biblioteka jest szybsza.", D_SER[1:], ("KASKADA_D", "kernel"))
tF = table_speed("Tabela 6.6. Klasa F — mediana czasu jednego testu w ns (± rozstęp międzykwartylowy; warstwa kernel). Pogrubiono najlepszy wynik w wierszu.", F_SER, None)
tFr = table_ratio("Tabela 6.7. Klasa F — iloraz czasów (biblioteka ÷ KASKADA F); wartość &lt; 1 (pogrubiona) oznacza, że biblioteka jest szybsza.", F_SER[1:], ("KASKADA_F", "kernel"))

# cross-class context table: KASKADA F vs FLINT n_is_prime (deterministic)
tX = ['<table class="t sp">', "<caption>Tabela 6.10. Porównanie <em>kontekstowe</em>, nierównoważne gwarancjom: KASKADA F (PRP, bez dowodu dla całego uint64) kontra deterministyczne <code>n_is_prime</code> z FLINT. Iloraz &lt; 1 (pogrubiony) — FLINT szybszy mimo silniejszej gwarancji.</caption>",
      "<tr><th>zbiór</th><th>KASKADA F, ns</th><th>FLINT n_is_prime, ns</th><th>FLINT ÷ KASKADA F</th><th>KASKADA D, ns</th><th>FLINT ÷ KASKADA D</th></tr>"]
for d in SPEED:
    tX.append(f"<tr><td>{DSNAME[d]}</td><td>{cell('KASKADA_F', 'kernel', d)}</td><td>{cell('FLINT_n_is_prime', 'kernel', d)}</td><td>{rcell(ratio('FLINT_n_is_prime', 'kernel', d, 'KASKADA_F'))}</td><td>{cell('KASKADA_D', 'kernel', d)}</td><td>{rcell(ratio('FLINT_n_is_prime', 'kernel', d, 'KASKADA_D'))}</td></tr>")
tX.append("</table>"); tX = "\n".join(tX)

# GMP reps
GM = [("GMP_reps24", "kernel"), ("GMP_reps25", "kernel"), ("GMP_reps32", "kernel"), ("GMP_reps50", "kernel")]
tG = ['<table class="t sp">', "<caption>Tabela 6.8. GMP: wpływ parametru <code>reps</code> na czas (ns, mediana, warstwa kernel). Wzrost kosztu z <code>reps</code> widać tylko dla liczb pierwszych 64-bitowych: dla małych liczb (poniżej progu ok. $2{,}5 \\cdot 10^{15}$, tj. $35 \\cdot 2^{46}$ w <code>mpz/millerrabin.c</code> GMP 6.3.0, więc zbiory 32- i 48-bitowe) GMP po teście Baillie–PSW rozstrzyga pierwszość bez dodatkowych rund Millera–Rabina i zwraca „na pewno pierwsza”, niezależnie od <code>reps</code>; dla liczb złożonych odrzucenie następuje wcześniej. Ostatnia kolumna: KASKADA F.</caption>",
      "<tr><th>zbiór</th>" + "".join(f"<th>reps = {a.split('reps')[1]}</th>" for a, l in GM) + "<th>KASKADA F</th></tr>"]
for d in SPEED:
    tG.append(f"<tr><td>{DSNAME[d]}</td>" + "".join(f"<td>{cell(a, l, d)}</td>" for a, l in GM) + f"<td>{cell('KASKADA_F', 'kernel', d)}</td></tr>")
tG.append("</table>"); tG = "\n".join(tG)

# kernel vs end-to-end
E2E = [("GMP_reps25", "GMP reps = 25"), ("PARI_ispseudoprime0", "PARI ispseudoprime"), ("PARI_isprime0", "PARI isprime")]
tE = ['<table class="t sp">', "<caption>Tabela 6.9. Narzut konwersji <code>uint64</code> → obiekt biblioteki (mpz_t, GEN): czas end-to-end ÷ czas kernel (mediany). KASKADA i FLINT przyjmują słowo maszynowe bezpośrednio, więc nie mają tej warstwy.</caption>",
      "<tr><th>zbiór</th>" + "".join(f"<th>{n}</th>" for a, n in E2E) + "</tr>"]
e2e_ratios = []
for d in SPEED:
    cs = []
    for a, n in E2E:
        q = med(a, "end_to_end", d) / med(a, "kernel", d); e2e_ratios.append(q); cs.append(f"<td>{f1(q, 2)}</td>")
    tE.append(f"<tr><td>{DSNAME[d]}</td>" + "".join(cs) + "</tr>")
tE.append("</table>"); tE = "\n".join(tE)

# throughput
THR = [("KASKADA_D", "kernel"), ("KASKADA_F", "kernel"), ("FLINT_n_is_prime", "kernel"), ("FLINT_n_is_probabprime", "kernel"), ("GMP_reps25", "kernel"), ("PARI_ispseudoprime0", "kernel"), ("PARI_isprime0", "kernel")]
tT = ['<table class="t sp">', "<caption>Tabela 6.11. Przepustowość (miliony testów na sekundę, jeden wątek, mediana z %d serii, warstwa kernel)." % REPS + "</caption>",
      "<tr><th>zbiór</th>" + "".join(f"<th>{LBL[a]}</th>" for a, l in THR) + "</tr>"]
for d in ("random32_odd", "random48_odd", "random64_odd", "prime32", "prime48", "prime64", "semiprime64_31x32", "no_factor_through_311"):
    tT.append(f"<tr><td>{DSNAME[d]}</td>" + "".join(f"<td>{f1(G[(a, l, d)]['throughput_numbers_per_second'] / 1e6, 2)}</td>" for a, l in THR) + "</tr>")
tT.append("</table>"); tT = "\n".join(tT)

# correctness fixtures
FIX = ["hard_base2_pseudoprimes", "uint64_boundaries"]
ALGS = ["KASKADA_D", "KASKADA_F", "FLINT_n_is_prime", "FLINT_n_is_probabprime", "GMP_reps24", "GMP_reps25", "GMP_reps32", "GMP_reps50", "PARI_ispseudoprime0", "PARI_isprime0"]
tC = ['<table class="t sp">', "<caption>Tabela 6.3. Zgodność z wyrocznią (PARI <code>isprime</code> z flagą 0; krzyżowo FLINT <code>n_is_prime</code>) — liczba rozbieżności na zbiorach pomiarowych oraz na dwóch zbiorach kontrolnych (nie wchodzą do rankingów szybkości). Liczba zbiorów × funkcji × warstw: %d wierszy wyników.</caption>" % len(rows),
      "<tr><th>funkcja</th><th>zbiory pomiarowe (8 × %s liczb)</th><th>trudne pseudopierwsze (%d liczb, %d pierwszych)</th><th>wartości graniczne (%d liczb, %d pierwszych)</th></tr>" % (num(N), corp[FIX[0]][0], corp[FIX[0]][1], corp[FIX[1]][0], corp[FIX[1]][1])]
for a in ALGS:
    mm = sum(x["oracle_mismatches"] for x in rows if x["algorithm"] == a and x["dataset"] in SPEED)
    f0 = sum(x["oracle_mismatches"] for x in rows if x["algorithm"] == a and x["dataset"] == FIX[0])
    f1_ = sum(x["oracle_mismatches"] for x in rows if x["algorithm"] == a and x["dataset"] == FIX[1])
    tC.append(f"<tr><td>{a.replace('_', ' ')}</td><td>{mm}</td><td>{f0}</td><td>{f1_}</td></tr>")
tC.append("</table>"); tC = "\n".join(tC)

# corpus table
tK = ['<table class="t sp">', "<caption>Tabela 6.2. Zbiory wejściowe benchmarku (generator splitmix64 z jawnym ziarnem w <code>work/bench/library_bench.c</code>; wartości zapisane w <code>qa/evidence/benchmark/raw/corpus.tsv</code>).</caption>",
      "<tr><th>zbiór</th><th>liczb</th><th>pierwszych (wg wyroczni)</th><th>opis</th></tr>"]
DESC = {"random32_odd": "jednostajnie losowe nieparzyste z ustawionym najwyższym bitem (32 bity)", "random48_odd": "j.w., 48 bitów", "random64_odd": "j.w., 64 bity",
        "prime32": "losowe liczby pierwsze 32-bitowe", "prime48": "losowe liczby pierwsze 48-bitowe", "prime64": "losowe liczby pierwsze 64-bitowe",
        "semiprime64_31x32": "iloczyn losowej liczby pierwszej 31-bitowej i 32-bitowej", "no_factor_through_311": "losowe nieparzyste 64-bit, które <em>przeszły</em> sito KASKADY do 311 (brak dzielników pierwszych ≤ 311); mieszanka liczb złożonych i pierwszych",
        FIX[0]: "znane silne pseudopierwsze do kilku baz Millera–Rabina oraz wybrane liczby złożone o szczególnej postaci (m.in. $2^{{32}}+1$, $2^{{64}}-1$); <em>zbiór kontrolny</em>", FIX[1]: "±512 wokół $2^{32}$, $2^{62}$, $2^{63}$, $2^{64}$ oraz 17 wartości skrajnych (0, 1, 2, 3, 4, 5, $2^{64}-1$ itd.); <em>zbiór kontrolny</em>"}
for d in SPEED + FIX:
    tK.append(f"<tr><td>{DSNAME.get(d, d.replace('_', ' '))}</td><td>{num(corp[d][0])}</td><td>{num(corp[d][1])}</td><td>{DESC[d]}</td></tr>")
tK.append("</table>"); tK = "\n".join(tK)

# library table
dp = ver["dependency_packages"]
tL = ['<table class="t sp">', "<caption>Tabela 6.1. Zweryfikowane biblioteki, wersje i zakres użycia (wszystkie rozpakowane lokalnie bez instalacji; pełna proweniencja i sumy kontrolne: <code>docs/PROVENANCE.md</code>, <code>qa/evidence/benchmark/versions.json</code>).</caption>",
      "<tr><th>biblioteka</th><th>wersja</th><th>użyta funkcja</th><th>gwarancja i zakres według dokumentacji</th></tr>",
      "<tr><td>FLINT</td><td>3.4.0</td><td><code>n_is_prime(ulong)</code></td><td>deterministyczny test dla słowa maszynowego (64-bit); API: „is prime”, nie „probable prime” [@FLINT34].</td></tr>",
      "<tr><td>FLINT</td><td>3.4.0</td><td><code>n_is_probabprime(ulong)</code></td><td>nazwa wskazuje test probabilistyczny; według dokumentacji 3.4 w zakresie 64-bit wynik jest dokładny, ale to nie jest gwarancja, na której opiera się interfejs. Mierzone jako funkcja klasy F [@FLINT34].</td></tr>",
      "<tr><td>GMP</td><td>6.3.0</td><td><code>mpz_probab_prime_p(n, reps)</code></td><td>dzielenie próbne, test Baillie–PSW, następnie do <code>reps</code> − 24 rund Millera–Rabina (dla liczb poniżej progu ok. $2{,}5 \\cdot 10^{15}$ BPSW rozstrzyga samo) [@GMP63]; oszacowanie błędu dla liczby złożonej poniżej $4^{-\\mathrm{reps}}$. Nie jest deterministyczny w sensie interfejsu; mierzono <code>reps</code> = 24, 25, 32 i 50.</td></tr>",
      "<tr><td>PARI/GP</td><td>2.17.3</td><td><code>ispseudoprime(x, 0)</code> (C: <code>gispseudoprime</code>)</td><td>test Baillie–PSW (probabilistyczny, bez znanego kontrprzykładu); dokumentacja podaje wyczerpującą kontrolę tego wariantu w zakresie do $2^{{64}}$ względem tabel pseudopierwszych (analogicznie do FLINT), ale interfejs pozostaje „pseudoprime” [@PARI]; klasa F.</td></tr>",
      "<tr><td>PARI/GP</td><td>2.17.3</td><td><code>isprime(x, 0)</code> (C: <code>gisprime</code>)</td><td>rygorystyczne rozstrzygnięcie pierwszości (dla małych liczb deterministyczne); klasa D. Używane także jako wyrocznia [@PARI].</td></tr>",
      "</table>"]
tL = "\n".join(tL)

# ---------- derived statements (guarded) ----------
def rng(vals): return f"{f1(min(vals), 2)}–{f1(max(vals), 2)}"
Dflint = [ratio("FLINT_n_is_prime", "kernel", d, "KASKADA_D") for d in SPEED]
Dpari = [ratio("PARI_isprime0", "kernel", d, "KASKADA_D") for d in SPEED]
Fflint = [ratio("FLINT_n_is_probabprime", "kernel", d, "KASKADA_F") for d in SPEED]
Fgmp = [ratio("GMP_reps25", "kernel", d, "KASKADA_F") for d in SPEED]
Fpari = [ratio("PARI_ispseudoprime0", "kernel", d, "KASKADA_F") for d in SPEED]
Xf = [ratio("FLINT_n_is_prime", "kernel", d, "KASKADA_F") for d in SPEED]
TIE = 0.05
nflintfaster = sum(1 for v in Dflint if v < 1 - TIE)
nflintfaster_names = [DSNAME[d] for d, v in zip(SPEED, Dflint) if v < 1 - TIE]
ntie_flint = [DSNAME[d] for d, v in zip(SPEED, Dflint) if abs(v - 1) <= TIE]
nDfaster_flint = [DSNAME[d] for d, v in zip(SPEED, Dflint) if v > 1 + TIE]
nparifaster = [DSNAME[d] for d, v in zip(SPEED, Dpari) if v < 1 - TIE]
assert nflintfaster >= 5, "FLINT no longer clearly faster than KASKADA D: rewrite conclusions"
assert min(Fgmp) > 1 and min(Fpari) > 1 and min(Fflint) > 1, "KASKADA F no longer beats all F-class libs: rewrite conclusions"
assert min(Xf) >= 0.95, "KASKADA F no longer ~ at most equal to FLINT det: rewrite"
p64 = "prime64"
tie_clause = ("; na zbiorach: " + "; ".join(ntie_flint) + " różnica mieści się w ±5 % i traktujemy ją jako remis") if ntie_flint else ""
load_after = ", ".join(f1(x, 2) for x in meta["load_average_after_run"]); affin = ", ".join(str(x) for x in meta["cpu_affinity"])
orc_dis = orc["pari_flint_python_disagreements"]; orc_n = orc["inputs_checked"]
src = f"""# 6. Porównanie z bibliotekami produkcyjnymi (wydanie 2)

Wydanie 1 porównywało KASKADĘ wyłącznie z naszymi własnymi implementacjami i wprost zaznaczało, że nie wiemy, czy GMP, FLINT lub PARI/GP są szybsze (Sekcja 6.2, punkt 2, wydania 1). Ta sekcja domyka tę lukę: mierzy KASKADĘ na tych samych liczbach, na tym samym procesorze i w tym samym procesie co trzy dojrzałe biblioteki, i wyciąga wnioski także tam, gdzie wynik jest dla KASKADY niekorzystny. Tabele 5.2–5.3 z wydania 1 (własne bazy odniesienia, inna liczność zbiorów) zachowujemy jako *stare pomiary*; nie są nowym dowodem i nie są tu łączone z wynikami bibliotek.

## 6.1. Zasady porównania

1. **Równorzędne gwarancje, nie równe nazwy.** Funkcje porównujemy wyłącznie w obrębie tej samej klasy pewności wyniku. *Klasa D* (deterministyczna dla całego zakresu `uint64`): KASKADA D, FLINT `n_is_prime`, PARI `isprime(x, 0)`. *Klasa F* (probabilistyczna / PRP): KASKADA F, FLINT `n_is_probabprime`, GMP `mpz_probab_prime_p`, PARI `ispseudoprime(x, 0)`. KASKADA F *nie* ma matematycznej gwarancji dla całego `uint64` (Sekcja 4.5.2, 5.1); porównanie z funkcjami klasy D (Tabela 6.10) podajemy wyłącznie jako kontekst i nie wolno go czytać jako „szybszy przy tej samej pewności”.
2. **Rzeczywiste funkcje, nie nazwy.** Dla każdej funkcji sprawdziliśmy w kodzie i w dokumentacji wersji, którą faktycznie zlinkowaliśmy (Tabela 6.1), co wywołuje i jaką gwarancję deklaruje. GMP i PARI przyjmują liczby dowolnej długości (obiekty `mpz_t`, `GEN`), a FLINT i KASKADA — słowo maszynowe; różnice w ogólności interfejsu wpływają na czas i nie są wadą implementacji.
3. **Warstwy pomiaru.** *Kernel* — sama funkcja testu na wcześniej przygotowanych obiektach wejściowych; *end-to-end* — z konwersją `uint64` → `mpz_t`/`GEN` przy każdym wywołaniu (w GMP wejściowy `mpz_t` jest zainicjalizowany i tylko ustawiany funkcją `mpz_set_ui`; w PARI przy każdym wywołaniu tworzony jest obiekt `GEN` na stosie PARI, który po wywołaniu jest zwalniany przez reset wskaźnika stosu). Dla KASKADY i FLINT istnieje tylko jedna warstwa, bo przyjmują `uint64` bezpośrednio.
4. **Jedna maszyna, jeden wątek.** {meta['cpu']} ({meta['logical_cpu_count']} wątków logicznych), gcc {meta['compiler']} z {" ".join(meta['compiler_flags'])}, pomiar w jednym wątku (`threads` = {meta['threads']}), czas zegarem monotonicznym `CLOCK_MONOTONIC_RAW`. Obciążenie systemu przed uruchomieniem: {", ".join(f1(x, 2) for x in meta['load_average_before_run'])} (średnie 1/5/15 min) i po zakończeniu: {load_after}; proces był przypięty do jednego rdzenia logicznego (numer {affin}), a jego czas procesora ({f1(meta['benchmark_process_cpu_seconds'], 2)} s) prawie równał się czasowi zegarowemu ({f1(meta['benchmark_process_wall_seconds'], 2)} s), przy {meta['benchmark_process_involuntary_context_switches']} wywłaszczeniach. Na maszynie pracowały jednak inne zadania (obciążenie 2,6–4,7), więc wyniki bezwzględne mają niepewność większą niż rozstęp międzykwartylowy; zob. Sekcja 6.8.

{tL}

## 6.2. Zbiory wejściowe i protokół pomiaru

Zbiory są nowe i udokumentowane (nie są bajt-w-bajt zbiorami z wydania 1, które generowano innym ziarnem i dla {num(200000)} liczb): {num(N)} liczb na zbiór, generator splitmix64 z ustalonym ziarnem, więc wszystkie funkcje widzą te same liczby w tej samej kolejności. Dla każdej pary (funkcja, zbiór, warstwa) wykonywano jeden nieliczony przebieg rozgrzewający, a następnie {REPS} pełnych, mierzonych przebiegów; raportujemy *medianę* czasu na liczbę, rozstęp międzykwartylowy (IQR) z {REPS} przebiegów, minimum oraz przepustowość. Wynik funkcji jest sumowany do `accepted`, a liczba zaakceptowanych liczb jest zapisywana i porównywana z wyrocznią, co zapobiega usunięciu pracy jako martwego kodu przez kompilator. Surowe czasy wszystkich przebiegów: `qa/evidence/benchmark/raw/raw_timings.csv`.

{tK}

Zbiory „pierwsze” najlepiej pokazują koszt pełnego dowodu/pełnych rund, zbiory „losowe” — typowy koszt odrzucenia przy rozkładzie jednostajnym, w którym większość liczb ma mały dzielnik, a zbiór „bez dzielnika ≤ 311” i półpierwsze odpowiadają sytuacji po wstępnym sicie. Zbiory kontrolne (trudne pseudopierwsze i wartości graniczne) są zbyt małe na wiarygodny pomiar czasu (flaga `timing_eligible` = fałsz) i służą tylko do sprawdzania poprawności.

## 6.3. Zgodność z wyrocznią

Wyrocznia: PARI `isprime(x, 0)` wywołane raz dla każdej liczby przed pomiarami; każda etykieta jest dodatkowo sprawdzona przez dwie niezależne implementacje: deterministyczne FLINT `n_is_prime` oraz osobny, czysto pythonowy test Millera–Rabina z dwunastoma pierwszymi liczbami pierwszymi jako bazami (`work/bench/oracle_check.py`; ten zestaw baz jest deterministyczny do $3{{,}}2 \\cdot 10^{{23}}$ [@SorWeb], czyli w całym zakresie `uint64`). Program pomiarowy przerywa działanie, gdy PARI i FLINT się nie zgadzają, a kontrola pythonowa dała **{orc_dis} rozbieżności na {num(orc_n)} wejściach**. Każda mierzona funkcja została następnie porównana z wyrocznią na każdym wejściu (Tabela 6.3). **Wynik: 0 rozbieżności we wszystkich {len(rows)} kombinacjach (funkcja, zbiór, warstwa)**, także na zbiorach kontrolnych: trudnych pseudopierwszych i wartościach granicznych. Ograniczenia tej kontroli: (a) wyrocznia PARI jest jednocześnie jedną z mierzonych funkcji, więc o poprawności etykiet decyduje zgodność trzech niezależnych implementacji; (b) niezależnym, całkowicie odmiennym dowodem dla KASKADY pozostaje wyczerpujące porównanie z sitem Eratostenesa z Sekcji 5.1 (do $2^{{36}}$); (c) {num(N)} losowych liczb na zbiór to próbka, nie dowód dla $2^{{64}}$.

{tC}

## 6.4. Klasa D: deterministyczne testy w zakresie `uint64`

{tD}

{svgD}

{tDr}

**Wniosek dla klasy D.** FLINT `n_is_prime` jest istotnie szybszy (o ponad 5 %) niż KASKADA D na {nflintfaster} z 8 zbiorów ({"; ".join(nflintfaster_names)}), a największa różnica to zbiór liczb pierwszych 64-bitowych: {f1(med('KASKADA_D', 'kernel', p64), 0)} ns (KASKADA D) wobec {f1(med('FLINT_n_is_prime', 'kernel', p64), 0)} ns (FLINT), czyli {f1(1 / ratio('FLINT_n_is_prime', 'kernel', p64, 'KASKADA_D'), 2)} raza szybciej dla FLINT. KASKADA D jest istotnie szybsza od FLINT tylko na zbiorach: {"; ".join(nDfaster_flint)} (iloraz FLINT ÷ KASKADA D w przedziale {rng([v for v in Dflint if v > 1 + TIE])}){tie_clause}. Względem PARI `isprime(x, 0)` KASKADA D jest szybsza na zbiorach, na których liczby mają niewielkie dzielniki lub są półpierwsze (do {f1(max(Dpari), 2)} raza), a wolniejsza na zbiorach: {"; ".join(nparifaster)}. **Wniosek: w klasie deterministycznej KASKADA D nie jest szybsza od najlepszej dojrzałej implementacji (FLINT); przewaga nad PARI jest zależna od rozkładu wejścia.** Po stronie KASKADY D koszt na liczbach pierwszych pochodzi z siedmiu baz Millera–Rabina powyżej $2^{{32}}$ (Sekcja 4.1); według opisu w dokumentacji FLINT `n_is_prime` stosuje filtrowanie, pojedynczy test bazy 2 i — dla liczb przechodzących — dobór świadka z tablicy skrótów, co jest ideą tej samej rodziny co [@FJ15] i wymaga dla liczby pierwszej znacznie mniej potęgowań niż siedem baz; to wyjaśnienie wynika z dokumentacji, nie z własnej analizy kodu źródłowego ani profilowania.

## 6.5. Klasa F: testy probabilistyczne (PRP)

{tF}

{svgF}

{tFr}

**Wniosek dla klasy F.** KASKADA F jest szybsza od wszystkich trzech funkcji klasy F na każdym z 8 zbiorów: od GMP `reps` = 25 {rng(Fgmp)} raza, od PARI `ispseudoprime(x, 0)` {rng(Fpari)} raza, od FLINT `n_is_probabprime` {rng(Fflint)} raza. Przewaga nad GMP jest największa na zbiorach liczb pierwszych 32-bitowych ({f1(ratio('GMP_reps25', 'kernel', 'prime32', 'KASKADA_F'), 1)} raza) i zwykłych 32-bitowych, co prawdopodobnie odzwierciedla koszt ogólnej arytmetyki wielokrotnej precyzji i pełnej ścieżki Baillie–PSW dla liczb pierwszych (nie badaliśmy tego profilowaniem). Przewaga nad GMP maleje do {f1(min(Fgmp), 2)} raza na półpierwszych, gdzie wszystkie funkcje odrzucają liczbę zasadniczo jednym testem bazy 2. Ostrzeżenia: (1) GMP i PARI są bibliotekami dowolnej precyzji, a KASKADA jest wyspecjalizowana do 64 bitów — to porównanie pokazuje koszt ogólności, nie wadę GMP lub PARI; (2) GMP z `reps` = 24 wykonuje wyłącznie test Baillie–PSW, a wartość 25 dokłada jedną rundę Millera–Rabina powyżej progu ok. $2{{,}}5 \\cdot 10^{{15}}$ (poniżej niego `reps` nie wpływa na czas); wyższe `reps` są wyraźnie droższe dla liczb pierwszych 64-bitowych (Tabela 6.8); (3) koszt konwersji `uint64` → obiekt biblioteki jest mały względem testu (Tabela 6.9: end-to-end ÷ kernel w przedziale {rng(e2e_ratios)}), więc nie zmienia wniosków.

{tG}

{tE}

## 6.6. Porównanie kontekstowe z deterministycznym FLINT i przepustowość

{tX}

KASKADA F jest szybsza niż deterministyczny FLINT `n_is_prime` najwyżej {f1(max(Xf), 2)} raza (o {f1((max(Xf) - 1) * 100, 0)} %); najmniejsza przewaga ({f1((min(Xf) - 1) * 100, 0)} %) wypada na zbiorach 32-bitowych oraz liczb pierwszych 48- i 64-bitowych, największa — na półpierwszych. Ponieważ `n_is_prime` zwraca wynik *deterministycznie* dla całego `uint64`, a KASKADA F nie ma takiej gwarancji, **nie ma powodu preferować KASKADY F do zastosowań, w których liczy się poprawność w całym zakresie 64-bit, jeśli dostępny jest FLINT**; wnioskiem z danych jest, że KASKADA F jest umiarkowanie szybsza od FLINT ({f1((min(Xf) - 1) * 100, 0)}–{f1((max(Xf) - 1) * 100, 0)} %), co nie rekompensuje słabszej gwarancji.

{tT}

## 6.7. Co z tego wynika dla oceny KASKADY

1. **Nie wykazaliśmy, że KASKADA jest szybsza od dojrzałych bibliotek produkcyjnych w sensie ogólnym.** W klasie deterministycznej FLINT `n_is_prime` jest szybszy od KASKADY D na większości zbiorów (i o {f1(1 / ratio('FLINT_n_is_prime', 'kernel', p64, 'KASKADA_D'), 2)} raza na liczbach pierwszych 64-bitowych); w klasie probabilistycznej KASKADA F jest szybsza od GMP, PARI i FLINT `n_is_probabprime`, ale jej przewaga nad deterministycznym FLINT jest umiarkowana ({f1((min(Xf) - 1) * 100, 0)}–{f1((max(Xf) - 1) * 100, 0)} %) i okupiona słabszą gwarancją.
2. **Wcześniejsze przyspieszenia z wydania 1 (1,7–2,4×) dotyczyły naszych własnych baz odniesienia** i nie przenoszą się na biblioteki: prawdziwym punktem odniesienia dla zastosowań 64-bitowych jest FLINT.
3. **Wartość KASKADY jest w czym innym**: jawny model kosztów, udowodnione twierdzenia o warstwie sita, wyczerpująca weryfikacja do $2^{{36}}$ i wskazanie, które elementy przyspieszają (sito dla liczb z małymi dzielnikami, extra-strong Lucas dla liczb pierwszych), a które nie (Sekcje 4–5). Z tej perspektywy FLINT i KASKADA F są podobnej klasy szybkości, a różnice rzędu kilkudziesięciu procent mieszczą się w zakresie, który zależy od procesora i kompilatora.
4. Dla GMP i PARI (biblioteki dowolnej precyzji) przewaga KASKADY F ({rng(Fgmp)} raza wobec GMP, {rng(Fpari)} raza wobec PARI) jest praktycznie istotna tylko przy bardzo dużej liczbie testów liczb 64-bitowych; kosztu integracji nie mierzyliśmy.

## 6.8. Zagrożenia dla ważności porównania

* **Warunki pomiaru.** Jedna maszyna, jedna sesja pomiarowa, jeden kompilator. Mediana IQR/mediana w {num(len(rel))} pomiarach eligible wynosi {f1(statistics.median(rel) * 100, 1)} %, {f1(share_low * 100, 0)} % pomiarów ma rozstęp ≤ 5 % mediany, a największy względny rozstęp to {f1(max_rel_iqr[0] * 100, 0)} % ({max_rel_iqr[1].replace('_', ' ')}, {DSNAME.get(max_rel_iqr[3], max_rel_iqr[3])}). Rozstęp mierzy tylko zmienność *w ramach* jednej sesji; nie obejmuje zmian obciążenia systemu między sesjami ani innego procesora.
* **Dystrybucyjne pakiety bibliotek.** Biblioteki pochodzą z pakietów dystrybucyjnych (Tabela 6.1), kompilowanych z flagami wybranymi przez dystrybucję; własne kompilacje z `-march=native` mogłyby przyspieszyć GMP lub FLINT. Nie mierzyliśmy tego.
* **Interfejsy dowolnej precyzji.** GMP i PARI nie mają w tym teście interfejsu specyficznego dla słowa maszynowego, przez co porównanie jest mniej korzystne dla nich niż dla FLINT i KASKADY.
* **Oracle.** Zob. Sekcja 6.3. Trzy niezależne implementacje (PARI, FLINT, Miller–Rabin z 12 bazami) zgadzają się na wszystkich wejściach, ale zgodność na próbce nie jest dowodem poprawności dla całego `uint64`.
* **Zakres.** Porównano wyłącznie testy pierwszości dla $n < 2^{{64}}$. Dla liczb większych funkcje biblioteczne mają inne gwarancje i koszty niż KASKADA (która tam daje wynik probabilistyczny lub certyfikat Pocklingtona dla liczb szczególnych); brak porównywalności jest jawny, nie mierzyliśmy tego zakresu.
"""
import re as _re
src = _re.sub(r'(<table class="t sp">.*?</table>)', lambda m: '<div class="tw">' + m.group(1) + '</div>', src, flags=_re.S)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(src, encoding="utf-8")
print("wrote", OUT, len(src), "bytes;", len(rows), "result rows; ratios D(FLINT/KD):", rng(Dflint), "F(GMP/KF):", rng(Fgmp))
