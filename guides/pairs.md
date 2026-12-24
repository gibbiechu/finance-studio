# 05 / Brent and WTI statistical arbitrage

**Interview opening.** Two benchmark prices can move together while their difference still drifts. This study looks for a stable relationship, delays execution by one observation and charges trading costs on both legs. The important result is how little survives a cost stress.

## Research protocol

1. Join EIA Europe Brent and Cushing WTI dollar spot prices on common dates from 2010–25. The result is 3,920 rows. Use levels rather than logs because WTI went negative in 2020. No forward filling. The walk-forward period starts in 2016.
2. Every 21 observations fit Brent on an intercept and WTI over the prior 504 observations. Exclude the signal date. The fitted slope is the number of WTI barrels offsetting one Brent barrel. Run the Engle–Granger residual test with a constant and five fixed lags. The null is no cointegration. A p-value no higher than 0.10 and a positive slope permit a new trade. The test assumes integrated series and repeated tests can give false positives.
3. Divide the latest residual by the training residual standard deviation to get z. Sell the spread above +2 and buy it below −2, provided the magnitude is below 4. Freeze the slope and intercept for that position. Close after crossing the near-mean threshold, hitting the stop or reaching 30 observations. Liquidate before the final mark.
4. The signal on t−1 fills at the next common close t and first earns the change to t+1. One-way costs are dollars per barrel times one plus the absolute hedge ratio. The rows show the latest screen p-value, even if a live position still uses its original hedge.

## Demonstrate the uncomfortable result

With four cents per barrel per leg and side, the 16 round trips produce $16.64 gross and $14.03 net cumulative P&L per Brent barrel. Peak-to-trough drawdown is $11.44. Raise cost to 25 cents. Only about $0.29 remains. This is a unit exposure, not a percentage return. Do not annualize it as a fund track record.

**Why stop here?** The benchmark assessments differ in timing, location and grade. Spot marks cannot be executed as continuous futures. A tradeable version needs synchronized futures quotes, rolls, contract sizes, collateral, funding and slippage. A small sample of trades cannot establish an edge.

Inspect models/markets.py. The tests alter a future observation, refit from scratch and check the earlier history. They also reconcile charges and check the book ends flat.

[EIA Brent](https://www.eia.gov/dnav/pet/hist/rbrted.htm) · [EIA WTI](https://www.eia.gov/dnav/pet/hist/rwtcd.htm) · [Engle–Granger test](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.coint.html)

Source for the two daily series, U.S. Energy Information Administration, Petroleum & Other Liquids spot prices through December 2025. The aligned sample ends at the last common 2025 observation.
