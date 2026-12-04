import math
import tempfile
import unittest
from pathlib import Path

from .monte_carlo import (
    run_simulation, simulate_terminal_prices, write_terminal_csv
)


class MonteCarloTests(unittest.TestCase):
    def test_reproducible_terminal_prices(self):
        self.assertEqual(simulate_terminal_prices(paths=20, seed=12),
                         simulate_terminal_prices(paths=20, seed=12))

    def test_terminal_price_count_and_positive(self):
        values = simulate_terminal_prices(paths=50)
        self.assertEqual(len(values), 50)
        self.assertTrue(all(value > 0 for value in values))

    def test_zero_volatility_is_deterministic(self):
        values = simulate_terminal_prices(sigma=0, paths=8)
        expected = 100 * math.exp(0.05)
        self.assertTrue(all(abs(value - expected) < 1e-10 for value in values))

    def test_path_simulation_is_reproducible(self):
        a = run_simulation(paths=30, steps=12, seed=3)
        b = run_simulation(paths=30, steps=12, seed=3)
        self.assertEqual(a.terminal_values, b.terminal_values)

    def test_result_metrics_are_finite(self):
        result = run_simulation(paths=100, steps=20)
        metrics = (result.mean_terminal, result.std_terminal,
                   result.median_terminal, result.probability_below_initial,
                   result.var_loss, result.cvar_loss)
        self.assertTrue(all(math.isfinite(x) for x in metrics))
        self.assertGreaterEqual(result.probability_below_initial, 0)
        self.assertLessEqual(result.probability_below_initial, 1)

    def test_csv_export(self):
        result = run_simulation(paths=5, steps=2)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.csv"
            write_terminal_csv(result.terminal_values, path)
            self.assertTrue(path.exists())
            self.assertEqual(len(path.read_text().splitlines()), 6)

    def test_invalid_parameters_rejected(self):
        with self.assertRaises(ValueError):
            run_simulation(s0=0)
        with self.assertRaises(ValueError):
            run_simulation(sigma=-0.1)
        with self.assertRaises(ValueError):
            run_simulation(paths=1)
        with self.assertRaises(ValueError):
            run_simulation(confidence=1.0)

if __name__ == "__main__":
    unittest.main()
