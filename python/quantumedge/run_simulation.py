from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from quantumedge.monte_carlo import demo

if __name__ == "__main__":
    demo()
