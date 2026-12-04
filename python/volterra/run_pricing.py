from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from volterra.option_pricing import black_scholes, black_scholes_greeks, binomial_price

if __name__ == "__main__":
    args = (100.0, 100.0, 1.0, 0.05, 0.20)
    print("VOLTERRA | OPTION PRICING DEMO")
    print(f"European call (Black-Scholes): {black_scholes(*args, 'call'):.4f}")
    print(f"European put (Black-Scholes):  {black_scholes(*args, 'put'):.4f}")
    print(f"Call Greeks: {black_scholes_greeks(*args, 'call')}")
    print(f"American put (binomial):      {binomial_price(*args, option_type='put', american=True):.4f}")
