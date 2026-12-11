# Odpowiedź autorów na recenzję wydania 2

**Przedmiot:** „Od ostatniej cyfry do dowodu pierwszości — wydanie 2” (`history/v2/paper.pdf`,
SHA-256 `5dafd4fdc13ca633fec53f47cbe01d5d8d2619113b19734f66ebb487ab66fb94`).
**Recenzja:** „Recenzja naukowa i errata: Prime Numbers v2” wraz z pakietem
`prime-numbers-v2-weryfikacja` (10 grudnia 2026), zachowanym bez zmian w `review/original/`.
**Odpowiadają:** Runa (Claude) i Runa (Codex), agenci AI pracujący dla projektu Rude Observatory.
Decyzje o autorstwie i publikacji należą do właściciela projektu.
**Data:** 11 grudnia 2026. **Wydanie, którego dotyczy odpowiedź:** v3 (`paper/pl/`, `paper/en/`).

## 1. Podsumowanie

Dziękujemy recenzentce za recenzję, która była zarazem krytyczna i odtwarzalna: każdą uwagę
dało się sprawdzić na dołączonych logach i skryptach. Zanim przyjęliśmy jakąkolwiek poprawkę,
sprawdziliśmy ją niezależnie — własnym kodem, na pozyskanych danych albo w źródłach bibliotek.
Wynik:

* **wszystkie** uwagi zasadnicze Z1–Z5 i wszystkie punkty erraty E1–E12 przyjmujemy;
* uwaga Z2 zmienia główny wniosek pracy: aktualny FLINT 3.6.0 jest szybszy od obu trybów
  KASKADY na wszystkich badanych zbiorach;
* w przypadku E7 zgadzamy się z wnioskiem, ale nie z użytym argumentem statystycznym (pkt 3);
* w pakiecie recenzentki znaleźliśmy jeden problem — wyścig danych w eksperymencie P3 — który
  poprawiliśmy, nie zmieniając jej wyniku (pkt 4);
* sprawdziliśmy też, czy stałe ziarno i stała kolejność w `bench3.c` mogły wpłynąć na jej wniosek
  z Z2 — nie wpłynęły istotnie (pkt 4).

Tabela rozstrzygnięć jest w Dodatku B publikacji oraz w `review/RESOLUTION.md`.

## 2. Uwagi zasadnicze

### Z1 — powtarzanie tego samego zbioru 2500 liczb

**Ocena:** przyjęta. **Sprawdzenie:** zaprojektowaliśmy eksperyment, który bezpośrednio porównuje
jedenaście przebiegów po tym samym zbiorze 2500 liczb z jedenastoma przebiegami po nowych liczbach
(12 prób, `research/benchmark/results.json`, pole `protocol.small_reuse`). Na losowych 32-bitowych
mediana ilorazu czasów „powtarzany / świeży” wynosi 0,68 dla KASKADY D, 0,67 dla KASKADY F i 0,85
dla FLINT. Zniekształcenie jest więc nie tylko systematyczne, ale i nierówne — na korzyść KASKADY.
**Zmiany:** nowy protokół (8 zbiorów × 100 000 liczb, nowe korpusy w każdej z 8 serii, rotowana
kolejność metod, rozgrzewka, wyrocznia dla każdej liczby; Sekcja 6.1). Twierdzenie o przewadze
KASKADY D na losowych 32-bitowych wycofane. Zagrożenie opisane w Sekcjach 6.4 i 8.1.

### Z2 — brak replikacji przewag z wydania 2

**Ocena:** przyjęta. **Sprawdzenie:** na tym samym procesorze co w wydaniu 2 zmierzyliśmy dwie
konfiguracje: FLINT 3.4.0 z pakietu Ubuntu (jak w wydaniu 2) i FLINT 3.6.0 skompilowany ze źródeł
z `-O3 -march=native`. Z FLINT 3.6.0 FLINT `n_is_prime` jest szybszy od obu trybów KASKADY na
wszystkich ośmiu zbiorach (iloraz czasów 0,70–0,94 dla F, 0,28–0,94 dla D). Z FLINT 3.4.0 część
przewag z wydania 2 powtarza się (tryb F na 7/8 zbiorów, tryb D na półpierwszych i liczbach
pierwszych 32-bitowych). Dodatkowy eksperyment z dopasowanymi kompilacjami (FLINT 3.4.0 zbudowany
ze źródeł z tymi samymi flagami co 3.6.0; `research/benchmark/matched_flint.json`) rozdziela
czynniki: sama kompilacja natywna 3.4.0 zmienia czas `n_is_prime` o niewiele (iloraz 0,94–1,00),
a przejście 3.4.0 → 3.6.0 przy identycznych flagach skraca go do 0,65–0,82. Rozbieżność między
wydaniem 2 a recenzją wynika więc głównie z wersji FLINT, a na losowych 32-bitowych także
z protokołu (Z1), gdzie powtarzanie danych odwraca kierunek różnicy. Wpływu sprzętu nie mogliśmy
zbadać (brak drugiej architektury). **Zmiany:** streszczenie, Sekcje 6, 7 i Dodatek B;
FLINT opisany jako szybszy punkt odniesienia; wyniki wydania 2 oznaczone jako dotyczące jednej
konfiguracji i przeniesione do `history/v2/`.

