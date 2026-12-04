import math
import unittest
from .option_pricing import (black_scholes, black_scholes_greeks, binomial_price,
                            implied_volatility, put_call_parity_call)

class VolterraTests(unittest.TestCase):
    def test_call_price_reference(self):
        self.assertAlmostEqual(black_scholes(100, 100, 1, 0.05, 0.2, "call"), 10.4506, places=3)
    def test_put_price_reference(self):
        self.assertAlmostEqual(black_scholes(100, 100, 1, 0.05, 0.2, "put"), 5.5735, places=3)
    def test_put_call_parity(self):
        c = black_scholes(100, 105, 0.8, 0.03, 0.22, "call")
        p = black_scholes(100, 105, 0.8, 0.03, 0.22, "put")
        self.assertAlmostEqual(c, p + 100 - 105*math.exp(-0.03*0.8), places=10)
    def test_greeks_ranges(self):
        g = black_scholes_greeks(100, 100, 1, 0.05, 0.2, "call")
        self.assertTrue(0 < g.delta < 1)
        self.assertGreater(g.gamma, 0)
        self.assertGreater(g.vega, 0)
    def test_implied_volatility_round_trip(self):
        price = black_scholes(100, 95, 0.5, 0.02, 0.31, "put")
        self.assertAlmostEqual(implied_volatility(price, 100, 95, 0.5, 0.02, "put"), 0.31, places=5)
    def test_binomial_converges_to_black_scholes(self):
        bs = black_scholes(100, 100, 1, 0.05, 0.2, "call")
        tree = binomial_price(100, 100, 1, 0.05, 0.2, 800, "call")
        self.assertAlmostEqual(tree, bs, delta=0.08)
    def test_american_put_not_less_than_european(self):
        euro = binomial_price(100, 110, 1, 0.05, 0.25, 300, "put", False)
        amer = binomial_price(100, 110, 1, 0.05, 0.25, 300, "put", True)
        self.assertGreaterEqual(amer + 1e-10, euro)
    def test_expiry_intrinsic(self):
        self.assertEqual(black_scholes(110, 100, 0, 0.05, 0.2, "call"), 10)
    def test_invalid_option_type(self):
        with self.assertRaises(ValueError):
            black_scholes(100, 100, 1, 0.05, 0.2, "straddle")
    def test_invalid_steps(self):
        with self.assertRaises(ValueError):
            binomial_price(100, 100, 1, 0.05, 0.2, 0)

if __name__ == "__main__":
    unittest.main()
