# 02 / Apple investment committee pitch

**One-minute investment thesis, 23 December 2026.** At $342.43, I would pass under the base assumptions. Services is an exceptional business. It accounts for about 26% of sales and 40% of gross profit. It also earned a 76.2% gross margin against 39.3% for products. The valuation issue is how long that advantage can compound. At an 8.5% discount rate and 6% product growth, the reference price requires five years of approximately 25% Services growth. The latest fiscal year delivered about 13%. My base case is $226, with scenarios from roughly $162 to $327. A lower required return is the most credible challenge to this conclusion.

## Present the six slides

1. **Decision.** Give the price, date and the condition behind the stance. The app uses a discretionary 15% band around the reference. Below the band it says Pass, within it Watch, above it Investigate upside. These labels are a discussion framework.
2. **Business quality.** Divide Services gross profit of $93.94B by total gross profit of $233.60B. A high gross margin helps mix, but shared expenses still matter.
3. **The market hurdle.** Describe the reverse DCF. If asked whether the market really forecasts 25.2%, say no. This is one solution with other variables fixed.
4. **Range.** The bear reduces five-year product growth by three points, Services growth by four and Services gross margin by three, and adds 75 basis points to the discount rate. The bull reverses all four changes. Neither has an assigned probability.
5. **Counterargument.** Try 7% WACC and 3.5% terminal growth in the linked DCF. Value nearly matches the quote even without faster Services growth. A 7.5% discount rate plus 9% product growth, 17% Services growth and three extra points of Services margin gives $345.81. The conclusion can reverse. Explain the business evidence you would require before using those assumptions.
6. **What to watch.** Review the next two quarterly reports for Services growth three points away from the assumption, sustained for two quarters. Rebuild if Services margin falls below 73%. Watch hardware upgrade demand and distribution terms. These are proposed review triggers. No monitoring is scheduled.

## Demonstrate it

Use **Pitch these assumptions** in the DCF. Step through the pitch. **Save slides** produces a portable HTML deck of the selected case. Open it locally, use arrow keys, expand Speaker notes and print from the browser. The bundled Apple-Pitch.html uses defaults. Use **Open matching DCF** to carry edits back. Selecting a sidebar item starts its defaults.

The code in models/equity.py computes the cases once. pitch.py turns the result into slides. Tests assert that the pitch and DCF agree. See the DCF guide for the 88-day adjustment and reinvestment assumptions. Historical case study only.

[Financial statements](https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/aapl-20260926.htm) · [Reference close](https://investor.apple.com/stock-price/default.aspx)