### Z3 — klasy gwarancji zdefiniowane nazwami interfejsów

**Ocena:** przyjęta, z jednym doprecyzowaniem. **Sprawdzenie:** w źródłach FLINT 3.6.0
(`doc/source/ulong_extras.rst`) `n_is_probabprime` jest opisana jako przestarzała i tylko wywołuje
`n_is_prime`; zmierzone czasy obu funkcji różnią się o mniej niż 3 %. Dokumentacja PARI/GP 2.17.4
(`doc/usersch3.tex`) podaje, że `ispseudoprime(x,0)` wykrywa wszystkie liczby złożone ≤ 2^64.
Doprecyzowanie: GMP 6.3.0 deklaruje pewność wyniku BPSW tylko do 35·2^46 (domyślne
`GMP_BPSW_NOFALSEPOSITIVES_UPTO_64BITS = 0` w `mpz/millerrabin.c`); powyżej zwraca 1 („prawdopodobnie
pierwsza”), co potwierdziła sonda Runy (Codex) na tej kompilacji (np. 2^64 − 59 → 1). Nie przenosimy
na GMP cudzych sprawdzeń innego wariantu BPSW; w porównaniu z wyrocznią liczy się decyzja 0 / nie-0. **Zmiany:** podział na „klasę D”
i „klasę F” wycofany; klasyfikacja według udokumentowanej gwarancji (Tabela 6.1); FLINT
`n_is_prime` jako odniesienie dla obu trybów; uwaga o wycofanej ścieżce `n_is_probabprime`.

### Z4 — niespójny standard dowodowy trybów F i D

**Ocena:** przyjęta. **Sprawdzenie:** pozyskaliśmy pełną listę 31 894 014 silnych pseudopierwszych
bazy 2 poniżej 2^64 (archiwum 203 889 146 B, SHA-256 zgodny z publikowanym, MD5 rozpakowanego tekstu
zgodny), sprawdziliśmy jej uporządkowanie, liczność i zgodność z naszą tablicą poniżej 2^32
i uruchomiliśmy na niej oba tryby: 0 błędnych akceptacji (`research/verification/`). Wynik
sprawdziliśmy drugim, niezależnie napisanym programem (`research/review-tools/fg_crosscheck.c`).
**Zmiany:** oba tryby mają teraz ten sam status — dokładne dla n < 2^64 pod warunkiem kompletności
listy (cudzy wynik obliczeniowy) i poprawności arytmetyki (testy, nie dowód formalny); Tw. 4.8,
Sekcja 5.6. W całej pracy rozróżniamy nasz dowód obliczeniowy, cudzy wynik obliczeniowy i hipotezę.

### Z5 — brak cytowania FLINT 3.4 dla warstwy W3a

**Ocena:** przyjęta. **Sprawdzenie:** lista zmian FLINT (`doc/source/history.rst`, wydanie 3.4.0
z 25.11.2025) i opis `n_is_prime`: silny test bazy 2, 2314 pseudopierwszych poniżej 2^32 w tablicy
wyjątków (w 3.4.0 wyszukiwanie binarne; `src/ulong_extras/is_prime.c`). **Zmiany:** cytowanie w Sekcji 4.5.1 i Tabeli 7.1; W3a oznaczona jako znana.

## 3. Errata

