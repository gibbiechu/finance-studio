import random

import pytest

from models.book import run


def replay(*lines):
    return run("\n".join(lines))["details"]


def test_priority():
    r = replay(
        "BUY A 100 20",
        "BUY B 100 25",
        "BUY C 102 10",
        "REPLACE A 100 15",
        "SELL Z 99 30",
    )
    assert [(x["maker"], x["price"], x["lots"]) for x in r["trades"]] == [
        ("C", 102, 10),
        ("A", 100, 15),
        ("B", 100, 5),
    ]
    assert r["open_orders"] == {"B": ["BUY", 100, 20]}
    assert (
        replay("BUY A 100 20", "BUY B 100 25", "REPLACE A 100 30", "MARKET SELL Z 5")[
            "trades"
        ][0]["maker"]
        == "B"
    )


def test_fok_and_ioc():
    r = replay("SELL A 50 10", "BUY B 50 11 FOK", "BUY C 60 12 IOC")
    assert len(r["trades"]) == 1 and r["trades"][0]["taker"] == "C"
    assert not r["open_orders"]
    assert not replay("MARKET BUY A 8")["trades"]


@pytest.mark.parametrize(
    "line",
    [
        "",
        "BUY A 0 3",
        "BUY A 2 -1",
        "CANCEL X",
        "BUY A 1 2\nSELL A 1 2",
        "SELL A 1 2 XXX",
        "MARKET BAD A 1",
    ],
)
def test_bad(line):
    with pytest.raises(ValueError):
        run(line)


def test_random_conservation():
    rng = random.Random(123)
    for _ in range(25):
        events = [
            f"{rng.choice(['BUY', 'SELL'])} X{i} {rng.randint(99, 103)} {rng.randint(1, 100)} {rng.choice(['IOC', 'GTC', 'FOK'])}"
            for i in range(120)
        ]
        assert replay(*events)["lot_check"] == 0
