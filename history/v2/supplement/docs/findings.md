# Wyniki pomiarów v2

AMD Ryzen 5 5600H, GCC 15.2.0, `-O3 -march=native -fno-lto -fopenmp`, jeden wątek przypięty do CPU logicznego 3. Obciążenie całego systemu (średnie 1/5/15 minut) przed przebiegiem 2,57/4,69/3,65, po przebiegu 2,60/4,66/3,64. W dwusekundowej próbce przed uruchomieniem CPU 3 był zajęty przez 0,5% czasu, jego wątek współdzielący rdzeń (CPU 2) przez 3,5%. Proces pomiarowy zużył 4,8336 s czasu CPU podczas 4,8350 s czasu ściennego. Inne zadania mogły wpływać na częstotliwość procesora lub pamięć podręczną. Pełne metadane zapisano w `versions.json`.

## Kernel, mediana w ns na liczbę (IQR)

| Zbiór | KASKADA D | FLINT D | PARI D | KASKADA F | FLINT F | PARI F | GMP reps=25 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Losowe nieparzyste 32-bit | 35,7 (5,7) | 38,7 (1,5) | 87,8 (0,8) | 36,2 (2,5) | 257,6 (0,8) | 95,4 (3,2) | 247,2 (1,7) |
| Losowe nieparzyste 48-bit | 108,0 (2,7) | 84,2 (1,7) | 158,5 (1,2) | 66,7 (2,3) | 373,7 (3,5) | 165,1 (2,7) | 276,6 (6,1) |
| Losowe nieparzyste 64-bit | 119,9 (2,8) | 95,0 (1,0) | 187,3 (1,1) | 74,8 (3,6) | 394,4 (1,4) | 194,9 (2,4) | 317,9 (0,9) |
| Pierwsze 32-bit | 139,0 (1,3) | 150,4 (1,0) | 457,7 (1,5) | 138,9 (1,1) | 623,1 (4,6) | 452,3 (26,7) | 2213,4 (27,6) |
| Pierwsze 48-bit | 1187,6 (3,0) | 525,0 (1,0) | 970,2 (4,1) | 486,4 (2,9) | 917,8 (11,2) | 970,3 (2,7) | 3323,4 (12,3) |
| Pierwsze 64-bit | 1661,0 (4,3) | 711,2 (3,1) | 1273,1 (3,0) | 668,3 (1,7) | 1290,3 (3,8) | 1308,6 (13,6) | 5074,1 (24,2) |
| Półpierwsze 31×32 | 259,4 (1,5) | 374,8 (0,4) | 517,4 (1,0) | 259,2 (0,7) | 362,4 (5,5) | 519,9 (2,0) | 383,0 (6,3) |
| Bez dzielników do 311 | 589,7 (3,5) | 440,4 (1,6) | 756,4 (7,7) | 357,2 (1,5) | 591,3 (2,0) | 736,1 (7,6) | 1461,8 (3,4) |

- W klasie D deterministyczny FLINT jest szybszy na pięciu z ośmiu zbiorów, w tym 2,34× na liczbach pierwszych 64-bit. KASKADA D jest szybsza m.in. dla półpierwszych 31×32 (1,44×). Dokładny PARI wygrywa z KASKADĄ D na liczbach pierwszych 48- i 64-bit.
- W klasie PRP KASKADA F wyprzedza badane API FLINT, PARI i GMP na wszystkich ośmiu zestawach. Mediana czasu GMP przy `reps=25` wynosi od 1,48× do 15,94× mediany F. Gwarancja F dla pełnego uint64 pozostaje probabilistyczna.
- GMP z `reps=24/25/32/50` może wykonać do 0/1/8/26 dodatkowych rund MR po udanym BPSW. Dla liczb pierwszych 32-/48-bit biblioteka zwraca 2 niezależnie od `reps`, więc koszt dodatkowych rund jest widoczny przede wszystkim przy pierwszych 64-bit. Szczegóły w `API-notes.md`.
- Kernel GMP/PARI używa przygotowanych obiektów. Warstwa `end_to_end` obejmuje konwersję do mpz/GEN. Czasy obu warstw, kwartyle i przepustowość zawiera `results.json`, a wszystkie powtórzenia `raw/raw_timings.csv`.

## Kontrola

- 24 128 wejść: 20 000 liczb z głównych zbiorów, 15 trudnych liczb złożonych i 4 113 wartości wokół granic. PARI, FLINT i oddzielny Pythonowy MR12 uzgodniły wszystkie etykiety, a mierzonym funkcjom nie wykryto rozbieżności.
- 160 grup po dziewięć powtórzeń, razem 1 440 pomiarów. Niezależnie przeliczono medianę, minimum, kwartyle, IQR i przepustowość z CSV. Liczby zaakceptowane przez każdą funkcję zgadzają się z etykietami we wszystkich powtórzeniach.
- Kontrole trudnych liczb złożonych i granic pominięto w rankingu czasu. Wyniki dotyczą jednej maszyny i jednej sesji pomiarowej.

## Próby wcześniejsze

Smoke ujawnił za mały bufor okien granicznych. Po zwiększeniu bufora powtórny smoke i pełny bieg zakończyły się poprawnie. Późniejszy przebieg przerwano przy obciążeniu systemu 9,49/5,74/3,56. Publikowany pomiar wykonano od początku w spokojniejszych warunkach.
