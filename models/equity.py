"""Two-segment, ten-year FCFF DCF with explicit reinvestment and reverse valuation."""

from datetime import date

from .common import chart, data, dollars, pct, result


def value(
    products, services, gm_change, opex, wacc, perpetuity, roic, capital, tax, quote
):
    a = data("apple")
    w, g = wacc / 100, perpetuity / 100
    if w - g <= 0.005 or roic <= perpetuity:
        raise ValueError(
            "Keep WACC more than 0.5 points above growth and return on capital above growth."
        )
    p, s = a["products"], a["services"]
    start = p + s
    pgm = 1 - a["product_cost"] / p
    sgm = 1 - a["service_cost"] / s
    start_opex = (a["research"] + a["sga"]) / start
    if (
        start - a["product_cost"] - a["service_cost"] - a["research"] - a["sga"]
        != a["reported_ebit"]
    ):
        raise ValueError("Historical statements do not reconcile")
    rows = []
    for i in range(1, 11):
        fade = max(0, (i - 5) / 5)
        prior = p + s
        p *= 1 + products / 100 * (1 - fade) + g * fade
        s *= 1 + services / 100 * (1 - fade) + g * fade
        sales = p + s
        gross = p * pgm + s * (sgm + gm_change / 100 * min(i / 5, 1))
        cost = sales * (start_opex + (opex / 100 - start_opex) * min(i / 5, 1))
        ebit = gross - cost
        nopat = ebit * (1 - tax / 100)
        invest = (sales - prior) / capital
        free = nopat - invest
        rows.append(
            dict(
                year=2026 + i,
                products=p,
                services=s,
                revenue=sales,
                service_share=s / sales,
                gross_profit=gross,
                opex=cost,
                ebit=ebit,
                margin=ebit / sales,
                nopat=nopat,
                net_reinvestment=invest,
                fcff=free,
                pv=free / (1 + w) ** i,
            )
        )
    terminal_free = nopat * (1 + g) * (1 - g / (roic / 100))
    terminal = terminal_free / (w - g) / (1 + w) ** 10
    ev = sum(r["pv"] for r in rows) + terminal
    cash = (
        a["cash"]
        + a["securities_current"]
        + a["securities_long"]
        - a["commercial_paper"]
        - a["debt_current"]
        - a["debt_long"]
    )
    # Roll the fiscal baseline forward to the reference date, before first annual cash flow.
    elapsed = (
        date.fromisoformat(a["price_date"]) - date.fromisoformat(a["fiscal_year_end"])
    ).days
    factor = (1 + w) ** (elapsed / 365)
    equity = ev * factor + cash
    fair = equity / a["shares"]
    return dict(
        price=fair,
        upside=fair / quote - 1,
        ev=ev * factor,
        net_cash=cash,
        equity=equity,
        terminal_fraction=terminal / ev,
        terminal_fcff=terminal_free,
        terminal_pv=terminal * factor,
        rows=rows,
    )


def run(**params):
    def scenario(**overrides):
        return value(**(params | overrides))

    base = scenario()
    p = params
    r = base.pop("rows")
    changes = {"products": 3, "services": 4, "gm_change": 3, "wacc": -0.75}
    cases = []
    for label, k in [("Bear", -1), ("Base", 0), ("Bull", 1)]:
        drivers = {field: p[field] + k * shock for field, shock in changes.items()}
        x = scenario(**drivers)
        cases.append(dict(case=label, **drivers, price=x["price"], upside=x["upside"]))
    grid = [
        dict(
            wacc=p["wacc"] + i * 0.5,
            perpetuity=p["perpetuity"] + j * 0.25,
            price=scenario(
                wacc=p["wacc"] + i * 0.5, perpetuity=p["perpetuity"] + j * 0.25
            )["price"],
        )
        for i in range(-2, 3)
        for j in range(-2, 3)
    ]

    def residual(rate):
        return scenario(services=rate)["price"] - p["quote"]

    # Bracket the growth hurdle. Fixed iterations keep both runtimes reproducible.
    lo, hi = -10.0, 50.0
    left = residual(lo)
    implied = None
    if left * residual(hi) <= 0:
        for _ in range(50):
            mid = (lo + hi) / 2
            if left * residual(mid) <= 0:
                hi = mid
            else:
                lo = mid
        implied = (lo + hi) / 2
    hurdle = f"{implied:.1f}%" if implied is not None else "Out of range"
    return result(
        {
            "DCF / share": dollars(base["price"]),
            "Vs reference": pct(base["upside"]),
            "Implied services": hurdle,
            "Terminal share": pct(base["terminal_fraction"]),
        },
        chart(
            "Operating forecast · USD billions",
            [x["year"] for x in r],
            Products=[x["products"] / 1000 for x in r],
            Services=[x["services"] / 1000 for x in r],
            FCFF=[x["fcff"] / 1000 for x in r],
        ),
        r,
        "Apple · FY2026 filing. The reverse DCF solves for five years of Services growth with all other inputs fixed. Change the cost of capital to test the dependence on distant cash flows.",
        **base,
        implied_services=implied,
        cases=cases,
        sensitivity=grid,
    )


