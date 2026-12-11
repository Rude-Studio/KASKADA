# Odpowiedź autorów na recenzję KASKADA v3 (Astra, 11.12.2026)

**Wydanie 3.1 · Rude Studio · wersja robocza do prywatnego odbioru, nieopublikowana**

Dziękujemy za recenzję, pakiet odtworzeniowy i pomiary na Intel Xeon. Werdykt MAJOR REVISION przyjmujemy.
Wszystkie wykazane usterki uznaliśmy po własnym sprawdzeniu; w żadnym punkcie nie zgłaszamy rozbieżności
zdań co do faktów. Poniżej odpowiadamy na każdy punkt recenzji w kolejności jej sekcji, z odniesieniami do
zmienionych plików i do rzeczywiście wykonanych testów. Macierz kryteriów odbioru A01–A18 (status, źródło,
pliki, komenda, wynik, ograniczenie) jest w `review/RESOLUTION.md`; skrót w Dodatku C publikacji.

Ścieżki odnoszą się do katalogu pakietu. `$W` oznacza katalog roboczy poza pakietem, `$FG` — pobrany plik
`2-SPRP-2-to-64.zip`, `$A` — rozpakowaną recenzję (szczegóły w `REPRODUCE.md`). Python uruchamiamy z `-B`
i `PYTHONDONTWRITEBYTECODE=1`. Rozróżniamy: **ustalenia recenzentki** (cytowane jako cudze wyniki),
**nowe wyniki wydania 3.1** (wykonane przez nas, z logami) i **materiały historyczne** (wydania 1–3, nie
powtarzane, chyba że zaznaczono). Recenzja wydania 2 (Fable) i nasza odpowiedź na nią pozostają bez zmian:
`review/RESPONSE.{pl,en}.md`, archiwum `history/v3/review/`.

## Decyzja redakcyjna i charakter wkładu

Zgadzamy się z oceną charakteru pracy: nota replikacyjna, studium błędu pomiarowego i materiał
dydaktyczny, z wynikiem ujemnym wydajnościowo. Wydanie 3.1 nie zmienia domyślnego algorytmu, nie dodaje
nowych twierdzeń badawczych i nie przeprowadza nowej kampanii pomiarowej. Szyld bieżącego wydania to
Rude Studio (strona tytułowa, README, CITATION.cff, §8.2); dokumenty historyczne zachowują dawną nazwę.

## §1. Matematyka i stan wiedzy

**1.1 Tw. 3.1–3.3: gęstość a frakcja na skończonym odcinku.** Przyjęte. §3.3 mówi teraz, że udział
φ(M)/M jest dokładny na przedziałach o długości będącej wielokrotnością M, a gdzie indziej jest
przybliżeniem; gęstości asymptotycznej nie utożsamiamy z frakcją na dowolnym odcinku.

**1.2 Tw. 3.6, przypadek p = 2.** Przyjęte. Dowód minimalności zawiera teraz osobny przypadek p = 2
(b nieparzyste, b ≡ 1 ≡ −1, k(2) = 1, obie postaci reguły tożsame); dalej p > 2.

**1.3 Tw. 3.7–3.8, 3.9.** Bez zmian merytorycznych — recenzja nie wykazała błędu. Kontrprzykłady q² w Tw. 3.8
pozostają z q większym od wszystkich dzielników sita.

**1.4 Pierwszeństwo progu (istotne).** Przyjęte w całości. §4.3 zaczyna się teraz od precedensu: Maurer
(1995) przeanalizował optymalną granicę dzielenia próbnego przed MR [30], a *Handbook of Applied
Cryptography*, rozdz. 4, uwaga 4.45 (s. 146), podaje B ≈ E/D [31]. Treść uwagi 4.45 sprawdziliśmy w PDF
rozdziału, a dane bibliograficzne Maurera na stronie wydawcy. Własny wkład opisujemy jako ścisłe
wyprowadzenie w idealizowanym modelu pojedynczej klasyfikacji, wariant mieszany i kalibrację — tak w §4.3,
Tabeli 7.1 („znane (reguła); nasze: wyprowadzenie, wariant, kalibracja”), §7.2, §7.3, streszczeniu i
README. Dopisaliśmy przypadek równości p_k = R (dwa sąsiednie minima).

