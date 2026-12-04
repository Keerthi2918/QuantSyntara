# QuantSyntara

**A Quantitative Research and Systems Engineering Sandbox built with C++17 and Python.**

QuantSyntara is an educational portfolio project that brings together a small C++ limit-order-book engine and three Python research/simulation modules. It is designed to demonstrate programming fundamentals, numerical methods, testing, and performance measurement—not to connect to a broker or execute live trades.

## Modules

| Module | Language | What it demonstrates |
|---|---|---|
| **QUANTCORE** | C++17 | Price-time-priority limit order book, matching, partial fills, best bid/ask, input validation |
| **LATENCYX** | C++17 | Local order-submission timing, throughput estimate, p50/p95/p99 latency samples, CSV summary |
| **ARBITRIX** | Python | OLS hedge-ratio estimation, spread, correlation, rolling z-scores, threshold labels |
| **VOLTERRA** | Python | Black–Scholes pricing, Greeks, implied volatility by bisection, CRR binomial pricing, put-call parity |
| **QUANTUMEDGE** | Python | Geometric Brownian motion Monte Carlo, reproducible seeds, summary statistics, loss VaR/CVaR, CSV export |

## Repository structure

```text
QuantSyntara/
├── CMakeLists.txt
├── README.md
├── .gitignore
├── cpp/
│   ├── apps/
│   ├── quantcore/
│   └── tests/
├── python/
│   ├── arbitrix/
│   ├── volterra/
│   ├── quantumedge/
│   └── requirements.txt
├── docs/
└── .github/workflows/
```

## Requirements

- C++17 compiler (GCC, Clang, or MSVC)
- CMake 3.16 or newer
- Python 3.10 or newer
- No third-party Python packages are required

## Build and run C++ (Windows PowerShell)

From the repository root:

```powershell
cmake -S . -B build
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
```

Run the demos (single-configuration generators such as MinGW may use `build/` directly; Visual Studio generators use `build/Release/`):

```powershell
.\build\Release\quantcore_demo.exe
.\build\Release\latencyx_benchmark.exe 100000 latencyx_results.csv
```

If using MinGW Makefiles, the executables are usually in `build/`:

```powershell
.\build\quantcore_demo.exe
.\build\latencyx_benchmark.exe 100000 latencyx_results.csv
```

## Run Python modules and tests (Windows PowerShell)

```powershell
python -m unittest discover -s python -t python -p "test_*.py" -v
python python/arbitrix/run_research.py
python python/volterra/run_pricing.py
python python/quantumedge/run_simulation.py
```

If the Python demos are run from the repository root, their import paths are configured by their runner scripts. No `pip install` step is needed.

## Testing

- C++: CTest runs the QUANTCORE test executable.
- Python: `unittest` covers ARBITRIX, VOLTERRA, and QUANTUMEDGE.
- LATENCYX reports measurements from the machine on which it is run. Results vary with CPU, compiler, build type, operating system, and background load. Do not compare runs unless the conditions are controlled.

## Important scope and limitations

- This is an educational simulator and research sandbox, not an exchange, broker, or production trading system.
- QUANTCORE currently implements a limit-order matching core. It does not claim to implement exchange-grade order modification, cancellation, stop orders, market-data feeds, persistence, networking, or concurrency.
- ARBITRIX uses synthetic data in its demo. OLS fit and z-score thresholds do not establish cointegration, predictive power, or profitability. It does not model fees, slippage, borrow costs, or execution.
- VOLTERRA uses simplified textbook models. Black–Scholes assumptions, dividends, volatility surfaces, and market microstructure are outside the current scope.
- QUANTUMEDGE is a stochastic model with user-selected assumptions. Simulated outcomes are not forecasts.
- LATENCYX is a local microbenchmark, not an exchange latency measurement. It does not measure network latency or guarantee real-world throughput.

## Responsible use

Use synthetic or authorized data only. Nothing in this repository is investment advice or a recommendation to trade.

## License

No license is currently included. Unless a license is added, the default copyright rules apply; others do not automatically have permission to reuse the code.
