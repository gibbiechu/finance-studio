# 03 / Options surface and delta hedging

**Interview opening.** A quoted option premium contains an implied level of risk. I can extract it across strikes and maturities, then ask how much a daily hedge would actually earn or lose under a different volatility assumption.

## From quotes to hedges

1. This public example uses 126 synthetic BTC option quotes. Run `python synthetic_chain.py` to rebuild them. For each of six expiries the generator applies a curved volatility smile to 21 strikes and places bid and ask 2% either side of model price. These are controlled inputs for testing the inversion and hedge, with no evidence of real market mispricing. The optional snapshot script collects a separate candidate chain from Deribit for local analysis.
2. With zero interest, convert each coin premium into model dollar units by multiplying by its expiry forward. Under Black-76 the call price is F times N(d1) less K times N(d2). Here N is the cumulative normal probability, d1 is log(F/K) divided by volatility times square-root time plus half that volatility-time term, and d2 subtracts the term. Puts follow parity. Solve for volatility with a bracketed root finder at bid, mid and ask. The model is a forward-price approximation for analysis, not inverse BTC collateral accounting.
3. Interpolate total variance (volatility squared times time) first along log strike divided by forward and then across expiries. The visible grid shows nearby quotes. The price uses interpolation. No extrapolation. No global static-arbitrage constraints, so bumps can remain.
4. Forward delta measures the first-order price change per dollar of forward change. Gamma measures how quickly delta changes. Vega here is per volatility point, theta per calendar day. The server returns all four under Calculations and checks.
5. Simulate 2,000 zero-drift lognormal forward paths. Buy the option, offset its delta with futures and rebalance daily. Charge the selected fee on changes in hedge notional and on closing. Final profit includes payoff, hedge gains and fees less premium. The bands are pointwise percentiles.

## Live demonstration

At a hypothetical $48,000 forward, 100% strike and 60 days, the interpolated volatility is about 60.00% and the call costs about $4,646.89. The simulated volatility defaults to 55%. Mean profit is negative. Change fees from 2 bp to zero with the seed unchanged. The loss narrows from about $404 to $371. Fees alone cannot explain it.

**Defend it.** Explain why a long option can lose when realized volatility is lower than implied. An ideal continuous hedge differs from a daily hedge. The model omits jumps, liquidity impact, stochastic skew, basis, settlement mechanics and margin constraints. The mean has sampling error. Repeat with different seeds.

Inspect models/options.py and tests/test_pricing.py. Tests check parity, all retained midpoints, surface knots, finite-difference Greeks and the effect of fees. snapshot.py documents the public feed and filters. Check data rights before redistributing exchange snapshots.

[Deribit inverse contract terms](https://support.deribit.com/hc/en-us/articles/31424939096093-Inverse-Options) · [Quote collection](https://docs.deribit.com/articles/options-data-collection-best-practices) · [Pricing background](https://www.optionseducation.org/advancedconcepts/black-scholes-formula)
