"""Regressions for the finite search and the v3.1 certificate contract."""
import copy
import importlib.util
import math
from pathlib import Path
import unittest
from unittest.mock import patch

import pocklington as current


def certificate(n, q, e, witness, child=None):
    return {"n": n, "factors": {q: e}, "witnesses": {q: witness},
            "sub": {} if child is None else {q: child}}


class PocklingtonTests(unittest.TestCase):
    def setUp(self):
        leaf = certificate(461168601842738790401, 2, 64, 3)
        middle = certificate(8301034833169298227219, leaf["n"], 1, 2, leaf)
        self.deep = certificate(398449671992126314906513, middle["n"], 1, 2, middle)

    def test_astra_proth_counterexample(self):
        old_path = Path(__file__).resolve().parents[1] / "history/v3/src/pocklington.py"
        spec = importlib.util.spec_from_file_location("pocklington_v3", old_path)
        historical = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(historical)
        odd_primes = [p for p in range(3, 200, 2)
                      if all(p % d for d in range(2, math.isqrt(p) + 1))]
        k = 57 * math.prod(odd_primes)
        n = (k << 288) + 1
        self.assertEqual(n.bit_length(), 565)
        self.assertTrue(k & 1 and k < 2**288)
        factors, rest = current.factor_partial(n - 1, current.bpsw)
        self.assertEqual(rest, 1)
        self.assertEqual(math.prod(q ** e for q, e in factors.items()), n - 1)
        self.assertTrue(all(pow(a, (n - 1) // 2, n) == 1 for a in range(2, 200)))
        self.assertEqual(pow(233, (n - 1) // 2, n), n - 1)
        proof = certificate(n, 2, 288, 233)
        self.assertIsNone(historical.certify(n))
        self.assertIs(historical.verify(proof), True)
        self.assertIsNone(current.certify(n))
        self.assertIs(current.verify(proof), True)

    def test_deep_certificate_and_generator(self):
        self.assertIs(current.verify(self.deep), True)
        generated = current.certify(2**89 - 1)
        self.assertIsNotNone(generated)
        self.assertIs(current.verify(generated), True)

    def test_mathematical_rejections(self):
        fixtures = {
            "wrong in-range witness": certificate(17, 2, 4, 4),
            "exponent does not divide": certificate(17, 2, 5, 3),
            "insufficient F": certificate(17, 2, 1, 3),
            "composite factor": certificate(17, 4, 2, 3),
            "composite target": certificate(341, 17, 1, 2),
        }
        deep_bad_witness = copy.deepcopy(self.deep)
        middle = next(iter(deep_bad_witness["sub"].values()))
        leaf = next(iter(middle["sub"].values()))
        leaf["witnesses"][2] = 9
        fixtures["wrong leaf congruence"] = deep_bad_witness
        for label, fixture in fixtures.items():
            with self.subTest(label=label):
                self.assertIs(current.verify(fixture), False)

    def test_format_rejections(self):
        nested_wrong_n = copy.deepcopy(self.deep)
        next(iter(nested_wrong_n["sub"].values()))["n"] += 2
        cycle = copy.deepcopy(self.deep)
        cycle["sub"][next(iter(cycle["sub"]))] = cycle
        simple = certificate(17, 2, 4, 3)
        fixtures = {
            "non-dictionary": [],
            "missing sub": {k: v for k, v in simple.items() if k != "sub"},
            "extra field": dict(simple, extra=0),
            "boolean n": dict(simple, n=True),
            "noninteger n": dict(simple, n="17"),
            "n below two": dict(simple, n=1),
            "non-dictionary factors": dict(simple, factors=[(2, 4)]),
            "empty factors": dict(simple, factors={}),
            "negative exponent": certificate(17, 2, -1, 3),
            "zero exponent": certificate(17, 2, 0, 3),
            "float exponent": certificate(17, 2, 4.0, 3),
            "huge exponent": certificate(17, 2, 10**50, 3),
            "float factor": certificate(17, 2.0, 4, 3),
            "factor one": certificate(17, 1, 4, 3),
            "factor equals n": certificate(17, 17, 1, 3),
            "out-of-range witness": certificate(17, 2, 4, 1),
            "float witness": certificate(17, 2, 4, 3.0),
            "noninteger witness key": dict(simple, witnesses={2.0: 3}),
            "unexpected witness": dict(simple, witnesses={2: 3, 3: 4}),
            "missing witness": dict(simple, witnesses={}),
            "unexpected child": dict(simple, sub={2: {}}),
            "missing child": dict(self.deep, sub={}),
            "inconsistent child n": nested_wrong_n,
            "cycle": cycle,
        }
        for label, fixture in fixtures.items():
            with self.subTest(label=label):
                with self.assertRaises(current.CertificateFormatError):
                    current.verify(fixture)

    def test_unexpected_error_is_observable(self):
        with patch.object(current, "is_prime_u64", side_effect=RuntimeError("test failure")):
            with self.assertRaisesRegex(RuntimeError, "^test failure$"):
                current.verify(certificate(17, 2, 4, 3))


if __name__ == "__main__":
    unittest.main(verbosity=2)
