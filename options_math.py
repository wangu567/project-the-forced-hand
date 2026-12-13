"""Options lab maths: turn a case's scenario paths into a price distribution at expiry and value an option structure."""

import datetime as dt

import numpy as np
import pandas as pd

from scenarios import build_paths

Z90 = 1.2816  # a path's low/high are read as its 10th/90th percentiles
GRID = np.arange(20.0, 220.0, 0.25)


def path_stats(spec: dict, when: dt.date) -> dict[str, tuple[float, float]]:
    """(mean, sd) of each path's price on a date; dates past the last point hold the final values."""
    df = build_paths(spec)
    ts = pd.Timestamp(when)
    row = df.loc[:ts].iloc[-1] if ts >= df.index[0] else df.iloc[0]
    out = {}
    for s in spec["scenarios"]:
        n = s["name"]
        sd = max((row[f"{n}_high"] - row[f"{n}_low"]) / (2 * Z90), 0.5)
        out[n] = (float(row[n]), float(sd))
    return out


def density(stats: dict[str, tuple[float, float]], probs: dict[str, float]) -> np.ndarray:
    """Mixture of normal distributions, one per path, weighted by the path odds; sums to 1 on the grid."""
    pdf = np.zeros_like(GRID)
    for n, (mu, sd) in stats.items():
        pdf += probs.get(n, 0) * np.exp(-0.5 * ((GRID - mu) / sd) ** 2) / sd
    total = pdf.sum()
    return pdf / total if total else pdf


def payoff(kind: str, k1: float, k2: float) -> np.ndarray:
    """Value at expiry per barrel, before the premium."""
    p = GRID
    if kind == "Call":
        return np.maximum(p - k1, 0)
    if kind == "Put":
        return np.maximum(k1 - p, 0)
    if kind == "Call spread":
        return np.clip(p - k1, 0, k2 - k1)
    if kind == "Put spread":
        return np.clip(k2 - p, 0, k2 - k1)
    if kind == "Strangle":
        return np.maximum(p - k2, 0) + np.maximum(k1 - p, 0)
    raise ValueError(kind)


def evaluate(pdf: np.ndarray, value: np.ndarray, premium: float) -> dict:
    profit = value - premium
    return {
        "ev": float((pdf * profit).sum()),
        "p_profit": float(pdf[profit > 0].sum()),
        "ev_multiple": float((pdf * value).sum() / premium) if premium > 0 else float("nan"),
    }


def breakeven_odds(stats, probs, value, premium, tail: str, middle: str, other: str) -> float | None:
    """Probability of the tail path that makes expected profit zero, holding the middle path's odds fixed."""
    rest = 1 - probs[middle]

    def ev(p_tail: float) -> float:
        pr = {middle: probs[middle], tail: p_tail, other: rest - p_tail}
        return evaluate(density(stats, pr), value, premium)["ev"]

    lo, hi = ev(0.0), ev(rest)
    if lo == hi:
        return None
    p = -lo / (hi - lo) * rest  # EV is linear in the tail's probability
    return p if 0 <= p <= rest else None
