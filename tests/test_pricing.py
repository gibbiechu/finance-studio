import numpy as np
import pytest

from models.options import greeks, iv, price, run, surface, vol


@pytest.mark.parametrize("call", [True, False])
@pytest.mark.parametrize("k", [80, 100, 120])
def test_price_and_derivatives(call, k):
    f, t, s = 100, 0.7, 0.28
    p = price(f, k, t, s, call)
    assert iv(f, k, t, p, call) == pytest.approx(s)
    assert price(f, k, t, s) - price(f, k, t, s, False) == pytest.approx(f - k)
    g = greeks(f, k, t, s, call)
    h = 0.001
    up, down = [price(f + d, k, t, s, call) for d in [h, -h]]
    assert g["delta"] == pytest.approx((up - down) / 2 / h)
    assert g["gamma"] == pytest.approx((up - 2 * p + down) / h**2, rel=3e-5)
    assert g["vega"] == pytest.approx(
        (price(f, k, t, s + 1e-5, call) - price(f, k, t, s - 1e-5, call)) / 0.002
    )
    assert g["theta"] == pytest.approx(
        (price(f, k, t - 1e-5, s, call) - price(f, k, t + 1e-5, s, call)) / (2e-5 * 365)
    )


def test_reference_and_limits():
    assert price(100, 100, 1, 0.2) == pytest.approx(7.9655674554)
    assert price(100, 95, 0, 0.4) == 5
    assert price(100, 120, 1, 0, False) == 20
    for bad in [-1, 0, 100, 105]:
        with pytest.raises(ValueError):
            iv(100, 100, 1, bad, True)
    with pytest.raises(ValueError):
        vol(999, 1)


def test_all_quotes_reprice():
    assert len(surface()) > 50
    for q in surface():
        assert q["bid_iv"] <= q["mid_iv"] <= q["ask_iv"]
        mid = (
            price(q["F"], q["k"], q["days"] / 365, q["mid_iv"], q["side"] == "C")
            / q["F"]
        )
        assert mid == pytest.approx((q["bid"] + q["ask"]) / 2)
        assert vol(q["days"], q["k"] / q["F"]) == pytest.approx(q["mid_iv"])


def test_hedge_cost_and_replicability():
    def hedge(fee):
        return run(48000, 100, 60, 0, "Call", 100 * vol(60, 1), fee, 42)

    r = hedge(0)
    assert r == hedge(0)
    assert np.all(
        np.array(hedge(5)["chart"]["series"]["Median"]) < r["chart"]["series"]["Median"]
    )


def test_public_teaching_surface():
    from models.common import data
    from synthetic_chain import generate

    quotes = data("chain")
    assert len(quotes) == 126
    assert all("date" not in q and "name" not in q for q in quotes)
    for saved, expected in zip(quotes, generate(), strict=True):
        assert saved["bid"] == pytest.approx(expected["bid"])
        assert saved["ask"] == pytest.approx(expected["ask"])
    assert vol(60, 1) == pytest.approx(0.60)
