"""Educational European/American option pricing tools (standard library only)."""
from __future__ import annotations
from dataclasses import dataclass
from math import erf, exp, log, sqrt
from typing import Literal

OptionType = Literal["call", "put"]


def _validate_inputs(spot: float, strike: float, time: float, rate: float, volatility: float) -> None:
    if spot <= 0 or strike <= 0:
        raise ValueError("spot and strike must be positive")
    if time < 0:
        raise ValueError("time to expiry cannot be negative")
    if volatility < 0:
        raise ValueError("volatility cannot be negative")


def _validate_kind(kind: str) -> None:
    if kind not in ("call", "put"):
        raise ValueError("option_type must be 'call' or 'put'")


def _cdf(x: float) -> float:
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


def _intrinsic(spot: float, strike: float, kind: OptionType) -> float:
    return max(spot - strike, 0.0) if kind == "call" else max(strike - spot, 0.0)


@dataclass(frozen=True)
class Greeks:
    delta: float
    gamma: float
    vega: float       # change in option value for a 1.00 change in volatility
    theta: float      # annualized change in value per year
    rho: float        # change in value for a 1.00 change in rate


def black_scholes(spot: float, strike: float, time: float, rate: float,
                  volatility: float, option_type: OptionType = "call") -> float:
    """Price a European option; rate and volatility are annual decimals."""
    _validate_inputs(spot, strike, time, rate, volatility)
    _validate_kind(option_type)
    if time == 0 or volatility == 0:
        return _intrinsic(spot, strike * exp(-rate * time), option_type) if time else _intrinsic(spot, strike, option_type)
    root_t = sqrt(time)
    d1 = (log(spot / strike) + (rate + 0.5 * volatility**2) * time) / (volatility * root_t)
    d2 = d1 - volatility * root_t
    if option_type == "call":
        return spot * _cdf(d1) - strike * exp(-rate * time) * _cdf(d2)
    return strike * exp(-rate * time) * _cdf(-d2) - spot * _cdf(-d1)


def black_scholes_greeks(spot: float, strike: float, time: float, rate: float,
                         volatility: float, option_type: OptionType = "call") -> Greeks:
    _validate_inputs(spot, strike, time, rate, volatility)
    _validate_kind(option_type)
    if time == 0 or volatility == 0:
        # At expiry/zero volatility, Greeks are discontinuous at the strike.
        delta = (1.0 if spot > strike else 0.0) if option_type == "call" else (-1.0 if spot < strike else 0.0)
        return Greeks(delta, 0.0, 0.0, 0.0, 0.0)
    st = sqrt(time)
    d1 = (log(spot / strike) + (rate + 0.5 * volatility**2) * time) / (volatility * st)
    d2 = d1 - volatility * st
    pdf = exp(-0.5 * d1*d1) / sqrt(2.0 * 3.141592653589793)
    gamma = pdf / (spot * volatility * st)
    vega = spot * pdf * st
    if option_type == "call":
        delta = _cdf(d1)
        theta = -(spot * pdf * volatility) / (2 * st) - rate * strike * exp(-rate*time) * _cdf(d2)
        rho = strike * time * exp(-rate*time) * _cdf(d2)
    else:
        delta = _cdf(d1) - 1.0
        theta = -(spot * pdf * volatility) / (2 * st) + rate * strike * exp(-rate*time) * _cdf(-d2)
        rho = -strike * time * exp(-rate*time) * _cdf(-d2)
    return Greeks(delta, gamma, vega, theta, rho)


def implied_volatility(market_price: float, spot: float, strike: float, time: float,
                       rate: float, option_type: OptionType = "call",
                       tolerance: float = 1e-8, max_iterations: int = 200) -> float:
    """Find Black-Scholes implied volatility by bisection."""
    if market_price < 0:
        raise ValueError("market_price cannot be negative")
    if time <= 0:
        raise ValueError("time to expiry must be positive for implied volatility")
    _validate_inputs(spot, strike, time, rate, 0.2)
    _validate_kind(option_type)
    lower_bound = max(spot - strike * exp(-rate*time), 0.0) if option_type == "call" else max(strike*exp(-rate*time)-spot, 0.0)
    upper_bound = spot if option_type == "call" else strike * exp(-rate*time)
    if market_price < lower_bound - tolerance or market_price >= upper_bound + tolerance:
        raise ValueError("market_price is outside the feasible Black-Scholes bounds")
    low, high = 1e-8, 5.0
    for _ in range(max_iterations):
        mid = (low + high) / 2.0
        price = black_scholes(spot, strike, time, rate, mid, option_type)
        if abs(price - market_price) <= tolerance:
            return mid
        if price > market_price:
            high = mid
        else:
            low = mid
    return (low + high) / 2.0


def binomial_price(spot: float, strike: float, time: float, rate: float,
                   volatility: float, steps: int = 200,
                   option_type: OptionType = "call", american: bool = False) -> float:
    """CRR binomial tree; supports European and American exercise."""
    _validate_inputs(spot, strike, time, rate, volatility)
    _validate_kind(option_type)
    if steps < 1:
        raise ValueError("steps must be at least 1")
    if time == 0 or volatility == 0:
        return _intrinsic(spot, strike, option_type) if time == 0 else max(
            _intrinsic(spot*exp(rate*time), strike, option_type)*exp(-rate*time), 0.0)
    dt = time / steps
    up = exp(volatility * sqrt(dt))
    down = 1.0 / up
    growth = exp(rate * dt)
    p = (growth - down) / (up - down)
    if not 0.0 <= p <= 1.0:
        raise ValueError("invalid risk-neutral probability; adjust steps or inputs")
    discount = exp(-rate * dt)
    values = [_intrinsic(spot * (up ** j) * (down ** (steps-j)), strike, option_type)
              for j in range(steps + 1)]
    for level in range(steps - 1, -1, -1):
        next_values = []
        for j in range(level + 1):
            continuation = discount * (p * values[j+1] + (1-p) * values[j])
            if american:
                node_spot = spot * (up ** j) * (down ** (level-j))
                continuation = max(continuation, _intrinsic(node_spot, strike, option_type))
            next_values.append(continuation)
        values = next_values
    return values[0]


def put_call_parity_call(put_price: float, spot: float, strike: float,
                         time: float, rate: float) -> float:
    """Infer European call value from put-call parity (no dividends)."""
    if put_price < 0 or spot <= 0 or strike <= 0 or time < 0:
        raise ValueError("invalid input to put-call parity")
    return put_price + spot - strike * exp(-rate*time)