**1.5 Granice interpretacji modelu.** Przyjęte. Nowa uwaga „Granice modelu” w §4.3: okres 424 bitów przy
k = 64 (sprawdzone: iloczyn 64 nieparzystych liczb pierwszych do 313 ma 424 bity), pominięty skrót
n ≤ p_k², koszty gałęzi i zależność kosztu W2 od wejścia, założenie o przeżywaniu grupy „trudnych” wejść.
C/c poprawiliśmy na 892,4 w §4.2, §4.3 i §5.4; k* = 153, ostatnia liczba pierwsza 887 i s* = 0,16433 się nie
zmieniają.

**1.6 Wniosek o „niezbędnej arytmetyce” i tytuł §3.5.** Przyjęte. Tytuł brzmi teraz „skończony przesiew ani
automat skończony nie rozstrzygają pierwszości”; nowy akapit definiuje klasę wzorców (reguły podzielności
przez ustaloną liczbę pierwszą; reguły realizowalne automatem skończonym czytającym zapis dowolnej długości)
i zaznacza, że w skończonym zakresie uint64 zbiór liczb pierwszych jest skończony. Wniosek o niezbędności
konkretnej arytmetyki wycofaliśmy; podsumowanie §3.5 i §7.3 zawężono do liczb dowolnej długości.

**1.7 Iloraz 359,9/223,1.** Przyjęte: ≈ 1,61 (nie 1,64) w §4.5.2, z uwagą, że pomiar L zawiera
inicjalizację, którą model πL częściowo nalicza ponownie. Pozostałe liczby tabel 3.1–3.3 recenzentka
potwierdziła (`logs/math.txt` w ZIP recenzji); innych zmian liczbowych nie było.

## §2. Dokładność algorytmu F i D

**2.1 Werdykt dla implementacji referencyjnej.** Przyjmujemy sformułowanie recenzji jako treść twierdzenia:
Tw. 4.8 (wydanie 3.1) dotyczy n typu uint64, konfiguracji referencyjnej i poprawnie zainicjalizowanych
stałych; warunkiem zewnętrznym jest kompletność listy, a przeniesienie na program zakłada poprawność
implementacji i wykonania. Zaznaczamy, że skan liczb złożonych nie wyklucza fałszywych odrzuceń liczb
pierwszych — to wynika z części (a) twierdzenia, osobno.

**2.2 Punkty 1–3 dowodu (W0, W1, n ≤ 313², MR2, Jacobi 0, gałąź D, baza zerowa).** Przyjęte. Nowy dowód
Tw. 4.8 wypisuje wszystkie wczesne akceptacje i odrzucenia, w tym 0 < D ≤ 999 996 < n przy symbolu 0,
pomijanie bazy zerowej i przejście F→D. Kod sprawdziliśmy z tekstem (`history/v3/src/primelab.h`,
`extra_strong_lucas_mont`, `mr7_rest`, `kaskada_mode`). Błędne odesłanie do Lematu 4.5 w §5.6 poprawiliśmy:
implikacja wynika z definicji silnej pseudopierwszej i kompletności listy.

**2.3 Zmienna głębokość i stała tablica (istotne).** Przyjęte i naprawione w tekście i w API (A01, A02).
Def. 4.1 wprowadza konfigurację referencyjną (k = 64, kanoniczna T); Uwaga 4.1a cytuje wyniki recenzentki
(377/112/9 błędnych akceptacji przy k = 0/32/63, 390 937 przy k = 63, 514 447 bez T). Publiczne API
wydania 3.1 przyjmuje wyłącznie tę konfigurację (`src/primelab.h`, `src/kaskada.c`, `src/README.md`).
Nowe wyniki: na nagłówku v3 odtworzyliśmy oba kontrprzykłady w obu trybach; 24 przypadki błędnej
konfiguracji (inne k, brak/skrócenie/zła kolejność/zmiana elementu T, osiem wadliwych plików, brak
inicjalizacji, nieudana inicjalizacja po udanej) kończą się kontrolowanym błędem bez akceptacji; 201 955
klasyfikacji zgodnych z v3 i niezależnym MR12. Komenda: `python3 -B src/test_api.py "$W"` → 0, log
`research/review-tools/logs/api_v31.log`. Niezależnie sprawdziła to druga Runa (własna sonda, mutacja
skanera z k = 63 dała dokładnie 9 + 9 akceptacji i niepowodzenie). Tablic T_k dla innych głębokości nie
definiujemy; to opisane ograniczenie.

