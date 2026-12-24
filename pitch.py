"""Generate a portable presentation from a thesis result, with no network dependencies."""

from html import escape
from pathlib import Path


def deck(r):
    d, p = r["details"], r["inputs"]
    slides = r["pitch"]

    def bars(values, fmt):
        biggest = max(v for _, v in values)
        return "".join(
            f'<div class="pair"><b>{escape(k)}</b><strong>{fmt(v)}</strong></div><div class="track"><div style="width:{100 * v / biggest:.3f}%"></div></div>'
            for k, v in values
        )

    dollar = lambda x: f"${x:,.2f}"
    percent = lambda x: f"{x:.1f}%"
    charts = [
        bars([("Reference", p["quote"]), ("Intrinsic value", d["price"])], dollar),
        bars(
            [("Product gross margin", 39.3), ("Services gross margin", 76.2)], percent
        ),
        bars(
            [("FY26 growth", 12.96), ("Assumed growth", p["services"])]
            + (
                [("Price-implied growth", d["implied_services"])]
                if (d["implied_services"] or 0) > 0
                else []
            ),
            percent,
        ),
        bars(
            [(c["case"], c["price"]) for c in d["cases"]] + [("Reference", p["quote"])],
            dollar,
        ),
        bars(
            [
                ("Selected case", d["price"]),
                ("Lower discount rate", d["counter_value"]),
                ("Reference", p["quote"]),
            ],
            dollar,
        ),
        '<h2>Sources</h2><a href="https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/aapl-20260926.htm">FY2026 Form 10-K</a><a href="https://investor.apple.com/stock-price/default.aspx">Apple stock history</a><a href="https://pages.stern.nyu.edu/~adamodar/pdfiles/eqnotes/valpacket1spr24.pdf">Valuation methods</a>',
    ]
    prompts = [
        "Open with the gap to the reference price. State which assumptions you are challenging and what you held fixed.",
        "A dollar of Services revenue generated almost twice the gross profit of a product dollar. Gross margin excludes shared operating expenses.",
        "This reverse calculation isolates one variable. The market can also reflect a lower required return, a different product cycle or a higher terminal growth rate.",
        "These cases change several inputs together. Use the DCF grid to isolate the effect of one change.",
        f"Try a {p['wacc'] - 1.5:.2f}% cost of capital, with other inputs fixed. The value becomes {dollar(d['counter_value'])}. Explain why you would or would not use that discount rate.",
        "Close by separating reported facts, forecast assumptions and the test that could change your view. Amounts are in US dollars.",
    ]
    pages = ""
    for i, (title, headline, body) in enumerate(slides):
        extra = (
            f"<p>At {p['wacc'] - 1.5:.2f}% WACC, holding operating assumptions fixed, value is {dollar(d['counter_value'])}.</p>"
            if i == 4
            else ""
        )
        pages += f'<section><small>{escape(title)}</small><div class="grid"><div><h1>{escape(headline)}</h1><p>{escape(body)}</p>{extra}</div><aside>{charts[i]}</aside></div><details><summary>Speaker notes</summary>{escape(prompts[i])}</details></section>'
    return (
        (Path(__file__).parent / "deck.template")
        .read_text()
        .replace("PAGES_HERE", pages)
    )


if __name__ == "__main__":
    from catalog import inputs, specs

    result = specs["thesis"][3](**inputs["thesis"]().model_dump())
    result["inputs"] = inputs["thesis"]().model_dump()
    Path("Apple-Pitch.html").write_text(deck(result))
