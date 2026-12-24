"""Empirical rate scenarios, a rolling oil spread study and Treasury risk backtests."""

from functools import lru_cache

import numpy as np

from . import risk
from .common import chart, data, dollars, result


def rates(window, decay, exposure):
    r = risk.forecast(data("treasury"), window, decay)
    h, e = [risk.summary(r, k) for k in (2, 3)]
    diff, low, high = risk.paired_ci(r)
    rows = [
        dict(date=d, loss=x * exposure, historical=a * exposure, ewma=b * exposure)
        for d, x, a, b in r
    ]
    return result(
        {
            "Days": len(r),
            "Historical hits": h["hits"],
            "EWMA hits": e["hits"],
            "Ties at limit": sum(a == x for _, x, a, _ in r),
        },
        chart(
            "Daily 99% loss limits · USD",
            [x[0] for x in r],
            Historical=[x["historical"] for x in rows],
            EWMA=[x["ewma"] for x in rows],
        ),
        rows,
        "A breach means loss strictly exceeded the forecast. The bootstrap compares EWMA minus historical quantile loss. An interval across zero leaves the ranking uncertain.",
        historical_coverage_p=h["p"],
        ewma_coverage_p=e["p"],
        score_difference_usd=diff * exposure,
        ci_low=low * exposure,
        ci_high=high * exposure,
        worst_loss=max(x["loss"] for x in rows),
    )


def tail(losses):
    q = np.quantile(losses, 0.99)
    # Fixed top 1% even with ties at the threshold.
    count = int(np.ceil(len(losses) * 0.01))
    return q, np.mean(np.sort(losses)[-count:])


def simulate(capital, weight, horizon, paths, block, seed, years):
    r = data("treasury")
    y = np.array([x[1:] for x in r if int(x[0][:4]) >= 2026 - years]) / 1e4
    changes = np.diff(y, axis=0)
    rng = np.random.default_rng(seed)
    terms = np.array([2, 10])
    position = capital * np.array([weight / 100, 1 - weight / 100])

    def values(shocks):
        # Static zero-coupon proxies, unchanged maturity. Pure rate-shock attribution.
        ratio = (1 + y[-1] / 2) / (1 + (y[-1] + shocks) / 2)
        return position * ratio ** (2 * terms)

    def walk(bootstrap):
        total = np.zeros((paths, 2))
        bands = []
        chol = np.linalg.cholesky(np.cov(changes.T))
        for i in range(horizon):
            if bootstrap:
                if i % block == 0:
                    start = rng.integers(len(changes), size=paths)
                total += changes[(start + i % block) % len(changes)]
            else:
                total += rng.standard_normal((paths, 2)) @ chol.T
            pnl = values(total) - position
            bands.append(np.quantile(pnl.sum(axis=1), [0.01, 0.5, 0.99]))
        return -pnl, bands

    loss, band = walk(True)
    normal, _ = walk(False)
    sample = loss.sum(axis=1)
    q, es = tail(sample)
    qn, en = tail(normal.sum(axis=1))
    ix = np.argsort(sample)[-int(np.ceil(paths * 0.01)) :]
    alloc = loss[ix].mean(axis=0)
    rows = [dict(day=i + 1, p01=a, median=b, p99=c) for i, (a, b, c) in enumerate(band)]
    return result(
        {
            "99% VaR": dollars(q),
            "Tail mean": dollars(es),
            "Gaussian VaR": dollars(qn),
            "+100 bp loss": dollars(capital - values(0.01).sum()),
        },
        chart(
            "Bootstrap portfolio P&L · USD",
            range(1, horizon + 1),
            P01=[r[0] for r in band],
            Median=[r[1] for r in band],
            P99=[r[2] for r in band],
        ),
        rows,
        "Paired Treasury shocks preserve curve moves. Compare the empirical tail against zero-drift Gaussian shocks. The static bond proxies omit income and rolling down the curve.",
        two_year_ES=alloc[0],
        ten_year_ES=alloc[1],
        total_ES=es,
        normal_ES=en,
        correlation=np.corrcoef(changes.T)[0, 1],
        sample_days=len(changes),
        end_date=r[-1][0],
    )


@lru_cache(maxsize=2048)
def fit(start, end):
    from statsmodels.tsa.stattools import coint

    a = np.array([r[1:] for r in data("oil")[start:end]])
    y, x = a.T
    beta, intercept = np.polyfit(x, y, 1)
    residual = y - intercept - beta * x
    p = coint(y, x, trend="c", maxlag=5, autolag=None)[1]
    return beta, intercept, residual.std(ddof=2), p


def pairs(lookback, entry, exit_z, stop, fee, hold, gate):
    if not exit_z < entry < stop:
        raise ValueError("Exit must be below entry and entry below stop.")
    r = data("oil")
    start = next(i for i, v in enumerate(r) if v[0] >= "2016")
    rows = []
    book = None
    pnl = costs = 0.0
    trades = 0
    # On date i fill yesterday's decision at today's close, then earn through i+1.
    for i in range(start, len(r) - 1):
        if (i - start) % 21 == 0:
            fit_end = i - 1
            model = fit(fit_end - lookback, fit_end)
        b, a, sd, p = model
        signal = r[i - 1]
        today = r[i]

        def zscore(params):
            b, a, sd, _ = params
            return (signal[1] - a - b * signal[2]) / sd

        z = zscore(book["model"] if book else model)
        action = "flat"
        cost = gross = 0.0
        if book:
            if (
                book["dir"] * z >= -exit_z
                or abs(z) >= stop
                or i - book["start"] >= hold
                or i == len(r) - 2
            ):
                action = "close"
                cost = fee * (1 + abs(book["model"][0]))
                book = None
            else:
                action = "hold"
        elif entry <= abs(z) < stop and p <= gate and b > 0 and i < len(r) - 2:
            book = dict(dir=-1 if z > 0 else 1, model=model, start=i)
            cost = fee * (1 + abs(b))
            action = "open"
            trades += 1
        if book:
            gross = book["dir"] * (
                (r[i + 1][1] - today[1]) - book["model"][0] * (r[i + 1][2] - today[2])
            )
        pnl += gross - cost
        costs += cost
        rows.append(
            dict(
                signal_date=signal[0],
                fill_date=today[0],
                date=r[i + 1][0],
                action=action,
                z=z,
                direction=book["dir"] if book else 0,
                hedge=book["model"][0] if book else 0,
                screen_p=p,
                gross=gross,
                cost=cost,
                net=pnl,
            )
        )
    path = np.array([0] + [x["net"] for x in rows])
    dd = np.maximum.accumulate(path) - path
    return result(
        {
            "Trades": trades,
            "Gross": dollars(pnl + costs),
            "After costs": dollars(pnl),
            "Max drawdown": dollars(dd.max()),
        },
        chart(
            "Cumulative P&L · USD per Brent barrel",
            [x["date"] for x in rows],
            Net=path[1:],
            Gross=np.cumsum([x["gross"] for x in rows]),
        ),
        rows,
        "Brent versus WTI spot benchmarks, with one observation of execution lag and a frozen hedge during each trade. Spot marks cannot be traded like continuous futures.",
        fees_usd=costs,
        net=pnl,
        annual_net={
            str(y): sum(
                x["gross"] - x["cost"] for x in rows if x["date"].startswith(str(y))
            )
            for y in range(2016, 2026)
        },
    )
