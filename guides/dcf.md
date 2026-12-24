# 01 / Apple discounted cash flow

**Interview opening.** The question is whether Apple's mix shift toward Services can support a $342.43 reference price. The base case yields $226.27 per share. Keeping the other inputs fixed, Services needs to grow about 25.2% a year for five years to match that price. That is a conditional hurdle. Several assumptions could move together.

## Rebuild it on paper

1. Start with the FY2026 filing. All money figures below are USD millions. Product sales of 355,533 less costs of 215,874 give 139,659 gross profit. Services sales of 123,301 less costs of 29,358 give 93,943. Subtract R&D of 45,765 and selling and administrative costs of 29,774. The result ties to reported operating income of 158,063.
2. Sales grow separately at 6% and 13% for five years. The first year reaches 376,864.98 and 139,330.13. From year six, growth fades in equal steps to 3% by year ten. Hold product gross margin constant. Transition Services margin by the selected number of percentage points and operating costs toward 16% of sales over five years.
3. Apply an assumed 18% tax to operating income to estimate after-tax operating profit (NOPAT). The business needs capital to grow. Each $3 of additional revenue consumes $1 of net investment. That proxy includes working capital and net fixed investment. Do not subtract depreciation or capex again. First-year free cash flow to the firm (FCFF) is 129,020.51.
4. Discount ten annual cash flows to fiscal year end at 8.5%. For year eleven, multiply year-ten NOPAT by 1.03, then keep 88% as cash flow. The remaining 12% equals 3% stable growth divided by 25% return on incremental capital. Divide that cash flow by 8.5% less 3%, then discount ten years. The terminal value supplies 61.78% of operating value.
5. Roll the operating value forward 88 days to 23 December 2026. Add cash and securities of 136,935 less commercial paper and term debt of 80,111. Divide equity value by 14,532.182 million October basic shares. The model holds net cash fixed during the stub. It does not separately price options, future buybacks or minimum operating cash.
6. The reverse calculation brackets annual Services growth between −10% and 50% and finds a root for model value less the reference. An out-of-range result means this interval failed to bracket a solution.

## Show the sensitivity

Set cost of capital to 7%, then run. The value rises to $311.79 and required Services growth falls to 15.8%. Set stable growth to 3.5% as well and the output reaches about $341.90. These are deliberately chosen sensitivities. The 8.5% default is an analyst assumption, not an independently estimated capital cost. A defensible next step would estimate debt and equity costs with dated inputs.

**If challenged on circular reasoning.** The reference price only sets the reverse valuation target and comparison. Change the reference and check that intrinsic value stays the same. Open the calculation table and export the ten rows. The PV column is at fiscal year end, before the 88-day adjustment.

Source files are data/apple.json and models/equity.py. Tests in tests/test_deals.py cover the balance sheet bridge, sensitivity center and inverse solution.

[Apple FY2026 10-K, pp. 32 and 34 and cover](https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/aapl-20260926.htm) · [Stock price history](https://investor.apple.com/stock-price/default.aspx) · [Damodaran valuation notes](https://pages.stern.nyu.edu/~adamodar/pdfiles/eqnotes/valpacket1spr24.pdf)
