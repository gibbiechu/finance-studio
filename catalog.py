"""Single input contract for the REST endpoints and browser controls."""

from typing import Literal

from pydantic import ConfigDict, Field, create_model

from models import banking, book, equity, markets, options

shared = {
    "products": ("Products growth %", 6.0, 0, 18, 0.5),
    "services": ("Services growth %", 13.0, 4, 30, 0.5),
    "gm_change": ("Services margin Δ, pts", 0.0, -12, 12, 0.5),
    "opex": ("Year 5 opex / sales %", 16.0, 11, 23, 0.5),
    "wacc": ("Cost of capital %", 8.5, 6, 14, 0.25),
    "perpetuity": ("Terminal growth %", 3.0, 0, 3.75, 0.25),
    "roic": ("Terminal return %", 25.0, 6, 60, 1),
    "capital": ("Sales / net investment", 3.0, 1, 10, 0.25),
    "tax": ("Operating tax %", 18.0, 10, 35, 1),
    "quote": ("Reference price $", 342.43, 10, 1000, 0.01),
}
seed = ("Random seed", 42, 0, 1000000, 1)
specs = {
    "dcf": (
        "Apple DCF",
        "What is Apple worth?",
        "Company filing · 2026",
        equity.run,
        shared,
    ),
    "thesis": (
        "Investment thesis",
        "Is Services growth enough?",
        "Apple · 23 Dec 2026",
        equity.thesis,
        shared,
    ),
    "options": (
        "Options surface",
        "What does a hedge cost?",
        "Simulated BTC quotes · Black-76",
        options.run,
        {
            "forward": ("BTC forward $", 48000.0, 1000, 250000, 100),
            "strike": ("Strike / forward %", 100.0, 85, 115, 1),
            "days": ("Calendar days", 60, 16, 270, 1),
            "shift": ("IV shift, points", 0.0, -25, 50, 1),
            "side": ("Contract", "Call", ["Call", "Put"]),
            "realized": ("Simulated volatility %", 55.0, 5, 150, 1),
            "fee": ("Hedge fee, bp", 2.0, 0, 50, 0.5),
            "seed": seed,
        },
    ),
    "monte": (
        "Monte Carlo",
        "How large is the tail loss?",
        "Treasury · 2014–25",
        markets.simulate,
        {
            "capital": ("Capital $", 100000.0, 1000, 100000000, 1000),
            "weight": ("Two-year allocation %", 40.0, 0, 100, 5),
            "horizon": ("Trading days", 20, 2, 90, 1),
            "paths": ("Paths per model", 10000, 1000, 30000, 1000),
            "block": ("Block length", 5, 1, 25, 1),
            "years": ("History in years", 8, 2, 12, 1),
            "seed": seed,
        },
    ),
    "pairs": (
        "Statistical arbitrage",
        "Does the spread revert?",
        "EIA oil benchmarks · 2010–25",
        markets.pairs,
        {
            "lookback": ("Fit observations", 504, 125, 1000, 1),
            "entry": ("Entry |z|", 2.0, 0.5, 4, 0.1),
            "exit_z": ("Exit |z|", 0.45, 0, 2, 0.05),
            "stop": ("Stop |z|", 4.0, 2, 10, 0.25),
            "fee": ("Cost $ / barrel per side", 0.04, 0, 2, 0.01),
            "hold": ("Maximum holding days", 30, 1, 120, 1),
            "gate": ("Maximum test p-value", 0.1, 0.01, 1, 0.01),
        },
    ),
    "book": (
        "Order book",
        "Which order fills first?",
        "Simulated venue · integer ticks",
        book.run,
        {"events": ("Order instructions", book.EXAMPLE)},
    ),
    "lbo": (
        "Leveraged buyout",
        "Can cash flows carry the debt?",
        "Illustrative sponsor case · USD millions",
        banking.lbo,
        {
            "entry": ("Entry EV / EBITDA", 10.0, 5, 18, 0.25),
            "leverage": ("Debt / EBITDA", 5.5, 0, 9, 0.25),
            "interest": ("Senior coupon %", 7.0, 1, 20, 0.5),
            "growth": ("Sales growth %", 5.0, -20, 25, 1),
            "margin": ("Margin change, pts", 2.0, -10, 10, 0.5),
            "capex": ("Capex / sales %", 4.0, 1, 15, 0.5),
            "sweep": ("Cash sweep %", 80.0, 0, 100, 5),
            "exit_multiple": ("Exit EV / EBITDA", 10.0, 5, 20, 0.25),
        },
    ),
    "merger": (
        "Merger model",
        "Will the deal lift earnings?",
        "Illustrative acquisition · USD millions",
        banking.merger,
        {
            "premium": ("Equity premium %", 30.0, 0, 100, 1),
            "stock": ("Stock funding %", 40.0, 0, 100, 5),
            "cash": ("Cash used $M", 150.0, 0, 1500, 25),
            "coupon": ("Debt cost %", 6.0, 1, 15, 0.25),
            "synergies": ("Annual savings $M", 35.0, 0, 200, 5),
            "writeup": ("Intangible uplift $M", 240.0, 0, 900, 10),
            "years": ("Amortization years", 8, 1, 20, 1),
            "cost": ("Integration bill $M", 50.0, 0, 300, 5),
        },
    ),
    "rates": (
        "Rates backtest",
        "When do limits fail?",
        "Treasury curve · 2016–25",
        markets.rates,
        {
            "window": ("Rolling days", 250, 50, 450, 1),
            "decay": ("Variance decay", 0.94, 0.75, 0.995, 0.005),
            "exposure": ("USD per basis point", 1000.0, 100, 100000, 100),
        },
    ),
    "offer": (
        "Kellanova deal",
        "What justifies $35.9B?",
        "Mars offer · 2024 proxy",
        banking.offer,
        {
            "rate": ("Cost of capital %", 6.5, 4, 12, 0.25),
            "multiple": ("Exit EV / EBITDA", 13.0, 8, 20, 0.5),
            "stress": ("Exit EBITDA change %", 0.0, -30, 30, 1),
            "stub": ("FY24 cash in H2 %", 50.0, 0, 100, 5),
            "advance": ("Earlier exit, months", 0, 0, 6, 1),
        },
    ),
}


def schema(key, fields):
    types = {}
    for k, item in fields.items():
        title, default, *args = item
        if isinstance(default, str):
            types[k] = (
                (Literal[tuple(args[0])], Field(default, title=title))
                if args
                else (str, Field(default, title=title, max_length=24000))
            )
        else:
            lo, hi, step = args
            types[k] = (
                type(default),
                Field(
                    default, title=title, ge=lo, le=hi, json_schema_extra={"step": step}
                ),
            )
    return create_model(
        key.title() + "Inputs",
        __config__=ConfigDict(extra="forbid", allow_inf_nan=False, strict=True),
        **types,
    )


inputs = {key: schema(key, spec[-1]) for key, spec in specs.items()}
