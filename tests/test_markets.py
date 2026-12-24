import pytest

from models import markets
from models.common import data
from models.risk import coverage, forecast, losses, paired_ci, score, summary


def test_snapshot():
    assert len(data("treasury")) == 3000
    assert len(data("oil")) == 3920
    assert min(r[2] for r in data("oil")) < 0
    for s in ("treasury", "oil"):
        dates = [r[0] for r in data(s)]
        assert dates == sorted(set(dates))


def test_rate_causality():
    t = data("treasury")
    assert losses([["a", 120, 200], ["b", 130, 210], ["c", 140, 200]]) == [0, 20]
    changed = t[:-2] + [[t[-2][0], 10, 590], t[-1]]
    a, b = forecast(t), forecast(changed)
    assert a[:-2] == b[:-2] and a[-2][2:] == b[-2][2:]
    assert a[-1][3] != b[-1][3]
    assert [summary(a, i)["hits"] for i in (2, 3)] == [21, 32]
    assert len(a) == 2499


def test_scores():
    assert score(3, 3) == 0 and score(5, 4) == pytest.approx(0.99)
    assert coverage(100, 1) == pytest.approx(1)
    assert paired_ci([("a", 1, 1, 1), ("b", 3, 2, 2)], draws=5) == (0, 0, 0)


def test_portfolio():
    r = markets.simulate(100000, 40, 20, 2000, 5, 42, 8)
    assert r == markets.simulate(100000, 40, 20, 2000, 5, 42, 8)
    d = r["details"]
    assert d["two_year_ES"] + d["ten_year_ES"] == pytest.approx(d["total_ES"])
    assert all(x["p01"] <= x["median"] <= x["p99"] for x in r["rows"])
    assert (
        markets.simulate(10000, 100, 2, 1000, 1, 30, 4)["details"]["ten_year_ES"] == 0
    )


def test_pair_costs_and_signals():
    def study(cost):
        return markets.pairs(504, 2, 0.45, 4, cost, 30, 0.1)

    free, paid = study(0), study(0.04)
    assert paid["details"]["net"] + paid["details"]["fees_usd"] == pytest.approx(
        free["details"]["net"]
    )
    assert all(r["signal_date"] < r["fill_date"] < r["date"] for r in paid["rows"])
    assert (
        sum(r["action"] == "open" for r in paid["rows"])
        == sum(r["action"] == "close" for r in paid["rows"])
        > 0
    )
    assert paid["rows"][-1]["hedge"] == 0


def test_pair_causality(monkeypatch):
    def compute():
        return markets.pairs(250, 1.5, 0.4, 4, 0.05, 15, 1)["rows"]

    a = compute()
    revised = [i.copy() for i in data("oil")]
    revised[-100][1] += 50
    with monkeypatch.context() as patch:
        patch.setattr(markets, "data", lambda name: revised)
        markets.fit.cache_clear()
        b = compute()
    markets.fit.cache_clear()
    assert a[:-100] == b[:-100]
    assert a[-100]["action"] == b[-100]["action"]
