import unittest
from .stat_arb import (
    analyze_pair, calculate_spread, classify_spread, estimate_hedge_ratio,
    rolling_zscores, synthetic_prices, zscore,
)


class ArbitrixTests(unittest.TestCase):
    def test_ols_recovers_linear_relationship(self):
        b = [2, 4, 6, 8]
        a = [5 + 3 * x for x in b]
        model = estimate_hedge_ratio(a, b)
        self.assertAlmostEqual(model.intercept, 5.0)
        self.assertAlmostEqual(model.hedge_ratio, 3.0)
        self.assertAlmostEqual(model.correlation, 1.0)

    def test_spread_is_zero_for_exact_model(self):
        b = [2, 4, 6]
        a = [5 + 3 * x for x in b]
        model = estimate_hedge_ratio(a, b)
        self.assertTrue(all(abs(x) < 1e-10 for x in calculate_spread(a, b, model)))

    def test_zscore_constant_series(self):
        self.assertEqual(zscore([4, 4, 4]), 0.0)

    def test_rolling_zscore_warmup(self):
        self.assertEqual(rolling_zscores([1, 2, 3, 4], 3)[:2], [None, None])
        self.assertIsNotNone(rolling_zscores([1, 2, 3, 4], 3)[2])

    def test_threshold_classification(self):
        self.assertEqual(classify_spread(2.1), "ABOVE_UPPER_THRESHOLD")
        self.assertEqual(classify_spread(-2.1), "BELOW_LOWER_THRESHOLD")
        self.assertEqual(classify_spread(0.4), "WITHIN_THRESHOLD")

    def test_invalid_series_rejected(self):
        with self.assertRaises(ValueError):
            estimate_hedge_ratio([1, 2], [1])
        with self.assertRaises(ValueError):
            estimate_hedge_ratio([1, 0, 3], [1, 2, 3])

    def test_synthetic_demo_runs(self):
        a, b = synthetic_prices()
        result = analyze_pair(a, b, window=10)
        self.assertEqual(len(result.spread), 40)
        self.assertEqual(len(result.rolling_zscores), 40)


if __name__ == "__main__":
    unittest.main(verbosity=2)