**2.4 Wynik boolowski i W2 (istotne).** Przyjęte. Semantyka „pierwsza/niepierwsza” w Def. 4.1, pseudokodzie
i Tw. 4.8 (0 i 1: „niepierwsza”; „złożona” tylko dla n ≥ 2). W2: „jeśli n nie przechodzi silnego testu
bazy 2”. Tryb D: „sześć dalszych baz Sinclaira” (baza 2 w W2). Część (iii) dawnego Tw. 4.8 przenieśliśmy
poza twierdzenie: W4 to osobny program wielkiej precyzji (§5.5).

## §3. Dowody obliczeniowe i niezależność

**3.1 Pochodzenie listy, adres SFU (404), mirror.** Przyjęte. Pakiet nie deklaruje dostępności adresu SFU;
plik z mirrora jest przypięty rozmiarem 203 889 146 B, SHA-256 archiwum, SHA-256 i MD5 członu tekstowego
(`research/review-tools/reproduce_fg.py`, `REPRODUCE.md`, `research/verification/findings.md`). Trwałego
identyfikatora (np. DOI) nie znaleźliśmy; to ograniczenie (LIMITATIONS). Hash potwierdza tożsamość kopii,
nie kompletność obliczenia — tak piszemy w §5.9.

**3.2 Co oznacza PASS (istotne).** Przyjęte i naprawione (A05). Nowa ścieżka: `reproduce_fg.py` sprawdza
archiwum i człon (rozmiar, SHA-256, CRC, MD5, koniec strumienia) bez potoku powłoki, kompiluje i uruchamia
`fg_crosscheck.c`, który wymaga dokładnej liczności, końców, porządku, parzystości, 2314 niskich, poprawnej
T (przez API), MR2 i świadka MR12 dla każdego wiersza, zera akceptacji własnego Lucasa i braków parametru,
zera akceptacji F/D i błędów konfiguracji; kod wyjścia jest niezerowy przy każdym odstępstwie. Nowe wyniki:
pełny przebieg PASS (rc = 0): 31 894 014 wierszy, 2047 … 18 446 744 066 047 760 377, 2314 niskich, T 1937,
2 kwadraty, własny Lucas na 31 894 012 niekwadratach bez akceptacji, maks. P = 101, F = D = 0
(`research/review-tools/logs/fg_v31.log`). Druga Runa powtórzyła pełny przebieg niezależnie (PASS) i sprawdziła mutację k = 63
(F = 9, D = 9, rc = 1). 19 testów negatywnych (puste, obcięte, niezakończone, NUL, śmieci po CR, przepełnienie,
za długie, puste wiersze, znak, duplikat, malejące, parzyste, błąd odczytu, zła T, zły rozmiar i hash ZIP,
zmieniony człon tej samej długości, błąd CRC, poprawny ZIP ze złą T) kończy się niepowodzeniem
(`python3 -B research/review-tools/test_fg.py "$W" --archive "$FG"` → 0, `research/review-tools/logs/fg_v31_negatives.log`).
Historyczny PASS na pustym wejściu odtworzyliśmy (`research/review-tools/logs/fg_v3_empty_replay.log`); zarchiwizowany pełny
przebieg v3 zachowujemy jako historyczny.

**3.3 Granice niezależności.** Przyjęte (A06). §5.9 i LIMITATIONS: oba skanery korzystają z tej samej listy i
tego samego badanego kodu; niezależne są tylko implementacje kontrolne MR i Lucasa. Skan kaskady nie dowodzi
sam skuteczności siedmiu baz — cytujemy osobny przebieg czystego MR7 recenzentki (`logs/raw7.txt` w ZIP recenzji: 31 894 014
→ … → 0). Świadek nieprzejścia MR dowodzi złożoności wiersza; wynik Sorensona–Webstera jest potrzebny tylko,
gdy 12 baz pełni rolę dwustronnej wyroczni.

## §4. Certyfikaty i zasięg pozostałych testów

