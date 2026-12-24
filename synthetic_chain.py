"""Generate the reproducible teaching surface, with no exchange observations."""

import json
from math import log
from pathlib import Path

from models.options import price


def generate():
    rows = []
    for days in (14, 30, 60, 90, 180, 270):
        forward = 48000
        for ratio in range(80, 121, 2):
            k = forward * ratio / 100
            x = log(k / forward)
            sigma = 0.60 - 0.08 * (days - 60) / 365 - 0.23 * x + 1.2 * x * x
            mid = price(forward, k, days / 365, sigma, k >= forward) / forward
            rows.append(
                dict(
                    expiry=f"{days:03d}d",
                    days=days,
                    F=forward,
                    k=k,
                    side="C" if k >= forward else "P",
                    bid=mid * 0.98,
                    ask=mid * 1.02,
                )
            )
    return rows


if __name__ == "__main__":
    Path("data/chain.json").write_text(json.dumps(generate(), indent=2) + "\n")
