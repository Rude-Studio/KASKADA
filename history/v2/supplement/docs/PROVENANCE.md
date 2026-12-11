# Pochodzenie zależności i reprodukcja

## Wersje użyte w pomiarze

Paczki binarne pochodziły z Ubuntu Resolute (http://archive.ubuntu.com/ubuntu/) i były pobrane przez apt-get download, zweryfikowane SHA-256 z podpisanych metadanych APT, następnie tylko rozpakowane przez dpkg-deb -x. Nie instalowano paczek. Zależności i nagłówki linkowano lokalnie, w tym runtime GMP 6.3.0 i MPFR 4.2.2. Finalny binarny harness używa dynamicznych libgmp/libmpfr z work/deps/extracted (kontrola LD_LIBRARY_PATH + ldd). Szczegółowe licencje i SHA-256 są w SHA256SUMS oraz qa/evidence/benchmark/versions.json.

| Biblioteka | Wersja użyta | Źródło upstream / licencja |
|---|---|---|
| GMP | 6.3.0 | https://gmplib.org/download/gmp/gmp-6.3.0.tar.xz — dual GPL-2+ / LGPL-3+ |
| FLINT | 3.4.0 | https://flintlib.org/download/flint-3.4.0.tar.gz — LGPL-2.1+ |
| PARI/GP | 2.17.3 | https://pari.math.u-bordeaux.fr/pub/pari/unix/pari-2.17.3.tar.gz — GPL-2+ |
| MPFR (zależność FLINT) | 4.2.2 | https://www.mpfr.org/mpfr-4.2.2/mpfr-4.2.2.tar.xz — LGPL-3+ |

Rzeczywiście użyte paczki, ich wersje, pełne archive.ubuntu.com URL-e, licencje paczek, SHA-256 i status ekstrakcji zapisano w qa/evidence/benchmark/versions.json. Wydanie produktu nie zawiera binariów tych bibliotek; reprodukcja pobiera je z zaufanego repozytorium i sprawdza sumy.

## API sprawdzone

- GMP: mpz_probab_prime_p, 6.3.0; reps 24, 25, 32, 50.
- FLINT: n_is_prime (word-size, deterministic uint64) i n_is_probabprime (probable-prime) 3.4.0.
- PARI/GP C API: gispseudoprime(GEN,0) i gisprime(GEN,0), 2.17.3.
- Oracle: PARI gisprime, porównany z FLINT n_is_prime i oddzielną Pythonową implementacją MR na pierwszych 12 bazach pierwszych. Granica tego testu według Sorensona–Webstera jest większa niż uint64. Szczegóły ustawień, gwarancji i źródła dokumentacji w qa/evidence/benchmark/API-notes.md.

## Reprodukcja

Wymagane są GCC, Python 3, APT, dpkg-deb i dostęp do oficjalnych repozytoriów Ubuntu. Uruchom z korzenia workspace:

~~~sh
sh work/bench/reproduce.sh
~~~

Opcjonalnie przekaż parametry run.py, np. sh work/bench/reproduce.sh --n 2500 --reps 9. Skrypt pobiera wyłącznie przypięte paczki do work/deps/packages/, sprawdza SHA-256, rozpakowuje je pod work/deps/extracted/, a następnie kompiluje i uruchamia harness. Nie używa sudo, nie instaluje pakietów i nie zmienia konfiguracji hosta. Wyniki trafiają do qa/evidence/benchmark/.
