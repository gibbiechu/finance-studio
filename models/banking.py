"""Enterprise multiples, levered returns and merger accounting. Dollar figures in millions."""

from .common import chart, dollars, pct, result


def offer(rate, multiple, stress, stub, advance):
    def case(w, m):
        cf = sum(
            x / (1 + w / 100) ** t
            for x, t in zip([1102 * stub / 100, 1348, 1359, 1533], [0.25, 1, 2, 3])
        )
        unit = 2741 * (1 + stress / 100) / (1 + w / 100) ** (3.5 - advance / 12)
        return cf + m * unit, cf, (35900 - cf) / unit

    ev, cf, need = case(rate, multiple)
    grid = [
        dict(
            rate=rate + i / 4,
            multiple=multiple + j / 2,
            value=case(rate + i / 4, multiple + j / 2)[0],
        )
        for i in range(-2, 3)
        for j in range(-2, 3)
    ]
    return result(
        {
            "Standalone EV": f"${ev / 1000:.2f}B",
            "Offer less EV": f"${(35900 - ev) / 1000:.2f}B",
            "Break-even": f"{need:.2f}×",
            "Exit weight": pct(1 - cf / ev),
        },
        chart(
            "Standalone value vs $35.9B offer · USD millions",
            [r["multiple"] for r in grid[10:15]],
            Model=[r["value"] for r in grid[10:15]],
            Offer=[35900] * 5,
        ),
        grid,
        "Mars and Kellanova, June 2024 valuation date. The offer is rounded. Changing exit timing or the share of annual cash flow earned in H2 can materially affect the answer.",
        ev=ev,
        pv_flows=cf,
        exit_pv=ev - cf,
        required_multiple=need,
        cash_price=83.50,
        premium=83.5 / 62.98 - 1,
    )


def lbo(entry, leverage, interest, growth, margin, capex, sweep, exit_multiple):
    # Hypothetical cash-free debt-free purchase. Entry revenue 500, EBITDA 100.
    ev = 100 * entry
    senior = leverage * 80
    junior = leverage * 20
    fees = 0.02 * ev + 0.015 * (senior + junior)
    sponsor = ev + fees - senior - junior
    if sponsor <= 0:
        raise ValueError("Debt exceeds uses. Reduce leverage.")
    cash = rcf = 0.0
    sales = 500
    tax_loss = 0
    rows = []
    failed = None
    for year in range(1, 6):
        opening = senior + junior + rcf
        revenue = sales * (1 + growth / 100)
        ebitda = revenue * (0.20 + margin / 100 * year / 5)
        dep = 0.03 * revenue
        coupon = senior * interest / 100 + junior * 0.115 + rcf * (interest + 2) / 100
        taxable = ebitda - dep - coupon
        tax = max(0, taxable - tax_loss) * 0.25
        tax_loss = max(0, tax_loss - taxable)
        investments = revenue * capex / 100 + 0.12 * (revenue - sales)
        fcf = ebitda - coupon - tax - investments
        required = min(senior, 0.01 * 80 * leverage)
        senior -= required
        funds = cash + fcf - required
        draw = min(50 - rcf, max(0, -funds))
        rcf += draw
        funds += draw
        if funds < -1e-8:
            failed = year
            rows.append(
                dict(
                    year=year,
                    revenue=revenue,
                    ebitda=ebitda,
                    interest=coupon,
                    opening_debt=opening,
                    fcf=fcf,
                    debt=rcf + senior + junior,
                    cash=0,
                    unfunded=-funds,
                )
            )
            break
        repay = min(rcf, funds)
        rcf -= repay
        funds -= repay
        extra = min(senior + junior, funds * sweep / 100)
        prepay = min(extra, senior)
        senior -= prepay
        junior -= extra - prepay
        ending = senior + junior + rcf
        balance = opening + draw - required - repay - extra - ending
        cash = funds - extra
        rows.append(
            dict(
                year=year,
                revenue=revenue,
                ebitda=ebitda,
                interest=coupon,
                tax=tax,
                tax_losses=tax_loss,
                net_investment=investments,
                fcf=fcf,
                opening_debt=opening,
                mandatory=required,
                draw=draw,
                revolver_repaid=repay,
                sweep=extra,
                senior=senior,
                junior=junior,
                revolver=rcf,
                debt=ending,
                cash=cash,
                net_leverage=(ending - cash) / ebitda,
                check=balance,
                unfunded=0,
            )
        )
        sales = revenue

    def proceeds(m):
        return 0 if failed else max(0, ebitda * m - ending + cash)

    moic = proceeds(exit_multiple) / sponsor
    irr = moic**0.2 - 1
    note = (
        f"Funding shortfall in year {failed}. No rescue capital assumed. Equity recovery set to zero."
        if failed
        else "Illustrative five-year acquisition. Excess cash repays the revolver first. Sponsor returns include accumulated cash and assume no dividends."
    )
    return result(
        {
            "Sponsor equity": dollars(sponsor) + "M",
            "Equity multiple": f"{moic:.2f}×",
            "Gross IRR": pct(irr),
            "Liquidity": f"Failed Y{failed}" if failed else "Funded",
        },
        chart(
            "Debt paydown · USD millions",
            [x["year"] for x in rows],
            Debt=[x["debt"] for x in rows],
            Cash=[x["cash"] for x in rows],
            EBITDA=[x["ebitda"] for x in rows],
        ),
        rows,
        note,
        entry_ev=ev,
        fees=fees,
        entry_debt=leverage * 100,
        sponsor=sponsor,
        uses_check=ev + fees - leverage * 100 - sponsor,
        proceeds=proceeds(exit_multiple),
        irr=irr,
        default_year=failed,
        exit_sensitivity={
            str(exit_multiple + i): proceeds(exit_multiple + i) / sponsor
            for i in [-2, -1, 0, 1, 2]
        },
    )


