"""ARBITRIX: educational statistical-arbitrage research utilities.

Uses only the Python standard library. All calculations are illustrative and
are not investment advice or instructions to place real trades.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, sqrt
from statistics import mean, pstdev
from typing import Iterable, Sequence


@dataclass(frozen=True)
class PairModel:
    intercept: float
    hedge_ratio: float
    correlation: float


@dataclass(frozen=True)
class ResearchReport:
    model: PairModel
    spread: tuple[float, ...]
    latest_zscore: float
    rolling_zscores: tuple[float | None, ...]
    latest_state: str


def _validate_series(prices_a: Sequence[float], prices_b: Sequence[float], minimum: int = 2) -> None:
    if len(prices_a) != len(prices_b) or len(prices_a) < minimum:
        raise ValueError(f"Price series must have equal length >= {minimum}")
    for series in (prices_a, prices_b):
        for value in series:
            if not isinstance(value, (int, float)) or not isfinite(value) or value <= 0:
                raise ValueError("Prices must be finite positive numbers")


def estimate_hedge_ratio(prices_a: Sequence[float], prices_b: Sequence[float]) -> PairModel:
    """Fit A = intercept + hedge_ratio * B using ordinary least squares."""
    _validate_series(prices_a, prices_b, 3)
    avg_a, avg_b = mean(prices_a), mean(prices_b)
    variance_b = sum((b - avg_b) ** 2 for b in prices_b)
    if variance_b == 0:
        raise ValueError("Series B must vary to estimate a hedge ratio")
    covariance = sum((a - avg_a) * (b - avg_b) for a, b in zip(prices_a, prices_b))
    beta = covariance / variance_b
    intercept = avg_a - beta * avg_b
    variance_a = sum((a - avg_a) ** 2 for a in prices_a)
    corr = 0.0 if variance_a == 0 else covariance / sqrt(variance_a * variance_b)
    return PairModel(intercept, beta, max(-1.0, min(1.0, corr)))


def calculate_spread(prices_a: Sequence[float], prices_b: Sequence[float], model: PairModel) -> list[float]:
    _validate_series(prices_a, prices_b)
    return [a - (model.intercept + model.hedge_ratio * b) for a, b in zip(prices_a, prices_b)]


def zscore(values: Sequence[float]) -> float:
    if len(values) < 2:
        raise ValueError("At least two observations are required")
    sd = pstdev(values)
    return 0.0 if sd == 0 else (values[-1] - mean(values)) / sd


def rolling_zscores(values: Sequence[float], window: int = 5) -> list[float | None]:
    if window < 2:
        raise ValueError("Window must be at least 2")
    result: list[float | None] = []
    for end in range(len(values)):
        if end + 1 < window:
            result.append(None)
        else:
            result.append(zscore(values[end + 1 - window:end + 1]))
    return result


def classify_spread(z: float, threshold: float = 2.0) -> str:
    if threshold <= 0:
        raise ValueError("Threshold must be positive")
    if z >= threshold:
        return "ABOVE_UPPER_THRESHOLD"
    if z <= -threshold:
        return "BELOW_LOWER_THRESHOLD"
    return "WITHIN_THRESHOLD"


def analyze_pair(prices_a: Sequence[float], prices_b: Sequence[float], window: int = 5, threshold: float = 2.0) -> ResearchReport:
    _validate_series(prices_a, prices_b, 3)
    model = estimate_hedge_ratio(prices_a, prices_b)
    spread = calculate_spread(prices_a, prices_b, model)
    zs = rolling_zscores(spread, window)
    latest = zscore(spread[-window:]) if len(spread) >= window else zscore(spread)
    return ResearchReport(model, tuple(spread), latest, tuple(zs), classify_spread(latest, threshold))


def synthetic_prices(count: int = 40) -> tuple[list[float], list[float]]:
    """Deterministic synthetic pair for repeatable demonstrations and tests."""
    if count < 5:
        raise ValueError("At least 5 observations are required")
    a, b = [], []
    for i in range(count):
        base = 100.0 + 0.7 * i + 2.0 * ((i % 7) - 3) / 3
        b_value = 80.0 + 0.45 * i + 1.4 * ((i % 5) - 2) / 2
        a.append(12.0 + 1.1 * b_value + 0.8 * ((i % 6) - 2.5))
        b.append(b_value)
    return a, b


def report_text(report: ResearchReport) -> str:
    return "\n".join([
        "ARBITRIX | PAIR RESEARCH REPORT",
        "=" * 36,
        f"OLS intercept:       {report.model.intercept:.4f}",
        f"OLS hedge ratio:     {report.model.hedge_ratio:.4f}",
        f"Price correlation:   {report.model.correlation:.4f}",
        f"Latest spread:       {report.spread[-1]:.4f}",
        f"Latest rolling z:    {report.latest_zscore:.4f}",
        f"Research state:      {report.latest_state}",
        "",
        "Interpretation: a threshold label is a statistical observation, not a",
        "forecast, guaranteed relationship, or instruction to trade.",
    ])
