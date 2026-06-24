"""Backtest metric calculations."""

from __future__ import annotations

from statistics import mean, median
from typing import Iterable, List, Optional


def simple_return(entry_price: float, exit_price: Optional[float], slippage: float = 0.0) -> Optional[float]:
    if exit_price is None or entry_price <= 0:
        return None
    adjusted_entry = entry_price * (1 + slippage)
    return (exit_price - adjusted_entry) / adjusted_entry


def max_drawdown(prices: Iterable[float]) -> Optional[float]:
    values = [price for price in prices if price is not None]
    if not values:
        return None
    peak = values[0]
    worst = 0.0
    for price in values:
        peak = max(peak, price)
        if peak > 0:
            worst = min(worst, (price - peak) / peak)
    return worst


def summarize_returns(returns: Iterable[Optional[float]]) -> dict:
    values: List[float] = [value for value in returns if value is not None]
    if not values:
        return {"count": 0, "mean": None, "median": None, "win_rate": None}
    return {
        "count": len(values),
        "mean": mean(values),
        "median": median(values),
        "win_rate": sum(1 for value in values if value > 0) / len(values),
    }