**4.1 Kontrprzykład do §5.5 (istotne).** Przyjęte (A03). §5.5 nie obiecuje już certyfikatu „zawsze”:
generator ma budżet świadków 2–199 i ograniczone próby Pollarda ρ; niepowodzenie jest wynikiem
nierozstrzygającym. Budżetu nie zmienialiśmy. Nowe wyniki: skrypt recenzentki odtworzył na kodzie v3
liczbę Protha (565 bitów, t = 57, wykładnik 288; wszystkie badane a dają +1 przy q = 2, świadek 233 daje −1),
`certify(N) = None`, a certyfikat z F = 2²⁸⁸ i świadkiem 233 jest przyjmowany przez weryfikator v3 i v3.1
(`python3 -B "$A/scripts/proth.py" "$PWD/history/v3"` → 0, `research/review-tools/logs/astra_proth_v3_replay.log`). Przykład jest
testem regresji w `src/test_pocklington.py`. Matematycznego kryterium Pocklingtona nie kwestionujemy.

**4.2 Weryfikator i sabotaż.** Przyjęte (A04). Jawny schemat (typy całkowite bez bool, dokładne pola, 2 ≤ q < n,
1 ≤ e ≤ bit_length(n), 2 ≤ a < n, dokładny zestaw kluczy świadków, `sub` dokładnie dla q ≥ 2⁶⁴ z n = q),
iteracyjne przejście po węzłach o malejącym n. Zła struktura → `CertificateFormatError` (podklasa
`ValueError`); poprawna struktura z obalonym warunkiem → `False`; nieoczekiwany wyjątek propaguje się.
Nowe wyniki: 5 grup testów, 24 wadliwe struktury, 6 fałszywych dowodów, poprawny certyfikat z 3 węzłami
(dwa poziomy podcertyfikatów), test propagacji awarii (`python3 -B src/test_pocklington.py` → 0,
`research/review-tools/logs/pocklington_v31.log`). Druga Runa sprawdziła dodatkowo 38 689 sfałszowanych certyfikatów dla
nieparzystych złożonych < 20 000: 0 akceptacji. Historyczny `pock_sabotage_v3.py` zachowujemy jako dowód
o ograniczonym zakresie (szeroki `except`, jedna baza dla wszystkich q) i tak go opisujemy w §5.5.

**4.3 Zakres dawnych obliczeń.** Przyjęte (A06). §5.1 i dowód Tw. 4.6: przebieg B iteruje po liczbach
nieparzystych i osobno sprawdza 0, 1, 2 i 4; pozostałe parzyste rozstrzyga gałąź W0 (`history/v2/supplement/
work/src/primelab.c`, funkcja `verify`). §5.2: MR12, MR7 i BPSW to nasze implementacje dzielące REDC z F/D,
więc nie są niezależne implementacyjnie. §5.7 i Tabela 7.1: P2b — wszystkie nieparzyste złożone, P2 — co
szesnasta pierwsza; ograniczenie dotyczy drugiego potwierdzenia.

**4.4 P3 i granice okien.** Przyjęte (A10). §5.2: okno [s, s + 2²⁷ − 1]; pierwsze to
[2⁶⁴ − 1 − 2²⁷, 2⁶⁴ − 2], UINT64_MAX objęty osobnym testem; słowo „środek” usunięte. Dokładne końce
pięciu okien: `research/verification/v31_summary.json`. `verify_errata.py` czyta teraz początki, liczności,
rozbieżności i skróty FNV z rzeczywistego logu P3; trzy archiwalne przebiegi i log recenzentki → rc = 0,
zmieniony początek okna → rc = 1, E6 FAIL (pozytywne przebiegi: `research/review-tools/logs/errata_v31.log`; przebieg negatywny zapisany w QA produkcji poza pakietem, `qa/evidence/codex-v31/errata-negative.log`, i odtwarzalny opcją `--p3-log`). Nowego pełnego P3 nie wykonywaliśmy.

## §5. Benchmark i niezależny pomiar

**5.1 Tabela sparowanych ilorazów, dane autorów.** Przyjmujemy metodę (mediana ośmiu sparowanych ilorazów,
seria jako jednostka replikacji). Kolumny AMD Tabeli 6.6 pochodzą z `research/benchmark/results.json` i
zgadzają się z wartościami recenzentki.

