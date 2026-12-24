# 06 / Limit order book

**Interview opening.** The engine is a tiny simulated exchange. Given the same messages in the same order, it produces the same trade tape and resting book. The key constraint is that no unit can disappear, trade twice or jump priority.

## Paste this example into Order instructions

    BUY A 100 20
    BUY B 100 25
    BUY C 102 10
    REPLACE A 100 15
    SELL Z 99 30

C fills 10 at 102 because it offers the best bid. A fills 15 at 100 before B fills the final 5. Reducing A at the same price kept its queue position. Now replace the fourth line with REPLACE A 100 30. Increasing quantity loses priority, so B fills ahead of A. Prices are integer ticks and sizes are positive whole lots.

## Command reference

- BUY or SELL, fresh alphanumeric ID, price, size, then optionally GTC, IOC or FOK.
- GTC rests any remainder until cancelled. IOC immediately discards the remainder. FOK first checks whether the entire quantity can execute and otherwise trades nothing.
- MARKET BUY G 25 consumes available asks in order and cancels a remainder. MARKET SELL works symmetrically.
- CANCEL A removes a live order. REPLACE A 101 30 changes price and size. A new price or larger size forfeits priority. IDs cannot be reused across new orders within a run.
- Each run replays a fresh book of up to 500 commands. A bad line rejects the run and reports its event number.

The maker is the resting order. The taker trades at the maker's price. Volume-weighted average price divides the sum of fill price times lots by executed lots. Blank chart segments mean one side is empty.

## What the code guarantees

After each event the best bid must sit below the best ask whenever both exist. Submitted lots equal removed lots plus resting lots plus twice executed lots. Every trade consumes both a buy and a sell. Replacements losing priority count as a removal and a new submission. Tests include randomized replays.

**Engineering trade-off.** The Python model sorts the live order IDs on each event, with stable sorting preserving insertion priority. This costs O(n log n) per sort. For higher throughput use price-indexed queues, an order locator, sequence numbers and a durable event journal. It has no exchange connection, latency model, account risk checks or self-trade prevention.

See models/book.py and tests/test_book.py. [CME matching examples](https://www.cmegroup.com/education/articles-and-reports/overview-what-makes-ags-markets-work) show why venue rules matter. This venue implements only price-time priority.