def merger(premium, stock, cash, coupon, synergies, writeup, years, cost):
    # Equity purchase. Existing target debt and related interest are retained.
    offer = 1000 * (1 + premium / 100)
    equity = offer * stock / 100
    debt = offer - equity - cash
    if debt < 0:
        raise ValueError("Cash plus stock exceeds consideration.")
    issued = equity / 50
    shares = 100 + issued
    dtl = writeup * 0.25
    goodwill = offer - 650 - writeup + dtl
    if goodwill < 0:
        raise ValueError("Negative goodwill. Lower the write-up or revisit price.")
    rows = []
    for y, ramp in enumerate([0.35, 0.75, 1, 1, 1], 1):
        bn = 300 * 1.04 ** (y - 1)
        tn = 60 * 1.03 ** (y - 1)
        lost = cash * 0.04
        expense = debt * coupon / 100
        amort = writeup / years if y <= years else 0
        integration = cost * ([0.65, 0.35, 0, 0, 0][y - 1])
        runrate = bn + tn + (synergies * ramp - expense - lost - amort) * 0.75
        reported = runrate - integration * 0.75
        standalone = bn / 100
        hurdle = (
            (standalone * issued - tn) / 0.75 + expense + lost + amort + integration
        )
        rows.append(
            dict(
                year=y,
                buyer_income=bn,
                target_income=tn,
                interest=expense,
                foregone_income=lost,
                amortization=amort,
                synergies=synergies * ramp,
                integration=integration,
                combined_income=reported,
                standalone_eps=standalone,
                combined_eps=reported / shares,
                adjusted_eps=runrate / shares,
                accretion=reported / shares / standalone - 1,
                break_even_synergies=hurdle,
            )
        )
    return result(
        {
            "Y1 EPS impact": pct(rows[0]["accretion"]),
            "Y3 EPS impact": pct(rows[2]["accretion"]),
            "New debt": dollars(debt) + "M",
            "Goodwill": dollars(goodwill) + "M",
        },
        chart(
            "Earnings per share · USD",
            range(1, 6),
            Buyer=[r["standalone_eps"] for r in rows],
            Combined=[r["combined_eps"] for r in rows],
            ExIntegration=[r["adjusted_eps"] for r in rows],
        ),
        rows,
        "Illustrative share acquisition. Combined EPS includes integration costs. A positive EPS change alone does not establish value creation.",
        consideration=offer,
        new_shares_m=issued,
        shares_m=shares,
        new_debt=debt,
        deferred_tax_liability=dtl,
        goodwill=goodwill,
        sources_check=offer - equity - cash - debt,
        ppa_check=offer - 650 - writeup + dtl - goodwill,
    )
