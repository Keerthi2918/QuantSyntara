# Testing and validation

## Local checks performed for this package

- CMake configure and C++17 build completed successfully in the package validation environment.
- CTest: 1/1 QUANTCORE test passed.
- Python `unittest`: 24/24 tests passed across ARBITRIX, VOLTERRA, and QUANTUMEDGE.
- QUANTCORE, LATENCYX, ARBITRIX, VOLTERRA, and QUANTUMEDGE demonstration programs ran successfully.

These results describe this generated package in the validation environment. Re-run the commands on your own Windows computer before publishing, because compiler, CMake generator, Python version, and operating system can affect results.

## Reproduce the checks

```powershell
cmake -S . -B build
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
python -m unittest discover -s python -t python -p "test_*.py" -v
```

LATENCYX is a microbenchmark. Its measurements vary with hardware, compiler optimization, build type, and system load. A successful run is not evidence of exchange-grade or network latency.
