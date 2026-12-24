# 04 / Portfolio Monte Carlo

**Interview opening.** If two risk models disagree, I want to know whether it comes from the historical sample, the distribution or the portfolio itself. Here the same two-rate exposure goes through two shock generators.

## What runs

The $100,000 example allocates 40% to a two-year proxy and the rest to a ten-year proxy. The Treasury snapshot ends in 2025. The default uses the final eight calendar years. The inputs are par yields, approximated as zero-coupon yields. That shortcut makes this a scenario exercise.

1. Difference consecutive observations in decimal rates. Sample paired changes in circular blocks of five days to retain some short-run clustering. Each block begins at a random historical index. Wrap at the last date if needed.
2. Independently simulate zero-mean Gaussian shocks. Factor the empirical covariance matrix into a triangular matrix, then multiply independent normal draws by it. The simulated two rates now move together. The bootstrap retains historical drift while this comparator has zero drift.
3. For maturity T, revalue each starting dollar by raising (1 + initial yield / 2) divided by (1 + shocked yield / 2) to 2T. This captures nonlinear sensitivity. Maturities stay fixed, so carry, coupon payments and roll are absent.
4. At the horizon sort losses. Value at risk is the 99th percentile. Expected shortfall averages the worst 1% of paths rounded up. Allocate each sleeve's loss on those same paths. The two contributions must sum to the portfolio result.

## What to show

With 10,000 paths, a 20-day horizon and seed 42, historical blocks give about $3,665 VaR and $4,211 expected shortfall. Gaussian VaR is around $3,771. This sample does not support a blanket claim that the bootstrap always gives a larger tail. The chart shows profit, so its lower band corresponds to losses.

Move the two-year allocation to 100%. VaR falls to about $1,171 and the ten-year tail contribution becomes zero. Shorter bonds are generally less sensitive to equal rate shocks. Change seed and path count to gauge simulation noise. The worst 1% contains only 100 paths by default.

**Challenge.** What would a trading desk need? Bootstrap an actual zero curve, price bond cash flows by payment date, account for carry and validate forecasts on fresh observations. Look at models/markets.py and tests/test_markets.py.

[Treasury yield archives](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives) · [Curve construction](https://home.treasury.gov/policy-issues/treasury-borrowing/interest-rate-statistics/treasury-yield-curve-methodology)
