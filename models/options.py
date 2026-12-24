"""Black-76 valuation, midpoint inversion, surface in forward moneyness and hedge simulation."""

from functools import lru_cache
from math import exp, log, pi, sqrt

import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr

from .common import chart, data, dollars, pct, result


def price(f, k, t, s, call=True):
    if min(f, k) <= 0 or min(t, s) < 0:
        raise ValueError("Invalid option terms")
    sign = 1 if call else -1
    if t * s == 0:
        return max(0, sign * (f - k))
    v = s * sqrt(t)
    d = log(f / k) / v + v / 2
    return sign * (f * ndtr(sign * d) - k * ndtr(sign * (d - v)))


def iv(f, k, t, mid, call):
    if not price(f, k, t, 0, call) < mid < (f if call else k):
        raise ValueError("Premium outside bounds")
    return brentq(lambda s: price(f, k, t, s, call) - mid, 1e-8, 10)


def greeks(f, k, t, s, call):
    d = log(f / k) / (s * sqrt(t)) + s * sqrt(t) / 2
    pdf = exp(-0.5 * d * d) / sqrt(2 * pi)
    return dict(
        delta=ndtr(d) - (not call),
        gamma=pdf / (f * s * sqrt(t)),
        vega=f * pdf * sqrt(t) / 100,
        theta=-f * pdf * s / (2 * sqrt(t) * 365),
    )


@lru_cache
def surface():
    points = []
    for r in data("chain"):
        # Align quote times within each expiry to one second before inversion.
        r = {**r, "days": round(r["days"] * 86400) / 86400}
        if r["ask"] > 2 * r["bid"]:
            continue
        try:
            vols = [
                iv(r["F"], r["k"], r["days"] / 365, r["F"] * p, r["side"] == "C")
                for p in (r["bid"], (r["bid"] + r["ask"]) / 2, r["ask"])
            ]
        except ValueError:
            continue
        points.append({**r, "bid_iv": vols[0], "mid_iv": vols[1], "ask_iv": vols[2]})
    return points


def vol(days, moneyness):
    slices = []
    for d in sorted(set(r["expiry"] for r in surface())):
        group = [r for r in surface() if r["expiry"] == d]
        x = [log(r["k"] / r["F"]) for r in group]
        target = log(moneyness)
        if min(x) <= target <= max(x):
            t = group[0]["days"]
            slices.append(
                (t, np.interp(target, x, [r["mid_iv"] ** 2 * t for r in group]))
            )
    if not slices or not slices[0][0] <= days <= slices[-1][0]:
        raise ValueError("Outside quoted surface. Try 60 days and 100% strike.")
    return sqrt(np.interp(days, *zip(*slices)) / days)


def run(forward, strike, days, shift, side, realized, fee, seed):
    k = forward * strike / 100
    call = side == "Call"
    base = vol(days, strike / 100)
    s = base + shift / 100
    if s <= 0.01:
        raise ValueError("Increase the volatility shift")
    t = days / 365
    premium = price(forward, k, t, s, call)
    g = greeks(forward, k, t, s, call)
    # Long option, short delta futures. Each rebalance pays one-way fees.
    rng = np.random.default_rng(seed)
    f = np.full(2000, float(forward))
    cash = np.full(2000, -premium)
    hedge = np.zeros_like(f)
    bands = []
    rv = realized / 100 / sqrt(365)
    for i in range(days):
        v = s * sqrt((days - i) / 365)
        new = (not call) - ndtr(np.log(f / k) / v + v / 2)
        cash -= abs(new - hedge) * f * fee / 10000
        hedge = new
        nxt = f * np.exp(rv * rng.standard_normal(len(f)) - 0.5 * rv**2)
        cash += hedge * (nxt - f)
        f = nxt
        u = s * sqrt((days - i - 1) / 365)
        if u:
            d = np.log(f / k) / u + u / 2
            mark = f * ndtr(d) - k * ndtr(d - u) + (0 if call else k - f)
        else:
            mark = np.maximum((f - k) * (1 if call else -1), 0)
            cash -= abs(hedge) * f * fee / 10000
        bands.append(np.quantile(cash + mark, [0.05, 0.5, 0.95]))
    pnl = cash + mark
    return result(
        {
            "Premium": dollars(premium),
            "Implied vol": pct(s),
            "Forward delta": f"{g['delta']:.4f}",
            "Mean hedge P&L": dollars(pnl.mean()),
        },
        chart(
            "Daily hedge P&L · USD per BTC",
            range(1, days + 1),
            P05=[r[0] for r in bands],
            Median=[r[1] for r in bands],
            P95=[r[2] for r in bands],
        ),
        surface(),
        f"{len(surface())} simulated two-sided BTC quotes. A long {side.lower()} hedged daily in 2,000 simulated paths. Volatility shift changes the option, not the simulated market.",
        greeks=g,
        base_iv=base,
        strike_usd=k,
        p05=np.quantile(pnl, 0.05),
        mean_standard_error=pnl.std(ddof=1) / sqrt(len(pnl)),
        premium_usd=premium,
    )
