# KASKADA F and D over unsigned 64-bit inputs

## v3.1 scan with the checked API

The v3.1 runner `../review-tools/reproduce_fg.py` verified the archive
and decompressed bytes, then used the v3.1 public API in a full cross-check.
The 31,894,014 entries had the expected endpoints (2047 and 18446744066047760377);
2,314 were below 2³². The loader verified all 1,937 canonical entries in T.
The independent MR2 test passed every row. Each row failed at least one of
the first twelve prime bases and thus had a compositeness witness. On two
squares the scanner used the square rejection. The independent Lucas test
rejected all 31,894,012 remaining rows, requiring P≤101 and finding a parameter
or a proper common factor each time. F and D returned nonprime for every
entry with no configuration errors or differences.

This confirms the result on the checked API with the byte-identical KASKADA
core. It depends on the external enumeration's completeness and correct
execution. It compares two C modes that share a core, plus independent
arithmetic in the scanner. Astra's separate seven-base check ran all seven
bases without the KASKADA prefilter, T or square test. The exhaustive sieve
experiments have smaller bounds and provide direct tests for prime inputs
as well. The v3.1 work did not repeat the sieve runs or repeat the original
FG enumeration. Current commands and logs are in [REPRODUCE.md](../../REPRODUCE.md)
and [logs/](../review-tools/logs/).

## Historical v3 observation and its scope

The v3 scan read **31,894,014** strictly increasing odd integers from the complete published Feitsma–Galway base-2 strong pseudoprime mirror. It confirmed the base-2 strong test using division-based arithmetic and classified every entry as composite with independently implemented MR12. Both unmodified KASKADA modes rejected every entry. The final value was `18446744066047760377`. There were 2,314 entries below 2³². Of those, the 1,937 surviving the configured depth-64 filter matched `exc32.bin` exactly, in order. Above the boundary, 31,664,995 entries reached the Lucas path and no parameter fallback occurred among them. See `results.json` and `scan.log`.

A composite accepted by either mode must pass its base-2 strong Miller–Rabin step, except if it accepts earlier. Earlier acceptance consists of recognizing a small prime itself or finding no divisor up to 313 and having $n \le 313^2$. Both are sufficient for primality. The scan therefore rules out composite acceptances in the full uint64 domain **conditional on the completeness of the externally enumerated list, the exact reference code, and the shipped table at depth 64**. We checked provenance, integrity, count, order and membership of the downloaded list. We did not independently enumerate it over the whole domain. Using a different table, filter depth or implementation requires separate justification, particularly for W3a.

For D, the result no longer rests only on the externally reported Sinclair seven bases. For F, it no longer rests only on an analogy to another Lucas implementation. The same exhaustion argument applies to both. The scan uses `primelab.h` from v2 with SHA-256 `8ac29259c7ae14e48c08e1678a5c70e33f6f41f323d291401aaad0ba51c99acb`. This is a finite-range computational verification and has no implication about extra-strong Baillie–PSW outside that range.

## Why primes pass

- The trivial cases and the small-prime prefilter return the correct result. For each odd filter prime $p_0$, multiplication by its inverse modulo $2^{64}$ is a permutation of the word. Its image on multiples of $p_0$ is exactly the interval $[0,\lfloor (2^{64}-1)/p_0\rfloor]$. This proves the divisibility predicate. If the input equals a filter prime, the code accepts it.
- A prime above the filter passes strong Miller–Rabin at base 2. A prime below $2^{32}$ cannot appear in the composite exception table. In D and F's fallback, each nonzero reduced Sinclair base also passes for a prime, and the implementation skips zero bases.
- For an odd prime $p>2^{32}$, a perfect square is impossible. In F, the selected $P$ has Jacobi symbol $(\Delta/p)=-1$ for $\Delta=P^2-4$. Over $\mathbb F_{p^2}$, the distinct roots $\alpha,\beta$ of $X^2-PX+1$ satisfy $\alpha\beta=1$ and $\alpha^p=\beta$, so $\alpha^{p+1}=1$. Write $p+1=d2^s$ with $d$ odd. If $\alpha^d$ has order 1 or 2, then $U_d=0$ and $V_d=\pm2$. If its order is $2^k$ with $2\le k\le s$, the two terms in $V_{d2^{k-2}}$ are inverse fourth roots of unity and sum to zero. This exponent is in the accepted range. Also $2V_{d+1}-PV_d=(P^2-4)U_d$, so the V-only ladder checks the same U condition when the discriminant is invertible. A zero Jacobi result on the high branch implies a proper common factor because $0<\Delta<10^6<n$. If the search reaches its cap, the MR branch still accepts the prime.

