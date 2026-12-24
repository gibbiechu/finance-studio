import pytest

from catalog import inputs, specs
from models.banking import offer
from models.equity import value


def model(key, **kwargs):
    return specs[key][3](**(inputs[key]().model_dump() | kwargs))


def test_sources():
    a = model("dcf")["details"]
    assert a["net_cash"] == 56824
    assert a["price"] == pytest.approx((a["ev"] + 56824) / 14532.182)
    assert a["price"] == pytest.approx(226.271736)
    assert a["sensitivity"][12]["price"] == a["price"]
    assert a["price"] > model("dcf", wacc=9)["details"]["price"]
    assert a["price"] < model("dcf", services=17)["details"]["price"]


def test_reverse():
    p = inputs["dcf"]().model_dump()
    d = model("dcf")["details"]
    assert value(**(p | {"services": d["implied_services"]}))["price"] == pytest.approx(
        p["quote"]
    )
    assert model("dcf", quote=10)["details"]["implied_services"] is None
    with pytest.raises(ValueError):
        value(**(p | {"wacc": 3}))


def test_thesis():
    for rate in [6, 8.5, 10]:
        a, b = [model(k, wacc=rate) for k in ["dcf", "thesis"]]
        assert b["rows"] == a["details"]["cases"]
        assert b["details"]["price"] == a["details"]["price"]
        assert a["metrics"]["DCF / share"] in b["note"]
        assert len(b["pitch"]) == 6


def test_offer():
    a = offer(6.5, 13, 0, 50, 0)["details"]
    assert a["ev"] == pytest.approx(32859.767414)
    assert offer(6.5, a["required_multiple"], 0, 50, 0)["details"][
        "ev"
    ] == pytest.approx(35900)
    assert (
        offer(6, 14, 0, 50, 0)["details"]["ev"]
        < 35900
        < offer(6, 14, 0, 50, 6)["details"]["ev"]
    )


@pytest.mark.parametrize("sweep", [0, 80, 100])
def test_loan_waterfall(sweep):
    r = model("lbo", sweep=sweep)
    d = r["details"]
    assert abs(d["uses_check"]) < 1e-8
    previous = 0
    for x in r["rows"]:
        assert min(x["cash"], x["junior"], x["senior"], x["revolver"]) >= -1e-8
        assert x["cash"] == pytest.approx(
            previous
            + x["fcf"]
            + x["draw"]
            - x["revolver_repaid"]
            - x["mandatory"]
            - x["sweep"]
        )
        assert abs(x["check"]) < 1e-8
        previous = x["cash"]
    assert d["sponsor"] * (1 + d["irr"]) ** 5 == pytest.approx(d["proceeds"])


def test_distress():
    a = model("lbo", interest=20, margin=-10, leverage=9, capex=15)
    assert a["details"]["default_year"] == 1
    assert a["details"]["proceeds"] == 0 and a["rows"][0]["unfunded"] > 0
    assert model("lbo", leverage=0)["rows"][0]["interest"] == 0


def test_merger():
    m = model("merger")
    d = m["details"]
    assert d["ppa_check"] == 0 and d["sources_check"] == 0
    assert model("merger", stock=100, cash=0)["details"]["new_debt"] == 0
    assert model("merger", synergies=m["rows"][0]["break_even_synergies"] / 0.35)[
        "rows"
    ][0]["accretion"] == pytest.approx(0)
    assert m["rows"][0]["accretion"] < 0 < m["rows"][2]["accretion"]