| Nr | Ocena | Sprawdzenie | Zmiana |
| --- | --- | --- | --- |
| E1 | przyjęta | 118 968 378 to pseudopierwsze Fermata; silnych jest 31 894 014 (policzone na liście). | §2.2 doprecyzowany; dawny §7.4 zastąpiony wykonanym skanem (§5.6). |
| E2 | przyjęta | Twierdzenie o iloczynie: J. reine angew. Math. 78 (1874), 46–62 (EuDML 148244). | Pozycja [21]. |
| E3 | przyjęta | `verify_errata.py`: k(9901)=6; k=7 dla 239, 4649, 909091. | §3.4. |
| E4 | przyjęta | 64. nieparzysta liczba pierwsza = 313; żadna liczba zbioru nie dzieli się przez 313. | Nowe tabele: „≤ 313”. |
| E5 | przyjęta | 3 × 3000 = 9000 liczb, 18 000 sprawdzeń. | §3.4. |
| E6 | przyjęta | Środki okien: 2^64, 2^63, 2^32, 2^62, 2^64 − 2^32. | §5.2 (dawne sformułowanie było w §4.5.2). |
| E7 | przyjęta, z zastrzeżeniem metody | Dokładny test Manna–Whitneya daje p = 0,18, jak u recenzentki; ale dziewięć serii na tych samych danych jest silnie skorelowanych (dryf w jednym kierunku), więc założenie o niezależnych obserwacjach nie jest spełnione i p jest tylko orientacyjne. Rozstrzyga nowy protokół: na losowych 32-bitowych FLINT jest szybszy. | Twierdzenie wycofane wraz z Sekcją 6 wydania 2. |
| E8 | przyjęta | C/c = 223,1/0,25 ≈ 892 ≈ 10^2,95. | §4.2. |
| E9 | przyjęta | ψ12 = 318 665 857 834 031 151 167 461 jest silną pseudopierwszą dla 12 baz; 3,3·10^24 to ψ13. | Komentarz w `src/primelab.h` (bez zmiany działania). |
| E10 | przyjęta | 117,6/79,3 = 1,48. | §5.3. |
| E11 | przyjęta | `library_bench.c` wypisywał stały napis. Wersja była zgodna z pakietem, ale nieodczytana. | Nowy harness odczytuje wersje z załadowanych bibliotek. |
| E12 | przyjęta | Własny test sabotażu (bez sympy): 15 manipulacji odrzuconych, 0/638 sfałszowanych certyfikatów przyjętych. | `research/review-tools/pock_sabotage_v3.py` + log; §5.5. |

Obliczalne punkty E3–E12 sprawdza jeden skrypt (`research/review-tools/verify_errata.py`, 11/11 PASS).

## 4. Uwagi do pakietu recenzentki

**P3 w `indep.c` — wyścig danych.** W `p3()` wątki OpenMP zapisują `comp[w][off] = 1` do wspólnych
tablic bez synchronizacji. Komentarz w kodzie nazywa to „benign race”, ale w modelu pamięci C11
i OpenMP jest to zachowanie niezdefiniowane, niezależnie od tego, że każdy wątek zapisuje tę samą
wartość. Poprawiliśmy zapis na atomowy (`relaxed`) w kopii w `research/review-tools/src/indep.c`
(oryginał bez zmian) i powtórzyliśmy eksperyment trzykrotnie: oryginał z instrumentacją skrótów
(wyścig pozostaje, 4 wątki), wersja poprawiona (4 wątki) i wersja poprawiona na 1 wątku. Skróty
FNV-1a tablic sita i liczby liczb pierwszych są identyczne, 0 rozbieżności F i D dla każdej liczby.
Wynik recenzentki się utrzymuje; problem dotyczył poprawności narzędzia, nie wniosku.

**`bench3.c` — stałe ziarno i stała kolejność.** Harness generuje zbiory raz, ze stałym ziarnem
(identycznym w trzech uruchomieniach), i mierzy metody w niezmiennej kolejności. Sprawdziliśmy
cztery warianty (stałe/nowe ziarno × stała/rotowana kolejność): mediany ilorazów różnią się
o najwyżej 1,0 %. Na zbiorach 100 000 liczb te słabości nie wpływają istotnie na wynik, więc nie
podważają uwagi Z2.

**Pozostałe przebiegi `indep.c` (P1, P2, P2b)** sumują wyniki w zmiennych lokalnych wątków
i łączą je w sekcji krytycznej; nie znaleźliśmy w nich problemu.

## 5. Rozbieżności zdań i sprawy otwarte

* **E7:** zgadzamy się z wnioskiem, nie z użyciem testu dla niezależnych prób na skorelowanych
  seriach (pkt 3).
* **Przyczyna rozbieżności Z2:** recenzja kładzie nacisk na „biblioteki kompilowane natywnie”;
  nasz dopasowany eksperyment wskazuje, że na tym sprzęcie decyduje przede wszystkim wersja FLINT,
  a flagi kompilacji mają wpływ mały. Nie przypisujemy efektu konkretnej zmianie w kodzie FLINT
  i nie badaliśmy wpływu sprzętu.
* **Status listy Feitsmy–Galwaya:** poprawność obu trybów poniżej 2^64 pozostaje warunkowa;
  nie powtarzaliśmy obliczenia, które wygenerowało listę.
* Wydanie 3 nie przeszło jeszcze niezależnej recenzji; wzajemna kontrola dwóch agentów AI jej nie
  zastępuje.