The Montgomery reduction takes $R=2^{64}$ and $q=(T \bmod R)n^{-1}\bmod R$, then returns the canonical residue of $(T-qn)/R$. The low words of $T$ and $qn$ coincide. The high-word subtraction therefore gives this quotient, which is within $(-n,n)$ for products of reduced operands. The unsigned correction in `redc` handles negative quotients. The modular addition, subtraction and halving stay in the reduced range, and the high Lucas index computes $n+1$ with a 128-bit intermediate. These bounds matter close to `UINT64_MAX`. The scan independently exercised 250,000 arithmetic vectors plus nine boundary neighborhoods and 4,096 squares with adjacent inputs.

## Historical comparison with Math::Prime::Util 0.75

For odd nonsquares on the high KASKADA branch, both KASKADA and MPU's **public extra-strong Lucas predicate** use $Q=1$, search $P=3,4,5,\ldots$ until $(P^2-4\mid n)=-1$, and test the same extra-strong acceptance conditions. KASKADA computes consecutive V terms. MPU's exact Lucas predicate computes U and V. KASKADA's cap is $P=1000$ with a Sinclair fallback. MPU bounds its search at 65535 and handles the gcd-equals-$n$ case and square detection differently. The gcd-equals-$n$ case cannot occur on KASKADA's high branch for $P\le1000$. The stand-alone functions can therefore behave differently on arbitrary arguments. The current native MPU primality API above $2^{32}$ uses **almost** extra-strong Lucas after MR2. That branch omits the U check used by the exact predicate in our equivalence checks.

`lucas_compare.py` compared both predicates to an independent companion-matrix implementation of U/V on 11,012 inputs, including five boundary neighborhoods and largest odd squares of 32-bit roots. It recorded 701 accepts and 10,311 rejects with no discrepancy. This comparison checks the algorithms and exercise cases. It does not substitute for the exhaustive v3 KASKADA scan.

## List provenance and historical reproduction

The mirror is a base-2 strong pseudoprime filter of the exhaustive Fermat base-2 list computed by Jan Feitsma and arranged by William Galway. The complete Fermat list has 118,968,378 entries; the strong list has 31,894,014. The mirror publisher lists the ZIP at 203,889,146 bytes and provides its SHA-256, which matched the downloaded ZIP. The internal decimal CRLF member has 663,879,564 bytes and its companion MD5, `c9e5180ad35d4948df846a9ae0666bab`, matched the decompressed bytes. The mirror was fetched over HTTPS and resumed after an interrupted transfer. No external list is redistributed here.

- [Historical Feitsma–Galway index at Simon Fraser University (HTTP 404 in v3.1 QA)](https://www.cecm.sfu.ca/Pseudoprimes/index-2-to-64.html)
- [Strong-list mirror and published SHA-256](https://miller-rabin.appspot.com/#links)
- [Download hosted by the mirror publisher](https://drive.google.com/file/d/0B5LrzXUFBfhKNDlkNDExYWUtNjYyMC00ZDJmLWE5YTQtYmI1ZGI2NDgxOTgz/view)
- [Baillie, Fiori and Wagstaff, Strengthening the Baillie–PSW primality test](https://arxiv.org/abs/2006.14425)
- [Sorenson and Webster, Strong pseudoprimes to twelve prime bases](https://arxiv.org/abs/1509.00864)
- [Math::Prime::Util 0.75 source and documentation](https://metacpan.org/release/DANAJ/Math-Prime-Util-0.75)

In the v3.1 run the same mirror ZIP and text matched the pinned sizes.
The new runner additionally checks text SHA-256
`3bf87f9a7fb5f64d0635534bdaee2b1e494f76d85596dcca678dc13e91cd6302`.
See [REPRODUCE.md](../../REPRODUCE.md) for the verified download URL and the v3.1 run.

To reproduce the **historical** v3 scan and Lucas comparison, run from
the package root with the ZIP and libraries in an external work directory:

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B research/verification/reproduce.py ../work/2-SPRP-2-to-64.zip ../work/scan
cmp research/verification/results.json ../work/scan/results.json
gcc -O3 -march=native -I history/v2/supplement/work/src \
    research/verification/lucas_probe.c -lm -o ../work/scan/lucas_probe
python3 -B research/verification/lucas_compare.py ../work/scan/lucas_probe \
    ../work/v3/src/Math-Prime-Util-0.75
```

See the benchmark preparation script for the verified local MPU XS build. The independent MR12 oracle is based on the computational bound of Sorenson and Webster, $318665857834031151167461>2^{64}$. Its arithmetic is independent of the Montgomery implementation in KASKADA.
