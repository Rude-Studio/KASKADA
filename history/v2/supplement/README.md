# Materiały towarzyszące — „Od ostatniej cyfry do dowodu pierwszości”, wydanie 2

Wydanie 2 dodaje porównanie algorytmu KASKADA z bibliotekami produkcyjnymi GMP 6.3.0, FLINT 3.4.0 i PARI/GP 2.17.3 (Sekcja 6 publikacji). Układ katalogów odtwarza strukturę projektu; **wszystkie polecenia uruchamia się z korzenia tego katalogu**.

## Zawartość

| ścieżka | co to jest |
|---|---|
| `work/src/primelab.h`, `primelab.c` | kod własny KASKADY (tryby F i D), testy odniesienia (MR, BPSW, dzielenie próbne), weryfikacja wyczerpująca, kontrole 64-bit, benchmarki wydania 1 |
| `work/src/pocklington.py` | warstwa W4: certyfikaty Pocklingtona + niezależny weryfikator (Python 3) |
| `work/exp/exc32.bin` | tablica wyjątków T (1937 liczb uint32, little-endian) |
| `work/exp/patterns.py`, `limbs.py`, `ratios.py` | tabele i kontrole z Sekcji 3, ilorazy z Tabeli 5.2 |
| `work/bench/` | harness porównania z bibliotekami (`library_bench.c`, `run.py`), niezależna wyrocznia (`oracle_check.py`), pozyskanie zależności (`fetch_deps.sh`), odtworzenie (`reproduce.sh`) |
| `qa/evidence/benchmark/` | surowe wyniki wydania 2: `results.json`, `versions.json`, `raw/raw_timings.csv`, `raw/corpus.tsv`, `runner.log` |
| `qa/evidence/v1/` | surowe wyniki wydania 1 — **stare pomiary**, nie nowe dowody |
| `work/figures/` | wykresy SVG z Sekcji 6 |
| `work/src/mk05.py`, `mk06.py` | generatory tabel (Sekcje 5 i 6) z surowych wyników |
| `qa/check_v2_claims.py` | kontrola: surowe czasy → podsumowanie → liczby cytowane w tekście |
| `MANIFEST.sha256` | sumy SHA-256 wszystkich plików pakietu (`sha256sum -c MANIFEST.sha256`) |
| `docs/` | `PROVENANCE.md` (źródła, wersje, licencje, sumy SHA-256 bibliotek), `API-notes.md` (jakie funkcje i gwarancje), `findings.md` (uwagi do wyników) |
| `work/run_all_verification.sh` | dowody obliczeniowe wydania 1 (ok. 20–30 min, 12 wątków) |

## Odtwarzanie

```
mkdir -p work/bin && gcc -O2 -march=native -fopenmp -o work/bin/primelab work/src/primelab.c -lm   # kod KASKADY
sh work/bench/fetch_deps.sh        # pobranie pakietów bibliotek, weryfikacja SHA-256, rozpakowanie lokalne (bez instalacji)
sh work/bench/reproduce.sh --out qa/evidence/benchmark-local   # kompilacja harnessu i własny pomiar; NIE nadpisuje referencyjnych wyników w qa/evidence/benchmark/
BENCH=qa/evidence/benchmark-local OUT=/tmp/06_local.src FIGS=/tmp/figs python3 work/src/mk06.py   # tabele i wykresy z własnego pomiaru (bez nadpisania wersji referencyjnej)
python3 work/src/mk06.py           # tabele i wykresy z wyników referencyjnych
python3 qa/check_v2_claims.py      # zgodność liczb w tekście z wynikami
```

## Zależności zewnętrzne i licencje

GMP, FLINT, PARI/GP **nie są dołączone** do tego pakietu. Skrypt `fetch_deps.sh` pobiera wersjonowane paczki z archiwum dystrybucji do katalogu lokalnego (`apt-get download` + `sha256sum -c` + `dpkg-deb -x`, bez instalacji i bez uprawnień administratora; wymaga APT ze skonfigurowanym archiwum Ubuntu); szczegóły i sumy kontrolne w `docs/PROVENANCE.md`. Licencje według plików copyright paczek: GMP — GPL-2+ lub LGPL-3+; FLINT — LGPL-2.1+; PARI/GP — GPL-2+. Kod własny KASKADY nie ma przypisanej licencji (decyzja właściciela publikacji).

## Ograniczenia

Pomiary z jednej maszyny (AMD Ryzen 5 5600H, 1 wątek) i jednej sesji, z pakietami dystrybucyjnymi bibliotek; wyniki bezwzględne zależą od procesora i obciążenia. Zbiory kontrolne (trudne pseudopierwsze, wartości graniczne) nie służą do rankingu szybkości. Szczegóły: Sekcja 6.8 publikacji.