def thesis(**p):
    out = run(**p)
    a = data("apple")
    d = out["details"]
    low, base, high = d["cases"]
    decision = (
        "Watch"
        if abs(d["upside"]) < 0.15
        else ("Pass" if d["upside"] < 0 else "Investigate upside")
    )
    implied = d["implied_services"]
    hurdle = (
        f"{implied:.1f}% yearly Services growth for five years"
        if implied is not None
        else "a Services path outside the tested −10% to 50% range"
    )
    note = f"{decision} at {dollars(p['quote'])}. The model implies {dollars(d['price'])} per share. Matching the reference price requires {hurdle}, holding the other assumptions fixed."
    d["counter_value"] = value(**(p | {"wacc": p["wacc"] - 1.5}))["price"]
    out["note"] = note
    out["metrics"] = {
        "Research stance": decision,
        "Bear": dollars(low["price"]),
        "Base": dollars(base["price"]),
        "Bull": dollars(high["price"]),
    }
    out["chart"] = chart(
        "Equity value per share · USD",
        ["Bear", "Base", "Bull"],
        Intrinsic=[c["price"] for c in d["cases"]],
        Reference=[p["quote"]] * 3,
    )
    out["rows"] = d["cases"]
    out["pitch"] = [
        [
            "01   Decision",
            note,
            f"Reference date 23 December 2026. Apple closed at $342.43. The selected comparison price is {dollars(p['quote'])}. This exercise uses a 15% valuation buffer.",
        ],
        [
            "02   What deserves a premium?",
            f"Services generated {pct(a['services'] / (a['products'] + a['services']))} of FY2026 revenue and {pct((a['services'] - a['service_cost']) / 233602)} of gross profit.",
            "Services gross margin was 76.2% versus 39.3% for Products. A shift toward Services can expand operating margins without a hardware price increase.",
        ],
        [
            "03   What must go right?",
            f"FY2026 Services growth was {pct(a['services'] / a['previous_services'] - 1)}. The model assumes {p['services']}% through FY2031, then fades toward {p['perpetuity']}%.",
            f"Products grow {p['products']}% annually for five years. At a {p['wacc']}% cost of capital, {pct(d['terminal_fraction'])} of operating value comes from after year ten.",
        ],
        [
            "04   Underwrite the downside",
            f"Bear {dollars(low['price'])} ({pct(low['upside'])}). Base {dollars(base['price'])} ({pct(base['upside'])}). Bull {dollars(high['price'])} ({pct(high['upside'])}).",
            "The bull case adds 3 points of product growth, 4 of Services growth and 3 of Services gross margin, while reducing WACC by 0.75 points. The bear reverses those changes. These are scenarios, not odds.",
        ],
        [
            "05   What would change the call?",
            f"Check the next two earnings releases. Rebuild if Services growth differs from {p['services']}% by over 3 points for two quarters or Services gross margin falls below 73%.",
            "A stronger device cycle could grow the installed base faster. Distribution rules could reduce Services margins. Test both against reinvestment and discount-rate sensitivity before revising the stance.",
        ],
        [
            "06   Model boundaries",
            f"Using FY2026 net cash of ${d['net_cash'] / 1000:.2f}B and October basic shares. Net investment equals incremental sales divided by {p['capital']}×. Terminal return on capital is {p['roic']}%.",
            "No interim cash bridge, separate option dilution or minimum operating cash deduction. Prices are dated. No price target horizon or personal investment advice. See the DCF for all ten forecast years.",
        ],
    ]
    return out
