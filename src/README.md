# KASKADA v3.1 source

The public C API lives in `primelab.h` and is linked once with `kaskada.c`.
The implementation privately includes the byte-identical [v3 core](../history/v3/src/primelab.h).
The configurable v3 header and its CLI are historical research instruments.
The v3 performance results apply to the historical calls, including the Intel replication.

## C API

```bash
mkdir -p ../work
gcc -O3 -std=c11 src/kaskada.c src/example.c -lm -o ../work/kaskada
../work/kaskada src/exc32.bin 514447
# F: not prime; D: not prime
```

- Call `kaskada_init_file(KASKADA_DEPTH, path)` to read exactly 1937 little-endian 32-bit words. Check its return code. It rejects missing, short, overlong, noncanonical and unreadable tables.
- Alternatively call `kaskada_init(KASKADA_DEPTH, T, count)` with a readable array of host-order `uint32_t` elements. The implementation compares every value to its embedded canonical copy and retains no caller-owned pointer. The caller can release or reuse the input array on return. `test_api.py` checks the pinned binary hash and exact correspondence with `exc32.inc`.
- Initialization returns 0 on success and `KASKADA_CONFIG_ERROR` (−1) on error. Any failed initialization invalidates prior state. Initialize in a single thread before classification. Synchronize every subsequent initialization with other initializations and all classification calls. Queries after successful initialization can run concurrently in any translation unit using the same linked implementation.
- `kaskada_classify(n, KASKADA_MODE_F, &result)` and the corresponding `KASKADA_MODE_D` call return 0 and write `KASKADA_PRIME` (1) or `KASKADA_NOT_PRIME` (0). Invalid configuration, mode or null output return −1 without writing an output. The Boolean convenience functions `is_prime_kaskada` and `is_prime_kaskada_d` return 0 on invalid configuration so old Boolean patterns cannot accept an input on initialization failure. Use the status-returning call when the application must distinguish a decision from a configuration error.
- 0 and 1 classify as nonprime. The entire input domain is `uint64_t`. Only k=64 and the exact filtered T are admitted. The arithmetic result relies on implementation correctness and completeness of the external Feitsma–Galway list. See paper §§4.5, 5.6 and 5.9 and the [verification record](../research/verification/findings.md).

## Pocklington certificates (W4)

`pocklington.py` uses arbitrary-size Python integers. `certify(n)` requires a
plain integer. It screens candidates, attempts partial factorization
(including at most 29 Pollard rho starts with at most 300 000 steps per start
on each unresolved cofactor), searches integer witnesses in the interval
[2, min(199, n−1)] and verifies the returned certificate. `None` is
inconclusive. A factored n−1 and even a known prime do not guarantee a
certificate within this witness budget. The historical optional `F_goal`
argument does not affect the search.

`verify(certificate)` accepts in-memory Python dictionaries. Every node has
exactly these fields, with plain integers (excluding booleans) and dictionaries:

| Field | Contract |
| --- | --- |
| `n` | Claimed prime, an integer ≥2. |
| `factors` | Nonempty mapping q → e with 2 ≤ q < n and 1 ≤ e ≤ n.bit_length(). The verifier checks primality of q and tests that F = ∏ qᵉ divides n−1 and F² > n. |
| `witnesses` | Exactly one key for each q in `factors`. The value a is an integer 2 ≤ a < n. The verifier checks the Fermat congruence and the gcd condition for each q. |
| `sub` | Exactly one child for each q ≥ 2⁶⁴ in `factors`, with child `n=q`. Children follow the same schema. Smaller q use the seven fixed bases and the cited uint64 result. |

`verify` returns `True` for a verified claim, `False` for failure of a
mathematical check in a structurally valid certificate, and raises
`CertificateFormatError` (a subclass of `ValueError`) for malformed input.
Unexpected execution errors propagate. The schema describes Python values,
with integer mapping keys. A JSON decoder needs to convert and validate
those keys before calling `verify`. Verification validates the entire
structure and traverses children iteratively with strictly decreasing n.
It assumes callers do not mutate a certificate during verification. The
verifier does not impose a resource budget on arbitrarily large proofs.

Run both regression suites with the commands in [REPRODUCE.md](../REPRODUCE.md).
