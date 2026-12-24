# 07 / Leveraged buyout

**Interview opening.** A buyer using debt can boost equity returns, but cash has to cover interest and required principal along the way. This model asks whether the sponsor can reach the exit without a cash shortfall. The example company and financing terms are fictional.

## Tie the opening balance

The business begins with $500M of sales and $100M of EBITDA, earnings before interest, taxes, depreciation and amortization. At 10× EBITDA the enterprise costs $1,000M. The acquisition is cash-free and debt-free. Transaction fees add 2% of price and financing fees add 1.5% of initial debt. Total uses are $1,028.25M.

The default 5.5× borrowing funds $550M, split $440M senior and $110M junior. Sponsor equity is the remaining $478.25M. All dollar amounts in the schedule are millions.

## Read the annual cash waterfall

1. Revenue compounds at 5%. The 20% starting EBITDA margin gradually adds two percentage points over five years. Year one revenue is $525M and EBITDA is $107.1M.
2. Interest uses opening debt balances. The senior rate is 7%, junior 11.5%, and the revolver costs two points above senior. Interest is paid in cash. Deduct depreciation at 3% of sales and interest to calculate taxable earnings. Apply 25% tax after losses carried forward.
3. Deduct capital spending and incremental working capital of 12% of sales growth. Amortize 1% of original senior principal each year, capped by the outstanding balance.
4. Draw the $50M revolving facility to cover deficits. If exhausted, the case stops and assumes no equity recovery. Otherwise pay down the revolver first, then sweep 80% of available cash including prior retained balances toward senior and then junior debt. Unused cash earns nothing.
5. Exit equity equals final EBITDA times exit multiple, less debt plus cash, floored at zero. Divide by initial equity for MOIC, the money multiple. With no interim distributions, its fifth root less one is the annualized gross return.

## What to show

At an unchanged 10× exit, the example earns 2.21× and 17.22% gross annualized. Turn off the cash sweep. Return falls to 16.91% because the company carries higher interest expense. Then try 9× leverage, 20% senior interest, 15% capex and a −10 point margin change. This case fails in year one.

**What is missing?** No covenant tests, fees on undrawn revolver, interest deductibility caps, management rollover or recovery analysis. An actual acquisition would need lender documents. A modeled shortfall is a liquidity warning, not a legal conclusion.

Code lives in models/banking.py. Tests reconcile sources and uses, annual cash, debt and exit proceeds. [LBO training reference](https://www.wallstreetprep.com/knowledge/basics-of-an-lbo-model/) · [Cash sweeps](https://www.wallstreetprep.com/knowledge/cash-sweep/)
