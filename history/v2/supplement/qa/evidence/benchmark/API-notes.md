# Biblioteki, API i metodyka benchmarku v2

## Zakres lokalnego sprawdzenia

Początkowo w środowisku nie było pakietów developerskich GMP, FLINT ani PARI/GP. Pobrano lokalnie paczki .deb z repozytorium Ubuntu Resolute przez apt-get download, rozpakowano je pod work/deps/extracted/ przez dpkg-deb -x; nie wykonywano instalacji. Zależności i nagłówki linkowano lokalnie, w tym runtime GMP 6.3.0 i MPFR 4.2.2; końcowy binarny harness używa dynamicznych libgmp/libmpfr z work/deps/extracted (kontrola LD_LIBRARY_PATH + ldd). Pobrane archiwa pozostają w work/deps/ jako dowód, nie w pakiecie produktu. Integracja w produkcie powinna pobierać własne wersjonowane zależności zgodnie z instrukcją, bez redystrybucji tych binariów.

Repozytorium: http://archive.ubuntu.com/ubuntu/. SHA-256 poniżej odpowiada sumom Packages repozytorium, które APT weryfikuje z podpisanych metadanych. Licencje odczytano z plików copyright w rozpakowanych paczkach:

| Pakiet | Wersja | Licencja | SHA-256 |
|---|---|---|---|
| libgmp10, libgmp-dev | 2:6.3.0+dfsg-5ubuntu2 | GPL-2+ lub LGPL-3+ | a9bbe9d4a4bcd5875bbd0f53e67c379bc881d1c1a80522d51dfb4b107cc31819, b43e38f2d5ae4aa38471e1b3f90ed63e96c2ce614ffe496cdcd72f9944e87a4a |
| libflint-dev, libflint22 | 3.4.0-1 | LGPL-2.1+ | 23109f7bca9be54a5dc84d84ef8d0dcb02b16440d6d4c1646d13b10bc0225965, d91e5e8cf82305748a9df32f391ccc6b2f89ec729245dccfc551b51728d4766a |
| libpari-dev, libpari-gmp-tls9, pari-gp | 2.17.3-1 | GPL-2+ | 9f2b1cb34b8d533efc795b2622c9f5ef1ffad5de5d8fd2c201450da2495eed21, aa095b43aeeb50fd954ecf44dc6fd8f163be080016ec3329f1bb3436e2eff408, aa6cd21f3f3da37bf561c60c3997b0f6b7f2662fa8fe1854f92146ac24b8b389 |
| libmpfr6, libmpfr-dev | 4.2.2-3 | LGPL-3+ | 74defa71b7f81d66b103afccfce750ad356976696b40c96c846ddc956fcfe937, 249eb64e3eb242c2c74b253570712284ae8549a2da97943d08fbd71a6446afd8 |

Wykonanie zgłosiło runtime GMP 6.3.0, PARI/GP 2.17.3 i FLINT 3.4.0 w runner.log. Nagłówki potwierdzają sygnatury C: n_is_prime(ulong), n_is_probabprime(ulong), mpz_probab_prime_p(mpz_srcptr,int), gisprime(GEN,long) oraz gispseudoprime(GEN,long).

## Gwarancje i ustawienia

