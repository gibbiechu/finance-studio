# 09 / Backtesting Treasury loss limits

**Interview opening.** A 99% one-day value-at-risk limit is a forecast of a quantile, not the maximum possible loss. On 2,499 test observations, one model missed 21 times and the other 32 times. The ordering depends on how exact ties are handled.

## What gets measured

Long two-year risk and short ten-year risk at $1,000 of price sensitivity per basis point on each side. A one-basis-point narrowing of the ten-year minus two-year curve loses $1,000. Parallel moves cancel to first order.

- Historical simulation takes the 248th ordered loss out of the last 250 by default. No data from the day being predicted enters that limit.
- EWMA, an exponentially weighted moving average, estimates variance with 94% of its old value and 6% of the newest squared loss. Under a zero-mean normal model, multiply the resulting standard deviation by about 2.326 for a 99% limit.
- The first 250 changes initialize variance. Scoring starts in 2016 and continues through 2025. A breach is strictly greater than the forecast. Nineteen additional losses equaled the historical limit. Counting those makes the total 40.
- A quantile loss puts 99 cents of penalty on each dollar over the limit and a cent on each unused dollar. Compare scores on identical dates. Resample paired differences in circular blocks of 20 dates, 2,000 times. The default 95% interval for EWMA minus historical is approximately −$12.53 to +$4.92 in scoring units. That includes zero.

## Demo and challenge

Change decay to 0.90. EWMA reacts faster, yet breaches rise to 38. A large favorable move can raise the variance forecast just like a loss. The historical model is unchanged. Inspect 10 February 2022 in the CSV. The $16,000 loss exceeded both default limits.

The Kupiec p-values test unconditional breach frequency under independent hits. They do not rule out clustered misses. Treasury rates are rounded and the curve methodology changed in 2021. Carry, funding, hedging costs and nonlinear repricing are omitted. Choose a fresh sample before claiming a general pattern.

See models/risk.py and models/markets.py. Tests perturb future rates to check forecast timing.

[Treasury archives](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives) · [Federal Reserve backtesting review](https://www.federalreserve.gov/Pubs/FEDS/2005/200521/200521pap.pdf)