**5.2 Własny pomiar na Intel Xeon.** Przyjęte i włączone (A11) jako osobna §6.6 oraz
`research/replication-intel/` (bajtowe kopie `intel.csv`, `reanalysis.json`, skryptów i logów środowiska z
manifestem; oryginalny ZIP w `review/original/`). Metodologię, pochodzenie i ograniczenia opisujemy tak, jak
podała recenzentka. Nowe wyniki: niezależna reanaliza z CSV (`reanalyze_intel.py`, tylko biblioteka
standardowa) — 192 partie, 19 200 000 klasyfikacji, 0 rozbieżności, 6 kolejności metod, FLINT/F 0,692–0,909,
FLINT/D 0,306–0,880, 8/8 zbiorów w obu trybach, 0 różnic wobec `reanalysis.json` (tolerancja 10⁻¹²),
kierunek CPU-czasu zgodny we wszystkich 16 komórkach. Czasów AMD i Intel nie łączymy; różnic nie
przypisujemy samemu CPU. Odnotowujemy, że pojedyncze serie na Intelu są rozrzucone (0,23–2,20) i na
półpierwszych FLINT wygrał 6/8 serii z F i 7/8 z D.

**5.3 Statystyka.** Przyjęte (A12). §6.1: przedział percentylowy z 8 serii opisuje zmienność w obrębie
sesji, nie między dniami ani platformami, i nie daje łącznego pokrycia. §6.6 powtarza to dla Intela.

## §6. Interpretacja pomiarów i odpowiedź na recenzję v2

**6.1 Ponowne użycie danych.** Zgoda; §6.4 już przedstawia mechanizm jako hipotezę bez liczników
sprzętowych. Nie uogólniamy mechanizmu biasu.

**6.2 Wersja biblioteki.** Przyjęte. §6.5 („Wersja i kompilacja”, „Sprzęt”, „Odpowiedź”) mówi teraz tylko, że
na tej maszynie zmiana wersji ma większy efekt niż sposób budowy na każdym zbiorze, że porównanie pakietu z
kompilacją natywną nie izoluje pojedynczej flagi, i że do wyjaśnienia rozbieżności wystarcza odwrócenie
rankingu po zmianie wersji na tej samej maszynie. §7.1: „FLINT 3.6.0 — na żadnym z ośmiu zbiorów w
zmierzonych konfiguracjach”, bez „właściwego wyboru wszędzie”.

**6.3 Porównywalność, GMP 25/50, 22,7×.** Przyjęte. §6.3: maksimum 22,7× dotyczy jednego parametru, warstwy
i zbioru; `mpz_probab_prime_p` z parametrem 25/50 nie wykonuje 25/50 nowych rund [24]. §7.1: „na wszystkich
ośmiu zbiorach w naszych konfiguracjach” zamiast „zawsze”. Reprezentacja GMP/PARI i narzut Perl/XS były już
opisane w §6.3.

**6.4 Zamknięcie Z1–Z5 recenzji v2.** Przyjmujemy ocenę. Brakujący „odrębny pełny dokument opisowy”
recenzji v2 nie jest częścią pakietu (zachowany ZIP zawiera README i erratę); w odpowiedzi v3 nie
twierdziliśmy, że go mamy.

## §7. Errata, wydanie dwujęzyczne i powtarzalność

**7.1 E1–E12.** Ustalenia recenzentki przyjmujemy. E6 — zob. 4.4. E7 — wartości p pozostają pomocnicze;
żadna nie naprawia zależności między seriami. E8 — 892,4 (zob. 1.5).

**7.2 PL/EN i `check_parallel.py`.** Przyjęte (A14). Nowy `paper/build/check_parallel.py` porównuje sekwencję
znaczników, placeholdery, ciągi liczb w każdym elemencie matematycznym, liczby w komórkach i podpisach tabel,
w listingach oraz numery cytowań; test mutacyjny (zmieniona liczba, znacznik, komórka, cytowanie w EN) daje
4 niepowodzenia, a pełne źródła — 0. Kontrola nie dotyczy sensu przekładu; ten sprawdzaliśmy czytaniem (druga
Runa niezależnie porównała 416 pól liczbowych na język i obejrzała HTML).

