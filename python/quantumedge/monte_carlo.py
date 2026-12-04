"""Reproducible Monte Carlo experiments using geometric Brownian motion.

This is an educational simulation. It is not a market forecast or investment advice.
"""
from __future__ import annotations

import csv
import math
import random
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, pstdev
from typing import List


@dataclass(frozen=True)
class SimulationResult:
    terminal_values: List[float]
    mean_terminal: float
    std_terminal: float
    median_terminal: float
    probability_below_initial: float
    var_loss: float
    cvar_loss: float


def _validate(s0: float, mu: float, sigma: float, years: float,
              paths: int, steps: int, confidence: float) -> None:
    numeric = (s0, mu, sigma, years, confidence)
    if not all(math.isfinite(x) for x in numeric):
        raise ValueError("All numeric parameters must be finite")
    if s0 <= 0:
        raise ValueError("s0 must be greater than zero")
    if sigma < 0:
        raise ValueError("sigma cannot be negative")
    if years <= 0:
        raise ValueError("years must be greater than zero")
    if not isinstance(paths, int) or paths < 2:
        raise ValueError("paths must be an integer of at least 2")
    if not isinstance(steps, int) or steps < 1:
        raise ValueError("steps must be a positive integer")
    if not 0.5 < confidence < 1.0:
        raise ValueError("confidence must be between 0.5 and 1.0")


def simulate_terminal_prices(s0: float = 100.0, mu: float = 0.05,
                             sigma: float = 0.20, years: float = 1.0,
                             paths: int = 10000, seed: int = 7) -> List[float]:
    """Backward-compatible one-step terminal-price simulation."""
    _validate(s0, mu, sigma, years, paths, 1, 0.95)
    rng = random.Random(seed)
    drift = (mu - 0.5 * sigma * sigma) * years
    diffusion = sigma * math.sqrt(years)
    return [
        s0 * math.exp(drift + diffusion * rng.gauss(0.0, 1.0))
        for _ in range(paths)
    ]


def run_simulation(s0: float = 100.0, mu: float = 0.05,
                   sigma: float = 0.20, years: float = 1.0,
                   paths: int = 10000, steps: int = 252,
                   seed: int = 7, confidence: float = 0.95) -> SimulationResult:
    """Simulate GBM paths and summarize terminal outcomes and loss-tail metrics."""
    _validate(s0, mu, sigma, years, paths, steps, confidence)
    rng = random.Random(seed)
    dt = years / steps
    drift = (mu - 0.5 * sigma * sigma) * dt
    diffusion = sigma * math.sqrt(dt)
    terminal = []
    for _ in range(paths):
        value = s0
        for _ in range(steps):
            value *= math.exp(drift + diffusion * rng.gauss(0.0, 1.0))
        terminal.append(value)

    ordered = sorted(terminal)
    # Loss is defined relative to the initial value; positive means a loss.
    losses = sorted(s0 - value for value in terminal)
    tail_count = max(1, math.ceil((1.0 - confidence) * paths))
    var_loss = losses[min(paths - 1, math.ceil(confidence * paths) - 1)]
    cvar_loss = mean(losses[-tail_count:])
    middle = paths // 2
    median = (ordered[middle] if paths % 2 else
              (ordered[middle - 1] + ordered[middle]) / 2.0)

    return SimulationResult(
        terminal_values=terminal,
        mean_terminal=mean(terminal),
        std_terminal=pstdev(terminal),
        median_terminal=median,
        probability_below_initial=sum(v < s0 for v in terminal) / paths,
        var_loss=var_loss,
        cvar_loss=cvar_loss,
    )


def write_terminal_csv(values: List[float], output_path: str | Path) -> None:
    """Write simulated terminal values to a CSV file."""
    path = Path(output_path)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["path_id", "terminal_value"])
        writer.writerows((index, f"{value:.10f}")
                         for index, value in enumerate(values, start=1))


def demo() -> None:
    result = run_simulation()
    print("QUANTUMEDGE — Monte Carlo / GBM simulation")
    print(f"Paths: {len(result.terminal_values):,}")
    print(f"Mean terminal value: {result.mean_terminal:.4f}")
    print(f"Median terminal value: {result.median_terminal:.4f}")
    print(f"Terminal-value standard deviation: {result.std_terminal:.4f}")
    print(f"Probability terminal value is below initial value: "
          f"{result.probability_below_initial:.2%}")
    print(f"95% VaR loss threshold: {result.var_loss:.4f}")
    print(f"95% CVaR average tail loss: {result.cvar_loss:.4f}")
    print("Synthetic experiment only; not a forecast.")
