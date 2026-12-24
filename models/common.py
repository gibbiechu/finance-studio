import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@lru_cache
def data(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text())


def result(metrics, chart, rows, note, **details):
    return dict(metrics=metrics, chart=chart, rows=rows, note=note, details=details)


def chart(title, labels, **series):
    return dict(
        title=title, labels=list(labels), series={k: list(v) for k, v in series.items()}
    )


def dollars(x):
    return ("−" if x < 0 else "") + f"${abs(x):,.2f}"


def pct(x):
    return f"{100 * x:.2f}%"
