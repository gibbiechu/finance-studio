"""One-day upper-tail loss forecasts for a hypothetical DV01-neutral Treasury steepener."""

from math import ceil, erfc, log, sqrt
from random import Random
from statistics import NormalDist, fmean

Q = 0.99
START = "2016-01-01"
WINDOW = 250
DECAY = 0.94


def losses(rows):
    # Long 2Y and short 10Y with equal dollar duration. One loss unit is $1,000.
    if any(a[0] >= b[0] for a, b in zip(rows, rows[1:])):
        raise ValueError("Dates must increase strictly")
    slopes = [y10 - y2 for _, y2, y10 in rows]
    return [a - b for a, b in zip(slopes, slopes[1:])]


def forecast(rows, window=WINDOW, decay=DECAY, q=Q):
    if window < 2 or not 0 < decay < 1 or not 0.5 < q < 1:
        raise ValueError("Check window, decay and quantile")
    changes = losses(rows)
    if len(changes) <= window:
        raise ValueError("Need a warm-up and at least one test date")
    variance = fmean(x * x for x in changes[:window])
    z = NormalDist().inv_cdf(q)
    rank = ceil(q * window) - 1
    result = []
    for i in range(window, len(changes)):
        date = rows[i + 1][0]
        # The window stops at i-1. Record both forecasts before the variance update.
        hist = sorted(changes[i - window : i])[rank]
        ewma = z * sqrt(variance)
        actual = changes[i]
        if date >= START:
            result.append((date, actual, hist, ewma))
        variance = decay * variance + (1 - decay) * actual**2
    return result


def score(x, v, q=Q):
    """Quantile loss penalizes overshoots and overly conservative estimates."""
    return (q - (x < v)) * (x - v)


def coverage(n, k, p=1 - Q):
    """Kupiec likelihood ratio and asymptotic p under independent hits."""
    if not n or not 0 <= k <= n:
        raise ValueError("Invalid sample")
    lr = 2 * sum(t * log(t / (n * prob)) for t, prob in ((k, p), (n - k, 1 - p)) if t)
    return erfc(sqrt(max(0, lr) / 2))


def summary(result, model):
    hits = [int(row[1] > row[model]) for row in result]
    return dict(
        n=len(result),
        hits=sum(hits),
        rate=fmean(hits),
        adjacent=sum(a * b for a, b in zip(hits, hits[1:])),
        mean_limit=fmean(row[model] for row in result),
        score=fmean(score(row[1], row[model]) for row in result),
        p=coverage(len(hits), sum(hits)),
    )


def paired_ci(result, block=20, draws=2000):
    """Circular paired block bootstrap of EWMA minus historical mean quantile loss."""
    delta = [score(x, e) - score(x, h) for _, x, h, e in result]
    rng = Random(42)
    n = len(delta)
    starts = range(n)

    def sample():
        values = []
        while len(values) < n:
            j = rng.choice(starts)
            values.extend(delta[(j + i) % n] for i in range(block))
        return fmean(values[:n])

    samples = sorted(sample() for _ in range(draws))
    return fmean(delta), samples[int(0.025 * draws)], samples[int(0.975 * draws)]
