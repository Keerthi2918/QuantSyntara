from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from arbitrix.stat_arb import analyze_pair, report_text, synthetic_prices

if __name__ == "__main__":
    prices_a, prices_b = synthetic_prices()
    print(report_text(analyze_pair(prices_a, prices_b, window=10, threshold=2.0)))
