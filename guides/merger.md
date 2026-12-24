# 08 / Merger accretion and dilution

**Interview opening.** A deal can dilute first-year earnings per share even when later savings make it accretive. The test compares the earnings brought in with new interest, lost cash income, purchase accounting and the extra shares issued. The acquisition is fictional.

## Reconstruct year one

All amounts are USD millions, except per-share figures. The target is valued at $1,000M before a 30% premium. The $1,300M equity purchase is financed with 40% stock, $150M cash and $630M debt. At $50 per buyer share the stock portion creates 10.4M shares. The total becomes 110.4M.

The target has $650M of book net assets. An extra $240M of intangibles creates a $60M deferred tax liability at 25%, assuming zero tax basis in the uplift. Goodwill is $1,300M less $650M less $240M plus $60M, or $470M. The eight-year straight-line amortization reduces annual accounting profit by $30M. The simplified model treats the corresponding deferred tax release within the 25% book tax adjustment.

1. Buyer income starts at $300M on 100M shares, or $3.00 standalone EPS. Target income is $60M. These figures are after tax and include existing debt costs.
2. The new debt costs $37.8M, cash used loses $6M of interest and intangibles cost $30M in year one. Savings deliver 35% of $35M. The first year absorbs 65% of $50M integration costs.
3. After the 25% tax adjustment, total earnings are $289.4625M. Divide by 110.4M shares to obtain about $2.62. The change relative to $3.00 is −12.60%.
4. The model grows standalone buyer and target income by 4% and 3%. Savings ramp to 75% then 100%. Integration costs finish after year two. EPS becomes 0.23% accretive in year three.

## Pitch the decision

Increase annual savings to $80M. Year three becomes 9.65% accretive but year one still dilutes. Inspect break_even_synergies in the exported rows. This is the cash saving needed in that year. Divide by the year's realization fraction to obtain the needed full run rate.

**Challenge.** EPS can rise simply because a buyer uses cheap financing. Value creation still depends on the present value of net synergies exceeding the premium and transaction costs. This is a book earnings model. It assumes a full-year close, unchanged debt principal, no refinancing and no issuance fees.

See models/banking.py and tests/test_deals.py for financing and allocation reconciliations. [Merger model concepts](https://www.wallstreetprep.com/knowledge/merger-model/)