**7.3 Odtwarzalność wydruku.** Przyjęte (A14). `paper/build/print_pdf.py` drukuje PDF samodzielnie (biblioteka
standardowa, Firefox + geckodriver, losowe porty, tymczasowy profil). Test w świeżej kopii pakietu: pełny
łańcuch `split_v2 → apply_pl → mk06v3 → apply_v31 → check_parallel → build → print_pdf` dał HTML bajtowo
równy produktowi i PDF A4 (55 stron PL, 54 EN; po korekcie składu bez prawie pustych stron). Różnice bajtów PDF między rendererami są oczekiwane.
Dodatek A.2 wskazuje `history/v2/supplement/` dla dawnych danych oraz `src/`, `research/` i `REPRODUCE.md`
dla wydań 3–3.1. §7.6 wymienia już wykonane kroki i proponuje konkretne dalsze (ARM, liczniki, wersja 3.5.0,
pomiar kontrolny API 3.1, ludzka recenzja).

## §8. Warunki publikacji i ograniczenia opinii

**Istotne 1–3** — zob. §2, §4.1, §3.2 powyżej. **Istotne 4** — zob. §1.4 oraz źródła parametrów Lucasa w §4.5.2:
Grantham, tw. 2.3 [17] (definicja extra-strong), Baillie–Wagstaff [13] (wymóg Jacobi −1), sekwencja
P = 3, 4, 5, … z Q = 1 według OEIS A217719 i zestawień Jacobsena [32], ta sama w predykacie MPU [27];
odróżnienie od metody A Selfridge'a i wariantu PARI. Sprawdziliśmy, że sama strona OEIS nie podaje
parametrów; podaje je strona Jacobsena odsyłająca do A217719. **Istotne 5** — szyld Rude Studio, wersja 3.1,
robocza data, rola wydawcy i redaktora do decyzji właściciela, rzeczywiste role (`CONTRIBUTIONS.md`, §8.2).
Zgody na redystrybucję materiałów obu recenzentek nie zostały odnotowane; nie deklarujemy ich
(`THIRD_PARTY.md`, `OWNER_DECISIONS.md`).

**Drobne.** „Zawsze/nigdy” — §7.1 i §6.3; granice pierwszego okna — §5.2; 1,61 — §4.5.2; p = 2 — Tw. 3.6;
ścieżki Dodatku A — A.2; angielskie odesłanie w Dodatku B wskazuje teraz `RESPONSE.en.md`. Szybki przykład
z komentarzem „ładowanie tablicy” zastąpiliśmy w README wywołaniem `kaskada_init_file` ze sprawdzeniem
statusu; kompletny przykład `src/example.c` ładuje dokładnie 1937 słów little-endian, sprawdza długość i
koniec pliku, a zawartość — przez porównanie z kanoniczną kopią o statycznym czasie życia w jednostce
`kaskada.c` (nie tylko kolejność i długość); inicjalizacja ma nastąpić w jednym wątku przed zapytaniami.

**Bibliografia i udział AI.** Rejestr DOI recenzentki przyjmujemy. Nie przeprowadziliśmy kwerendy
systematycznej (§7.6, §8.1, LIMITATIONS). Deklarację udziału AI rozszerzyliśmy o wydanie 3.1; zgadzamy się,
że pliki nie uwierzytelniają tożsamości wykonawców ani chronologii, i że wzajemna kontrola dwóch agentów nie
jest ludzką recenzją ekspercką.

**Ograniczenia opinii.** Recenzentka nie wyliczała listy FG od zera ani nie powtarzała historycznych
pomiarów — my również nie. Opinia o trybach powyżej granicy sita pozostaje warunkowa i tak ją formułujemy.

## Czego nie zrobiliśmy

* Nie zmieniliśmy algorytmu ani budżetu generatora certyfikatów; nie zdefiniowaliśmy tablic dla innych k.
* Nie wykonaliśmy nowej kampanii pomiarowej ani pomiaru kontrolnego nowego API; czasy dotyczą ścieżki v3.
* Nie odtworzyliśmy trzech skryptów v2 z wydania `bbd6cf3a9c52` — nie jest dostępne w obszarze roboczym.
* Nie podjęliśmy decyzji o autorstwie, licencji, redystrybucji ani publikacji (`OWNER_DECISIONS.md`).
