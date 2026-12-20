---
description: NSE bulk and block deals and institutional (FII/DII) activity
argument-hint: [SYMBOL] (optional filter)
---

Report institutional and large-deal activity. Optional symbol filter: `$ARGUMENTS`.

1. Run `python scripts/market_data.py deals --kind bulk` and `python scripts/market_data.py deals --kind block`.
2. If a symbol was given, filter to it. Otherwise show the 10 largest deals by value (quantity x price).
3. Table: Symbol | Client | Buy/Sell | Quantity | Price | Value (Rs crore).
4. Highlight names with repeated buying or selling by the same client, and deals above 1% of equity.
5. Search the web for the latest FII/DII net cash-market flow (state the date and source) and summarise the trend.

Rules:
- A big deal is not a signal by itself: explain that sellers can be promoters, funds rebalancing or arbitrage desks.
- If NSE blocks the request, say so; do not fabricate deals.
- End with: "Educational information only. Not SEBI-registered investment advice."