- **KASKADA D**: implementacja v1, głębokość filtra 64; dla większych kandydatów MR przez bazę 2 i pozostałe sześć baz Sinclaira. Własny dowód zakresu z v1 obejmuje uint64. Wartości poniżej 2³² korzystają z kompletnej tablicy wyjątków z v1.
- **KASKADA F**: ten sam filtr i MR2, następnie extra-strong Lucas (z fallbackiem D dla braku parametru); jest testem probable-prime i nie przypisujemy mu matematycznej gwarancji dla całego uint64.
- **GMP 6.3.0 mpz_probab_prime_p**: zwroty 0 composite, 1 probably prime, 2 definitely prime. Manual opisuje próby dzielenia, BPSW i do reps−24 dodatkowych rund Millera–Rabina. Kod wydania 6.3.0 (`mpz/millerrabin.c`) domyślnie kończy udany BPSW wynikiem 2 dla kandydatów poniżej 35·2⁴⁶, niezależnie od reps. Po przekroczeniu progu udany BPSW prowadzi do maksymalnie 0, 1, 8 lub 26 dodatkowych rund dla badanych reps=24,25,32,50. Lokalny test zwrócił 2 dla wszystkich pierwszych 32-/48-bitowych i 1 dla wszystkich pierwszych 64-bitowych w tych czterech ustawieniach. Porównanie obejmuje klasę PRP dla pełnego uint64.
- **FLINT 3.4.0 n_is_prime**: API word-size, deterministic dla każdej wartości słowa. Dokumentacja opisuje filtrację i pojedynczy MR2, po czym tablicę/hashy świadków dla pseudopierwszych do 2⁶⁴. To porównanie trybu D.
- **FLINT 3.4.0 n_is_probabprime**: faktycznie dostępne w nagłówku i bibliotece; dokumentacja 3.4 opisuje probable-prime i BPSW-wariant skontrolowany wyczerpująco względem tabel pseudopierwszych do 2⁶⁴. API pozostaje opisane jako probable-prime (nie interfejs dowodu); porównanie z F.
- **PARI/GP 2.17.3**: C API gispseudoprime(x,0) wywołuje tryb GP ispseudoprime(x,0): dzielenie przez małe pierwsze do 101 i BPSW z MR2 oraz wariantem Lucasa. Dokumentacja API klasyfikuje dodatni wynik jako PRP i podaje wyczerpującą kontrolę wersji testu do 2⁶⁴ na tabelach pseudopierwszych. gisprime(x,0) odpowiada isprime(x,0) i rygorystycznie rozstrzyga pierwszość. To także jedna z wyroczni. C API przyjmuje i zwraca obiekty GEN, więc zarejestrowano osobno kernel na wcześniej skonwertowanym GEN oraz end-to-end z konwersją każdego uint64.
- **Oracle**: PARI gisprime(...,0) wyznacza prawdę poza mierzonym odcinkiem. Każda etykieta w corpusie jest porównana przez FLINT n_is_prime oraz trzeci, czysty Pythonowy Miller–Rabin z pierwszymi 12 liczbami pierwszymi jako bazami i wbudowanym pow(a,d,n). Granica udowodniona przez Sorenson–Webster (318665857834031151167461) przewyższa uint64. Każdy benchmarkowany wynik porównywany jest poza timerem; niezgodność między trzema oracle przerywa QA. Raport oracle_check.json zawiera liczność, maksimum i rozbieżności.

## Metoda

Corpus jest deterministyczny (zapisany kompletnie w raw/corpus.tsv): losowe nieparzyste 32/48/64-bit, pierwsze 32/48/64-bit, półpierwsze 31×32-bit, liczby 64-bit bez dzielników pierwszych do 311, zestaw utrwalonych pseudopierwszych/trudnych kompozytów oraz okna wokół 2³², 2⁶², 2⁶³ i granicy uint64. Małe zbiory pseudopierwszych i granic służą kontroli poprawności, nie rankingowi szybkości.

Jedna rozgrzewka, dziewięć pełnych przebiegów, jeden wątek, identyczna kolejność liczb. Timer CLOCK_MONOTONIC_RAW. Raport zawiera medianę, minimum, kwartyle, IQR, ns/liczbę i liczby/s. Kernel używa przygotowanych wcześniej mpz_t lub GEN. End-to-end obejmuje mpz_set_ui na zainicjalizowanym mpz_t w GMP lub utworzenie GEN na stosie PARI i przywrócenie wskaźnika stosu. Inicjalizacja GMP i stosu PARI pozostaje poza timerem. KASKADA i FLINT przyjmują bezpośrednio słowo maszynowe, dlatego mają jedną miarę.

Flagi: GCC -O3 -march=native -fno-lto -fopenmp, jeden wątek. Proces przypięto do CPU logicznego 3 po chwilowym pomiarze obciążenia rdzeni. CPU, kompilator, obciążenie całego systemu przed i po pomiarze oraz czas CPU i ścienny procesu zapisano w versions.json. Inne procesy mogły wpływać na częstotliwość procesora lub pamięć podręczną. Wynik dotyczy jednej maszyny i jednej sesji.

Pythonowy oracle używa odrębnej implementacji/modularnego pow w Pythonie, bez wywoływania GMP, FLINT ani PARI. To niezależne sprawdzenie etykiet, choć korzysta z klasycznego testu MR, a nie odrębnego twierdzenia o pierwszości. Corpus v2 został wygenerowany nowym stałym ziarnem i nie odtwarza losowego zbioru v1; stare pomiary nie są użyte jako dowód.

## Źródła API

- GMP 6.3 manual: https://gmplib.org/manual/Number-Theoretic-Functions
- Kod GMP 6.3.0, `mpz/millerrabin.c`: https://gmplib.org/download/gmp/gmp-6.3.0.tar.xz (SHA-256 pobranego archiwum: `a3c2b80201b89e68616f4ad30bc66aee4927c3ce50e33929ca819d5c43538898`).
- FLINT 3.4 manual, wydanie i źródło archiwów: https://flintlib.org/downloads.html oraz https://flintlib.org/download/flint-3.4.0.pdf (rozdział 4.1.12–4.1.13)
- Sorenson–Webster, Strong pseudoprimes to twelve prime bases: https://arxiv.org/abs/1509.00864
- PARI/GP manual: https://pari.math.u-bordeaux.fr/dochtml/html/Basic_number_theory.html
